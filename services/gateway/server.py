"""ComputeMesh OpenAI & Ollama Compatible Distributed Streaming Gateway Server.

Provides OpenAI-compatible endpoints (/v1/chat/completions, /v1/models) and
Ollama-compatible endpoints (/api/chat, /api/generate, /api/tags, /api/show, /api/version),
integrated with double-entry financial metering, Stripe Connect payouts, and Free Teaser testing.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import logging
import os
import sqlite3
import sys
import threading
import time
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlparse

from cm_project_bootstrap import REPO_ROOT
from services.billing.accounting import AccountingStore
from services.billing.ledger import InsufficientBalanceError, Ledger
from services.billing.owner_accounts import OwnerAccountStore, OwnerAccountStoreError
from services.billing.stripe_connect import SettlementExecutor, StripeConnectService
from services.billing.stripe_integration import (
    StripePaymentService,
    StripeSessionStore,
    stripe_session_store_path_from_env,
)
from services.billing.threadsafe_ledger import ThreadSafeLedger
from services.common.config import CONFIG
from services.gateway.ai_act_compliance import (
    attach_art50_envelope,
    build_art50_json_headers,
    build_art50_stream_headers,
    scan_inference_payload_for_prohibited_practices,
)
from services.gateway.auth import (
    GatewayAuthManager,
    extract_bearer_token,
    resolve_client_ip,
)
from services.gateway.catalog import (
    current_models,
    model_modalities,
    model_modality_flags,
    resolve_model_id,
)
from services.gateway.dashboard import (
    NODE_TELEMETRY_REGISTRY,
    _extract_candidate_local_urls,
    fresh_node_telemetry_entries,
    render_node_remote_dashboard_html,
    save_node_telemetry_registry,
)
from services.gateway.inference import InferenceEngine
from services.gateway.inference_backend import InferenceBackendError
from services.gateway.metrics_exporter import MetricsRegistry
from services.gateway.routes_billing import BillingRoutesHandler
from services.gateway.routes_provider import ProviderRoutesHandler
from services.gateway.teaser import TeaserQuotaManager, get_teaser_paywall_message
from services.mcp.platform.artifacts import (
    ArtifactAccessDenied,
    ArtifactNotFound,
    ArtifactStore,
)
from services.mcp.platform.session import (
    AgentSessionStore,
    ApprovalStatus,
    SessionStateConflict,
    TurnStatus,
)
from services.mcp.platform.session_projection import (
    SessionProjectionDenied,
    authorize_session,
    project_approval,
    project_approvals,
    project_events,
    project_item,
    project_items,
    project_session,
    project_sessions,
    project_turn,
    project_turns,
)
from services.portal.passkey_routes import (
    FLEET_ACCOUNT_STORE,
    PasskeyAuthHandler,
    session_account_from_headers,
)
from services.portal.routes_downloads import get_download_file_response
from services.portal.routes_payouts import PortalPayoutsHandler

from services.gateway.security import (
    GLOBAL_RATE_LIMITER,
    MAX_REQUEST_PAYLOAD_BYTES,
    SECURITY_HEADERS,
    sanitize_error_message,
)

logger = logging.getLogger(__name__)


def _resolve_owner_account_store_path() -> Path:
    env_path = os.environ.get("COMPUTEMESH_OWNER_ACCOUNTS_DB_PATH")
    if env_path:
        return Path(env_path)
    if sys.platform == "win32":
        return Path.home() / ".computemesh" / "owner_accounts.db"
    p = Path("/var/lib/computemesh/owner_accounts.db")
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        return p
    except OSError:
        return Path("/tmp/computemesh_owner_accounts.db")


COMMUNITY_POOL_OWNER_ID = "community_dev_pool"
OWNER_ACCOUNT_STORE = OwnerAccountStore(_resolve_owner_account_store_path())
try:
    OWNER_ACCOUNT_STORE.ensure_owner(COMMUNITY_POOL_OWNER_ID, display_name="Community Dev Pool")
except (OSError, RuntimeError, sqlite3.Error):
    pass
_NODE_HEARTBEAT_LOCK = threading.RLock()
_MAX_HEARTBEAT_NONCE_HISTORY = 256


def owner_id_for_key(owner_key: str) -> str | None:
    """Derive a stable owner_id from a shared fleet owner key.

    The raw key is never stored; only this derived id is persisted in
    OWNER_ACCOUNT_STORE, so recovering the original key from the database is
    not possible. Requires a non-empty, valid secret key.
    """
    cleaned = str(owner_key or "").strip()
    if not cleaned:
        return None
    return "acct_" + hashlib.sha256(cleaned.encode("utf-8")).hexdigest()[:24]


def _heartbeat_nonce_history(node_data: dict[str, Any] | None) -> list[str]:
    if not isinstance(node_data, dict):
        return []
    raw = node_data.get("heartbeat_nonces", [])
    if not isinstance(raw, list):
        return []
    return [str(item).strip() for item in raw if str(item).strip()][-_MAX_HEARTBEAT_NONCE_HISTORY:]


def _commit_heartbeat_record(
    *,
    node_id: str,
    auth_token: str,
    previous_node_id: str,
    incoming_public_key: str,
    nonce: str,
    record: dict[str, Any],
    owner_id: str | None,
) -> tuple[bool, str | None]:
    """Atomically apply a heartbeat, replay check, and explicit alias retirement."""
    with _NODE_HEARTBEAT_LOCK:
        aliases = [
            old_id
            for old_id, old_node in NODE_TELEMETRY_REGISTRY.items()
            if old_id != node_id
            and old_node.get("auth_token") == auth_token
            and not old_node.get("is_peer_relay", False)
        ]
        if aliases and (not previous_node_id or previous_node_id not in aliases):
            return False, "explicit previous_node_id is required to rename an authenticated node"

        if previous_node_id and previous_node_id != node_id:
            previous = NODE_TELEMETRY_REGISTRY.get(previous_node_id)
            if previous is not None:
                if previous.get("auth_token") != auth_token:
                    return False, "previous_node_id does not match the authenticated node"
                previous_pub = str(previous.get("public_key", "")).strip()
                if previous_pub and incoming_public_key and previous_pub.lower() != incoming_public_key.lower():
                    return False, "public key does not match the authenticated previous node"

        current = NODE_TELEMETRY_REGISTRY.get(node_id)
        current_history = _heartbeat_nonce_history(current)
        alias_histories = [
            _heartbeat_nonce_history(NODE_TELEMETRY_REGISTRY.get(alias))
            for alias in aliases
        ]
        if nonce and (
            nonce in current_history
            or any(nonce in history for history in alias_histories)
        ):
            return False, "heartbeat nonce replay detected"

        history = current_history
        if nonce:
            history = (history + [nonce])[-_MAX_HEARTBEAT_NONCE_HISTORY:]
        committed = dict(record)
        committed["heartbeat_nonces"] = history
        committed["previous_node_id"] = previous_node_id

        for old_id in aliases:
            old_node = NODE_TELEMETRY_REGISTRY.pop(old_id, None)
            old_owner_id = str((old_node or {}).get("owner_id", "")).strip() or owner_id
            if old_owner_id:
                OWNER_ACCOUNT_STORE.unbind_provider_node(old_owner_id, old_id)

        NODE_TELEMETRY_REGISTRY[node_id] = committed
        save_node_telemetry_registry(NODE_TELEMETRY_REGISTRY)
    return True, None


def _validate_client_tools(value: Any) -> list[dict[str, Any]] | None:
    """Validate client-owned OpenAI function tools before forwarding them."""
    if value is None or value == []:
        return None
    if not isinstance(value, list) or len(value) > 128:
        raise ValueError("tools must be an array with at most 128 entries")
    result: list[dict[str, Any]] = []
    names: set[str] = set()
    for tool in value:
        if not isinstance(tool, dict) or tool.get("type") != "function":
            raise ValueError("only function tools are supported")
        function = tool.get("function")
        if not isinstance(function, dict):
            raise TypeError("tool function must be an object")
        name = str(function.get("name", "")).strip()
        if not name or len(name) > 128 or name in names:
            raise ValueError("tool names must be non-empty, unique, and at most 128 characters")
        parameters = function.get("parameters", {})
        if not isinstance(parameters, dict):
            raise TypeError("tool parameters must be a JSON schema object")
        names.add(name)
        result.append(tool)
    return result


def _extract_discrete_hardware_fingerprint(n: dict[str, Any]) -> tuple[Any, ...]:
    inv = n.get("inventory", {}) if n else {}
    gpus = inv.get("gpus", []) if inv else []
    from tools.appliance.hardware_detector import is_integrated_display_adapter
    discrete = []
    for g in gpus:
        if isinstance(g, dict):
            v = str(g.get("vendor", "")).strip().lower()
            m = str(g.get("model_name", "")).strip()
            vr = int(g.get("vram_bytes", 0) or 0)
            if g.get("healthy", True) and not is_integrated_display_adapter(v, m):
                discrete.append((v, m, vr))
        elif isinstance(g, str) and g.strip():
            discrete.append(("gpu_name", g.strip()))
    if discrete:
        discrete.sort(key=lambda x: str(x))
        return tuple(discrete)
    total_vr = int(inv.get("total_vram_bytes", 0) or 0)
    if total_vr > 0:
        return ("vram_only", total_vr)
    return ()


def _build_fleet_payload(
    owner_id: str | None,
    *,
    include_remote_urls: bool = False,
    limit: int | None = None,
    offset: int = 0,
    status_filter: str | None = None,
) -> dict[str, Any]:
    """Shared node summary for both the raw owner_key fleet API and the
    passkey-session-authenticated portal fleet view (services/portal/passkey_routes.py)."""
    from services.portal.passkey_routes import FLEET_ACCOUNT_STORE
    from tools.appliance.hardware_detector import is_integrated_display_adapter

    now = datetime.now(UTC)
    online_max_age_seconds = 45
    stale_max_age_seconds = 300

    # P0 FIX: Never pop/purge registered or enrolled nodes from registry.
    # All known nodes remain persistent and are classified with explicit status.

    bound_node_ids = list(OWNER_ACCOUNT_STORE.list_provider_nodes(owner_id)) if owner_id else []
    if owner_id and owner_id.startswith("facc_"):
        acc = FLEET_ACCOUNT_STORE.get_account(owner_id)
        if acc and acc.owner_key:
            alt_id = owner_id_for_key(acc.owner_key)
            if alt_id and alt_id != owner_id:
                for nid in OWNER_ACCOUNT_STORE.list_provider_nodes(alt_id):
                    if nid not in bound_node_ids:
                        bound_node_ids.append(nid)
    elif owner_id and owner_id.startswith("acct_"):
        for facc in [FLEET_ACCOUNT_STORE.get_account_by_email("frede@inetconnector.com")]:
            if facc and facc.owner_key and owner_id_for_key(facc.owner_key) == owner_id:
                for nid in OWNER_ACCOUNT_STORE.list_provider_nodes(facc.account_id):
                    if nid not in bound_node_ids:
                        bound_node_ids.append(nid)
    if owner_id == COMMUNITY_POOL_OWNER_ID:
        for nid, nd in NODE_TELEMETRY_REGISTRY.items():
            if (nd.get("owner_id") == COMMUNITY_POOL_OWNER_ID or nd.get("is_community_pool")) and nid not in bound_node_ids:
                bound_node_ids.append(nid)
    elif not bound_node_ids and owner_id is None:
        # Fallback to direct nodes in telemetry registry
        bound_node_ids = [nid for nid, nd in NODE_TELEMETRY_REGISTRY.items() if not nd.get("is_peer_relay", False)]

    candidates = []
    for node_id in bound_node_ids:
        n = NODE_TELEMETRY_REGISTRY.get(node_id)
        if not n:
            continue

        updated_at_ts = 0.0
        updated_at_str = str(n.get("updated_at", "")).strip() if not n.get("is_peer_relay", False) else ""
        age_seconds = float("inf")
        if updated_at_str:
            try:
                ts = datetime.fromisoformat(updated_at_str)
                updated_at_ts = ts.timestamp()
                age_seconds = (now - ts).total_seconds()
            except (TypeError, ValueError):
                age_seconds = float("inf")

        is_quarantined = bool(n.get("is_quarantined", False) or n.get("quarantined", False))
        if is_quarantined:
            status = "quarantined"
            is_online = False
        elif age_seconds <= online_max_age_seconds:
            status = "online"
            is_online = True
        elif age_seconds <= stale_max_age_seconds:
            status = "stale"
            is_online = False
        else:
            status = "offline"
            is_online = False

        clock_skew_ms = n.get("clock_skew_ms")
        if clock_skew_ms is None and age_seconds != float("inf"):
            clock_skew_ms = round(abs(age_seconds) * 1000, 1)

        candidates.append({
            "node_id": node_id,
            "data": n,
            "status": status,
            "is_online": is_online,
            "updated_at_ts": updated_at_ts,
            "age_seconds": age_seconds,
            "clock_skew_ms": clock_skew_ms,
            "hw_sig": _extract_discrete_hardware_fingerprint(n),
            "auth_token": str(n.get("auth_token", "")).strip(),
            "client_ip": str(n.get("client_ip", "")).strip(),
        })

    status_priority = {"online": 0, "stale": 1, "offline": 2, "quarantined": 3}
    candidates.sort(key=lambda x: (status_priority.get(x["status"], 99), -x["updated_at_ts"]))

    seen_physical_keys: dict[Any, str] = {}
    deduped_candidates = []
    alias_collisions = []

    for c in candidates:
        token = c["auth_token"]
        ip = c["client_ip"]
        hw = c["hw_sig"]

        phys_key = None
        if token and not token.startswith("peer_relayed_"):
            phys_key = ("token", token)
        elif ip and hw:
            phys_key = ("ip_hw", ip, hw)

        if phys_key and phys_key in seen_physical_keys:
            primary_nid = seen_physical_keys[phys_key]
            c["alias_collision"] = True
            c["duplicate_of"] = primary_nid
            collision_record = {
                "duplicate_node_id": c["node_id"],
                "primary_node_id": primary_nid,
                "collision_key": phys_key[0],
                "detected_at": now.isoformat().replace("+00:00", "Z"),
            }
            alias_collisions.append(collision_record)
            continue

        if phys_key:
            seen_physical_keys[phys_key] = c["node_id"]
        c["alias_collision"] = False
        c["duplicate_of"] = None
        deduped_candidates.append(c)

    nodes_out = []
    total_vram_bytes = 0
    total_tflops = 0.0
    online_count = 0
    stale_count = 0
    offline_count = 0
    quarantined_count = 0

    target_version = CONFIG.appliance_version

    for c in deduped_candidates:
        node_id = c["node_id"]
        n = c["data"]
        status = c["status"]
        is_online = c["is_online"]

        if status == "online":
            online_count += 1
        elif status == "stale":
            stale_count += 1
        elif status == "quarantined":
            quarantined_count += 1
        else:
            offline_count += 1

        inv = n.get("inventory", {}) if n else {}
        telem = n.get("telemetry", {}) if n else {}
        gpus = inv.get("gpus", []) if inv else []
        healthy_gpus = [
            g for g in gpus
            if (isinstance(g, dict) and not is_integrated_display_adapter(g.get("vendor", "unknown"), g.get("model_name", "")))
            or isinstance(g, str)
        ]
        node_vram = sum(g.get("vram_bytes", 0) for g in healthy_gpus if isinstance(g, dict))
        if node_vram == 0 and inv.get("total_vram_bytes", 0) > 0:
            node_vram = inv.get("total_vram_bytes", 0)
        node_tflops = float(telem.get("local_compute_tflops", 0.0) or 0.0)

        if is_online and not c["alias_collision"]:
            total_vram_bytes += node_vram
            total_tflops += node_tflops

        node_version = str(n.get("version") or n.get("appliance_version") or target_version).strip()
        commit_sha = n.get("commit_sha")
        protocol_version = n.get("protocol_version", 2)
        models = n.get("models") or inv.get("models") or []

        if status in ("offline", "stale"):
            update_status = "BLOCKED/OFFLINE"
        elif status == "quarantined":
            update_status = "BLOCKED/QUARANTINED"
        elif node_version == target_version:
            update_status = "UP_TO_DATE"
        else:
            update_status = "UPDATE_AVAILABLE"

        display_name = str(n.get("display_name") or n.get("name") or node_id).strip()

        raw_runtime = telem.get("model_runtime") or telem.get("model_engine") or {}
        model_runtime = raw_runtime if isinstance(raw_runtime, dict) else {}
        engine_ready = bool(
            model_runtime.get("ready", False)
            or str(model_runtime.get("state", "")).upper() in ("READY", "RUNNING")
            or str(model_runtime.get("inference_state", "")).upper() in ("INFERENCE_READY", "READY")
        )
        engine_state = str(model_runtime.get("state", "stopped" if not engine_ready else "running"))
        engine_error = str(model_runtime.get("last_error", "") or "")
        compute_measurement = str(telem.get("compute_measurement", "unavailable" if node_tflops == 0.0 else "measured"))
        inference_ready = bool(is_online and engine_ready)

        gpu_counts: dict[str, int] = {}
        for g in gpus:
            g_name = (g.get("model_name") if isinstance(g, dict) else str(g)).strip()
            if g_name:
                gpu_counts[g_name] = gpu_counts.get(g_name, 0) + 1
        gpu_summary_parts = [f"{cnt}x {name}" if cnt > 1 else name for name, cnt in gpu_counts.items()]
        gpu_summary = ", ".join(gpu_summary_parts) if gpu_summary_parts else "CPU / Keine diskrete GPU"

        node_entry = {
            "node_id": node_id,
            "display_name": display_name,
            "status": status,
            "is_online": is_online,
            "is_community_pool": bool(owner_id == COMMUNITY_POOL_OWNER_ID or n.get("owner_id") == COMMUNITY_POOL_OWNER_ID or n.get("is_community_pool")),
            "claimed": bool(owner_id != COMMUNITY_POOL_OWNER_ID and not (n.get("owner_id") == COMMUNITY_POOL_OWNER_ID or n.get("is_community_pool"))),
            # Mobile heartbeat proves device presence, not that a tested
            # inference runtime is ready for paid fleet scheduling.
            "available_for_routing": is_online and not c["alias_collision"] and not n.get("mobile_device", False),
            "vram_gb": round(node_vram / (1024**3), 1),
            "tflops": round(node_tflops, 1) if is_online else 0.0,
            "gpus": [(g.get("model_name") if isinstance(g, dict) else str(g)) for g in gpus] if gpus else [],
            "gpu_count": len(gpus),
            "gpu_summary": gpu_summary,
            "inference_ready": inference_ready,
            "model_runtime_state": engine_state,
            "model_runtime_error": engine_error,
            "compute_measurement": compute_measurement,
            "model_runtime": model_runtime,
            "updated_at": n.get("updated_at") if n else None,
            "last_seen": n.get("updated_at") if n else None,
            "clock_skew_ms": c["clock_skew_ms"],
            "software_version": node_version,
            "commit_sha": commit_sha,
            "protocol_version": protocol_version,
            "auth_status": "quarantined" if status == "quarantined" else ("authenticated" if (c["auth_token"] or n.get("mobile_device", False)) else "unauthenticated"),
            "is_enrolled": True,
            "capabilities": {
                "gpus": gpus,
                "vram_bytes": node_vram,
                "models": models,
            },
            "update_status": update_status,
            "alias_collision": c["alias_collision"],
            "duplicate_of": c["duplicate_of"],
            "dashboard_port": n.get("dashboard_port", 8080) if n else 8080,
            "payout_address": n.get("payout_address", "") if n else "",
            "network": n.get("network", {}) if n else {},
            "workspaces": n.get("workspaces", []) if n else [],
            "candidate_local_urls": _extract_candidate_local_urls(n) if n else [],
        }
        if include_remote_urls and n:
            node_entry["remote_url"] = f"/node/{node_id}"

        if not status_filter or status_filter == status:
            nodes_out.append(node_entry)

    total_nodes_count = len(nodes_out)
    if offset > 0 or limit is not None:
        start_idx = max(0, offset)
        end_idx = start_idx + limit if limit is not None else len(nodes_out)
        paged_nodes = nodes_out[start_idx:end_idx]
        has_more = end_idx < total_nodes_count
    else:
        paged_nodes = nodes_out
        has_more = False

    is_suspended = False
    suspension_reason = None
    banned_at = None
    if owner_id:
        try:
            from services.portal.passkey_routes import FLEET_ACCOUNT_STORE
            if FLEET_ACCOUNT_STORE.is_fleet_banned(owner_id):
                is_suspended = True
                binfo = FLEET_ACCOUNT_STORE.get_fleet_ban_info(owner_id)
                if binfo:
                    suspension_reason = binfo.get("reason")
                    banned_at = binfo.get("banned_at")
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            logger.debug("fleet ban lookup failed: %s", exc, exc_info=True)
        if not is_suspended and OWNER_ACCOUNT_STORE.is_owner_banned(owner_id):
            is_suspended = True
            binfo = OWNER_ACCOUNT_STORE.get_owner_ban_info(owner_id)
            if binfo:
                suspension_reason = binfo.get("reason")
                banned_at = binfo.get("banned_at")

    payload_dict = {
        "owner_id": owner_id,
        "total_nodes_bound": len(deduped_candidates),
        "total_nodes_known": total_nodes_count,
        "total_nodes_online": online_count,
        "total_nodes_stale": stale_count,
        "total_nodes_offline": offline_count,
        "total_nodes_quarantined": quarantined_count,
        "status_summary": {
            "online": online_count,
            "stale": stale_count,
            "offline": offline_count,
            "quarantined": quarantined_count,
        },
        "total_vram_gb": round(total_vram_bytes / (1024**3), 1),
        "total_tflops": round(total_tflops, 1),
        "nodes": paged_nodes,
        "total_nodes_count": total_nodes_count,
        "limit": limit,
        "offset": offset,
        "has_more": has_more,
        "alias_collisions": alias_collisions,
        "target_software_version": target_version,
        "is_community_pool": bool(owner_id == COMMUNITY_POOL_OWNER_ID),
        "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }
    if is_suspended:
        payload_dict["is_suspended"] = True
        payload_dict["suspension_reason"] = suspension_reason or "Administrative suspension"
        payload_dict["banned_at"] = banned_at
    return payload_dict

def _build_ledger_from_env() -> Ledger:
    ledger_path_env = os.environ.get("COMPUTEMESH_LEDGER_PATH")
    path = Path(ledger_path_env) if ledger_path_env else None
    if os.environ.get("COMPUTEMESH_UNIFIED_OWNER_CREDITS", "").strip().lower() in ("1", "true", "yes", "on"):
        from services.billing.owner_gateway_ledger import GatewayOwnerCreditLedger
        return GatewayOwnerCreditLedger(storage_path=path)
    return ThreadSafeLedger(storage_path=path)


DEFAULT_PORT = CONFIG.default_gateway_port





def _build_account_store_from_env() -> AccountingStore:
    store_path_env = os.environ.get("COMPUTEMESH_ACCOUNTING_DB_PATH") or os.environ.get("COMPUTEMESH_ACCOUNT_STORE_PATH")
    if store_path_env:
        return AccountingStore(storage_path=Path(store_path_env))
    if sys.platform == "win32":
        p = Path.home() / ".computemesh" / "accounting.db"
    else:
        p = Path("/var/lib/computemesh/accounting.db")
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        logger.debug("accounting database directory creation failed", exc_info=True)
    return AccountingStore(storage_path=p)


def _build_stripe_service(ledger: Ledger, account_store: AccountingStore | None = None) -> StripePaymentService:
    webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "").strip()
    stripe_api_key = os.environ.get("STRIPE_API_KEY", "").strip()
    session_store_path_env = stripe_session_store_path_from_env()
    session_store = StripeSessionStore(Path(session_store_path_env)) if session_store_path_env else None
    return StripePaymentService(
        ledger=ledger,
        webhook_secret=webhook_secret,
        stripe_api_key=stripe_api_key,
        session_store=session_store,
        webhook_event_store=account_store,
    )


def _stripe_readiness(service: StripePaymentService) -> dict[str, Any]:
    """Return non-sensitive Stripe readiness facts for operational health checks."""
    api_key = service.stripe_api_key
    mode = "live" if api_key.startswith("sk_live_") else "test" if api_key.startswith("sk_test_") else "unconfigured"
    webhook_configured = bool(service._webhook_secrets())
    session_store_configured = service.session_store is not None
    if mode == "unconfigured":
        status = "not_configured"
    elif session_store_configured and webhook_configured:
        status = "ready"
    else:
        status = "degraded"
    return {
        "status": status,
        "mode": mode,
        "checkout_configured": mode != "unconfigured" and session_store_configured,
        "webhook_configured": webhook_configured,
        "session_store_configured": session_store_configured,
    }


def _build_settlement_executor(ledger: Ledger, account_store: AccountingStore | None = None) -> SettlementExecutor | None:
    if not account_store:
        return None
    stripe_api_key = os.environ.get("STRIPE_API_KEY", "").strip()
    return SettlementExecutor(
        ledger=ledger,
        account_store=account_store,
        stripe_connect=StripeConnectService(stripe_api_key=stripe_api_key),
    )


class GatewayHandler(BaseHTTPRequestHandler):
    """High-performance Hardened HTTP Request Handler for OpenAI and Ollama APIs."""

    server_version = "ComputeMesh-Gateway/1.2"
    sys_version = ""

    ledger: Ledger = _build_ledger_from_env()
    account_store: AccountingStore = _build_account_store_from_env()
    stripe_svc: StripePaymentService = _build_stripe_service(ledger, account_store)
    settlement_executor: SettlementExecutor | None = _build_settlement_executor(ledger, account_store)
    metrics: MetricsRegistry = MetricsRegistry()
    teaser_manager: TeaserQuotaManager = TeaserQuotaManager(
        max_requests=CONFIG.teaser.max_free_requests,
        max_tokens=CONFIG.teaser.max_free_tokens,
        window_seconds=CONFIG.teaser.window_seconds,
    )
    auth_manager: GatewayAuthManager = GatewayAuthManager(ledger=ledger, teaser_manager=teaser_manager, owner_account_store=OWNER_ACCOUNT_STORE)
    billing_routes: BillingRoutesHandler = BillingRoutesHandler(ledger=ledger, stripe_svc=stripe_svc, auth_manager=auth_manager)
    provider_routes: ProviderRoutesHandler = ProviderRoutesHandler(account_store=account_store, settlement_executor=settlement_executor, auth_manager=auth_manager, ledger=ledger)
    inference_engine: InferenceEngine = InferenceEngine(ledger=ledger, metrics=metrics, teaser_manager=teaser_manager)
    agent_session_store: AgentSessionStore | None = None
    agent_artifact_store: ArtifactStore | None = None
    passkey_handler: PasskeyAuthHandler = PasskeyAuthHandler()
    payouts_handler: PortalPayoutsHandler = PortalPayoutsHandler(ledger=ledger, account_store=account_store)

    @classmethod
    def sync_subsystems(cls) -> None:
        """Synchronizes sub-handlers when class-level dependencies are modified."""
        cls.auth_manager = GatewayAuthManager(ledger=cls.ledger, teaser_manager=cls.teaser_manager, api_keys=getattr(cls, "api_keys", {}), owner_account_store=OWNER_ACCOUNT_STORE)
        cls.billing_routes = BillingRoutesHandler(ledger=cls.ledger, stripe_svc=cls.stripe_svc, auth_manager=cls.auth_manager)
        try:
            cls.provider_routes = ProviderRoutesHandler(account_store=cls.account_store, settlement_executor=cls.settlement_executor, auth_manager=cls.auth_manager, ledger=cls.ledger)
        except (ImportError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            logger.debug("provider routes initialization failed: %s", exc, exc_info=True)
        try:
            cls.payouts_handler = PortalPayoutsHandler(ledger=cls.ledger, account_store=cls.account_store)
        except (ImportError, RuntimeError, TypeError, ValueError, sqlite3.Error) as exc:
            logger.debug("payout routes initialization failed: %s", exc, exc_info=True)
        backend = getattr(getattr(cls, "inference_engine", None), "backend", None)
        cls.inference_engine = InferenceEngine(ledger=cls.ledger, metrics=cls.metrics, teaser_manager=cls.teaser_manager, backend=backend)

    @classmethod
    def _get_agent_session_store(cls) -> AgentSessionStore:
        if cls.agent_session_store is None:
            raw_path = os.environ.get("COMPUTEMESH_AGENTS_SESSION_DB", "").strip()
            path = Path(raw_path) if raw_path else REPO_ROOT / "data" / "agents" / "sessions.sqlite3"
            if not path.is_absolute():
                path = REPO_ROOT / path
            cls.agent_session_store = AgentSessionStore(path)
        return cls.agent_session_store

    @classmethod
    def _get_agent_artifact_store(cls) -> ArtifactStore:
        if cls.agent_artifact_store is None:
            raw_root = os.environ.get("COMPUTEMESH_AGENTS_ARTIFACT_ROOT", "").strip()
            root = Path(raw_root) if raw_root else REPO_ROOT / "data" / "agents" / "artifacts"
            if not root.is_absolute():
                root = REPO_ROOT / root
            raw_db = os.environ.get("COMPUTEMESH_AGENTS_ARTIFACT_DB", "").strip()
            database = Path(raw_db) if raw_db else REPO_ROOT / "data" / "agents" / "artifacts.sqlite3"
            if not database.is_absolute():
                database = REPO_ROOT / database
            cls.agent_artifact_store = ArtifactStore(root, database)
        return cls.agent_artifact_store

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def _check_rate_limit(self) -> bool:
        client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))
        auth_token = extract_bearer_token(self.headers)
        is_authenticated = bool(auth_token) and self.auth_manager.is_valid_key(auth_token)
        rate_id = f"token_{auth_token}" if is_authenticated else f"ip_{client_ip}"
        allowed, retry_after = GLOBAL_RATE_LIMITER.is_allowed(rate_id, is_authenticated=is_authenticated)
        if not allowed:
            self._send_rate_limit_response(retry_after)
            return False
        return True

    def _send_rate_limit_response(self, retry_after: float) -> None:
        payload = {
            "error": {
                "message": f"Too many requests. Rate limit exceeded. Retry in {retry_after}s.",
                "type": "rate_limit_error",
                "code": 429,
            }
        }
        body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(HTTPStatus.TOO_MANY_REQUESTS)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        self.send_header("Retry-After", str(int(retry_after) + 1))
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def _send_json(
        self,
        data: dict[str, Any],
        status: HTTPStatus = HTTPStatus.OK,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        body = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Forwarded-For, Stripe-Signature")
        self.send_header(
            "Access-Control-Expose-Headers",
            "X-ComputeMesh-Teaser-Remaining, X-ComputeMesh-Teaser-Limit, "
            "X-ComputeMesh-Teaser-Reset-Seconds, X-ComputeMesh-Teaser-Reset-At, Retry-After, "
            "X-AI-Generated, X-AI-Model, X-AI-Publisher, X-AI-Act-Transparency, X-AI-Output-Digest",
        )
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        for h_name, h_val in (extra_headers or {}).items():
            self.send_header(h_name, h_val)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)
        try:
            self.wfile.flush()
        except (OSError, ValueError) as exc:
            logger.debug("response flush failed: %s", exc, exc_info=True)
        self.close_connection = True

    def _send_teaser_quota_response(self, client_ip: str) -> None:
        headers = self.teaser_manager.response_headers(client_ip)
        retry_after = headers.get("X-ComputeMesh-Teaser-Reset-Seconds", "3600")
        headers["Retry-After"] = retry_after
        limit = self.teaser_manager.max_requests
        reset_minutes = max(1, (int(retry_after) + 59) // 60)
        paywall = get_teaser_paywall_message(limit)
        message = (
            f"Free teaser limit reached ({limit}/{limit}). "
            f"Your demo quota refreshes automatically in about {reset_minutes} minutes."
        )
        payload = {
            "message": message,
            "error": {
                "message": message,
                "type": "teaser_quota_exceeded",
                "code": 429,
            },
            "teaser": {
                "remaining_requests": 0,
                "limit": limit,
                "retry_after_seconds": int(retry_after),
                "reset_at": headers.get("X-ComputeMesh-Teaser-Reset-At", ""),
                "upgrade_message": paywall,
            },
        }
        self._send_json(payload, HTTPStatus.TOO_MANY_REQUESTS, headers)

    def _send_error_response(
        self,
        message: str,
        error_type: str,
        status: HTTPStatus | int,
        details: dict[str, Any] | None = None,
    ) -> None:
        status_val = status.value if isinstance(status, HTTPStatus) else int(status)
        try:
            http_status = HTTPStatus(status_val)
        except ValueError:
            http_status = HTTPStatus.BAD_REQUEST
        clean_msg = sanitize_error_message(message)
        payload = {
            "error": {
                "message": clean_msg,
                "type": error_type,
                "code": status_val,
            }
        }
        if details:
            payload["error"].update(details)
        self._send_json(payload, http_status)

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.OK)
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-Forwarded-For, Stripe-Signature")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True

    @staticmethod
    def _is_custom_tool_path(path: str) -> bool:
        return any(
            path == prefix or path.startswith(prefix + "/")
            for prefix in ("/v1/mcp/custom-tools", "/api/v1/mcp/custom-tools", "/mcp/custom-tools")
        )

    def _require_mcp_admin(self) -> bool:
        allowed, error_message, status = self.auth_manager.authenticate_admin(self.headers)
        if not allowed:
            self._send_error_response(error_message or "Operator authentication required", "authentication_error", status)
        return allowed

    def _read_request_body(self, *, required: bool = True) -> tuple[bytes | None, bool]:
        """Validate Content-Length / Transfer-Encoding headers and read body with bounded timeout."""
        transfer_encoding = self.headers.get("Transfer-Encoding")
        raw_cl_values = self.headers.get_all("Content-Length") or []

        if transfer_encoding is not None and str(transfer_encoding).strip():
            self.close_connection = True
            self._send_error_response(
                "Unsupported or conflicting Transfer-Encoding header",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        if len(raw_cl_values) > 1:
            self.close_connection = True
            self._send_error_response(
                "Conflicting Content-Length headers",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        if not raw_cl_values:
            if required:
                self._send_error_response(
                    "Content-Length header required",
                    "invalid_request_error",
                    HTTPStatus.BAD_REQUEST,
                )
                return None, False
            return b"", True

        raw_cl = str(raw_cl_values[0]).strip()
        if not raw_cl or "," in raw_cl or raw_cl.startswith("+"):
            self.close_connection = True
            self._send_error_response(
                "Invalid Content-Length header",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        try:
            content_length = int(raw_cl)
        except ValueError:
            self.close_connection = True
            self._send_error_response(
                "Invalid Content-Length header",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        if content_length < 0:
            self.close_connection = True
            self._send_error_response(
                "Invalid negative Content-Length header",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        if content_length > MAX_REQUEST_PAYLOAD_BYTES:
            self.close_connection = True
            self._send_error_response(
                f"Payload exceeds maximum allowed size ({MAX_REQUEST_PAYLOAD_BYTES} bytes)",
                "payload_too_large",
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
            )
            return None, False

        if content_length == 0:
            return b"", True

        try:
            read_timeout = float(os.environ.get("COMPUTEMESH_GATEWAY_READ_TIMEOUT_SECONDS", "15.0"))
        except ValueError:
            read_timeout = 15.0
        read_timeout = min(120.0, max(0.1, read_timeout))

        conn = getattr(self, "connection", None)
        prev_timeout = None
        timeout_applied = False
        if conn is not None and hasattr(conn, "gettimeout") and hasattr(conn, "settimeout"):
            try:
                prev_timeout = conn.gettimeout()
                conn.settimeout(read_timeout)
                timeout_applied = True
            except OSError:
                timeout_applied = False

        try:
            raw_body = self.rfile.read(content_length)
        except TimeoutError:
            self.close_connection = True
            self._send_error_response(
                "Request body read timed out",
                "request_timeout",
                HTTPStatus.REQUEST_TIMEOUT,
            )
            return None, False
        finally:
            if timeout_applied and conn is not None:
                try:
                    conn.settimeout(prev_timeout)
                except OSError:
                    pass

        if len(raw_body) < content_length:
            self.close_connection = True
            self._send_error_response(
                "Incomplete request body",
                "invalid_request_error",
                HTTPStatus.BAD_REQUEST,
            )
            return None, False

        return raw_body, True

    def _stream_agent_events_sse(
        self,
        store: AgentSessionStore,
        session_id: str,
        *,
        principal_id: str | None,
        is_admin: bool,
        after_sequence: int,
        max_events: int,
        wait_seconds: float,
        heartbeat_seconds: float,
    ) -> None:
        session = authorize_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
        cursor = max(0, int(after_sequence))
        event_budget = max(1, min(int(max_events), 500))
        page = store.read_event_page(session.session_id, after_sequence=cursor, limit=event_budget)

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Connection", "close")
        self.end_headers()

        def write_sse(event_name: str, data: dict[str, Any], *, event_id: int | None = None, comment: str | None = None) -> bool:
            lines: list[str] = []
            if comment:
                lines.append(f": {comment}")
            if event_id is not None:
                lines.append(f"id: {event_id}")
            lines.append(f"event: {event_name}")
            lines.append("data: " + json.dumps(data, ensure_ascii=False, separators=(",", ":")))
            frame = ("\n".join(lines) + "\n\n").encode("utf-8")
            try:
                self.wfile.write(frame)
                self.wfile.flush()
            except (OSError, ValueError):
                return False
            return True

        open_payload: dict[str, Any] = {
            "session_id": session.session_id,
            "cursor": cursor,
            "cursor_gap": page.cursor_gap,
            "latest_sequence": page.latest_sequence,
        }
        if page.gap_reason:
            open_payload["gap_reason"] = page.gap_reason
        if not write_sse("stream.open", open_payload):
            self.close_connection = True
            return
        if page.cursor_gap and not write_sse("cursor.gap", {
            "session_id": session.session_id,
            "requested_after_sequence": cursor,
            "latest_sequence": page.latest_sequence,
            "gap_reason": page.gap_reason,
        }):
            self.close_connection = True
            return

        emitted = 0
        has_more = page.has_more
        deadline = time.monotonic() + max(0.0, min(float(wait_seconds), 30.0))
        while True:
            for event in page.events:
                if not write_sse(event.event_type, event.to_dict(), event_id=event.sequence):
                    self.close_connection = True
                    return
                cursor = event.sequence
                emitted += 1
                if emitted >= event_budget:
                    break
            has_more = page.has_more or (emitted >= event_budget and store.latest_event_sequence(session.session_id) > cursor)
            if emitted >= event_budget or time.monotonic() >= deadline:
                break
            remaining = deadline - time.monotonic()
            step_wait = min(max(0.05, float(heartbeat_seconds)), remaining)
            page = store.read_event_page(
                session.session_id,
                after_sequence=cursor,
                limit=max(1, event_budget - emitted),
                wait_seconds=step_wait,
            )
            if (
                not page.events
                and time.monotonic() < deadline
                and not write_sse("heartbeat", {"cursor": cursor, "ts": time.time()}, comment="heartbeat")
            ):
                self.close_connection = True
                return

        backpressure = bool(emitted >= event_budget and has_more)
        write_sse("stream.checkpoint", {
            "session_id": session.session_id,
            "next_sequence": cursor,
            "has_more": has_more,
            "backpressure": backpressure,
            "emitted_count": emitted,
        })
        self.close_connection = True

    def do_DELETE(self) -> None:
        if not self._check_rate_limit():
            return
        parsed_path = urlparse(self.path)
        clean_path = parsed_path.path.rstrip("/")
        query = parse_qs(parsed_path.query)

        if self._is_custom_tool_path(clean_path) and not self._require_mcp_admin():
            return
        if clean_path.startswith(("/v1/mcp/custom-tools/", "/api/v1/mcp/custom-tools/")):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            t_name = clean_path.split("/")[-1]
            store = get_custom_tool_store()
            deleted = store.delete_tool(t_name)
            self.inference_engine.tool_registry.unregister_tool(t_name)
            self._send_json({"name": t_name, "deleted": deleted})
            return

        ws_prefix = next(
            (prefix for prefix in ("/api/v1/fleet/workspaces", "/v1/fleet/workspaces") if clean_path.startswith(prefix)),
            None,
        )
        if ws_prefix is not None:
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            owner_id = owner_id_for_key(owner_key) if owner_key else (account.account_id if account else None)
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)

            if not auth.is_authenticated and not owner_id:
                self._send_error_response("Authentication required to remove workspace", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            relative = clean_path[len(ws_prefix):].strip("/").split("/") if clean_path[len(ws_prefix):].strip("/") else []
            ws_target = relative[0] if relative else (query.get("id", [""])[0].strip() or query.get("path", [""])[0].strip())

            # Read optional JSON body with strict Content-Length validation
            raw_body, ok_body = self._read_request_body(required=False)
            if not ok_body or raw_body is None:
                return
            body = {}
            if raw_body:
                try:
                    body = json.loads(raw_body.decode("utf-8"))
                except Exception:
                    pass

            if not ws_target:
                ws_target = str(body.get("id", "")).strip() or str(body.get("path", "")).strip()

            if not ws_target:
                self._send_error_response("Workspace ID or path is required", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return

            delete_physical = query.get("delete_physical", ["false"])[0].lower() in ("true", "1") or bool(body.get("delete_physical"))
            confirm_name = query.get("confirm_name", [""])[0].strip() or str(body.get("confirm_name", "")).strip() or None
            target_node_id = query.get("node_id", [""])[0].strip() or str(body.get("node_id", "")).strip()

            if target_node_id and target_node_id in NODE_TELEMETRY_REGISTRY:
                node_owner = NODE_TELEMETRY_REGISTRY[target_node_id].get("owner_id")
                req_owner = owner_id or auth.owner_id or auth.account_id
                if node_owner and req_owner and node_owner != req_owner and auth.account_id != "admin_root":
                    self._send_error_response("Forbidden: target node belongs to different owner", "forbidden", HTTPStatus.FORBIDDEN)
                    return

            from tools.appliance.workspace_manager import unregister_local_workspace
            res = unregister_local_workspace(ws_target, delete_physical_folder=delete_physical, confirm_name=confirm_name)
            if not res.get("success", False) and not res.get("unregistered", False):
                self._send_error_response(res.get("error", "Workspace not found"), "not_found", HTTPStatus.NOT_FOUND)
                return

            # Atomically update in-memory telemetry & pending queues across nodes
            ws_id_norm = res.get("id") or ws_target
            ws_path_norm = res.get("path") or ws_target
            for nid, nrec in NODE_TELEMETRY_REGISTRY.items():
                if target_node_id and nid != target_node_id:
                    continue
                existing_ws = nrec.get("workspaces", [])
                nrec["workspaces"] = [w for w in existing_ws if w.get("id") != ws_id_norm and w.get("path") != ws_path_norm]
                pending = nrec.get("pending_workspaces", [])
                nrec["pending_workspaces"] = [p for p in pending if p.get("name") != ws_id_norm and p.get("path") != ws_path_norm]
                removed = nrec.setdefault("removed_workspaces", [])
                if ws_id_norm not in removed:
                    removed.append(ws_id_norm)
                if ws_path_norm not in removed:
                    removed.append(ws_path_norm)

            self._send_json({"status": "unregistered", "result": res})
            return

        agent_session_prefix = next(
            (prefix for prefix in ("/v1/agents/sessions", "/api/v1/agents/sessions") if clean_path.startswith(prefix)),
            None,
        )
        if agent_session_prefix is not None:
            relative = clean_path[len(agent_session_prefix):].strip("/").split("/") if clean_path[len(agent_session_prefix):].strip("/") else []
            if len(relative) != 1:
                self._send_error_response("Invalid agent session delete path", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent session authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            session_id = relative[0]
            try:
                store = self._get_agent_session_store()
                principal_id = auth.owner_id or auth.account_id
                is_admin = auth.account_id == "admin_root"
                deleted = store.delete_session(session_id, principal_id=principal_id, is_admin=is_admin)
                if not deleted:
                    self._send_error_response(f"Session {session_id} not found", "not_found", HTTPStatus.NOT_FOUND)
                    return
                self._send_json({"schema_version": 1, "object": "agent_session_deleted", "session_id": session_id, "deleted": True})
            except PermissionError as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except Exception as exc:
                logger.error("Failed to delete agent session %s: %s", session_id, exc)
                self._send_error_response("Internal server error deleting session", "internal_error", HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self._send_error_response("Method Not Allowed", "invalid_request_error", HTTPStatus.METHOD_NOT_ALLOWED)

    def _is_direct_loopback_request(self) -> bool:
        """Return True only for direct local loopback callers, never proxied external clients."""
        loopback_hosts = {"127.0.0.1", "::1", "localhost", "testclient"}
        client_addr = getattr(self, "client_address", None)
        client_ip = str(client_addr[0]).strip() if client_addr else ""
        if client_ip not in loopback_hosts:
            return False
        xff = self.headers.get("X-Forwarded-For", "").strip()
        if xff:
            hops = [h.strip() for h in xff.split(",") if h.strip()]
            if any(h not in loopback_hosts for h in hops):
                return False
        xri = self.headers.get("X-Real-IP", "").strip()
        if xri and xri not in loopback_hosts:
            return False
        return True

    def _is_authenticated_or_direct_loopback(self) -> bool:
        """Allow authenticated callers (API key, owner key, or session) or direct local loopback."""
        if self._is_direct_loopback_request():
            return True
        owner_key = self.headers.get("X-Owner-Key", "").strip()
        if not owner_key:
            auth_hdr = self.headers.get("Authorization", "").strip()
            if auth_hdr.startswith("Bearer "):
                candidate = auth_hdr[7:].strip()
                if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                    owner_key = candidate
        if owner_key:
            return True
        if session_account_from_headers(self.headers) is not None:
            return True
        auth = self.auth_manager.authenticate_request(
            self.headers, getattr(self, "client_address", None), allow_teaser=False
        )
        return bool(auth.is_authenticated)

    def do_GET(self) -> None:
        if not self._check_rate_limit():
            return

        parsed_path = urlparse(self.path)
        clean_path = parsed_path.path.rstrip("/")
        query = parse_qs(parsed_path.query)
        if self._is_custom_tool_path(clean_path) and not self._require_mcp_admin():
            return

        agent_prefix = next(
            (prefix for prefix in ("/v1/agents/sessions", "/api/v1/agents/sessions") if clean_path.startswith(prefix)),
            None,
        )
        if agent_prefix is not None:
            relative = clean_path[len(agent_prefix):].strip("/").split("/") if clean_path[len(agent_prefix):].strip("/") else []
            valid_subpaths = (
                len(relative) <= 1
                or (len(relative) == 2 and relative[1] in {"events", "artifacts", "turns", "items"})
                or (len(relative) == 3 and relative[1] == "events" and relative[2] == "stream")
            )
            if not valid_subpaths:
                self._send_error_response("Invalid agent session path", "invalid_request_error", HTTPStatus.NOT_FOUND)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent session authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            try:
                store = self._get_agent_session_store()
                principal_id = auth.owner_id or auth.account_id
                is_admin = auth.account_id == "admin_root"

                def bounded_int(name: str, default: int, minimum: int, maximum: int) -> int:
                    raw = query.get(name, [str(default)])[0]
                    value = int(raw)
                    if value < minimum or value > maximum:
                        raise ValueError(f"{name} is outside the allowed range")
                    return value

                def optional_bool(name: str) -> bool | None:
                    raw = query.get(name, [None])[0]
                    if raw is None or str(raw).strip() == "":
                        return None
                    norm = str(raw).strip().lower()
                    if norm in {"1", "true", "yes"}:
                        return True
                    if norm in {"0", "false", "no"}:
                        return False
                    raise ValueError(f"{name} must be a boolean")

                if len(relative) == 0:
                    list_limit = bounded_int("limit", 100, 1, 500)
                    payload = project_sessions(
                        store,
                        principal_id=principal_id,
                        limit=list_limit,
                        cursor=query.get("cursor", [None])[0],
                        search=query.get("search", query.get("q", [None]))[0],
                        status=query.get("status", [None])[0],
                        workspace=query.get("workspace", [None])[0],
                        pinned=optional_bool("pinned"),
                        archived=optional_bool("archived"),
                        parent_session_id=query.get("parent_session_id", [None])[0],
                        session_kind=query.get("session_kind", [None])[0],
                        is_admin=is_admin,
                    )
                elif len(relative) == 1:
                    session_id = relative[0]
                    payload = project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                elif relative[1] == "artifacts":
                    session_id = relative[0]
                    project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                    refs = self._get_agent_artifact_store().list_for_session(
                        session_id,
                        principal_id=principal_id,
                    )
                    projected_refs = []
                    for ref in refs:
                        item = ref.to_dict()
                        item.pop("principal_id", None)
                        projected_refs.append(item)
                    payload = {
                        "schema_version": 1,
                        "object": "agent_artifacts",
                        "session_id": session_id,
                        "artifacts": projected_refs,
                    }
                elif relative[1] == "turns":
                    session_id = relative[0]
                    list_limit = bounded_int("limit", 100, 1, 500)
                    status_param = query.get("status", [None])[0]
                    statuses = [s.strip() for s in str(status_param).split(",") if s.strip()] if status_param else None
                    payload = project_turns(
                        store,
                        session_id,
                        principal_id=principal_id,
                        statuses=statuses,
                        limit=list_limit,
                        is_admin=is_admin,
                    )
                elif relative[1] == "items":
                    session_id = relative[0]
                    turn_filter = query.get("turn_id", [None])[0]
                    payload = project_items(
                        store,
                        session_id,
                        principal_id=principal_id,
                        turn_id=turn_filter,
                        after_sequence=bounded_int("after_sequence", 0, 0, 2_147_483_647),
                        limit=bounded_int("limit", 200, 1, 500),
                        is_admin=is_admin,
                    )
                else:
                    last_event_id_hdr = str(self.headers.get("Last-Event-ID") or "").strip()
                    default_after = int(last_event_id_hdr) if last_event_id_hdr else 0
                    if default_after < 0 or default_after > 2_147_483_647:
                        raise ValueError("Last-Event-ID is outside the allowed range")
                    after_seq = bounded_int("after_sequence", default_after, 0, 2_147_483_647)
                    ev_limit = bounded_int("limit", 100, 1, 500)
                    wait_sec = float(query.get("wait_seconds", ["0"])[0])
                    if not (0.0 <= wait_sec <= 30.0):
                        raise ValueError("wait_seconds is outside the allowed range")
                    want_sse = (
                        len(relative) == 3
                        or query.get("stream", ["0"])[0] in {"1", "true"}
                        or "text/event-stream" in str(self.headers.get("Accept") or "").lower()
                    )
                    if want_sse:
                        hb_sec = float(query.get("heartbeat_seconds", ["5"])[0])
                        if not (0.05 <= hb_sec <= 15.0):
                            raise ValueError("heartbeat_seconds is outside the allowed range")
                        self._stream_agent_events_sse(
                            store,
                            relative[0],
                            principal_id=principal_id,
                            is_admin=is_admin,
                            after_sequence=after_seq,
                            max_events=ev_limit,
                            wait_seconds=wait_sec,
                            heartbeat_seconds=hb_sec,
                        )
                        return
                    payload = project_events(
                        store,
                        relative[0],
                        principal_id=principal_id,
                        after_sequence=after_seq,
                        limit=ev_limit,
                        wait_seconds=wait_sec,
                        is_admin=is_admin,
                    )
                self._send_json(payload)
            except SessionProjectionDenied as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except ArtifactAccessDenied as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except KeyError:
                self._send_error_response("Agent session not found", "not_found", HTTPStatus.NOT_FOUND)
            except (TypeError, ValueError):
                self._send_error_response("Invalid agent session query", "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return

        artifact_prefix = next(
            (prefix for prefix in ("/v1/agents/artifacts", "/api/v1/agents/artifacts") if clean_path.startswith(prefix)),
            None,
        )
        if artifact_prefix is not None:
            relative = clean_path[len(artifact_prefix):].strip("/").split("/") if clean_path[len(artifact_prefix):].strip("/") else []
            if len(relative) != 1:
                self._send_error_response("Invalid agent artifact path", "invalid_request_error", HTTPStatus.NOT_FOUND)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent artifact authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            principal_id = auth.owner_id or auth.account_id
            try:
                ref = self._get_agent_artifact_store().get_ref(relative[0], principal_id=principal_id)
                data = self._get_agent_artifact_store().read_bytes(relative[0], principal_id=principal_id)
            except ArtifactAccessDenied as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
                return
            except ArtifactNotFound:
                self._send_error_response("Agent artifact not found", "not_found", HTTPStatus.NOT_FOUND)
                return
            start = 0
            end = len(data) - 1
            status = HTTPStatus.OK
            range_header = str(self.headers.get("Range") or "").strip()
            if range_header:
                if not range_header.startswith("bytes=") or "," in range_header:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{len(data)}")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    return
                range_value = range_header[6:].strip()
                raw_start, separator, raw_end = range_value.partition("-")
                try:
                    if not separator or (not raw_start and not raw_end):
                        raise ValueError
                    if raw_start:
                        start = int(raw_start)
                        end = int(raw_end) if raw_end else len(data) - 1
                    else:
                        suffix_length = int(raw_end)
                        if suffix_length < 1:
                            raise ValueError
                        start = max(0, len(data) - suffix_length)
                        end = len(data) - 1
                except (TypeError, ValueError):
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{len(data)}")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    return
                if start < 0 or start >= len(data) or end < start:
                    self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    self.send_header("Content-Range", f"bytes */{len(data)}")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    return
                end = min(end, len(data) - 1)
                data = data[start : end + 1]
                status = HTTPStatus.PARTIAL_CONTENT
            self.send_response(status)
            self.send_header("Content-Type", ref.mime_type)
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(ref.name)}")
            self.send_header("Accept-Ranges", "bytes")
            if status is HTTPStatus.PARTIAL_CONTENT:
                self.send_header("Content-Range", f"bytes {start}-{end}/{ref.size_bytes}")
            for h_name, h_val in SECURITY_HEADERS.items():
                self.send_header(h_name, h_val)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(data)
            self.close_connection = True
            return

        approval_prefix = next(
            (prefix for prefix in ("/v1/agents/approvals", "/api/v1/agents/approvals") if clean_path.startswith(prefix)),
            None,
        )
        if approval_prefix is not None:
            relative = clean_path[len(approval_prefix):].strip("/").split("/") if clean_path[len(approval_prefix):].strip("/") else []
            if len(relative) > 1:
                self._send_error_response("Invalid agent approval path", "invalid_request_error", HTTPStatus.NOT_FOUND)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent approval authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            try:
                store = self._get_agent_session_store()
                principal_id = auth.owner_id or auth.account_id
                is_admin = auth.account_id == "admin_root"
                raw_limit = query.get("limit", ["100"])[0]
                list_limit = int(raw_limit)
                if list_limit < 1 or list_limit > 500:
                    raise ValueError("limit is outside the allowed range")
                if not relative:
                    status = query.get("status", [None])[0]
                    if status is not None and status not in {"pending", "approved", "rejected", "expired", "consumed"}:
                        raise ValueError("invalid approval status")
                    payload = project_approvals(
                        store,
                        principal_id=principal_id,
                        session_id=query.get("session_id", [None])[0],
                        status=status,
                        limit=list_limit,
                        is_admin=is_admin,
                    )
                else:
                    payload = project_approval(store, relative[0], principal_id=principal_id, is_admin=is_admin)
                self._send_json(payload)
            except SessionProjectionDenied as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except KeyError:
                self._send_error_response("Agent approval not found", "not_found", HTTPStatus.NOT_FOUND)
            except (TypeError, ValueError):
                self._send_error_response("Invalid agent approval query", "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return

        if clean_path in ("/metrics", "/v1/metrics"):
            text = self.metrics.render_prometheus_text()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
            for h_name, h_val in SECURITY_HEADERS.items():
                self.send_header(h_name, h_val)
            self.send_header("Content-Length", str(len(text.encode("utf-8"))))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(text.encode("utf-8"))
            self.close_connection = True
            return

        if clean_path == "/healthz":
            self._send_json({
                "status": "healthy",
                "service": "computemesh-gateway",
                "stripe": _stripe_readiness(self.stripe_svc),
            })
            return

        if clean_path in ("/health", "/webui/health", "/api/health", "/v1/health"):
            self._send_json({
                "status": "ok",
                "slots_idle": 1,
                "slots_processing": 0,
                "service": "computemesh-gateway",
                "stripe": _stripe_readiness(self.stripe_svc),
            })
            return

        if clean_path in ("/props", "/webui/props", "/api/props", "/v1/props", "/api/v1/props"):
            self._handle_props()
            return

        if clean_path in ("/slots", "/webui/slots", "/api/slots", "/v1/slots"):
            self._handle_slots()
            return

        if clean_path in ("/tools", "/webui/tools"):
            # The public gateway does not run llama.cpp's optional native
            # --tools server. Keep the WebUI contract explicit: no native
            # tools are available here. ComputeMesh MCP tools remain exposed
            # separately through the authenticated/public MCP API routes.
            self._send_json([])
            return

        if clean_path.startswith("/node/"):
            node_rel = clean_path.removeprefix("/node/").strip("/")
            parts = node_rel.split("/", 1)
            node_id = parts[0].strip()
            sub_path = "/" + parts[1] if len(parts) > 1 else ""
            if sub_path in ("/props", "/webui/props", "/api/props", "/v1/props"):
                self._handle_props()
                return
            if sub_path in ("/slots", "/webui/slots", "/api/slots", "/v1/slots"):
                self._handle_slots()
                return
            if sub_path in ("/v1/models", "/models", "/webui/models", "/api/models", "/api/tags", "/api/v1/models"):
                self._handle_node_models(node_id)
                return
            if sub_path in ("/api/version", "/version"):
                self._send_json({"version": "1.2.156", "node_id": node_id})
                return
            if not node_id or node_id not in NODE_TELEMETRY_REGISTRY:
                self._send_error_response(f"Node '{node_id}' not found in cluster telemetry registry.", "not_found", HTTPStatus.NOT_FOUND)
                return

            node_data = NODE_TELEMETRY_REGISTRY[node_id]
            expected_auth_token = str(node_data.get("auth_token", "")).strip()

            _parsed_node_url = urlparse(self.path)
            _node_qs = parse_qs(_parsed_node_url.query)

            from services.common.node_access import (
                get_node_session,
                issue_node_session,
                node_session_cookie,
            )
            from services.portal.passkey_routes import _cookie_domain_for_host
            from_owner_session = session_account_from_headers(self.headers)
            candidate_owner_ids: set[str] = set()
            if from_owner_session is not None:
                if getattr(from_owner_session, "account_id", ""):
                    candidate_owner_ids.add(str(from_owner_session.account_id).strip())
                if getattr(from_owner_session, "owner_key", ""):
                    k_id = owner_id_for_key(from_owner_session.owner_key)
                    if k_id:
                        candidate_owner_ids.add(k_id)

            # Check explicit owner key from header, Authorization Bearer, or query parameter
            explicit_owner_key = (
                self.headers.get("X-Owner-Key", "").strip()
                or _node_qs.get("owner_key", [""])[0].strip()
                or _node_qs.get("key", [""])[0].strip()
            )
            if not explicit_owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    cand = auth_hdr[7:].strip()
                    if cand.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        explicit_owner_key = cand
            if explicit_owner_key:
                k_id = owner_id_for_key(explicit_owner_key)
                if k_id:
                    candidate_owner_ids.add(k_id)
                candidate_owner_ids.add(explicit_owner_key)

            bound_owner_ids: set[str] = set()
            raw_node_owner = str(node_data.get("owner_id", "")).strip()
            if raw_node_owner:
                bound_owner_ids.add(raw_node_owner)
            store_owner = OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id)
            if store_owner:
                bound_owner_ids.add(store_owner)
            for cand in candidate_owner_ids:
                if node_id in OWNER_ACCOUNT_STORE.list_provider_nodes(cand):
                    bound_owner_ids.add(cand)

            authorized_by_owner = bool(candidate_owner_ids and bound_owner_ids and (candidate_owner_ids & bound_owner_ids))
            node_session = get_node_session(self.headers, node_id)
            authorized_by_session = bool(node_session and (node_session.owner_id in bound_owner_ids or node_session.owner_id in candidate_owner_ids))

            # Check node auth_token in query or header
            provided_token = (
                _node_qs.get("auth", [""])[0].strip()
                or _node_qs.get("token", [""])[0].strip()
                or self.headers.get("X-Node-Auth-Token", "").strip()
            )
            authorized_by_token = False
            if provided_token and expected_auth_token:
                import hmac
                authorized_by_token = hmac.compare_digest(provided_token, expected_auth_token)

            # Enforce authentication if node telemetry is protected with an auth token
            if not expected_auth_token:
                self._send_error_response("Node has no configured authentication token.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            if not (authorized_by_owner or authorized_by_session or authorized_by_token):
                accept_hdr = str(self.headers.get("Accept", "")).lower()
                if "text/html" in accept_hdr:
                    self.send_response(HTTPStatus.FOUND)
                    self.send_header("Location", "/fleet")
                    self.end_headers()
                    self.close_connection = True
                    return
                self._send_error_response("Unauthorized: Valid node session required to view this node's telemetry.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            if sub_path in ("/api/status", "/status"):
                clean_node = {k: v for k, v in node_data.items() if k not in ("auth_token", "enrollment_token")}
                self._send_json(clean_node)
                return

            html = render_node_remote_dashboard_html(node_id, "", node_data)
            body = html.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            if (authorized_by_owner or authorized_by_token) and not authorized_by_session:
                matching_owners = candidate_owner_ids & bound_owner_ids
                effective_owner_id = next(iter(matching_owners)) if matching_owners else (raw_node_owner or store_owner or "anonymous")
                cookie_domain = _cookie_domain_for_host(self.headers.get("Host"))
                self.send_header(
                    "Set-Cookie",
                    node_session_cookie(
                        issue_node_session(node_id, effective_owner_id),
                        secure=str(getattr(CONFIG.endpoints, "scheme", "https")) == "https",
                        domain=cookie_domain,
                    ),
                )
            for h_name, h_val in SECURITY_HEADERS.items():
                self.send_header(h_name, h_val)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)
            self.close_connection = True
            return

        if clean_path.startswith("/generated/"):
            sub_rel = clean_path.removeprefix("/generated/").lstrip("/\\")
            gen_dir = (REPO_ROOT / "portal" / "generated").resolve()
            candidate = (gen_dir / sub_rel).resolve()
            if candidate.is_relative_to(gen_dir) and candidate.is_file():
                suffix = candidate.suffix.lower()
                ctype = "image/png" if suffix == ".png" else "image/jpeg" if suffix in (".jpg", ".jpeg") else "application/octet-stream"
                data = candidate.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                for h_name, h_val in SECURITY_HEADERS.items():
                    self.send_header(h_name, h_val)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "public, max-age=86400")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(data)
                self.close_connection = True
                return

        if clean_path in ("/models/sse", "/webui/models/sse", "/v1/models/sse"):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            for h_name, h_val in SECURITY_HEADERS.items():
                self.send_header(h_name, h_val)
            self.end_headers()
            self.wfile.write(b'data: {"status": "ok", "action": "ready"}\n\n')
            self.wfile.flush()
            self.close_connection = True
            return

        if clean_path in ("/status", "/health", "/v1/models", "/models", "/webui/models", "/webui/v1/models", "/api/models", "/api/v1/models"):
            self._handle_models()
            return

        if clean_path in ("/api/tags", "/api/v1/tags"):
            self._handle_ollama_tags()
            return

        if clean_path in ("/api/portal/qr", "/api/v1/qr"):
            query_params = parse_qs(parsed_path.query)
            text = query_params.get("data", [""])[0].strip() or query_params.get("text", [""])[0].strip()
            if not text:
                text = "https://mesh.inetconnector.com/downloads/ComputeMesh-Android.apk"
            try:
                import io

                import qrcode
                import qrcode.image.svg
                factory = qrcode.image.svg.SvgPathImage
                img = qrcode.make(text, image_factory=factory, box_size=8, border=2)
                bio = io.BytesIO()
                img.save(bio)
                svg_bytes = bio.getvalue()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/svg+xml")
                self.send_header("Content-Length", str(len(svg_bytes)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Cache-Control", "public, max-age=3600")
                self.end_headers()
                self.wfile.write(svg_bytes)
            except (ImportError, OSError, RuntimeError, ValueError) as exc:
                logger.debug("QR generation logging failed: %s", exc, exc_info=True)
                self._send_error_response(f"QR generation failed: {exc}", "internal_error", HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        if clean_path in ("/api/version", "/api/v1/version"):
            self._send_json({"version": f"0.5.7-computemesh-{CONFIG.appliance_version}"})
            return

        if clean_path in ("/mesh/stats", "/api/v1/mesh/stats"):
            live_nodes = fresh_node_telemetry_entries()
            if not live_nodes:
                payload = {
                    "source": "not_configured",
                    "active_gpus": 0,
                    "total_vram_gb": 0,
                    "total_nodes": 0,
                    "total_tflops": 0.0,
                    "tokens_served_today": 0,
                    "average_latency_ms": None,
                    "network_uptime_percent": None,
                    "measurement_status": "not_measured",
                    "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                }
            else:
                from tools.appliance.hardware_detector import (
                    is_integrated_display_adapter,
                )
                total_vram_bytes = 0
                total_gpus = 0
                for n in live_nodes:
                    inv = n.get("inventory", {})
                    gpus = inv.get("gpus", [])
                    healthy_gpus = [
                        g for g in gpus
                        if not is_integrated_display_adapter(g.get("vendor", "unknown"), g.get("model_name", ""))
                    ]
                    node_vram = sum(g.get("vram_bytes", 0) for g in healthy_gpus)
                    if not healthy_gpus and inv.get("total_vram_bytes", 0) > 0 and not is_integrated_display_adapter("unknown", inv.get("host_architecture", "")):
                        node_vram = inv.get("total_vram_bytes", 0)
                        healthy_gpus = [1]
                    total_vram_bytes += node_vram
                    total_gpus += len(healthy_gpus)

                total_vram = total_vram_bytes / (1024**3)
                total_tflops = sum(float(n.get("telemetry", {}).get("local_compute_tflops", 0.0) or 0.0) for n in live_nodes)
                total_nodes = len(live_nodes)
                tokens = sum(int(n.get("telemetry", {}).get("tokens_processed", 0) or 0) for n in live_nodes)

                payload = {
                    "source": "authenticated_cluster",
                    "active_gpus": total_gpus,
                    "total_vram_gb": round(total_vram, 1),
                    "total_nodes": total_nodes,
                    "total_tflops": round(total_tflops, 1),
                    "tokens_served_today": tokens,
                    "average_latency_ms": None,
                    "network_uptime_percent": None,
                    "measurement_status": "live",
                    "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                }
            self._send_json(payload)
            return

        if clean_path in ("/api/v1/mesh/fleet", "/mesh/fleet"):
            owner_key = query.get("owner_key", [""])[0].strip() or self.headers.get("X-Owner-Key", "").strip()
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None:
                owner_key = account.owner_key
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            if not owner_key:
                self._send_error_response("Owner authentication is required.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            owner_id = owner_id_for_key(owner_key)
            self._send_json(_build_fleet_payload(owner_id, include_remote_urls=True))
            return

        if clean_path in ("/api/v1/fleet/workspaces", "/v1/fleet/workspaces"):
            parsed_path = urlparse(self.path)
            query = parse_qs(parsed_path.query)
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session, 4. Query params
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            if not owner_key:
                candidate = query.get("owner_key", [""])[0].strip() or query.get("key", [""])[0].strip()
                if candidate:
                    owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            owner_id = owner_id_for_key(owner_key) if owner_key else (account.account_id if account else None)
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            is_direct_local = self._is_direct_loopback_request()
            if not auth.is_authenticated and not owner_id and not is_direct_local:
                self._send_error_response("Authentication required to list workspaces", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            fleet_info = _build_fleet_payload(owner_id, include_remote_urls=False)
            nodes = fleet_info.get("nodes", [])
            all_ws = []
            requested_nid = query.get("node_id", [""])[0].strip()
            active_node_id = requested_nid if requested_nid and any(n.get("node_id") == requested_nid for n in nodes) else ""
            for node in nodes:
                nid = node.get("node_id", "")
                removed_set = set(NODE_TELEMETRY_REGISTRY.get(nid, {}).get("removed_workspaces", []))
                n_ws = [w for w in node.get("workspaces", []) if isinstance(w, dict) and w.get("id") not in removed_set and w.get("path") not in removed_set]
                if node.get("is_online") and not active_node_id:
                    active_node_id = nid
                for w in n_ws:
                    entry = dict(w)
                    entry["node_id"] = nid
                    entry["node_name"] = node.get("display_name") or node.get("node_name") or nid
                    entry.setdefault("registration_source", "node_heartbeat")
                    entry.setdefault("status", "active")
                    all_ws.append(entry)
            if not all_ws or not nodes:
                is_local_appliance = (
                    is_direct_local
                    and (
                        sys.platform == "win32"
                        or os.environ.get("COMPUTEMESH_DESKTOP_APPLIANCE") == "1"
                        or (hasattr(self, "client_address") and self.client_address[0] in ("127.0.0.1", "::1", "localhost", "testclient"))
                    )
                )
                if is_local_appliance:
                    try:
                        from tools.appliance.workspace_manager import (
                            get_local_node_info,
                            load_local_workspaces,
                            get_fleet_nodes_info,
                        )
                        local_info = get_local_node_info()
                        local_ws = load_local_workspaces()
                        fleet_nodes = get_fleet_nodes_info()
                        effective_nid = active_node_id or local_info["node_id"]
                        removed_set = set(NODE_TELEMETRY_REGISTRY.get(effective_nid, {}).get("removed_workspaces", []))
                        if not nodes:
                            nodes = fleet_nodes or [{
                                "node_id": local_info["node_id"],
                                "display_name": local_info["display_name"],
                                "node_name": local_info["node_name"],
                                "hardware": local_info["hardware"],
                                "is_online": True,
                                "workspaces": [w for w in local_ws if w.get("id") not in removed_set and w.get("path") not in removed_set],
                            }]
                            active_node_id = local_info["node_id"]
                        for w in local_ws:
                            if w.get("id") in removed_set or w.get("path") in removed_set:
                                continue
                            if not any(x.get("path") == w.get("path") or x.get("id") == w.get("id") for x in all_ws):
                                entry = dict(w)
                                entry["node_id"] = effective_nid
                                entry["node_name"] = local_info["display_name"]
                                entry.setdefault("registration_source", "user_registered")
                                entry.setdefault("status", "active")
                                all_ws.append(entry)
                    except Exception:
                        pass
            self._send_json({"workspaces": all_ws, "active_node_id": active_node_id, "nodes": nodes})
            return

        if clean_path in ("/api/v1/fleet/workspaces/diff", "/v1/fleet/workspaces/diff"):
            if not self._is_authenticated_or_direct_loopback():
                self._send_error_response("Authentication required to inspect workspace diff", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            parsed_path = urlparse(self.path)
            query = parse_qs(parsed_path.query)
            ws_path = query.get("workspace", [""])[0].strip() or query.get("path", [""])[0].strip()
            file_path = query.get("file", [""])[0].strip() or None
            staged = query.get("staged", ["false"])[0].lower() in ("true", "1")

            if not ws_path:
                try:
                    from tools.appliance.workspace_manager import get_projects_base_dir
                    ws_path = str(get_projects_base_dir())
                except Exception:
                    ws_path = "."

            try:
                from tools.appliance.workspace_manager import get_workspace_diff
                payload = get_workspace_diff(ws_path, file_path=file_path, staged=staged)
                self._send_json(payload, HTTPStatus.OK)
            except Exception as exc:
                self._send_json({"error": str(exc), "has_changes": False, "diff": ""}, HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        if clean_path in ("/api/appliance/service/status", "/appliance/service/status"):
            if not self._is_authenticated_or_direct_loopback():
                self._send_error_response("Authentication required to inspect appliance service status", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            try:
                from services.appliance_dashboard.server import get_service_status_payload
                server_port = getattr(self.server, "server_port", 8000) if hasattr(self, "server") else 8000
                payload = get_service_status_payload(server_port=server_port)
                self._send_json(payload, HTTPStatus.OK)
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        if clean_path in ("/v1/mcp/tools", "/api/v1/mcp/tools", "/mcp/tools"):
            auth = self.auth_manager.authenticate_request(
                self.headers, getattr(self, "client_address", None), allow_teaser=True
            )
            tools = self.inference_engine.tool_registry.get_openai_tools(
                is_owner=auth.can_use_owner_tools and auth.is_authenticated and not auth.is_teaser
            )
            self._send_json({"object": "list", "data": tools})
            return

        # MCP Ledger Explorer & Statistics Routes
        if clean_path in ("/v1/mcp/ledger/stats", "/api/v1/mcp/ledger/stats", "/mcp/ledger/stats"):
            from services.mcp.ledger import get_compact_ledger
            self._send_json(get_compact_ledger().get_stats())
            return

        if clean_path in ("/v1/mcp/ledger/blocks", "/api/v1/mcp/ledger/blocks", "/mcp/ledger/blocks"):
            from services.mcp.ledger import get_compact_ledger
            try:
                offset = int(query.get("offset", [0])[0])
                limit = int(query.get("limit", [20])[0])
            except (ValueError, TypeError):
                self._send_error_response("Ungültige offset/limit Query-Parameter", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if offset < 0 or limit < 1 or limit > 100:
                self._send_error_response("Query-Parameter offset (>=0) oder limit (1..100) außerhalb des zulässigen Bereichs", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            ledger = get_compact_ledger()
            blocks = ledger.get_blocks_slice(offset=offset, limit=limit)
            self._send_json({"blocks": blocks, "stats": ledger.get_stats()})
            return

        if clean_path.startswith(("/v1/mcp/ledger/blocks/", "/api/v1/mcp/ledger/blocks/")):
            from services.mcp.ledger import get_compact_ledger
            raw_idx = clean_path.split("/")[-1]
            try:
                b_idx = int(raw_idx)
                if b_idx < 0:
                    raise ValueError("negative block index")
                b_data = get_compact_ledger().get_block_by_index(b_idx, include_receipts=True)
                if not b_data:
                    self._send_error_response(f"Block #{b_idx} nicht gefunden", "not_found", HTTPStatus.NOT_FOUND)
                else:
                    self._send_json(b_data)
            except ValueError:
                self._send_error_response("Ungültiger Block-Index", "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return

        if clean_path.startswith(("/v1/mcp/ledger/receipts/", "/api/v1/mcp/ledger/receipts/")):
            from services.mcp.ledger import get_compact_ledger
            receipt_id = clean_path.split("/")[-1].strip()
            if not receipt_id or len(receipt_id) > 128 or any(ord(c) < 32 for c in receipt_id):
                self._send_error_response("Ungültige receipt_id", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            r_data = get_compact_ledger().get_receipt(receipt_id)
            if not r_data:
                self._send_error_response(f"Proof-of-Execution Receipt '{receipt_id}' nicht gefunden", "not_found", HTTPStatus.NOT_FOUND)
            else:
                self._send_json(r_data)
            return

        if clean_path in ("/v1/mcp/ledger/sync", "/api/v1/mcp/ledger/sync"):
            has_peer_hdrs = any(
                self.headers.get(h)
                for h in ("X-Ledger-Peer-Id", "X-Ledger-Signature", "X-Ledger-Nonce", "X-Ledger-Timestamp")
            )
            if has_peer_hdrs:
                from services.mcp.ledger.sync import get_ledger_sync_engine
                sync_engine = get_ledger_sync_engine()
                ok_peer, _peer, err_peer, status_peer = sync_engine.authenticate_sync_request(
                    method="GET",
                    path=clean_path,
                    headers=self.headers,
                )
                if not ok_peer:
                    self._send_error_response(
                        err_peer or "Peer authentication required for ledger sync",
                        "authentication_error",
                        HTTPStatus(status_peer),
                    )
                    return
            else:
                if not self._require_mcp_admin():
                    return
                from services.mcp.ledger.sync import get_ledger_sync_engine
                sync_engine = get_ledger_sync_engine()

            try:
                since = int(query.get("since", [-1])[0])
                limit = int(query.get("limit", [50])[0])
            except (ValueError, TypeError):
                self._send_error_response("Ungültige since/limit Query-Parameter", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if since < -1 or limit < 1 or limit > 100:
                self._send_error_response("Query-Parameter since (>=-1) oder limit (1..100) außerhalb des zulässigen Bereichs", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            sync_blocks = sync_engine.get_blocks_since(since_index=since, limit=limit)
            self._send_json({"blocks": sync_blocks, "count": len(sync_blocks)})
            return

        # MCP Persistent Custom Tools Routes
        if clean_path in ("/v1/mcp/custom-tools", "/api/v1/mcp/custom-tools", "/mcp/custom-tools"):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            tag_filter = query.get("tag", [None])[0]
            search_filter = query.get("search", [None])[0]
            tools = get_custom_tool_store().list_tools(tag=tag_filter, search=search_filter)
            self._send_json({"object": "list", "data": tools, "count": len(tools)})
            return

        if (clean_path.startswith(("/v1/mcp/custom-tools/", "/api/v1/mcp/custom-tools/"))) and not clean_path.endswith("/execute"):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            tool_name = clean_path.split("/")[-1]
            tool = get_custom_tool_store().get_tool(tool_name)
            if not tool:
                self._send_error_response(f"Custom Tool '{tool_name}' nicht gefunden", "not_found", HTTPStatus.NOT_FOUND)
            else:
                self._send_json(tool)
            return

        if clean_path == "/api/auth/me":
            account = session_account_from_headers(self.headers)
            candidate_key = ""
            if account is None:
                candidate_key = self.headers.get("X-Owner-Key", "").strip()
                if not candidate_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        token = auth_hdr[7:].strip()
                        if token.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            candidate_key = token
                if not candidate_key:
                    candidate_key = query.get("owner_key", [""])[0].strip() or query.get("key", [""])[0].strip()

                if candidate_key:
                    acc = FLEET_ACCOUNT_STORE.get_account_by_owner_key(candidate_key)
                    if acc is None:
                        derived_id = owner_id_for_key(candidate_key)
                        if derived_id:
                            acc = FLEET_ACCOUNT_STORE.get_account(derived_id)
                            if acc is None:
                                try:
                                    acc = FLEET_ACCOUNT_STORE.create_account(
                                        email=f"{derived_id}@owner.computemesh.local",
                                        proposed_owner_key=candidate_key,
                                        account_id=derived_id,
                                    )
                                except Exception:
                                    acc = FLEET_ACCOUNT_STORE.get_account(derived_id)
                    account = acc

            if account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return

            cookie_header = None
            try:
                from services.portal.passkey_routes import _cookie_domain_for_host, _session_cookie_header
                sess_token = FLEET_ACCOUNT_STORE.create_session(account.account_id)
                cookie_domain = _cookie_domain_for_host(self.headers.get("Host"))
                cookie_header = _session_cookie_header(sess_token, domain=cookie_domain)
            except Exception:
                pass
            extra_h = {"Set-Cookie": cookie_header} if cookie_header else None
            self._send_json(
                {"account_id": account.account_id, "email": account.email, "owner_key": account.owner_key or candidate_key},
                extra_headers=extra_h
            )
            return

        if clean_path == "/api/auth/passkeys":
            data, status, cookie = self.passkey_handler.list_passkeys(self.headers)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/portal/fleet/audit_log":
            data, status, cookie = self.passkey_handler.get_audit_log(self.headers)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path in ("/api/portal/fleet", "/api/portal/fleet/community"):
            if clean_path == "/api/portal/fleet/community" or query.get("pool", [""])[0] == "community":
                payload = _build_fleet_payload(COMMUNITY_POOL_OWNER_ID, include_remote_urls=False)
                payload["is_community_pool"] = True
                self._send_json(payload)
                return
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session, 4. Query params
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            if not owner_key:
                candidate = query.get("owner_key", [""])[0].strip() or query.get("key", [""])[0].strip()
                if candidate:
                    owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            if not owner_key and account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return
            facc = FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key) if owner_key else None
            facc_id = facc.account_id if facc else (account.account_id if account else None)
            derived_owner_id = owner_id_for_key(owner_key) if owner_key else None
            owner_id = facc_id or derived_owner_id
            payload = _build_fleet_payload(derived_owner_id or facc_id, include_remote_urls=True)
            is_banned = False
            binfo = None
            for check_id in filter(None, [facc_id, derived_owner_id, owner_id]):
                if FLEET_ACCOUNT_STORE.is_fleet_banned(check_id):
                    is_banned = True
                    binfo = FLEET_ACCOUNT_STORE.get_fleet_ban_info(check_id)
                    break
            if is_banned and binfo:
                payload["is_suspended"] = True
                payload["suspension_reason"] = binfo.get("reason", "Administrative suspension")
                payload["banned_at"] = binfo.get("banned_at")

            extra_h = None
            if "cm_fleet_session" not in str(self.headers.get("Cookie", "")):
                try:
                    eff_acc = facc or account
                    if eff_acc is None and owner_key:
                        d_id = derived_owner_id or owner_id_for_key(owner_key)
                        if d_id:
                            eff_acc = FLEET_ACCOUNT_STORE.get_account(d_id) or FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key)
                            if eff_acc is None:
                                try:
                                    eff_acc = FLEET_ACCOUNT_STORE.create_account(
                                        email=f"{d_id}@owner.computemesh.local",
                                        proposed_owner_key=owner_key,
                                        account_id=d_id,
                                    )
                                except Exception:
                                    eff_acc = FLEET_ACCOUNT_STORE.get_account(d_id)
                    if eff_acc is not None:
                        from services.portal.passkey_routes import _cookie_domain_for_host, _session_cookie_header
                        s_tok = FLEET_ACCOUNT_STORE.create_session(eff_acc.account_id)
                        cookie_domain = _cookie_domain_for_host(self.headers.get("Host"))
                        extra_h = {"Set-Cookie": _session_cookie_header(s_tok, domain=cookie_domain)}
                except Exception:
                    pass

            self._send_json(payload, extra_headers=extra_h)
            return

        if clean_path == "/api/portal/fleet/payouts":
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            if not owner_key and account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return
            owner_id = owner_id_for_key(owner_key)
            if not owner_id:
                self._send_json({"error": "invalid owner key"}, HTTPStatus.UNAUTHORIZED)
                return
            data = self.payouts_handler.get_payout_overview(owner_id)
            self._send_json(data)
            return

        if clean_path in ("/api/portal/fleet/mcp_settings", "/api/v1/mesh/fleet/mcp_settings"):
            # Resolve session cookies without invoking the legacy auto-create
            # path for arbitrary X-Owner-Key/Bearer header values. Raw owner
            # keys below must already belong to an existing fleet account.
            account = session_account_from_headers(
                {"Cookie": self.headers.get("Cookie", "")}
            )
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = query.get("owner_key", [""])[0].strip() or self.headers.get("X-Owner-Key", "").strip()
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        candidate = auth_hdr[7:].strip()
                        if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = candidate
            if not owner_key and account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return
            # Only an actual, authenticated fleet account may enumerate
            # owner-only tools or change MCP policy. Never hash an arbitrary
            # claimant-supplied string into an authorization identity.
            verified_account = account or FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key)
            if verified_account is None:
                self._send_json({"error": "valid fleet authentication required"}, HTTPStatus.UNAUTHORIZED)
                return
            owner_id = owner_id_for_key(verified_account.owner_key)
            disabled = FLEET_ACCOUNT_STORE.get_mcp_disabled_tools(owner_id)
            all_tools = [t.name for t in self.inference_engine.tool_registry.list_tools(is_owner=True)]
            enabled_tools = [t for t in all_tools if t not in disabled]
            self._send_json({
                "owner_id": owner_id,
                "disabled_tools": disabled,
                "enabled_tools": enabled_tools,
                "total_tools": len(all_tools),
            })
            return

        if clean_path in ("/api/admin/fleet/banned", "/api/portal/fleet/admin/banned"):
            master_key_header = self.headers.get("X-Master-Killswitch-Key", "").strip()
            auth_hdr = self.headers.get("Authorization", "").strip()
            candidate = master_key_header
            if not candidate and auth_hdr.startswith("Bearer "):
                candidate = auth_hdr[7:].strip()
            master_env_key = os.environ.get("COMPUTEMESH_MASTER_ADMIN_KEY", "").strip()
            admin_env_key = os.environ.get("COMPUTEMESH_ADMIN_KEY", "").strip()
            is_master = bool(
                (master_env_key and candidate and hmac.compare_digest(candidate, master_env_key))
                or (admin_env_key and candidate and len(admin_env_key) >= 24 and hmac.compare_digest(candidate, admin_env_key))
            )
            if not is_master:
                self._send_json({"error": "Admin/Master-Berechtigung erforderlich"}, HTTPStatus.FORBIDDEN)
                return
            banned = FLEET_ACCOUNT_STORE.list_banned_fleets(active_only=False)
            self._send_json({"status": "ok", "banned_fleets": banned, "total": len(banned)})
            return

        if clean_path in ("/api/portal/fleet/killswitch/status", "/api/killswitch/status"):
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            owner_id = owner_id_for_key(owner_key) if owner_key else None
            from runtime.safety.dead_mans_switch import get_lease_guard
            guard = get_lease_guard()
            st = guard.get_status(owner_id=owner_id)
            self._send_json(st)
            return

        if clean_path in (
            "/api/portal/download/ollama-starter",
            "/api/portal/download/ollama-reset",
            "/download/ollama-starter",
            "/download/ollama-reset",
            "/api/v1/download/ollama-starter",
            "/api/v1/download/ollama-reset",
        ):
            account = session_account_from_headers(self.headers)
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = (
                    query.get("key", [""])[0].strip()
                    or query.get("owner_key", [""])[0].strip()
                    or self.headers.get("X-Owner-Key", "").strip()
                )
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        candidate = auth_hdr[7:].strip()
                        if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = candidate

            os_target = query.get("os", ["windows"])[0].strip()
            script_type = "reset" if "reset" in clean_path else "starter"
            content, filename, content_type = get_download_file_response(
                script_type=script_type,
                os_target=os_target,
                owner_key=owner_key,
            )
            body = content.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", f"{content_type}; charset=utf-8")
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Content-Length", str(len(body)))
            for h_name, h_val in SECURITY_HEADERS.items():
                self.send_header(h_name, h_val)
            self.end_headers()
            self.wfile.write(body)
            return

        if clean_path in ("/api/v1/pricing", "/v1/pricing", "/pricing"):
            from services.common.pricing import DEFAULT_PRICE_TIERS, MICRO_UNITS_PER_USD
            tiers_data = {
                m_id: {
                    "model_id": tier.model_id,
                    "prompt_usd_per_million": tier.prompt_usd_per_million,
                    "completion_usd_per_million": tier.completion_usd_per_million,
                    "blended_usd_per_million": round(tier.blended_usd_per_million, 4),
                    "cloud_reference_usd_per_million": tier.cloud_reference_usd_per_million,
                    "provider_share_ratio": 0.75,
                }
                for m_id, tier in DEFAULT_PRICE_TIERS.items()
            }
            self._send_json({
                "currency": "USD",
                "micro_units_per_usd": MICRO_UNITS_PER_USD,
                "credits_per_usd": MICRO_UNITS_PER_USD,
                "tiers": tiers_data,
            })
            return

        if clean_path in ("/v1/billing/balance", "/api/v1/billing/balance", "/api/billing/balance", "/billing/balance"):
            res, err, status = self.billing_routes.handle_get_balance(self.headers)
            if err:
                self._send_error_response(err, "billing_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in ("/v1/billing/webhook", "/api/v1/billing/webhook", "/api/billing/webhook", "/billing/webhook"):
            self._send_json({"status": "ok", "message": "Stripe Webhook Endpoint Active"})
            return

        if clean_path == "/v1/providers/status":
            res, err, status = self.provider_routes.handle_status(self.headers)
            if err:
                self._send_error_response(err, "provider_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path == "/v1/admin/providers":
            res, err, status = self.provider_routes.handle_admin_list_providers(self.headers)
            if err:
                self._send_error_response(err, "admin_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path == "/v1/admin/settlements":
            res, err, status = self.provider_routes.handle_admin_list_settlements(self.headers, query)
            if err:
                self._send_error_response(err, "admin_error", status)
            else:
                self._send_json(res or {}, status)
            return

        self._send_error_response("Not Found", "invalid_request_error", HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if not self._check_rate_limit():
            return

        parsed_path = urlparse(self.path)
        clean_path = parsed_path.path.rstrip("/")
        if self._is_custom_tool_path(clean_path) and not self._require_mcp_admin():
            return

        raw_body, ok_body = self._read_request_body(required=True)
        if not ok_body or raw_body is None:
            return

        if clean_path in ("/v1/billing/webhook", "/api/v1/billing/webhook", "/api/billing/webhook", "/billing/webhook"):
            res, err, status = self.billing_routes.handle_post_webhook(self.headers, raw_body)
            if err:
                self._send_error_response(err, "webhook_error", status)
            else:
                self._send_json(res or {}, status)
            return

        try:
            body = json.loads(raw_body.decode("utf-8")) if raw_body else {}
        except (json.JSONDecodeError, UnicodeDecodeError, TypeError):
            self._send_error_response("Malformed JSON request body", "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return

        if clean_path in ("/api/v1/fleet/workspaces", "/v1/fleet/workspaces"):
            parsed_path = urlparse(self.path)
            query = parse_qs(parsed_path.query)
            # Priority: 1. Header, 2. Authorization Bearer, 3. Account session
            owner_key = self.headers.get("X-Owner-Key", "").strip()
            if not owner_key:
                auth_hdr = self.headers.get("Authorization", "").strip()
                if auth_hdr.startswith("Bearer "):
                    candidate = auth_hdr[7:].strip()
                    if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                        owner_key = candidate
            account = session_account_from_headers(self.headers)
            if not owner_key and account is not None and getattr(account, "owner_key", ""):
                owner_key = account.owner_key
            if account is not None and owner_key and not getattr(account, "owner_key", ""):
                try:
                    FLEET_ACCOUNT_STORE.rotate_owner_key(account.account_id, proposed_key=owner_key)
                except Exception:
                    pass
            owner_id = owner_id_for_key(owner_key) if owner_key else (account.account_id if account else None)
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)

            if not auth.is_authenticated and not owner_id:
                self._send_error_response("Authentication required to register workspace", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            path_str = str(body.get("path", "")).strip()
            name_str = str(body.get("name", "")).strip() or None
            node_id_req = str(body.get("node_id", "")).strip()
            create_if_missing = bool(body.get("create_if_missing", False))

            if not path_str:
                self._send_error_response("Path is required", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return

            if "\0" in path_str:
                self._send_error_response("Null bytes in path are forbidden", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return

            if node_id_req and node_id_req in NODE_TELEMETRY_REGISTRY:
                node_owner = NODE_TELEMETRY_REGISTRY[node_id_req].get("owner_id")
                req_owner = owner_id or auth.owner_id or auth.account_id
                if node_owner and req_owner and node_owner != req_owner and auth.account_id != "admin_root":
                    self._send_error_response("Forbidden: Target node belongs to different owner", "forbidden", HTTPStatus.FORBIDDEN)
                    return

            registered = None
            try:
                from tools.appliance.workspace_manager import register_local_workspace
                registered = register_local_workspace(
                    path_str,
                    custom_name=name_str,
                    create_if_missing=create_if_missing,
                    registration_source="user_registered",
                    node_id=node_id_req or None,
                )
            except FileNotFoundError as exc:
                self._send_error_response(str(exc), "not_found", HTTPStatus.NOT_FOUND)
                return
            except ValueError as exc:
                self._send_error_response(str(exc), "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            except Exception as exc:
                logger.warning("Local workspace register error: %s", exc)
                self._send_error_response(f"Registration error: {exc}", "internal_error", HTTPStatus.INTERNAL_SERVER_ERROR)
                return

            if not registered:
                self._send_error_response("Could not register workspace", "internal_error", HTTPStatus.INTERNAL_SERVER_ERROR)
                return

            target_node = node_id_req
            if not target_node or target_node not in NODE_TELEMETRY_REGISTRY:
                for nid, nrec in NODE_TELEMETRY_REGISTRY.items():
                    if nrec.get("is_online"):
                        target_node = nid
                        break
                if not target_node:
                    for nid in NODE_TELEMETRY_REGISTRY.keys():
                        if "mifcom" in nid or "win" in nid:
                            target_node = nid
                            break
            if target_node and target_node in NODE_TELEMETRY_REGISTRY:
                nrec = NODE_TELEMETRY_REGISTRY[target_node]
                removed = nrec.get("removed_workspaces", [])
                if registered["id"] in removed:
                    removed.remove(registered["id"])
                if registered["path"] in removed:
                    removed.remove(registered["path"])

                existing_ws = nrec.setdefault("workspaces", [])
                if not any(w.get("path") == registered["path"] for w in existing_ws):
                    existing_ws.append(registered)
                nrec.setdefault("pending_workspaces", []).append({
                    "path": registered["path"],
                    "name": registered["name"],
                })

            self._send_json({"status": "registered", "workspace": registered})
            return

        if clean_path in ("/api/appliance/service/control", "/appliance/service/control"):
            svc_auth = self.auth_manager.authenticate_request(
                self.headers, getattr(self, "client_address", None), allow_teaser=False
            )
            if not svc_auth.is_authenticated or svc_auth.is_teaser or not svc_auth.can_use_owner_tools:
                self._send_error_response(
                    svc_auth.error_message or "Owner authentication required for service control",
                    "unauthorized",
                    HTTPStatus.UNAUTHORIZED,
                )
                return
            try:
                from services.appliance_dashboard.server import execute_service_control
                act = str(body.get("action", "")).strip().lower() if isinstance(body, dict) else ""
                ok, msg = execute_service_control(act)
                self._send_json({"success": ok, "message": msg, "action": act}, HTTPStatus.OK if ok else HTTPStatus.BAD_REQUEST)
            except Exception as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        agent_session_prefix = next(
            (prefix for prefix in ("/v1/agents/sessions", "/api/v1/agents/sessions") if clean_path.startswith(prefix)),
            None,
        )
        if agent_session_prefix is not None:
            relative = clean_path[len(agent_session_prefix):].strip("/").split("/") if clean_path[len(agent_session_prefix):].strip("/") else []
            allowed_actions = {"turns", "queue", "control", "steer", "metadata", "fork", "side-chat"}
            if (relative and (len(relative) != 2 or relative[1] not in allowed_actions)) or not isinstance(body, dict):
                self._send_error_response("Invalid agent task path", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent task authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            try:
                input_items = body.get("input", body.get("messages", body.get("message")))
                store = self._get_agent_session_store()
                principal_id = auth.owner_id or auth.account_id
                is_admin = auth.account_id == "admin_root"
                idem_key = body.get("idempotency_key") or self.headers.get("Idempotency-Key")
                raw_expected_ver = body.get("expected_version")
                expected_ver = int(raw_expected_ver) if raw_expected_ver is not None else None
                if relative:
                    if relative[1] == "control":
                        action = str(body.get("action") or "").strip().lower()
                        if action not in {"pause", "resume", "cancel"}:
                            raise ValueError("action must be pause, resume or cancel")
                        session_id = relative[0]
                        project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                        control = store.request_control(
                            session_id,
                            action,
                            principal_id=principal_id,
                            turn_id=str(body.get("turn_id") or "").strip() or None,
                            is_admin=is_admin,
                        )
                        session_payload = project_session(
                            store,
                            session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                        )
                        turn_payload = project_turn(store.get_turn(control.turn_id)) if control.turn_id else None
                        self._send_json({
                            "schema_version": 1,
                            "object": "agent_control",
                            "control": control.to_dict(),
                            "session": session_payload["session"],
                            "turn": turn_payload,
                        }, HTTPStatus.ACCEPTED if control.status.value == "requested" else HTTPStatus.OK)
                        return
                    if relative[1] == "steer":
                        if input_items is None:
                            raise ValueError("input is required for steer")
                        session_id = relative[0]
                        project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                        turn_id = str(body.get("turn_id") or "").strip()
                        if not turn_id:
                            active_turns = store.list_turns(
                                statuses=[
                                    TurnStatus.RUNNING,
                                    TurnStatus.WAITING_FOR_TOOL,
                                    TurnStatus.WAITING_FOR_APPROVAL,
                                    TurnStatus.WAITING_FOR_SUBAGENTS,
                                    TurnStatus.COMPACTING,
                                    TurnStatus.RESUMING,
                                ],
                                session_id=session_id,
                                limit=1,
                            )
                            if not active_turns:
                                raise SessionStateConflict("no active turn found in session to steer")
                            turn_id = active_turns[0].turn_id
                        item = store.steer_turn(
                            session_id,
                            turn_id,
                            input_items,
                            expected_version=expected_ver,
                            idempotency_key=idem_key,
                        )
                        session_payload = project_session(
                            store,
                            session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                        )
                        turn_payload = project_turn(store.get_turn(turn_id))
                        self._send_json({
                            "schema_version": 2,
                            "object": "agent_steer",
                            "session": session_payload["session"],
                            "turn": turn_payload,
                            "item": project_item(item),
                        }, HTTPStatus.OK)
                        return
                    if relative[1] == "metadata":
                        session_id = relative[0]
                        project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                        store.update_metadata(session_id, body, expected_version=expected_ver)
                        session_payload = project_session(
                            store,
                            session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                        )
                        self._send_json({
                            "schema_version": 2,
                            "object": "agent_session_metadata",
                            "session": session_payload["session"],
                        }, HTTPStatus.OK)
                        return
                    if relative[1] == "fork":
                        session_id = relative[0]
                        project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                        raw_up_to = body.get("up_to_sequence")
                        up_to_seq = int(raw_up_to) if raw_up_to is not None else None
                        forked = store.fork_session(
                            session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                            up_to_sequence=up_to_seq,
                            title=str(body.get("title") or "").strip() or None,
                        )
                        session_payload = project_session(
                            store,
                            forked.session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                        )
                        self._send_json({
                            "schema_version": 2,
                            "object": "agent_session_fork",
                            "session": session_payload["session"],
                        }, HTTPStatus.CREATED)
                        return
                    if relative[1] == "side-chat":
                        session_id = relative[0]
                        project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                        ctx_turn = str(body.get("context_turn_id") or "").strip() or None
                        side_chat = store.create_side_chat(
                            session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                            context_turn_id=ctx_turn,
                            title=str(body.get("title") or "").strip() or None,
                        )
                        side_turn = None
                        if input_items is not None:
                            side_turn = store.start_turn(
                                side_chat.session_id,
                                input_items,
                                priority=body.get("priority", 0),
                                deadline_at=body.get("deadline_at"),
                            )
                        session_payload = project_session(
                            store,
                            side_chat.session_id,
                            principal_id=principal_id,
                            is_admin=is_admin,
                        )
                        self._send_json({
                            "schema_version": 2,
                            "object": "agent_side_chat",
                            "session": session_payload["session"],
                            "turn": project_turn(side_turn) if side_turn is not None else None,
                        }, HTTPStatus.CREATED)
                        return
                    if input_items is None:
                        raise ValueError("input is required")
                    session_id = relative[0]
                    project_session(store, session_id, principal_id=principal_id, is_admin=is_admin)
                    allow_queue = relative[1] == "queue" or bool(body.get("queue", False))
                    turn = store.start_turn(
                        session_id,
                        input_items,
                        priority=body.get("priority", 0),
                        deadline_at=body.get("deadline_at"),
                        expected_version=expected_ver,
                        idempotency_key=idem_key,
                        allow_queue=allow_queue,
                    )
                    session_payload = project_session(
                        store,
                        session_id,
                        principal_id=principal_id,
                        is_admin=is_admin,
                    )
                    self._send_json({
                        "schema_version": 1,
                        "object": "agent_turn",
                        "session": session_payload["session"],
                        "turn": project_turn(turn),
                    }, HTTPStatus.CREATED)
                    return
                agent_id = str(body.get("agent_id") or "").strip()
                agent_version = str(body.get("agent_version") or "1").strip()
                model = str(body.get("model") or "").strip()
                if not agent_id or not model or input_items is None:
                    raise ValueError("agent_id, model and input are required")
                session, turn = store.create_task(
                    agent_id,
                    model,
                    input_items,
                    agent_version=agent_version,
                    principal_id=principal_id,
                    environment_type=str(body.get("environment_type") or "none"),
                    tenant_id=str(auth.account_id or principal_id or ""),
                    priority=body.get("priority", 0),
                    deadline_at=body.get("deadline_at"),
                    routing=body.get("routing"),
                )
                metadata_updates = {
                    k: body[k]
                    for k in ("title", "workspace", "branch", "tags", "notes")
                    if body.get(k)
                }
                if metadata_updates:
                    store.update_metadata(session.session_id, metadata_updates)
                self._send_json({
                    "schema_version": 1,
                    "object": "agent_task",
                    "session": project_session(
                        store,
                        session.session_id,
                        principal_id=principal_id,
                        is_admin=is_admin,
                    )["session"],
                    "turn": turn.to_dict(),
                }, HTTPStatus.CREATED)
            except SessionProjectionDenied as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except PermissionError as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except SessionStateConflict as exc:
                self._send_error_response(str(exc), "conflict", HTTPStatus.CONFLICT)
            except (TypeError, ValueError):
                self._send_error_response("Invalid agent task request", "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return

        approval_prefix = next(
            (prefix for prefix in ("/v1/agents/approvals", "/api/v1/agents/approvals") if clean_path.startswith(prefix)),
            None,
        )
        if approval_prefix is not None:
            relative = clean_path[len(approval_prefix):].strip("/").split("/") if clean_path[len(approval_prefix):].strip("/") else []
            if len(relative) != 1 or not isinstance(body, dict):
                self._send_error_response("Invalid agent approval request", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=False)
            if not auth.is_authenticated or auth.is_teaser:
                self._send_error_response(auth.error_message or "Agent approval authentication required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            decision = str(body.get("decision") or "").strip().lower()
            if decision not in {"approved", "rejected"}:
                self._send_error_response("Approval decision must be approved or rejected", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            try:
                store = self._get_agent_session_store()
                resolved = store.resolve_approval(
                    relative[0],
                    principal_id=auth.owner_id or auth.account_id,
                    decision=decision,
                    reason=str(body.get("reason") or ""),
                    is_admin=auth.account_id == "admin_root",
                )
                payload = project_approval(
                    store,
                    resolved.approval_id,
                    principal_id=auth.owner_id or auth.account_id,
                    is_admin=auth.account_id == "admin_root",
                )
                if resolved.status is ApprovalStatus.APPROVED:
                    try:
                        resumed_turn = store.resume_approved_turn(resolved.approval_id)
                    except SessionStateConflict:
                        resumed_turn = None
                    if resumed_turn is not None:
                        payload["resume"] = {
                            "turn_id": resumed_turn.turn_id,
                            "status": resumed_turn.status.value,
                        }
                self._send_json(payload)
            except PermissionError as exc:
                self._send_error_response(str(exc), "forbidden", HTTPStatus.FORBIDDEN)
            except KeyError:
                self._send_error_response("Agent approval not found", "not_found", HTTPStatus.NOT_FOUND)
            except SessionStateConflict as exc:
                self._send_error_response(str(exc), "conflict", HTTPStatus.CONFLICT)
            return

        self._is_node_tunnel = False
        if clean_path.startswith("/node/"):
            node_rel = clean_path.removeprefix("/node/").strip("/")
            parts = node_rel.split("/", 1)
            node_id = parts[0].strip() if parts else ""
            node_data = NODE_TELEMETRY_REGISTRY.get(node_id)
            expected_token = str(node_data.get("auth_token", "")).strip() if node_data else ""
            from services.common.node_access import get_node_session
            account = session_account_from_headers(self.headers)
            session_owner_id = owner_id_for_key(account.owner_key) if account is not None else None
            bound_owner_id = str(node_data.get("owner_id", "")).strip() if node_data else ""
            if node_data and not bound_owner_id:
                bound_owner_id = OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id)
            node_session = get_node_session(self.headers, node_id) if node_data else None
            supplied_token = self.headers.get("X-Node-Auth-Token", "").strip()
            authorization = self.headers.get("Authorization", "").strip()
            if not supplied_token and authorization.startswith("Bearer "):
                supplied_token = authorization.removeprefix("Bearer ").strip()
            authorized = bool(
                node_data
                and expected_token
                and supplied_token
                and hmac.compare_digest(supplied_token, expected_token)
            )
            authorized = authorized or bool(node_session and node_session.owner_id == bound_owner_id)
            authorized = authorized or bool(session_owner_id and bound_owner_id and session_owner_id == bound_owner_id)
            if len(parts) <= 1 or not authorized:
                self._send_error_response("Unauthorized node tunnel request.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            self._is_node_tunnel = True
            clean_path = "/" + parts[1]

        if clean_path == "/api/auth/register/begin":
            data, status, cookie = self.passkey_handler.register_begin(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/register/complete":
            data, status, cookie = self.passkey_handler.register_complete(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/login/begin":
            data, status, cookie = self.passkey_handler.login_begin(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/login/complete":
            data, status, cookie = self.passkey_handler.login_complete(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/magic_link/request":
            data, status, cookie = self.passkey_handler.request_magic_link(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/magic_link/verify":
            data, status, cookie = self.passkey_handler.verify_magic_link(body, self.headers, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/passkeys/delete":
            data, status, cookie = self.passkey_handler.delete_passkey(self.headers, body, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/auth/passkeys/rename":
            data, status, cookie = self.passkey_handler.rename_passkey(self.headers, body)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/portal/fleet/mobile/enrollment_token":
            data, status, cookie = self.passkey_handler.create_enrollment_token(
                self.headers, scope="mobile_device",
            )
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path == "/api/portal/fleet/mobile/enrollment/consume":
            from services.portal.mobile_device_auth import enroll_mobile_device
            data, status = enroll_mobile_device(FLEET_ACCOUNT_STORE, body)
            self._send_json(data, status)
            return

        if clean_path == "/api/v1/mobile/heartbeat":
            from services.portal.mobile_device_auth import mobile_heartbeat
            data, status = mobile_heartbeat(
                FLEET_ACCOUNT_STORE, body, self.headers.get("Authorization", ""),
            )
            self._send_json(data, status)
            return

        if clean_path == "/api/portal/fleet/mobile/revoke":
            from services.portal.mobile_device_auth import revoke_mobile_device
            account = session_account_from_headers(self.headers)
            if account is None:
                self._send_error_response("Fleet session required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            data, status = revoke_mobile_device(
                FLEET_ACCOUNT_STORE, account.account_id, body.get("node_id", ""),
            )
            self._send_json(data, status)
            return

        if clean_path == "/api/portal/fleet/enrollment_token":
            data, status, cookie = self.passkey_handler.create_enrollment_token(self.headers)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path in ("/api/portal/fleet/enrollment/consume", "/api/v1/mesh/fleet/enrollment/consume"):
            enrollment_token = str(body.get("enrollment_token", "")).strip()
            owner_key = FLEET_ACCOUNT_STORE.verify_and_consume_enrollment_token(enrollment_token)
            if not owner_key:
                self._send_error_response("Enrollment token is invalid or expired.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            self._send_json({"status": "ok", "owner_key": owner_key})
            return

        if clean_path in ("/api/auth/owner_key/rotate", "/api/portal/owner_key/rotate"):
            data, status, cookie = self.passkey_handler.rotate_owner_key(self.headers, body, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path in ("/api/auth/email/update", "/api/portal/auth/email/update"):
            data, status, cookie = self.passkey_handler.update_email(self.headers, body, self.client_address)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path in ("/api/portal/fleet/mcp_settings", "/api/v1/mesh/fleet/mcp_settings"):
            # Resolve session cookies without invoking the legacy auto-create
            # path for arbitrary X-Owner-Key/Bearer header values. Raw owner
            # keys below must already belong to an existing fleet account.
            account = session_account_from_headers(
                {"Cookie": self.headers.get("Cookie", "")}
            )
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = str(body.get("owner_key", "")).strip() or parse_qs(parsed_path.query).get("owner_key", [""])[0].strip() or self.headers.get("X-Owner-Key", "").strip()
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        candidate = auth_hdr[7:].strip()
                        if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = candidate
            if not owner_key and account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return
            # Only an actual, authenticated fleet account may enumerate
            # owner-only tools or change MCP policy. Never hash an arbitrary
            # claimant-supplied string into an authorization identity.
            verified_account = account or FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key)
            if verified_account is None:
                self._send_json({"error": "valid fleet authentication required"}, HTTPStatus.UNAUTHORIZED)
                return
            owner_id = owner_id_for_key(verified_account.owner_key)
            disabled_tools = body.get("disabled_tools", [])
            if not isinstance(disabled_tools, list):
                disabled_tools = []
            FLEET_ACCOUNT_STORE.set_mcp_disabled_tools(owner_id, disabled_tools)
            OWNER_ACCOUNT_STORE.set_mcp_disabled_tools(owner_id, disabled_tools)
            self._send_json({
                "status": "ok",
                "owner_id": owner_id,
                "disabled_tools": disabled_tools,
            })
            return

        if clean_path in ("/api/portal/fleet/session_exchange", "/api/v1/mesh/fleet/session_exchange"):
            from services.common.node_access import issue_node_session, node_session_cookie
            from services.portal.passkey_routes import _cookie_domain_for_host, _session_cookie_header
            
            account = session_account_from_headers(self.headers)
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = str(body.get("owner_key", "")).strip() or self.headers.get("X-Owner-Key", "").strip()
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        cand = auth_hdr[7:].strip()
                        if cand.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = cand

            verified_account = account or (FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key) if owner_key else None)
            if verified_account is None and owner_key:
                derived = owner_id_for_key(owner_key)
                if derived:
                    try:
                        verified_account = FLEET_ACCOUNT_STORE.create_account(
                            email=f"{derived}@owner.computemesh.local",
                            proposed_owner_key=owner_key,
                            account_id=derived,
                        )
                    except Exception:
                        verified_account = FLEET_ACCOUNT_STORE.get_account(derived)

            if verified_account is None:
                self._send_error_response("Valid owner key or fleet session required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            s_tok = FLEET_ACCOUNT_STORE.create_session(verified_account.account_id)
            cookie_domain = _cookie_domain_for_host(self.headers.get("Host"))
            fleet_cookie = _session_cookie_header(s_tok, domain=cookie_domain)

            target_node_id = str(body.get("node_id", "")).strip()
            extra_cookies = [fleet_cookie]
            if target_node_id:
                node_cookie = node_session_cookie(
                    issue_node_session(target_node_id, verified_account.account_id),
                    secure=str(getattr(CONFIG.endpoints, "scheme", "https")) == "https",
                    domain=cookie_domain,
                )
                extra_cookies.append(node_cookie)

            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json")
            for c in extra_cookies:
                self.send_header("Set-Cookie", c)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "account_id": verified_account.account_id, "node_id": target_node_id}).encode("utf-8"))
            return

        if clean_path == "/api/auth/logout":
            data, status, cookie = self.passkey_handler.logout(self.headers)
            self._send_json(data, status, extra_headers={"Set-Cookie": cookie} if cookie else None)
            return

        if clean_path in ("/api/v1/node/heartbeat", "/api/node/heartbeat", "/v1/node/heartbeat"):
            node_id = str(body.get("node_id", "")).strip()
            # Android identities must use the mobile-specific credential DB,
            # even after a restart before their telemetry registry is loaded.
            if node_id.startswith("android-"):
                self._send_error_response("Android nodes require scoped mobile heartbeat", "forbidden", HTTPStatus.FORBIDDEN)
                return
            auth_token = str(body.get("auth_token", "")).strip()
            if not node_id:
                self._send_error_response("Valid node_id is required", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return

            if not auth_token:
                self._send_error_response("Non-empty auth_token is required for node authentication", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))
            sys.stderr.write(f"[HEARTBEAT] node_id={node_id} client={client_ip}\n")
            sys.stderr.flush()

            raw_nonce = body.get("nonce", "")
            if raw_nonce is None:
                raw_nonce = ""
            if not isinstance(raw_nonce, str) or len(raw_nonce.strip()) > 256:
                self._send_error_response("nonce is invalid", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            heartbeat_nonce = raw_nonce.strip()
            raw_previous_node_id = body.get("previous_node_id", "")
            if raw_previous_node_id is None:
                raw_previous_node_id = ""
            if not isinstance(raw_previous_node_id, str) or len(raw_previous_node_id.strip()) > 512:
                self._send_error_response("previous_node_id is invalid", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            previous_node_id = raw_previous_node_id.strip()
            incoming_pub = str(body.get("public_key", "")).strip()
            incoming_sig = str(body.get("signature", "")).strip()
            incoming_ts = body.get("timestamp")

            existing_node = NODE_TELEMETRY_REGISTRY.get(node_id)
            if existing_node and existing_node.get("mobile_device"):
                self._send_error_response(
                    "Mobile nodes require the authenticated mobile heartbeat route",
                    "forbidden", HTTPStatus.FORBIDDEN,
                )
                return
            registered_pub = str(existing_node.get("public_key", "")).strip() if existing_node else ""
            existing_owner_id = ""
            if existing_node:
                existing_owner_id = OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id) or ""
                if not existing_owner_id:
                    existing_owner_id = str(existing_node.get("owner_id", "")).strip()

            expected_token = str(existing_node.get("auth_token", "")).strip() if existing_node else ""
            token_matches = bool(expected_token and hmac.compare_digest(auth_token, expected_token))
            sent_owner_key_pre = str(body.get("owner_key", "")).strip()
            owner_authorized = False
            if sent_owner_key_pre:
                sender_owner = owner_id_for_key(sent_owner_key_pre)
                if sender_owner and (
                    (existing_node is None and not existing_owner_id)
                    or (
                        existing_node is not None
                        and bool(existing_owner_id)
                        and (
                            hmac.compare_digest(existing_owner_id, sender_owner)
                            or (existing_owner_id == COMMUNITY_POOL_OWNER_ID and token_matches)
                        )
                    )
                ):
                    owner_authorized = True

            enrollment_owner_key = ""
            if existing_node and not token_matches and not owner_authorized:
                enrollment_token = str(body.get("enrollment_token", "")).strip()
                if enrollment_token:
                    enrollment_owner_key = FLEET_ACCOUNT_STORE.verify_and_consume_enrollment_token(enrollment_token) or ""
                    enrollment_owner_id = owner_id_for_key(enrollment_owner_key)
                    if enrollment_owner_id and (
                        not existing_owner_id
                        or hmac.compare_digest(existing_owner_id, enrollment_owner_id)
                    ):
                        owner_authorized = True

            incoming_proof_valid = False
            registered_proof_valid = False
            crypto_authorized = False
            if incoming_pub and incoming_sig and incoming_ts is not None and heartbeat_nonce:
                try:
                    from tools.security.node_key_storage import verify_node_heartbeat

                    incoming_proof_valid = verify_node_heartbeat(
                        incoming_pub,
                        node_id,
                        auth_token,
                        int(incoming_ts),
                        incoming_sig,
                        nonce=heartbeat_nonce,
                        previous_node_id=previous_node_id,
                    )
                    registered_proof_valid = bool(
                        incoming_proof_valid
                        and registered_pub
                        and incoming_pub.lower() == registered_pub.lower()
                    )
                    # A key that is not already registered cannot bootstrap a
                    # legacy node on its own.  It may bind only with the
                    # existing bearer token or an explicit owner/enrollment
                    # authorization.  For a new node there is no existing
                    # identity to take over.
                    crypto_authorized = incoming_proof_valid and (
                        not existing_node
                        or token_matches
                        or registered_proof_valid
                        or owner_authorized
                    )
                    if crypto_authorized:
                        sys.stderr.write(
                            f"[HEARTBEAT] Node {node_id} presented verified Ed25519 proof; updating authenticated state.\n"
                        )
                        sys.stderr.flush()
                except (KeyError, TypeError, ValueError, OSError, RuntimeError) as verif_exc:
                    sys.stderr.write(f"[HEARTBEAT] Node {node_id} verification error: {verif_exc}\n")

            if existing_node and not token_matches and not owner_authorized and not crypto_authorized:
                self._send_error_response(
                    "Unauthorized: auth_token mismatch and no valid enrollment or cryptographic proof",
                    "unauthorized",
                    HTTPStatus.UNAUTHORIZED,
                )
                return

            # A public key is state, not caller-supplied metadata.  Bind it only
            # on a proof signed by that key; rotate a registered key only with
            # the existing owner/enrollment authorization and a proof by the new key.
            if incoming_pub:
                if registered_pub:
                    if incoming_pub.lower() != registered_pub.lower() and not (
                        owner_authorized and incoming_proof_valid
                    ):
                        self._send_error_response(
                            "Unauthorized: public key rotation requires owner authorization and proof of possession",
                            "unauthorized",
                            HTTPStatus.UNAUTHORIZED,
                        )
                        return
                elif not incoming_proof_valid:
                    self._send_error_response(
                        "Unauthorized: first public-key binding requires proof of possession",
                        "unauthorized",
                        HTTPStatus.UNAUTHORIZED,
                    )
                    return

            # A token-authenticated rename must name the prior registry entry;
            # a caller may not silently retire an arbitrary node-id alias.
            with _NODE_HEARTBEAT_LOCK:
                aliases = [
                    old_id
                    for old_id, old_node in NODE_TELEMETRY_REGISTRY.items()
                    if old_id != node_id
                    and old_node.get("auth_token") == auth_token
                    and not old_node.get("is_peer_relay", False)
                ]
                if aliases and (not previous_node_id or previous_node_id not in aliases):
                    self._send_error_response(
                        "Unauthorized: previous_node_id is required for node-id changes",
                        "unauthorized",
                        HTTPStatus.UNAUTHORIZED,
                    )
                    return
                if previous_node_id and previous_node_id != node_id:
                    previous = NODE_TELEMETRY_REGISTRY.get(previous_node_id)
                    if previous is not None:
                        if previous.get("auth_token") != auth_token:
                            self._send_error_response(
                                "Unauthorized: previous_node_id does not match the authenticated node",
                                "unauthorized",
                                HTTPStatus.UNAUTHORIZED,
                            )
                            return
                        previous_pub = str(previous.get("public_key", "")).strip()
                        if previous_pub and incoming_pub and previous_pub.lower() != incoming_pub.lower():
                            self._send_error_response(
                                "Unauthorized: public key does not match previous node identity",
                                "unauthorized",
                                HTTPStatus.UNAUTHORIZED,
                            )
                            return

            sent_owner_key = str(body.get("owner_key", "")).strip()
            # A one-time enrollment/migration proof is authoritative for the
            # owner identity.  Never let an unrelated owner_key supplied in
            # the same request override the owner bound by that proof.
            if enrollment_owner_key:
                sent_owner_key = enrollment_owner_key
            resolved_owner_key = FLEET_ACCOUNT_STORE.resolve_latest_owner_key(sent_owner_key) if sent_owner_key else ""
            active_owner_key = resolved_owner_key or sent_owner_key
            key_rotated = bool(resolved_owner_key and resolved_owner_key != sent_owner_key)

            owner_binding_error: str | None = None
            owner_rebound = False
            owner_id = owner_id_for_key(active_owner_key)
            if existing_node and not existing_owner_id and owner_id and not enrollment_owner_key:
                # A node bearer token proves possession of the node credential,
                # not possession of a newly submitted fleet-owner credential.
                # Legacy rows without a durable owner binding therefore need a
                # one-time enrollment/migration proof before an owner can be
                # created or attached.  Do this check before touching the
                # durable owner store or the telemetry registry.
                self._send_error_response(
                    "Owner binding for a legacy node requires explicit enrollment authorization",
                    "forbidden",
                    HTTPStatus.FORBIDDEN,
                )
                return
            if existing_node and existing_owner_id and owner_id and not hmac.compare_digest(owner_id, existing_owner_id):
                # A node bearer token may follow an already provisioned fleet
                # owner during an intentional migration, but it may not
                # create an arbitrary owner identity as part of that move.
                # New owner accounts must therefore already exist in the
                # durable owner store (or use the explicit enrollment path).
                reassignment_authorized = bool(
                    (
                        enrollment_owner_key
                        and hmac.compare_digest(
                            owner_id,
                            owner_id_for_key(enrollment_owner_key),
                        )
                    )
                    or (
                        token_matches
                        and (
                            OWNER_ACCOUNT_STORE.get_owner(owner_id) is not None
                            or FLEET_ACCOUNT_STORE.get_account_by_owner_key(active_owner_key) is not None
                        )
                    )
                    or (
                        existing_owner_id == COMMUNITY_POOL_OWNER_ID
                        and (token_matches or registered_proof_valid)
                        and (
                            OWNER_ACCOUNT_STORE.get_owner(owner_id) is not None
                            or FLEET_ACCOUNT_STORE.get_account_by_owner_key(active_owner_key) is not None
                        )
                    )
                )
                if not reassignment_authorized:
                    self._send_error_response(
                        "Owner reassignment requires an authenticated provisioned owner",
                        "forbidden",
                        HTTPStatus.FORBIDDEN,
                    )
                    return
            if not owner_id and existing_owner_id:
                # Preserve existing fleet owner binding across reboots
                owner_id = existing_owner_id
            if not owner_id:
                # Auto-assign unallocated/unowned nodes to the Community Dev Pool
                owner_id = COMMUNITY_POOL_OWNER_ID
            if owner_id:
                try:
                    OWNER_ACCOUNT_STORE.ensure_owner(owner_id, display_name="Community Dev Pool" if owner_id == COMMUNITY_POOL_OWNER_ID else "")
                    OWNER_ACCOUNT_STORE.bind_provider_node(owner_id, node_id)
                except OwnerAccountStoreError:
                    try:
                        previous_owner = OWNER_ACCOUNT_STORE.rebind_provider_node(owner_id, node_id)
                        owner_rebound = previous_owner is not None and previous_owner != owner_id
                    except OwnerAccountStoreError as rebind_exc:
                        # Do not fail the heartbeat over a fleet-binding
                        # conflict -- telemetry/pricing must keep working.
                        owner_binding_error = str(rebind_exc)
                        owner_id = OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id)

            now_iso = datetime.now(UTC).isoformat().replace("+00:00", "Z")
            existing_tokens = int(existing_node.get("telemetry", {}).get("tokens_processed", 0) or 0) if existing_node else 0
            pending_ws_for_node = (existing_node.pop("pending_workspaces", []) if existing_node else [])
            incoming_tokens = int(body.get("telemetry", {}).get("tokens_processed", 0) or 0)
            final_tokens = max(existing_tokens, incoming_tokens)
            provider_payable_micro = max(0, int(self.ledger.get_balance(f"provider:{node_id}")))

            telemetry_data = body.get("telemetry", {})
            telemetry_data["tokens_processed"] = final_tokens
            telemetry_data["provider_payable_micro_units"] = provider_payable_micro
            telemetry_data["earnings_cm"] = provider_payable_micro

            dash_port = int(body.get("dashboard_port") or body.get("network", {}).get("dashboard_port") or 8080)
            final_pub = registered_pub
            if (
                incoming_pub
                and incoming_proof_valid
                and (not registered_pub or registered_proof_valid or owner_authorized)
            ):
                final_pub = incoming_pub

            heartbeat_record = {
                "node_id": node_id,
                "display_name": body.get("display_name") or body.get("name") or node_id,
                "auth_token": auth_token,
                "public_key": final_pub,
                "owner_id": owner_id,
                "is_community_pool": bool(owner_id == COMMUNITY_POOL_OWNER_ID),
                "client_ip": str(client_ip),
                "dashboard_port": dash_port,
                "network": body.get("network", {}),
                "local_ip": str(body.get("local_ip", "")).strip(),
                "inventory": body.get("inventory", {}),
                "telemetry": telemetry_data,
                "global_mesh": body.get("global_mesh", {}),
                "software": body.get("software", {}),
                "version": body.get("version") or body.get("software", {}).get("version") or body.get("appliance_version"),
                "commit_sha": body.get("commit_sha") or body.get("software", {}).get("commit_sha"),
                "protocol_version": body.get("protocol_version") or body.get("software", {}).get("protocol_version") or 2,
                "models": body.get("models") or body.get("inventory", {}).get("models", []),
                "machine_identity": body.get("machine_identity", {}),
                "workspaces": [
                    w for w in body.get("workspaces", [])
                    if isinstance(w, dict) and w.get("id") not in (existing_node.get("removed_workspaces", []) if existing_node else []) and w.get("path") not in (existing_node.get("removed_workspaces", []) if existing_node else [])
                ],
                "removed_workspaces": list(existing_node.get("removed_workspaces", [])) if existing_node else [],
                "clock_skew_ms": body.get("clock_skew_ms", 0),
                "updated_at": now_iso,
            }
            committed, commit_error = _commit_heartbeat_record(
                node_id=node_id,
                auth_token=auth_token,
                previous_node_id=previous_node_id,
                incoming_public_key=incoming_pub,
                nonce=heartbeat_nonce,
                record=heartbeat_record,
                owner_id=owner_id,
            )
            if not committed:
                self._send_error_response(
                    f"Unauthorized: {commit_error or 'heartbeat state transition rejected'}",
                    "unauthorized",
                    HTTPStatus.UNAUTHORIZED,
                )
                return

            # Register discovered cluster peers (e.g. LAN miners or secondary appliances)
            # Deliberately do not set updated_at=now_iso for relayed peers so they do not falsely appear as direct online nodes
            gm = body.get("global_mesh", {})
            for peer in gm.get("nodes", []):
                p_id = str(peer.get("node_id", "")).strip()
                p_vram_gb = float(peer.get("vram_gb", 0.0) or 0.0)
                if p_id and p_id != node_id and not peer.get("is_local", False) and p_id not in ("windows-laptop", "unnamed-node", "test-node-custom", "mifcom") and p_vram_gb > 0:
                    p_vram_bytes = int(p_vram_gb * 1024 * 1024 * 1024)
                    p_tflops = float(peer.get("tflops", 0.0) or 0.0)
                    p_gpus_cnt = int(peer.get("gpus_count", 1) or 1)

                    if p_id not in NODE_TELEMETRY_REGISTRY:
                        NODE_TELEMETRY_REGISTRY[p_id] = {
                            "node_id": p_id,
                            # Relayed records are still protected from direct
                            # node views; never persist an empty token.
                            "auth_token": f"peer_relayed_{p_id}",
                            "is_peer_relay": True,
                            "inventory": {
                                "total_vram_bytes": p_vram_bytes,
                                "total_gpus": p_gpus_cnt,
                                "gpus": [
                                    {
                                        "vendor": "amd" if "amd" in str(peer.get("gpu_summary", "")).lower() else "nvidia",
                                        "model_name": str(peer.get("gpu_summary", "Cluster GPU Node")),
                                        "vram_bytes": p_vram_bytes // max(1, p_gpus_cnt),
                                        "healthy": True,
                                    }
                                ],
                            },
                            "telemetry": {
                                "tokens_processed": peer.get("tokens", 0),
                                "local_compute_tflops": p_tflops,
                                "is_simulated": False,
                            },
                            "updated_at": "",
                        }

            save_node_telemetry_registry(NODE_TELEMETRY_REGISTRY)
            resp = {
                "status": "ok",
                "message": "heartbeat registered",
                "node_id": node_id,
                "owner_key": active_owner_key,
                "key_rotated": key_rotated,
                "owner_rebound": owner_rebound,
                "tokens_processed": final_tokens,
                "earnings_cm": provider_payable_micro,
                "earnings_usd": round(provider_payable_micro / 1_000_000.0, 6),
            }
            pending_ws = pending_ws_for_node
            if pending_ws:
                resp["create_workspaces"] = pending_ws
            if owner_binding_error:
                resp["owner_binding_error"] = owner_binding_error
            self._send_json(resp)
            return

        if clean_path in ("/api/v1/node/sync_key", "/api/node/sync_key"):
            node_id = str(body.get("node_id", "")).strip()
            auth_token = str(body.get("auth_token", "")).strip()
            sent_owner_key = str(body.get("owner_key", "")).strip()
            if not node_id:
                self._send_error_response("Valid node_id is required", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if not auth_token:
                self._send_error_response("auth_token is required", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return

            node_data = NODE_TELEMETRY_REGISTRY.get(node_id)
            expected_token = str(node_data.get("auth_token", "")).strip() if node_data else ""
            bound_owner_id = str(node_data.get("owner_id", "")).strip() if node_data else ""
            if node_data and not bound_owner_id:
                bound_owner_id = OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id)
            resolved = FLEET_ACCOUNT_STORE.resolve_latest_owner_key(sent_owner_key) if sent_owner_key else ""
            active_key = resolved or sent_owner_key
            supplied_owner_id = owner_id_for_key(active_key) if active_key else ""
            if not node_data or not expected_token or not hmac.compare_digest(auth_token, expected_token) or not bound_owner_id or supplied_owner_id != bound_owner_id:
                self._send_error_response("Authenticated node and owner binding are required.", "unauthorized", HTTPStatus.UNAUTHORIZED)
                return
            key_rotated = bool(resolved and resolved != sent_owner_key)
            self._send_json({
                "status": "ok",
                "node_id": node_id,
                "owner_key": active_key,
                "key_rotated": key_rotated,
            })
            return

        if clean_path in ("/api/portal/fleet/unbind_node", "/api/v1/mesh/fleet/unbind_node"):
            node_id = str(body.get("node_id", "")).strip()
            if not node_id:
                self._send_error_response("node_id is required", "invalid_request", HTTPStatus.BAD_REQUEST)
                return

            account = session_account_from_headers(self.headers)
            owner_key = str(body.get("owner_key", "")).strip()
            mobile_owner_account = FLEET_ACCOUNT_STORE.active_mobile_device_account(node_id)
            if mobile_owner_account is not None:
                # The telemetry registry is ephemeral; device credentials and
                # ownership are durable. Revoke the device even if the gateway
                # restarted and its in-memory node card disappeared.
                if account is None and owner_key:
                    account = FLEET_ACCOUNT_STORE.get_account_by_owner_key(owner_key)
                if account is None or account.account_id != mobile_owner_account:
                    self._send_error_response("Not authorized for mobile device", "forbidden", HTTPStatus.FORBIDDEN)
                    return
                from services.portal.mobile_device_auth import revoke_mobile_device
                data, status = revoke_mobile_device(
                    FLEET_ACCOUNT_STORE, mobile_owner_account, node_id,
                )
                self._send_json(data, status)
                return

            if account is not None:
                owner_id = owner_id_for_key(account.owner_key)
            elif owner_key:
                owner_id = owner_id_for_key(owner_key)
            else:
                owner_id = owner_id_for_key(owner_key) if owner_key else ""

            stored_owner_id = ""
            node_data = NODE_TELEMETRY_REGISTRY.get(node_id)
            if node_data:
                stored_owner_id = str(node_data.get("owner_id", "")).strip() or OWNER_ACCOUNT_STORE.owner_for_provider_node(node_id)
            if not owner_id or not stored_owner_id or not hmac.compare_digest(owner_id, stored_owner_id):
                self._send_error_response("Owner authorization is required for this node.", "forbidden", HTTPStatus.FORBIDDEN)
                return

            # Removing a mobile node must revoke its durable device secret,
            # not just remove its current registry row (which would re-enrol
            # on the next authenticated heartbeat).
            if node_data and node_data.get("mobile_device"):
                from services.portal.mobile_device_auth import revoke_mobile_device
                if account is None:
                    self._send_error_response("Authenticated fleet account required", "forbidden", HTTPStatus.FORBIDDEN)
                    return
                data, status = revoke_mobile_device(
                    FLEET_ACCOUNT_STORE, account.account_id, node_id,
                )
                self._send_json(data, status)
                return

            unbound = OWNER_ACCOUNT_STORE.unbind_provider_node(owner_id, node_id)
            if unbound and node_id in NODE_TELEMETRY_REGISTRY:
                NODE_TELEMETRY_REGISTRY.pop(node_id, None)
                save_node_telemetry_registry(NODE_TELEMETRY_REGISTRY)

            self._send_json({"status": "ok", "unbound": unbound, "node_id": node_id})
            return

        if clean_path in (
            "/api/portal/fleet/payouts/onboard",
            "/api/portal/fleet/payouts/refresh",
            "/api/portal/fleet/payouts/settle",
        ):
            account = session_account_from_headers(self.headers)
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = str(body.get("owner_key", "")).strip() or self.headers.get("X-Owner-Key", "").strip()
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        candidate = auth_hdr[7:].strip()
                        if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = candidate
            if not owner_key and account is None:
                self._send_json({"error": "not signed in"}, HTTPStatus.UNAUTHORIZED)
                return
            owner_id = owner_id_for_key(owner_key)
            if not owner_id:
                self._send_json({"error": "invalid owner key"}, HTTPStatus.UNAUTHORIZED)
                return

            if clean_path == "/api/portal/fleet/payouts/onboard":
                email = (account.email if account else "") or str(body.get("email", "")).strip()
                country = str(body.get("country", "DE")).strip().upper()
                return_url = str(body.get("return_url", "https://mesh.inetconnector.com/fleet?stripe=return")).strip()
                refresh_url = str(body.get("refresh_url", "https://mesh.inetconnector.com/fleet?stripe=refresh")).strip()
                try:
                    data = self.payouts_handler.start_onboarding(
                        owner_id=owner_id,
                        email=email,
                        country=country,
                        return_url=return_url,
                        refresh_url=refresh_url,
                    )
                    self._send_json(data)
                except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
                    from services.billing.stripe_connect import (
                        is_stripe_connect_platform_activation_error,
                    )
                    status = HTTPStatus.SERVICE_UNAVAILABLE if is_stripe_connect_platform_activation_error(exc) else HTTPStatus.BAD_REQUEST
                    self._send_json({"error": str(exc)}, status)
                return

            if clean_path == "/api/portal/fleet/payouts/refresh":
                data = self.payouts_handler.refresh_status(owner_id)
                self._send_json(data)
                return

            if clean_path == "/api/portal/fleet/payouts/settle":
                amount_micro = body.get("amount_micro_units")
                try:
                    data = self.payouts_handler.execute_settlement(owner_id, amount_micro)
                    if "error" in data:
                        self._send_json(data, HTTPStatus.BAD_REQUEST)
                    else:
                        self._send_json(data)
                except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
                    self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return

        # Master Admin Fleet Ban & Unban Routes
        if clean_path in (
            "/api/admin/fleet/ban",
            "/api/portal/fleet/admin/ban",
            "/api/admin/fleet/unban",
            "/api/portal/fleet/admin/unban",
        ):
            master_key_header = self.headers.get("X-Master-Killswitch-Key", "").strip()
            auth_hdr_raw = self.headers.get("Authorization", "").strip()
            candidate = master_key_header
            if not candidate and auth_hdr_raw.startswith("Bearer "):
                candidate = auth_hdr_raw[7:].strip()
            master_env_key = os.environ.get("COMPUTEMESH_MASTER_ADMIN_KEY", "").strip()
            admin_env_key = os.environ.get("COMPUTEMESH_ADMIN_KEY", "").strip()
            is_master = bool(
                (master_env_key and candidate and hmac.compare_digest(candidate, master_env_key))
                or (admin_env_key and candidate and len(admin_env_key) >= 24 and hmac.compare_digest(candidate, admin_env_key))
            )
            if not is_master:
                self._send_json({
                    "error": "Berechtigungs-Schutz: Nur der Master-Administrator (Plattform-Inhaber) darf Flotten dauerhaft sperren oder entsperren."
                }, HTTPStatus.FORBIDDEN)
                return

            target_owner_id = str(body.get("owner_id", "")).strip()
            if not target_owner_id:
                self._send_json({"error": "owner_id parameter is required"}, HTTPStatus.BAD_REQUEST)
                return

            if "ban" in clean_path and not clean_path.endswith("unban"):
                reason = str(body.get("reason", "Administrative suspension")).strip()
                banned_by = str(body.get("banned_by", "master_admin")).strip()
                ban_result = FLEET_ACCOUNT_STORE.ban_fleet(target_owner_id, reason=reason, banned_by=banned_by)
                OWNER_ACCOUNT_STORE.ban_owner(target_owner_id, reason=reason, banned_by=banned_by)
                self._send_json({
                    "status": "ok",
                    "action": "ban",
                    "owner_id": target_owner_id,
                    "message": f"Flotte '{target_owner_id}' wurde durch den Master-Administrator dauerhaft gesperrt.",
                    "ban": ban_result,
                }, HTTPStatus.OK)
                return

            if "unban" in clean_path:
                reason = str(body.get("reason", "Administrative reactivation")).strip()
                unbanned_by = str(body.get("unbanned_by", "master_admin")).strip()
                unbanned = FLEET_ACCOUNT_STORE.unban_fleet(target_owner_id, reason=reason, unbanned_by=unbanned_by)
                OWNER_ACCOUNT_STORE.unban_owner(target_owner_id, reason=reason, unbanned_by=unbanned_by)
                self._send_json({
                    "status": "ok",
                    "action": "unban",
                    "owner_id": target_owner_id,
                    "unbanned": unbanned,
                    "message": f"Flotte '{target_owner_id}' wurde erfolgreich reaktiviert. Normalbetrieb ist wieder freigegeben.",
                }, HTTPStatus.OK)
                return

        # Kill Switch Multi-Tenant & Master Endpoints
        if clean_path in (
            "/api/portal/fleet/killswitch/trigger",
            "/api/killswitch/trigger",
            "/api/portal/fleet/killswitch/reset",
            "/api/killswitch/reset",
            "/api/portal/fleet/killswitch/renew",
            "/api/killswitch/renew",
        ):
            account = session_account_from_headers(self.headers)
            owner_key = ""
            if account is not None:
                owner_key = account.owner_key
            else:
                owner_key = str(body.get("owner_key", "")).strip() or self.headers.get("X-Owner-Key", "").strip()
                if not owner_key:
                    auth_hdr = self.headers.get("Authorization", "").strip()
                    if auth_hdr.startswith("Bearer "):
                        candidate = auth_hdr[7:].strip()
                        if candidate.startswith(("inet-", "ok_", "owner_", "cm_owner_", "owk_")):
                            owner_key = candidate

            owner_id = owner_id_for_key(owner_key) if owner_key else (account.account_id if account else None)
            from runtime.safety.dead_mans_switch import get_lease_guard
            guard = get_lease_guard()

            master_key_header = self.headers.get("X-Master-Killswitch-Key", "").strip()
            auth_hdr_raw = self.headers.get("Authorization", "").strip()
            master_cand = master_key_header
            if not master_cand and auth_hdr_raw.startswith("Bearer "):
                master_cand = auth_hdr_raw[7:].strip()
            master_env_key = os.environ.get("COMPUTEMESH_MASTER_ADMIN_KEY", "").strip()
            admin_env_key = os.environ.get("COMPUTEMESH_ADMIN_KEY", "").strip()
            is_master = bool(
                (master_env_key and master_cand and hmac.compare_digest(master_cand, master_env_key))
                or (admin_env_key and master_cand and len(admin_env_key) >= 24 and hmac.compare_digest(master_cand, admin_env_key))
            )

            req_scope = str(body.get("scope", "fleet")).lower().strip()
            reason = str(body.get("reason", "Emergency Operator Action"))

            if "trigger" in clean_path:
                if req_scope in ("global", "platform", "cluster"):
                    if not is_master:
                        if owner_id:
                            guard.trip_fleet(owner_id, reason=reason)
                        self._send_json({
                            "status": "forbidden",
                            "scope": "fleet" if owner_id else "unauthorized",
                            "owner_id": owner_id,
                            "error": "Berechtigungs-Schutz: Ein Flottenbetreiber darf niemals das Gesamtsystem zum Einsturz bringen oder stoppen. Der globale Plattform-Not-Aus ist strikt dem Plattform-Inhaber (inetconnector / Stripe Account Owner) vorbehalten.",
                            "message": "Deine eigene Flotte wurde isoliert und gestoppt. Das Restsystem und alle anderen Provider laufen 100% unterbrechungsfrei weiter.",
                            "guard": guard.get_status(owner_id=owner_id),
                        }, HTTPStatus.FORBIDDEN)
                        return

                    guard.trip(reason=reason, is_master=True)
                    self._send_json({
                        "status": "global_tripped",
                        "scope": "global",
                        "message": f"Globaler Plattform-Not-Aus durch Plattform-Inhaber ausgelöst: {reason}",
                        "guard": guard.get_status(),
                    }, HTTPStatus.OK)
                    return

                if not owner_id:
                    self._send_json({"error": "Authentifizierung als Flottenbetreiber erforderlich"}, HTTPStatus.UNAUTHORIZED)
                    return

                trip_res = guard.trip_fleet(owner_id, reason=reason)
                self._send_json({
                    "status": "ok",
                    "scope": "fleet",
                    "owner_id": owner_id,
                    "message": f"Flotten-Not-Aus aktiviert für Flotte '{owner_id}'. Alle Rechenknoten deiner Flotte wurden angehalten.",
                    "fleet_status": trip_res,
                    "guard": guard.get_status(owner_id=owner_id),
                }, HTTPStatus.OK)
                return

            if "reset" in clean_path:
                if req_scope in ("global", "platform", "cluster"):
                    if not is_master:
                        self._send_json({
                            "error": "Berechtigungs-Schutz: Nur der Plattform-Inhaber (inetconnector / Stripe Account Owner) darf den globalen Not-Aus zurücksetzen."
                        }, HTTPStatus.FORBIDDEN)
                        return
                    guard.reset(reason=reason)
                    self._send_json({
                        "status": "ok",
                        "scope": "global",
                        "message": f"Globaler Plattform-Not-Aus zurückgesetzt: {reason}",
                        "guard": guard.get_status(),
                    }, HTTPStatus.OK)
                    return

                if not owner_id:
                    self._send_json({"error": "Authentifizierung als Flottenbetreiber erforderlich"}, HTTPStatus.UNAUTHORIZED)
                    return

                guard.reset_fleet(owner_id, reason=reason)
                self._send_json({
                    "status": "ok",
                    "scope": "fleet",
                    "owner_id": owner_id,
                    "message": f"Flotten-Not-Aus für Flotte '{owner_id}' aufgehoben. Normaler Inferenzbetrieb wieder freigegeben.",
                    "guard": guard.get_status(owner_id=owner_id),
                }, HTTPStatus.OK)
                return

            if "renew" in clean_path:
                if guard.is_tripped:
                    self._send_json({"error": f"Globaler Not-Aus ist aktiv ({guard.trip_reason})"}, HTTPStatus.SERVICE_UNAVAILABLE)
                    return
                if owner_id and guard.is_fleet_tripped(owner_id):
                    self._send_json({"error": f"Flotte '{owner_id}' ist im Not-Aus ({guard.get_fleet_trip_reason(owner_id)})"}, HTTPStatus.SERVICE_UNAVAILABLE)
                    return
                self._send_json({
                    "status": "ok",
                    "message": "Authorization lease active",
                    "guard": guard.get_status(owner_id=owner_id),
                }, HTTPStatus.OK)
                return

        if clean_path in ("/api/v1/billing/quote", "/v1/billing/quote"):
            from services.portal.routes_quotes import PortalQuotesHandler
            quotes_handler = PortalQuotesHandler()
            res, err, status = quotes_handler.handle_quote(body)
            if err:
                self._send_error_response(err, "quote_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in ("/api/v1/register", "/v1/register"):
            from services.portal.routes_registration import PortalRegistrationHandler
            reg_handler = PortalRegistrationHandler()
            res, err, status = reg_handler.handle_register(body)
            if err:
                self._send_error_response(err, "registration_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in ("/api/v1/contact", "/api/contact", "/v1/contact"):
            from services.portal.mail_dispatcher import send_contact_inquiry
            name = str(body.get("name", "")).strip()
            email = str(body.get("email", "")).strip()
            topic = str(body.get("topic", "developer")).strip()
            message = str(body.get("message", "")).strip()

            if not name or len(name) < 2:
                self._send_error_response("Name is required (min 2 characters)", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if not email or "@" not in email or "." not in email:
                self._send_error_response("Valid email address is required", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if not message or len(message) < 3:
                self._send_error_response("Message is required (min 3 characters)", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return

            client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))
            user_agent = self.headers.get("User-Agent", "")

            success = send_contact_inquiry(
                from_name=name,
                from_email=email,
                topic=topic,
                message=message,
                ip_address=client_ip,
                user_agent=user_agent,
            )

            if success:
                self._send_json({"status": "ok", "message": "Inquiry sent successfully"})
            else:
                self._send_error_response(
                    "Failed to send message. Please contact mesh@inetconnector.com directly.",
                    "internal_error",
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                )
            return

        if clean_path in ("/v1/billing/topup", "/api/v1/billing/topup", "/api/billing/topup", "/billing/topup"):
            res, err, status = self.billing_routes.handle_post_topup(self.headers, body)
            if err:
                self._send_error_response(err, "billing_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in ("/v1/billing/checkout", "/api/v1/billing/checkout", "/api/billing/checkout", "/billing/checkout"):
            res, err, status = self.billing_routes.handle_post_checkout(self.headers, body)
            if err:
                self._send_error_response(err, "stripe_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path == "/v1/providers/register":
            res, err, status = self.provider_routes.handle_register(self.headers, body)
            if err:
                self._send_error_response(err, "provider_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in ("/v1/providers/stripe/onboard", "/v1/providers/stripe/onboarding"):
            res, err, status = self.provider_routes.handle_stripe_onboard(self.headers, body)
            if err:
                self._send_error_response(err, "stripe_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path == "/v1/providers/stripe/refresh":
            res, err, status = self.provider_routes.handle_stripe_refresh(self.headers)
            if err:
                self._send_error_response(err, "stripe_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path == "/v1/admin/settlements/provider":
            res, err, status = self.provider_routes.handle_admin_settlement(self.headers, body)
            if err:
                self._send_error_response(err, "settlement_error", status)
            else:
                self._send_json(res or {}, status)
            return

        if clean_path in (
            "/v1/chat/completions",
            "/chat/completions",
            "/completion",
            "/completions",
            "/v1/completions",
            "/webui/chat/completions",
            "/webui/completion",
            "/webui/completions",
            "/webui/v1/chat/completions",
            "/webui/v1/completions",
            "/infill",
            "/webui/infill",
        ):
            self._handle_chat_completions(body)
            return

        if clean_path in ("/tokenize", "/webui/tokenize", "/api/tokenize"):
            content = str(body.get("content", ""))
            tokens = [ord(c) for c in content]
            self._send_json({"tokens": tokens})
            return

        if clean_path in ("/detokenize", "/webui/detokenize", "/api/detokenize"):
            tokens = body.get("tokens", [])
            content = "".join(chr(t) for t in tokens if isinstance(t, int) and 0 <= t < 0x110000)
            self._send_json({"content": content})
            return

        if clean_path in ("/api/chat", "/api/v1/chat"):
            self._handle_ollama_chat(body)
            return

        if clean_path in ("/api/generate", "/api/v1/generate"):
            self._handle_ollama_generate(body)
            return

        if clean_path in ("/api/show", "/api/v1/show"):
            self._handle_ollama_show(body)
            return

        # MCP Ledger Receipt Verification & Sync Ingestion
        if clean_path in ("/v1/mcp/ledger/verify-receipt", "/api/v1/mcp/ledger/verify-receipt"):
            from services.mcp.ledger import MerkleTree, get_compact_ledger
            from services.mcp.ledger.block import ProofOfExecutionReceipt
            receipt_id = str(body.get("receipt_id", "")).strip()
            if not receipt_id:
                self._send_error_response("receipt_id Parameter erforderlich", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            res = get_compact_ledger().get_receipt(receipt_id)
            if not res:
                self._send_json({"verified": False, "receipt_id": receipt_id, "error": "Receipt nicht in Ledger gefunden"}, HTTPStatus.NOT_FOUND)
                return
            is_valid = False
            if res.get("is_confirmed") and res.get("merkle_proof") is not None and res.get("block"):
                r_dict = res["receipt"]
                receipt_obj = ProofOfExecutionReceipt(**r_dict)
                leaf_h = receipt_obj.compute_leaf_hash()
                expected_root = res["block"]["merkle_root"]
                is_valid = MerkleTree.verify_proof(leaf_h, res["merkle_proof"], expected_root)
            self._send_json({
                "verified": is_valid,
                "receipt_id": receipt_id,
                "is_confirmed": res.get("is_confirmed", False),
                "block_index": res.get("receipt", {}).get("block_index"),
                "tool_name": res.get("receipt", {}).get("tool_name"),
                "elapsed_seconds": res.get("receipt", {}).get("elapsed_seconds"),
                "node_id": res.get("receipt", {}).get("node_id"),
                "timestamp": res.get("receipt", {}).get("timestamp"),
            })
            return

        if clean_path in ("/v1/mcp/ledger/blocks/broadcast", "/api/v1/mcp/ledger/blocks/broadcast"):
            from services.mcp.ledger.sync import get_ledger_sync_engine
            sync_engine = get_ledger_sync_engine()
            allowed, auth_peer, auth_err, auth_status = sync_engine.authenticate_broadcast_request(
                method="POST",
                path=clean_path,
                headers=self.headers,
                raw_body=raw_body,
            )
            if not allowed or auth_peer is None:
                self._send_error_response(
                    auth_err or "Peer authentication required for ledger broadcast",
                    "authentication_error",
                    HTTPStatus(auth_status),
                )
                return
            if not isinstance(body, dict):
                self._send_error_response("JSON-Objekt erforderlich", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            b_data = body.get("block")
            r_data = body.get("receipts", [])
            if not isinstance(b_data, dict):
                self._send_error_response("block payload erforderlich", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            signer_peer_id = body.get("signer_peer_id")
            block_signature = body.get("block_signature")
            ok, msg = sync_engine.ingest_remote_block(
                b_data,
                r_data,
                signer_peer_id=signer_peer_id,
                block_signature=block_signature,
                require_signer_id=auth_peer.peer_id,
            )
            if ok:
                status_code = HTTPStatus.OK
            elif "Konflikt" in msg:
                status_code = HTTPStatus.CONFLICT
            else:
                status_code = HTTPStatus.BAD_REQUEST
            self._send_json({"status": "ok" if ok else "error", "message": msg, "block_index": b_data.get("index")}, status_code)
            return

        if clean_path in ("/v1/mcp/ledger/sync-trigger", "/api/v1/mcp/ledger/sync-trigger"):
            if not self._require_mcp_admin():
                return
            if not isinstance(body, dict):
                self._send_error_response("JSON-Objekt erforderlich", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            if body.get("peer_url") is not None or body.get("auth_token") is not None:
                self._send_error_response(
                    "Arbitrary peer_url and auth_token are not permitted; specify a server-configured peer_id",
                    "invalid_request_error",
                    HTTPStatus.BAD_REQUEST,
                )
                return
            peer_id = str(body.get("peer_id", "")).strip()
            if not peer_id:
                self._send_error_response("peer_id Parameter erforderlich", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
            from services.mcp.ledger.sync import get_ledger_sync_engine
            res = get_ledger_sync_engine().sync_from_peer(peer_id=peer_id)
            if res.get("success"):
                self._send_json(res, HTTPStatus.OK)
            else:
                err_text = str(res.get("error", ""))
                if "Keine serverseitig konfigurierten Ledger-Peers" in err_text:
                    err_status = HTTPStatus.SERVICE_UNAVAILABLE
                elif any(
                    marker in err_text
                    for marker in ("Unbekannter Ledger-Peer", "widerrufen", "Sync-Scope", "Sicherheitsrichtlinie", "Allowlist")
                ):
                    err_status = HTTPStatus.FORBIDDEN
                else:
                    err_status = HTTPStatus.BAD_GATEWAY
                self._send_json(res, err_status)
            return

        # MCP Custom Tools Creation, Execution & Deletion
        if clean_path in ("/v1/mcp/custom-tools", "/api/v1/mcp/custom-tools"):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            t_name = str(body.get("name", "")).strip()
            t_desc = str(body.get("description", "")).strip()
            t_params = body.get("parameters", {})
            t_code = str(body.get("python_code", "") or body.get("code", "")).strip()
            t_tags = body.get("tags", ["custom", "dynamic"])
            try:
                store = get_custom_tool_store()
                saved = store.save_tool(name=t_name, description=t_desc, parameters=t_params, code=t_code, tags=t_tags)
                store.load_into_registry(self.inference_engine.tool_registry)
                self._send_json(saved, HTTPStatus.CREATED)
            except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
                self._send_error_response(str(exc), "custom_tool_save_error", HTTPStatus.BAD_REQUEST)
            return

        if clean_path.startswith("/v1/mcp/custom-tools/") and clean_path.endswith("/execute"):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            parts = clean_path.split("/")
            t_name = parts[-2]
            t_inputs = body.get("inputs", {})
            exec_res = get_custom_tool_store().execute_tool(name=t_name, inputs=t_inputs)
            self._send_json(exec_res)
            return

        if clean_path in ("/v1/mcp/custom-tools/delete", "/api/v1/mcp/custom-tools/delete") or (clean_path.startswith("/v1/mcp/custom-tools/") and clean_path.endswith("/delete")):
            from services.mcp.dynamic.custom_tool_store import get_custom_tool_store
            t_name = str(body.get("name", "")).strip()
            if not t_name and clean_path.endswith("/delete"):
                t_name = clean_path.split("/")[-2]
            store = get_custom_tool_store()
            deleted = store.delete_tool(t_name)
            self.inference_engine.tool_registry.unregister_tool(t_name)
            self._send_json({"name": t_name, "deleted": deleted})
            return

        self._send_error_response("Not Found", "invalid_request_error", HTTPStatus.NOT_FOUND)

    def _handle_props(self) -> None:
        models = current_models()
        default_model = models[0].id if models else "qwen2.5:7b"
        props = {
            "default_generation_settings": {
                "n_ctx": 32768,
                "n_predict": -1,
                "model": default_model,
                "params": {
                    "temperature": 0.7,
                    "top_k": 40,
                    "top_p": 0.95,
                    "min_p": 0.05,
                    "n_predict": -1,
                    "n_keep": 0,
                    "stop": ["<|im_end|>", "<|endoftext|>"],
                    "samplers": ["top_k", "top_p", "min_p", "temperature"],
                },
            },
            "total_slots": 1,
            "chat_template": "{% for message in messages %}{{'<|im_start|>' + message['role'] + '\\n' + message['content'] + '<|im_end|>\\n'}}{% endfor %}{% if add_generation_prompt %}{{'<|im_start|>assistant\\n'}}{% endif %}",
            "modalities": model_modality_flags(models[0]) if models else {"vision": False, "audio": False, "video": False},
            "webui_settings": {
                "theme": "Dark",
                "system_message": "Du bist ComputeMesh AI, ein hochperformanter intelligenter Assistent im dezentralen GPU-Netzwerk mit Live-Werkzeugen.",
            },
            "role": "model",
            "build": f"computemesh-gateway-{CONFIG.appliance_version}",
            "commit": "master",
        }
        self._send_json(props)

    def _handle_slots(self) -> None:
        models = current_models()
        default_model = models[0].id if models else "qwen2.5:7b"
        slots = [
            {
                "id": 0,
                "state": 0,
                "model": default_model,
                "n_ctx": 32768,
                "params": {},
            }
        ]
        self._send_json(slots)

    def _handle_node_models(self, node_id: str) -> None:
        node_data = NODE_TELEMETRY_REGISTRY.get(node_id, {})
        runtime = node_data.get("telemetry", {}).get("model_runtime", {})
        active_m = runtime.get("model_id") or runtime.get("active_model")
        n_models = node_data.get("models") or node_data.get("capabilities", {}).get("models") or []
        node_name = str(node_data.get("display_name") or node_data.get("name") or node_id).strip()
        data = []
        seen = set()
        if active_m:
            seen.add(active_m)
            data.append({
                "id": active_m,
                "object": "model",
                "created": int(time.time()),
                "owned_by": f"fleet-peer:{node_id}",
                "node_id": node_id,
                "node_name": node_name,
                "permission": [],
                "root": active_m,
                "parent": None,
                "modalities": ["text"],
                "capabilities": ["text"],
                "availability": "available_warm",
                "available": True,
                "status": "loaded",
                "is_fleet_node_model": True,
            })
        for m in n_models:
            mid = m.get("model_id") if isinstance(m, dict) else (m.get("id") if isinstance(m, dict) else str(m))
            if mid and mid not in seen:
                seen.add(mid)
                is_act = bool(isinstance(m, dict) and m.get("active"))
                data.append({
                    "id": mid,
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": f"fleet-peer:{node_id}",
                    "node_id": node_id,
                    "node_name": node_name,
                    "permission": [],
                    "root": mid,
                    "parent": None,
                    "modalities": ["text"],
                    "capabilities": ["text"],
                    "availability": "available_warm" if is_act else "available_cold",
                    "available": True,
                    "status": "loaded" if is_act else "unloaded",
                    "is_fleet_node_model": True,
                })
        if not data:
            self._handle_models()
            return
        self._send_json({"object": "list", "data": data})

    def _handle_models(self) -> None:
        models = current_models()
        if not models and os.environ.get("COMPUTEMESH_MODEL_REGISTRY_URL", "").strip():
            self._send_error_response("Model registry unavailable", "service_unavailable", HTTPStatus.SERVICE_UNAVAILABLE)
            return
        openai_model_list = self.path.partition("?")[0].rstrip("/") in {"/v1/models", "/api/v1/models"}

        # Priority 1: Models served by verified, online fleet nodes
        fleet_models_data: list[dict[str, Any]] = []
        seen_model_ids: set[str] = set()
        now = datetime.now(UTC)
        online_fleet_nodes_exist = False

        for nid, nd in NODE_TELEMETRY_REGISTRY.items():
            if nd.get("is_peer_relay", False):
                continue
            updated_at_str = str(nd.get("updated_at", "")).strip()
            age_s = float("inf")
            if updated_at_str:
                try:
                    ts = datetime.fromisoformat(updated_at_str)
                    age_s = (now - ts).total_seconds()
                except Exception:
                    pass
            is_node_online = age_s <= 45 and not bool(nd.get("is_quarantined", False))
            if is_node_online:
                online_fleet_nodes_exist = True
                runtime = nd.get("telemetry", {}).get("model_runtime", {})
                active_m = runtime.get("model_id") or runtime.get("active_model")
                node_name = str(nd.get("display_name") or nd.get("name") or nid).strip()
                n_models = nd.get("models") or nd.get("capabilities", {}).get("models") or []
                cand_list: list[tuple[str, bool]] = []
                if active_m:
                    cand_list.append((str(active_m), True))
                for m in n_models:
                    mid = m.get("model_id") if isinstance(m, dict) else (m.get("id") if isinstance(m, dict) else str(m))
                    if mid and str(mid) not in [c[0] for c in cand_list]:
                        cand_list.append((str(mid), bool(isinstance(m, dict) and m.get("active"))))
                for mid, is_act in cand_list:
                    if mid not in seen_model_ids:
                        seen_model_ids.add(mid)
                        fleet_models_data.append({
                            "id": mid,
                            "object": "model",
                            "created": int(time.time()),
                            "owned_by": f"fleet-peer:{nid}",
                            "node_id": nid,
                            "node_name": node_name,
                            "permission": [],
                            "root": mid,
                            "parent": None,
                            "modalities": ["text"],
                            "capabilities": ["text"],
                            "availability": "available_warm" if is_act else "available_cold",
                            "available": bool(is_act or not online_fleet_nodes_exist),
                            "status": "loaded" if is_act else "unloaded",
                            "is_fleet_node_model": True,
                        })

        catalog_models_data = [
            {
                "id": m.id,
                "object": "model",
                "created": getattr(m, "created", 0),
                "owned_by": getattr(m, "owned_by", "computemesh"),
                "permission": [],
                "root": m.id,
                "parent": None,
                "modalities": list(model_modalities(m)) if openai_model_list else model_modality_flags(m),
                "capabilities": list(model_modalities(m)),
                "availability": getattr(m, "availability", "catalogued") if not online_fleet_nodes_exist else "available_cold",
                "available": getattr(m, "available", True) if not online_fleet_nodes_exist else False,
                "status": "unloaded" if online_fleet_nodes_exist else "catalogued",
                "is_fleet_node_model": False,
            }
            for m in models
            if m.id not in seen_model_ids
        ]
        include_unavailable = "include_unavailable=1" in self.path or "all=1" in self.path
        if online_fleet_nodes_exist and not include_unavailable:
            fleet_models_data = [m for m in fleet_models_data if m.get("available") and m.get("status") == "loaded"]
            catalog_models_data = [m for m in catalog_models_data if m.get("available")]
        self._send_json({"object": "list", "data": fleet_models_data + catalog_models_data})

    def _handle_ollama_tags(self) -> None:
        models = [model for model in current_models() if bool(getattr(model, "available", False))]
        if not models and os.environ.get("COMPUTEMESH_MODEL_REGISTRY_URL", "").strip():
            self._send_error_response("Model registry unavailable", "service_unavailable", HTTPStatus.SERVICE_UNAVAILABLE)
            return
        models_data = [
            {
                "name": m.id,
                "model": m.id,
                "modified_at": datetime.now(UTC).isoformat(),
                "size": getattr(m, "artifact_size_bytes", 0),
                "digest": getattr(m, "artifact_digest", ""),
                "details": {
                    "parent_model": "",
                    "format": "computemesh-gateway",
                    "family": "qwen2_vl" if "vl" in m.id else ("llama" if "llama" in m.id else ("qwen2" if "qwen" in m.id else ("llava" if "llava" in m.id else "deepseek"))),
                    "families": ["qwen2_vl", "clip"] if "vl" in m.id else (["llama", "clip"] if "vision" in m.id else (["llava", "clip"] if "llava" in m.id else ["llama" if "llama" in m.id else ("qwen2" if "qwen" in m.id else "deepseek")])),
                    "parameter_size": "",
                    "quantization_level": getattr(m, "quantization", ""),
                    "availability": getattr(m, "availability", "available_warm"),
                },
            }
            for m in models
        ]
        self._send_json({"models": models_data})

    def _handle_ollama_show(self, body: dict[str, Any]) -> None:
        requested = str(body.get("name", "") or body.get("model", "")).strip()
        model_id = resolve_model_id(requested)
        is_vision = "vl" in model_id.lower() or "vision" in model_id.lower() or "llava" in model_id.lower()
        family = "qwen2_vl" if "vl" in model_id.lower() else ("llama" if "llama" in model_id.lower() else ("llava" if "llava" in model_id.lower() else "qwen2"))
        self._send_json({
            "modelfile": f"# ComputeMesh Dynamic Modelfile\nFROM {model_id}\nTEMPLATE \"\"\"{{{{ .Prompt }}}}\"\"\"",
            "parameters": "stop                           \"<|im_end|>\"\ncontext_length                 32768",
            "template": "{{ .Prompt }}",
            "details": {
                "parent_model": "",
                "format": "gguf",
                "family": family,
                "families": [family, "clip"] if is_vision else [family],
                "parameter_size": "",
                "quantization_level": next((getattr(model, "quantization", "") for model in current_models() if model.id == model_id), ""),
            },
            "model_info": {"general.architecture": family},
        })

    def _reject_if_prohibited_ai_practice(self, body: dict[str, Any]) -> bool:
        match = scan_inference_payload_for_prohibited_practices(body)
        if match is None:
            return False
        self._send_error_response(
            f"Request blocked by EU AI Act {match.article} prohibited practice safeguard ({match.title}).",
            match.error_code,
            HTTPStatus.FORBIDDEN,
            {"article": match.article, "category_id": match.category_id},
        )
        return True

    def _send_art50_json(
        self,
        data: dict[str, Any],
        model_id: str,
        status: HTTPStatus = HTTPStatus.OK,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        enriched = attach_art50_envelope(data, model_id)
        body_bytes = json.dumps(enriched, indent=2, ensure_ascii=False).encode("utf-8")
        merged_headers = dict(extra_headers or {})
        merged_headers.update(build_art50_json_headers(model_id, body_bytes))
        self._send_json(enriched, status, merged_headers)

    def _handle_chat_completions(self, body: dict[str, Any]) -> None:
        auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=True)
        if not auth.is_authenticated:
            self._send_error_response(auth.error_message or "Unauthorized", "authentication_error", auth.status_code)
            return
        if self._reject_if_prohibited_ai_practice(body):
            return

        model_req = str(body.get("model", "")).strip()
        try:
            model_id = resolve_model_id(model_req)
        except ValueError as exc:
            details = {}
            if hasattr(exc, "allowed_models"):
                details["allowed_models"] = list(getattr(exc, "allowed_models", []))
                details["recommended_model"] = getattr(exc, "recommended_model", None)
                details["warning"] = "The requested model is not valid for ComputeMesh; choose a listed model to remain in the mesh."
            self._send_error_response(str(exc), "model_not_available", HTTPStatus.BAD_REQUEST, details)
            return
        messages = body.get("messages", [])
        if not messages and "prompt" in body:
            prompt_val = body.get("prompt")
            if isinstance(prompt_val, str) and prompt_val:
                messages = [{"role": "user", "content": prompt_val}]
            elif isinstance(prompt_val, list):
                messages = [{"role": "user", "content": " ".join(str(p) for p in prompt_val)}]
        stream = bool(body.get("stream", False))
        try:
            client_tools = _validate_client_tools(body.get("tools"))
        except ValueError as exc:
            self._send_error_response(str(exc), "invalid_request_error", HTTPStatus.BAD_REQUEST)
            return
        tool_choice = body.get("tool_choice")
        if tool_choice is not None:
            valid_choice = tool_choice in {"auto", "none", "required"} if isinstance(tool_choice, str) else (
                isinstance(tool_choice, dict)
                and tool_choice.get("type") == "function"
                and isinstance(tool_choice.get("function"), dict)
                and str(tool_choice["function"].get("name", ""))
                in {str(tool["function"]["name"]) for tool in (client_tools or [])}
            )
            if not valid_choice:
                self._send_error_response("tool_choice is invalid", "invalid_request_error", HTTPStatus.BAD_REQUEST)
                return
        if "enable_mcp" in body:
            enable_mcp = bool(body.get("enable_mcp"))
        elif client_tools:
            enable_mcp = False
        else:
            enable_mcp = True
        max_tokens_val = body.get("max_tokens") or body.get("max_completion_tokens")
        max_tokens = int(max_tokens_val) if max_tokens_val is not None and str(max_tokens_val).isdigit() else None
        client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))

        is_node_tunnel = getattr(self, "_is_node_tunnel", False)
        is_teaser = auth.is_teaser and not is_node_tunnel
        is_self_compute = auth.is_provider_self_compute or is_node_tunnel

        if auth.is_quota_exceeded and not is_node_tunnel:
            self._send_teaser_quota_response(client_ip)
            return

        if not stream:
            res, err, status = self.inference_engine.execute_chat_completion(
                account_id=auth.account_id or "cust_default",
                model_id=model_id,
                messages=messages,
                is_teaser=is_teaser,
                is_provider_self_compute=is_self_compute,
                is_owner=auth.can_use_owner_tools and not is_teaser,
                client_ip=client_ip,
                max_tokens=max_tokens,
                enable_mcp=enable_mcp,
                client_tools=client_tools,
                tool_choice=tool_choice,
            )
            if err:
                self._send_error_response(err, "inference_error", status)
            else:
                headers = self.teaser_manager.response_headers(client_ip) if is_teaser else None
                self._send_art50_json(res or {}, model_id, HTTPStatus(status), headers)
            return

        # SSE Streaming response
        try:
            stream_gen = self.inference_engine.stream_chat_completions(
                account_id=auth.account_id or "cust_default",
                model_id=model_id,
                messages=messages,
                is_teaser=is_teaser,
                is_provider_self_compute=is_self_compute,
                is_owner=auth.can_use_owner_tools and not is_teaser,
                client_ip=client_ip,
                max_tokens=max_tokens,
                enable_mcp=enable_mcp,
                client_tools=client_tools,
                tool_choice=tool_choice,
            )
            first_chunk = next(stream_gen, None)
        except InsufficientBalanceError as exc:
            self._send_error_response(str(exc), "insufficient_quota", HTTPStatus.PAYMENT_REQUIRED)
            return
        except InferenceBackendError as exc:
            self._send_error_response(sanitize_error_message(exc), "inference_error", HTTPStatus.SERVICE_UNAVAILABLE)
            return
        except (KeyError, TypeError, ValueError, OSError, RuntimeError) as exc:
            self._send_error_response(sanitize_error_message(exc), "internal_error", HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Connection", "close")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        for h_name, h_val in build_art50_stream_headers(model_id).items():
            self.send_header(h_name, h_val)
        self.end_headers()
        if first_chunk:
            self.wfile.write(first_chunk)
            self.wfile.flush()
        for chunk in stream_gen:
            self.wfile.write(chunk)
            self.wfile.flush()
        self.close_connection = True

    def _handle_ollama_chat(self, body: dict[str, Any]) -> None:
        auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=True)
        if not auth.is_authenticated:
            self._send_error_response(auth.error_message or "Unauthorized", "authentication_error", auth.status_code)
            return
        if self._reject_if_prohibited_ai_practice(body):
            return

        model_req = str(body.get("model", "")).strip()
        try:
            model_id = resolve_model_id(model_req)
        except ValueError as exc:
            details = {}
            if hasattr(exc, "allowed_models"):
                details["allowed_models"] = list(getattr(exc, "allowed_models", []))
                details["recommended_model"] = getattr(exc, "recommended_model", None)
                details["warning"] = "The requested model is not valid for ComputeMesh; choose a listed model to remain in the mesh."
            self._send_error_response(str(exc), "model_not_available", HTTPStatus.BAD_REQUEST, details)
            return
        messages = body.get("messages", [])
        stream = bool(body.get("stream", True))
        opt_predict = body.get("options", {}).get("num_predict") if isinstance(body.get("options"), dict) else None
        max_tokens = int(opt_predict) if opt_predict is not None and str(opt_predict).isdigit() else None
        client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))

        if auth.is_quota_exceeded:
            self._send_teaser_quota_response(client_ip)
            return

        if not stream:
            res, err, status = self.inference_engine.execute_ollama_chat(
                account_id=auth.account_id or "cust_default",
                model_id=model_id,
                messages=messages,
                is_teaser=auth.is_teaser,
                is_provider_self_compute=auth.is_provider_self_compute,
                is_owner=auth.can_use_owner_tools and not auth.is_teaser,
                client_ip=client_ip,
                max_tokens=max_tokens,
            )
            if err:
                self._send_error_response(err, "inference_error", status)
            else:
                headers = self.teaser_manager.response_headers(client_ip) if auth.is_teaser else None
                self._send_art50_json(res or {}, model_id, HTTPStatus(status), headers)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Connection", "close")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        for h_name, h_val in build_art50_stream_headers(model_id).items():
            self.send_header(h_name, h_val)
        self.end_headers()
        for chunk in self.inference_engine.stream_ollama_chat(
            account_id=auth.account_id or "cust_default",
            model_id=model_id,
            messages=messages,
            is_teaser=auth.is_teaser,
            is_provider_self_compute=auth.is_provider_self_compute,
            is_owner=auth.can_use_owner_tools and not auth.is_teaser,
            client_ip=client_ip,
            max_tokens=max_tokens,
        ):
            self.wfile.write(chunk)
            self.wfile.flush()
        self.close_connection = True

    def _handle_ollama_generate(self, body: dict[str, Any]) -> None:
        auth = self.auth_manager.authenticate_request(self.headers, getattr(self, "client_address", None), allow_teaser=True)
        if not auth.is_authenticated:
            self._send_error_response(auth.error_message or "Unauthorized", "authentication_error", auth.status_code)
            return
        if self._reject_if_prohibited_ai_practice(body):
            return

        model_req = str(body.get("model", "")).strip()
        try:
            model_id = resolve_model_id(model_req)
        except ValueError as exc:
            details = {}
            if hasattr(exc, "allowed_models"):
                details["allowed_models"] = list(getattr(exc, "allowed_models", []))
                details["recommended_model"] = getattr(exc, "recommended_model", None)
                details["warning"] = "The requested model is not valid for ComputeMesh; choose a listed model to remain in the mesh."
            self._send_error_response(str(exc), "model_not_available", HTTPStatus.BAD_REQUEST, details)
            return
        prompt = body.get("prompt", "")
        images = body.get("images") if isinstance(body.get("images"), list) else None
        stream = bool(body.get("stream", True))
        opt_predict = body.get("options", {}).get("num_predict") if isinstance(body.get("options"), dict) else None
        max_tokens = int(opt_predict) if opt_predict is not None and str(opt_predict).isdigit() else None
        client_ip = resolve_client_ip(self.headers, getattr(self, "client_address", None))

        if auth.is_quota_exceeded:
            self._send_teaser_quota_response(client_ip)
            return

        if not stream:
            res, err, status = self.inference_engine.execute_ollama_generate(
                account_id=auth.account_id or "cust_default",
                model_id=model_id,
                prompt=prompt,
                images=images,
                is_teaser=auth.is_teaser,
                is_provider_self_compute=auth.is_provider_self_compute,
                is_owner=auth.can_use_owner_tools and not auth.is_teaser,
                client_ip=client_ip,
                max_tokens=max_tokens,
            )
            if err:
                self._send_error_response(err, "inference_error", status)
            else:
                headers = self.teaser_manager.response_headers(client_ip) if auth.is_teaser else None
                self._send_art50_json(res or {}, model_id, HTTPStatus(status), headers)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Connection", "close")
        for h_name, h_val in SECURITY_HEADERS.items():
            self.send_header(h_name, h_val)
        for h_name, h_val in build_art50_stream_headers(model_id).items():
            self.send_header(h_name, h_val)
        self.end_headers()
        for chunk in self.inference_engine.stream_ollama_generate(
            account_id=auth.account_id or "cust_default",
            model_id=model_id,
            prompt=prompt,
            images=images,
            is_teaser=auth.is_teaser,
            is_provider_self_compute=auth.is_provider_self_compute,
            is_owner=auth.can_use_owner_tools and not auth.is_teaser,
            client_ip=client_ip,
            max_tokens=max_tokens,
        ):
            self.wfile.write(chunk)
            self.wfile.flush()
        self.close_connection = True


def create_gateway_server(host: str = "127.0.0.1", port: int = 0) -> tuple[ThreadingHTTPServer, int]:
    """Creates a ThreadingHTTPServer instance bound to host and port."""
    server = ThreadingHTTPServer((host, port), GatewayHandler)
    bound_port = server.server_address[1]
    return server, bound_port


def run_gateway_server(host: str = "0.0.0.0", port: int = DEFAULT_PORT) -> None:
    server, bound_port = create_gateway_server(host, port)
    worker_runtime = None
    try:
        if os.environ.get("COMPUTEMESH_AGENTS_WORKER_ENABLED", "").strip().lower() in {"1", "true", "yes", "on"}:
            from services.gateway.agent_worker_runtime import (
                build_gateway_agent_worker_runtime,
            )

            worker_runtime = build_gateway_agent_worker_runtime(
                backend=GatewayHandler.inference_engine.backend,
                session_store=GatewayHandler._get_agent_session_store(),
                repo_root=REPO_ROOT,
                tool_registry=GatewayHandler.inference_engine.tool_registry,
                ledger=GatewayHandler.ledger,
            )
            if worker_runtime is not None:
                worker_runtime.start()
        print(f"ComputeMesh Gateway Server listening on http://{host}:{bound_port}")
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Gateway server...")
    finally:
        if worker_runtime is not None:
            worker_runtime.close()
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ComputeMesh OpenAI/Ollama Compatible Gateway Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host address to bind (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Port to listen on (default: {DEFAULT_PORT})")
    args = parser.parse_args(argv)

    run_gateway_server(host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
