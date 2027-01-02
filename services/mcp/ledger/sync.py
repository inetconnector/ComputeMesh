# SPDX-License-Identifier: Apache-2.0
"""
ComputeMesh Multi-Node Ledger Sync & Gossip Engine.
Enables cryptographically authenticated and SSRF-hardened block/PoE receipt replication across trusted cluster nodes.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from .block import LedgerBlock, ProofOfExecutionReceipt
from .compact_chain import CompactLedger, get_compact_ledger
from .merkle_tree import MerkleTree
from .peer_security import (
    DEFAULT_MAX_SYNC_RESPONSE_BYTES,
    SCOPE_LEDGER_BLOCK_BROADCAST,
    SCOPE_LEDGER_SYNC_SERVE,
    LedgerPeerTrustStore,
    LedgerSecurityError,
    TrustedLedgerPeer,
    authenticate_ledger_http_request,
    get_ledger_audience,
    load_local_ledger_signer,
    normalize_peer_base_url,
    perform_pinned_peer_http_request,
    sign_ledger_block,
    sign_ledger_http_request,
    verify_ledger_block_signature,
)

logger = logging.getLogger("ComputeMesh.MCP.LedgerSync")

MAX_RECEIPTS_PER_BLOCK = 10_000
MAX_BLOCKS_PER_SYNC_RESPONSE = 200


class LedgerSyncEngine:
    """Orchestrates authenticated block replication, Ed25519 verification, and SSRF-safe sync across trusted peers."""

    def __init__(
        self,
        ledger: CompactLedger | None = None,
        peer_store: LedgerPeerTrustStore | None = None,
        *,
        max_response_bytes: int = DEFAULT_MAX_SYNC_RESPONSE_BYTES,
        max_receipts_per_block: int = MAX_RECEIPTS_PER_BLOCK,
    ) -> None:
        self._ledger = ledger
        self._injected_peer_store = peer_store
        self.max_response_bytes = int(max_response_bytes)
        self.max_receipts_per_block = int(max_receipts_per_block)

    @property
    def ledger(self) -> CompactLedger:
        if self._ledger is None:
            self._ledger = get_compact_ledger()
        return self._ledger

    @ledger.setter
    def ledger(self, value: CompactLedger | None) -> None:
        self._ledger = value

    def get_peer_store(self) -> LedgerPeerTrustStore:
        if self._injected_peer_store is not None:
            return self._injected_peer_store
        return LedgerPeerTrustStore.from_environment()

    def authenticate_broadcast_request(
        self,
        *,
        method: str,
        path: str,
        headers: Any,
        raw_body: bytes,
    ) -> tuple[bool, TrustedLedgerPeer | None, str | None, int]:
        """Authenticate an incoming HTTP block broadcast with Ed25519 signature + persistent replay protection."""
        try:
            peer_store = self.get_peer_store()
        except LedgerSecurityError as exc:
            return False, None, str(exc), 503

        ok, peer, err, status = authenticate_ledger_http_request(
            method=method,
            path=path,
            headers=headers,
            raw_body=raw_body,
            peer_store=peer_store,
            replay_consumer=lambda p, n, exp, now: self.ledger.consume_replay_nonce(p, n, exp, now),
            expected_scope=SCOPE_LEDGER_BLOCK_BROADCAST,
            expected_audience=get_ledger_audience(),
        )
        return ok, peer, err, int(status)

    def authenticate_sync_request(
        self,
        *,
        method: str,
        path: str,
        headers: Any,
    ) -> tuple[bool, TrustedLedgerPeer | None, str | None, int]:
        """Authenticate an incoming HTTP ledger sync pull with Ed25519 signature + persistent replay protection."""
        try:
            peer_store = self.get_peer_store()
        except LedgerSecurityError as exc:
            return False, None, str(exc), 503

        ok, peer, err, status = authenticate_ledger_http_request(
            method=method,
            path=path,
            headers=headers,
            raw_body=b"",
            peer_store=peer_store,
            replay_consumer=lambda p, n, exp, now: self.ledger.consume_replay_nonce(p, n, exp, now),
            expected_scope=SCOPE_LEDGER_SYNC_SERVE,
            expected_audience=get_ledger_audience(),
        )
        return ok, peer, err, int(status)

    def get_blocks_since(self, since_index: int = -1, limit: int = 50) -> list[dict[str, Any]]:
        """Extracts sequential blocks and their receipts starting immediately after since_index."""
        safe_limit = max(1, min(100, int(limit)))
        local_signer = load_local_ledger_signer()
        audience = get_ledger_audience()

        with self.ledger._db_session() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT block_index, timestamp, prev_hash, merkle_root, receipt_count,
                       receipt_leaf_hashes, node_id, block_hash
                FROM blocks
                WHERE block_index > ?
                ORDER BY block_index ASC
                LIMIT ?
                """,
                (int(since_index), safe_limit),
            )
            rows = cur.fetchall()
            results = []
            for r in rows:
                b_idx = r[0]
                block_obj = LedgerBlock(
                    index=b_idx,
                    timestamp=r[1],
                    prev_hash=r[2],
                    merkle_root=r[3],
                    receipt_count=r[4],
                    receipt_leaf_hashes=json.loads(r[5]),
                    node_id=r[6],
                    block_hash=r[7],
                )

                cur.execute(
                    """
                    SELECT receipt_id, timestamp, tool_name, task_hash, code_ast_hash,
                           inputs_hash, outputs_hash, elapsed_seconds, node_id, status, block_index
                    FROM receipts
                    WHERE block_index = ?
                    ORDER BY timestamp ASC
                    """,
                    (b_idx,),
                )
                r_rows = cur.fetchall()
                receipts = [
                    {
                        "receipt_id": rr[0],
                        "timestamp": rr[1],
                        "tool_name": rr[2],
                        "task_hash": rr[3],
                        "code_ast_hash": rr[4],
                        "inputs_hash": rr[5],
                        "outputs_hash": rr[6],
                        "elapsed_seconds": rr[7],
                        "node_id": rr[8],
                        "status": rr[9],
                        "block_index": rr[10],
                    }
                    for rr in r_rows
                ]

                item: dict[str, Any] = {
                    "block": block_obj.to_dict(),
                    "receipts": receipts,
                }
                if local_signer is not None:
                    signer_id, priv_bytes = local_signer
                    item["signer_peer_id"] = signer_id
                    item["block_signature"] = sign_ledger_block(
                        block_obj,
                        signer_peer_id=signer_id,
                        private_key_bytes=priv_bytes,
                        audience=audience,
                    )
                results.append(item)

            return results

    def ingest_remote_block(
        self,
        block_data: dict[str, Any],
        receipts_data: list[dict[str, Any]],
        *,
        signer_peer_id: str | None = None,
        block_signature: str | None = None,
        require_signer_id: str | None = None,
    ) -> tuple[bool, str]:
        """Validates Ed25519 peer provenance, cryptographic integrity, and atomically writes the block."""
        try:
            if not isinstance(block_data, dict):
                return False, "Ungültiges block-Format (JSON-Objekt erforderlich)."
            if not isinstance(receipts_data, list):
                return False, "Ungültiges receipts-Format (Liste erforderlich)."
            if len(receipts_data) > self.max_receipts_per_block:
                return (
                    False,
                    f"Block überschreitet das maximale Receipt-Limit ({self.max_receipts_per_block}).",
                )

            raw_leaf_hashes = block_data.get("receipt_leaf_hashes")
            if not isinstance(raw_leaf_hashes, list):
                return False, "receipt_leaf_hashes muss eine Liste sein."

            block = LedgerBlock(
                index=int(block_data["index"]),
                timestamp=float(block_data["timestamp"]),
                prev_hash=str(block_data["prev_hash"]),
                merkle_root=str(block_data["merkle_root"]),
                receipt_count=int(block_data["receipt_count"]),
                receipt_leaf_hashes=[str(h) for h in raw_leaf_hashes],
                node_id=str(block_data["node_id"]),
                block_hash=str(block_data["block_hash"]),
            )

            if block.index < 0:
                return False, "Ungültiger Block-Index (< 0)."
            if block.receipt_count != len(receipts_data):
                return (
                    False,
                    f"Receipt-Anzahl Diskrepanz: Header meldet {block.receipt_count}, erhalten {len(receipts_data)}.",
                )
            if len(block.receipt_leaf_hashes) != len(receipts_data):
                return False, "Anzahl der Receipt-Leaf-Hashes stimmt nicht mit Receipts überein."

            # Extract and verify cryptographic Ed25519 peer provenance (fail-closed)
            sig_envelope = block_data.get("signature") if isinstance(block_data.get("signature"), dict) else {}
            eff_signer_id = str(
                signer_peer_id
                or sig_envelope.get("signer_peer_id")
                or block_data.get("signer_peer_id")
                or ""
            ).strip()
            eff_signature = str(
                block_signature
                or sig_envelope.get("signature")
                or block_data.get("block_signature")
                or ""
            ).strip()

            peer_store = self.get_peer_store()
            if not peer_store.has_peers():
                return False, "Keine vertrauenswürdigen Ledger-Peers konfiguriert (fail-closed)."
            if not eff_signer_id or not eff_signature:
                return False, "Fehlende kryptografische Peer-Signatur für Remote-Block."
            if require_signer_id is not None and eff_signer_id != require_signer_id:
                return (
                    False,
                    f"Block-Signierer '{eff_signer_id}' stimmt nicht mit authentifiziertem Peer '{require_signer_id}' überein.",
                )

            signer = peer_store.get_peer(eff_signer_id)
            if signer is None or signer.revoked:
                return False, f"Block-Signierer '{eff_signer_id}' ist unbekannt oder widerrufen."
            if not (
                SCOPE_LEDGER_BLOCK_BROADCAST in signer.scopes
                or SCOPE_LEDGER_SYNC_SERVE in signer.scopes
            ):
                return False, f"Peer '{eff_signer_id}' besitzt keine Berechtigung zur Block-Signatur."

            expected_audience = get_ledger_audience()
            if signer.audience != expected_audience:
                return False, f"Audience-Konflikt für Peer '{eff_signer_id}'."

            if not verify_ledger_block_signature(
                block,
                signer_peer_id=signer.peer_id,
                signature_b64=eff_signature,
                public_key_bytes=signer.public_key_bytes,
                audience=expected_audience,
            ):
                return False, "Ungültige Ed25519-Herkunftssignatur für Remote-Block."

            # Reconstruct receipts, validate unique IDs, block_index binding, leaf hashes & Merkle root
            reconstructed_receipts: list[ProofOfExecutionReceipt] = []
            leaf_hashes: list[str] = []
            seen_receipt_ids: set[str] = set()
            for rd in receipts_data:
                if not isinstance(rd, dict):
                    return False, "Ungültiges Receipt-Objekt in Block-Payload."
                rid = str(rd["receipt_id"]).strip()
                if not rid:
                    return False, "Receipt ohne gültige receipt_id abgelehnt."
                if rid in seen_receipt_ids:
                    return False, f"Konflikt: Doppelte receipt_id '{rid}' innerhalb von Block #{block.index}."
                seen_receipt_ids.add(rid)

                raw_r_idx = rd.get("block_index")
                if raw_r_idx is not None and int(raw_r_idx) != block.index:
                    return (
                        False,
                        f"Receipt '{rid}' verweist auf abweichenden Block #{raw_r_idx} (erwartet #{block.index}).",
                    )

                r_obj = ProofOfExecutionReceipt(
                    receipt_id=rid,
                    timestamp=float(rd["timestamp"]),
                    tool_name=str(rd["tool_name"]),
                    task_hash=str(rd["task_hash"]),
                    code_ast_hash=str(rd["code_ast_hash"]),
                    inputs_hash=str(rd["inputs_hash"]),
                    outputs_hash=str(rd["outputs_hash"]),
                    elapsed_seconds=float(rd["elapsed_seconds"]),
                    node_id=str(rd["node_id"]),
                    status=str(rd.get("status", "verified_success")),
                    block_index=block.index,
                )
                reconstructed_receipts.append(r_obj)
                leaf_hashes.append(r_obj.compute_leaf_hash())

            if leaf_hashes != block.receipt_leaf_hashes:
                return False, "Berechnete Receipt-Leaf-Hashes stimmen nicht mit Block-Header überein."

            tree = MerkleTree(leaf_hashes)
            if tree.root != block.merkle_root:
                return False, f"Merkle-Root Diskrepanz: Erwartet {block.merkle_root}, berechnet {tree.root}."

            if not block.verify_integrity(block.prev_hash):
                return False, "Block-Hash Integritätsprüfung fehlgeschlagen (Header manipuliert)."

            # Atomically check predecessor, block/receipt conflicts, and commit inside lock + BEGIN IMMEDIATE
            ok, msg = self.ledger.ingest_remote_block_atomic(block, reconstructed_receipts)
            if ok:
                logger.info(
                    "Erfolgreich Remote-Block #%s (%s) von Peer '%s' synchronisiert.",
                    block.index,
                    block.block_hash[:16],
                    signer.peer_id,
                )
            return ok, msg

        except (
            LedgerSecurityError,
            ImportError,
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            IndexError,
            RuntimeError,
        ) as exc:
            logger.exception("Fehler bei Ingestion von Remote-Block")
            return False, f"Ausnahmefehler bei Block-Ingestion: {exc}"

    def _resolve_allowlisted_peer(
        self,
        *,
        peer_id: str | None = None,
        peer_url: str | None = None,
    ) -> TrustedLedgerPeer:
        peer_store = self.get_peer_store()
        if not peer_store.has_peers():
            raise LedgerSecurityError("Keine serverseitig konfigurierten Ledger-Peers vorhanden (fail-closed).")

        clean_pid = str(peer_id or "").strip()
        clean_url = str(peer_url or "").strip()
        if clean_pid:
            peer = peer_store.get_peer(clean_pid)
            if peer is None:
                raise LedgerSecurityError(f"Unbekannter Ledger-Peer '{clean_pid}'.")
            if peer.revoked:
                raise LedgerSecurityError(f"Ledger-Peer '{clean_pid}' ist widerrufen.")
            if clean_url and normalize_peer_base_url(clean_url) != peer.normalized_origin():
                raise LedgerSecurityError(
                    f"Angegebene URL stimmt nicht mit konfiguriertem Peer '{clean_pid}' überein."
                )
            return peer

        if clean_url:
            normalize_peer_base_url(clean_url)
            matched = peer_store.find_peer_by_origin(clean_url)
            if matched is None:
                raise LedgerSecurityError("Peer-URL ist nicht in der serverseitigen Allowlist konfiguriert.")
            return matched

        raise LedgerSecurityError("peer_id erforderlich.")

    def sync_from_peer(
        self,
        peer_url: str | None = None,
        auth_token: str | None = None,
        timeout: float = 8.0,
        *,
        peer_id: str | None = None,
        max_response_bytes: int | None = None,
    ) -> dict[str, Any]:
        """Fetches and cryptographically verifies missing blocks strictly from a server-configured allowlisted peer."""
        if auth_token is not None and str(auth_token).strip():
            return {
                "success": False,
                "error": "Caller-supplied auth_token ist unzulässig; Peer-Zugangsdaten müssen serverseitig konfiguriert sein.",
                "peer_id": peer_id,
            }

        try:
            peer = self._resolve_allowlisted_peer(peer_id=peer_id, peer_url=peer_url)
            if SCOPE_LEDGER_SYNC_SERVE not in peer.scopes:
                return {
                    "success": False,
                    "error": f"Peer '{peer.peer_id}' hat keinen Sync-Scope.",
                    "peer_id": peer.peer_id,
                }
        except LedgerSecurityError as exc:
            return {"success": False, "error": str(exc), "peer_id": peer_id}

        stats = self.ledger.get_stats()
        current_height = int(stats.get("block_height", 0))
        req_headers: dict[str, str] = {}
        local_signer = load_local_ledger_signer()
        if local_signer is not None:
            signer_id, priv_bytes = local_signer
            req_headers.update(
                sign_ledger_http_request(
                    method="GET",
                    path="/v1/mcp/ledger/sync",
                    peer_id=signer_id,
                    private_key_bytes=priv_bytes,
                    raw_body=b"",
                    scope=SCOPE_LEDGER_SYNC_SERVE,
                    audience=get_ledger_audience(),
                )
            )

        try:
            status_code, body_bytes = perform_pinned_peer_http_request(
                peer=peer,
                method="GET",
                endpoint_path="/v1/mcp/ledger/sync",
                query_string=f"since={current_height}",
                headers=req_headers or None,
                timeout=timeout,
                max_response_bytes=max_response_bytes or self.max_response_bytes,
            )
            if status_code != 200:
                return {
                    "success": False,
                    "error": f"Peer antwortete mit HTTP {status_code}",
                    "peer_id": peer.peer_id,
                }
            data = json.loads(body_bytes.decode("utf-8"))
            if not isinstance(data, dict):
                return {
                    "success": False,
                    "error": "Ungültiges JSON-Objekt vom Sync-Peer.",
                    "peer_id": peer.peer_id,
                }

            blocks_to_sync = data.get("blocks", [])
            if not isinstance(blocks_to_sync, list):
                return {
                    "success": False,
                    "error": "Ungültiges blocks-Feld in Peer-Antwort.",
                    "peer_id": peer.peer_id,
                }
            if len(blocks_to_sync) > MAX_BLOCKS_PER_SYNC_RESPONSE:
                return {
                    "success": False,
                    "error": f"Peer lieferte zu viele Blöcke ({len(blocks_to_sync)} > {MAX_BLOCKS_PER_SYNC_RESPONSE}).",
                    "peer_id": peer.peer_id,
                }

            synced_count = 0
            for item in blocks_to_sync:
                if not isinstance(item, dict):
                    return {
                        "success": False,
                        "error": "Ungültiger Block-Eintrag in Peer-Antwort.",
                        "synced_count": synced_count,
                        "peer_id": peer.peer_id,
                    }
                b_dict = item.get("block")
                r_list = item.get("receipts", [])
                if not b_dict:
                    continue
                ok, msg = self.ingest_remote_block(
                    b_dict,
                    r_list,
                    signer_peer_id=item.get("signer_peer_id"),
                    block_signature=item.get("block_signature"),
                )
                if not ok:
                    return {
                        "success": False,
                        "error": f"Abbruch bei Block #{b_dict.get('index') if isinstance(b_dict, dict) else '?'}: {msg}",
                        "synced_count": synced_count,
                        "peer_id": peer.peer_id,
                    }
                synced_count += 1

            new_stats = self.ledger.get_stats()
            return {
                "success": True,
                "synced_count": synced_count,
                "previous_height": current_height,
                "new_height": new_stats.get("block_height", current_height),
                "peer_id": peer.peer_id,
            }

        except LedgerSecurityError as exc:
            return {"success": False, "error": str(exc), "peer_id": peer.peer_id}
        except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
            return {"success": False, "error": f"Synchronisationsfehler: {exc}", "peer_id": peer.peer_id}

    def broadcast_block(
        self,
        block: LedgerBlock,
        receipts: list[ProofOfExecutionReceipt],
        peer_ids: list[str] | None = None,
        timeout: float = 3.0,
        *,
        peer_urls: list[str] | None = None,
    ) -> dict[str, Any]:
        """Broadcasts a signed block to allowlisted peer cluster nodes using pinned SSRF-safe HTTP(S)."""
        local_signer = load_local_ledger_signer()
        if local_signer is None:
            return {
                "broadcast_count": 0,
                "results": {},
                "error": "COMPUTEMESH_LEDGER_SIGNING_KEY_B64U ist nicht konfiguriert.",
            }
        signer_id, priv_bytes = local_signer
        audience = get_ledger_audience()
        block_sig = sign_ledger_block(
            block,
            signer_peer_id=signer_id,
            private_key_bytes=priv_bytes,
            audience=audience,
        )

        payload_bytes = json.dumps(
            {
                "block": block.to_dict(),
                "receipts": [r.to_dict() for r in receipts],
                "signer_peer_id": signer_id,
                "block_signature": block_sig,
            },
            ensure_ascii=False,
        ).encode("utf-8")

        targets: list[tuple[str, str | None, str | None]] = []
        for pid in peer_ids or []:
            targets.append((pid, pid, None))
        for url in peer_urls or []:
            targets.append((url, None, url))

        results: dict[str, Any] = {}
        for label, pid, purl in targets:
            try:
                peer = self._resolve_allowlisted_peer(peer_id=pid, peer_url=purl)
                auth_headers = sign_ledger_http_request(
                    method="POST",
                    path="/v1/mcp/ledger/blocks/broadcast",
                    peer_id=signer_id,
                    private_key_bytes=priv_bytes,
                    raw_body=payload_bytes,
                    scope=SCOPE_LEDGER_BLOCK_BROADCAST,
                    audience=audience,
                )
                auth_headers["Content-Type"] = "application/json; charset=utf-8"
                status_code, _ = perform_pinned_peer_http_request(
                    peer=peer,
                    method="POST",
                    endpoint_path="/v1/mcp/ledger/blocks/broadcast",
                    body=payload_bytes,
                    headers=auth_headers,
                    timeout=timeout,
                    max_response_bytes=65536,
                )
                results[label] = {"status": status_code, "ok": status_code == 200}
            except (LedgerSecurityError, OSError, ValueError, RuntimeError) as exc:
                results[label] = {"status": 0, "ok": False, "error": str(exc)}

        return {"broadcast_count": len(targets), "results": results}


_global_sync_engine: LedgerSyncEngine | None = None


def get_ledger_sync_engine() -> LedgerSyncEngine:
    """Returns singleton instance of the Ledger Sync Engine."""
    global _global_sync_engine
    if _global_sync_engine is None:
        _global_sync_engine = LedgerSyncEngine()
    return _global_sync_engine
