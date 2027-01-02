# SPDX-License-Identifier: Apache-2.0
"""Cryptographic Peer Authentication, Block Provenance & SSRF-Safe Transport for MCP Ledger.

Enforces fail-closed peer federation:
- Trusted peers are loaded exclusively from server-side configuration.
- Remote block ingestion requires a valid Ed25519 provenance signature from a
  trusted, non-revoked peer bound to the cluster audience.
- HTTP block broadcasts require signed Ed25519 request authentication with
  audience, scope, timestamp-skew, and persistent replay-nonce verification.
- Outbound peer HTTP(S) sync/broadcast requests only target allowlisted peer
  origins, validate DNS/IPs (blocking loopback/private/link-local/CGNAT/IPv6
  mapped private addresses unless explicitly permitted for a configured peer),
  pin the resolved IP on the socket (preventing DNS rebinding), forbid all HTTP
  redirects, and cap response byte size and timeouts.
"""

from __future__ import annotations

import base64
import hashlib
import http.client
import ipaddress
import json
import os
import socket
import ssl
import time
import urllib.parse
from collections.abc import Callable
from dataclasses import dataclass, field
from http import HTTPStatus
from pathlib import Path
from typing import Any

from tools.security.ed25519_verify import verify_ed25519_signature

from .block import LedgerBlock

LEDGER_BLOCK_SIGNATURE_DOMAIN = "computemesh.mcp.ledger.block.v1"
LEDGER_HTTP_AUTH_DOMAIN = "computemesh.mcp.ledger.http.v1"
DEFAULT_LEDGER_AUDIENCE = "computemesh-mcp-ledger"
SCOPE_LEDGER_BLOCK_BROADCAST = "ledger:block:broadcast"
SCOPE_LEDGER_SYNC_SERVE = "ledger:sync:serve"

HEADER_PEER_ID = "X-Ledger-Peer-Id"
HEADER_TIMESTAMP = "X-Ledger-Timestamp"
HEADER_NONCE = "X-Ledger-Nonce"
HEADER_AUDIENCE = "X-Ledger-Audience"
HEADER_SCOPE = "X-Ledger-Scope"
HEADER_SIGNATURE = "X-Ledger-Signature"

DEFAULT_MAX_CLOCK_SKEW_SECONDS = 60.0
DEFAULT_NONCE_TTL_SECONDS = 300.0
DEFAULT_MAX_SYNC_RESPONSE_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_PEER_HTTP_TIMEOUT_SECONDS = 15.0
MIN_PEER_HTTP_TIMEOUT_SECONDS = 0.5
_CGNAT_NETWORK = ipaddress.ip_network("100.64.0.0/10")

_BLOCKED_HOST_SUFFIXES = (
    ".localhost",
    ".local",
    ".internal",
    ".lan",
    ".home.arpa",
    ".corp",
    ".cluster.local",
)


class LedgerSecurityError(ValueError):
    """Raised when a ledger peer policy, signature, or transport invariant fails."""


def get_ledger_audience() -> str:
    return os.environ.get("COMPUTEMESH_LEDGER_AUDIENCE", DEFAULT_LEDGER_AUDIENCE).strip() or DEFAULT_LEDGER_AUDIENCE


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _decode_key_bytes(value: str, expected_len: int, label: str) -> bytes:
    cleaned = str(value or "").strip()
    if not cleaned:
        raise LedgerSecurityError(f"{label} darf nicht leer sein.")
    # Support hex encoding if exact hex length matches
    if len(cleaned) == expected_len * 2:
        try:
            raw_hex = bytes.fromhex(cleaned)
            if len(raw_hex) == expected_len:
                return raw_hex
        except ValueError:
            pass
    # Support base64 / base64url (with or without padding)
    padded = cleaned + "=" * ((4 - len(cleaned) % 4) % 4)
    for decoder in (base64.urlsafe_b64decode, base64.b64decode):
        try:
            raw = decoder(padded.encode("ascii"))
            if len(raw) == expected_len:
                return raw
        except (ValueError, UnicodeError):
            continue
    raise LedgerSecurityError(f"{label} hat ungültiges Format (erwartet {expected_len} Bytes).")


def is_ip_non_public(value: str) -> bool:
    """Return True if IP is non-global, loopback, private, link-local, CGNAT, or mapped private IPv6."""
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        return True
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    if isinstance(ip, ipaddress.IPv4Address) and ip in _CGNAT_NETWORK:
        return True
    return (
        not ip.is_global
        or ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def normalize_peer_base_url(url: str) -> tuple[str, str, int, str]:
    """Validate and normalize a peer origin URL.

    Returns ``(scheme, host, port, base_path)``. Rejects non-HTTP(S) schemes,
    embedded credentials, fragments (``#``), query strings (``?``), path
    traversal, and control characters.
    """
    raw = str(url or "").strip()
    if not raw:
        raise LedgerSecurityError("Peer-URL darf nicht leer sein.")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in raw):
        raise LedgerSecurityError("Peer-URL enthält unzulässige Steuerzeichen.")
    if "#" in raw or "?" in raw:
        raise LedgerSecurityError("Peer-URL darf weder Fragment (#) noch Query-Parameter (?) enthalten.")

    try:
        parsed = urllib.parse.urlsplit(raw)
        port = parsed.port
    except ValueError as exc:
        raise LedgerSecurityError(f"Ungültige Peer-URL: {exc}") from exc

    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        raise LedgerSecurityError("Sicherheitsrichtlinie: Nur http:// und https:// sind für Ledger-Peers zulässig.")
    if parsed.username is not None or parsed.password is not None:
        raise LedgerSecurityError("Sicherheitsrichtlinie: Zugangsdaten in Peer-URLs sind unzulässig.")
    if not parsed.hostname:
        raise LedgerSecurityError("Peer-URL enthält keinen Hostnamen.")

    host = parsed.hostname.strip().lower().rstrip(".")
    if not host:
        raise LedgerSecurityError("Peer-URL enthält keinen gültigen Hostnamen.")

    effective_port = port or (443 if scheme == "https" else 80)
    if effective_port < 1 or effective_port > 65535:
        raise LedgerSecurityError("Peer-URL enthält einen ungültigen Port.")

    base_path = (parsed.path or "").rstrip("/")
    if base_path:
        segments = [seg for seg in base_path.split("/") if seg]
        if any(seg in (".", "..") for seg in segments):
            raise LedgerSecurityError("Peer-URL darf keine Pfad-Traversal-Segmente enthalten.")
        base_path = "/" + "/".join(segments)

    return scheme, host, effective_port, base_path


def format_peer_origin(scheme: str, host: str, port: int, base_path: str = "") -> str:
    host_display = f"[{host}]" if ":" in host else host
    default_port = 443 if scheme == "https" else 80
    netloc = host_display if port == default_port else f"{host_display}:{port}"
    return f"{scheme}://{netloc}{base_path}"


def resolve_peer_addresses(
    host: str,
    port: int,
    *,
    allow_private_network: bool = False,
) -> tuple[str, ...]:
    """Resolve peer host to IP addresses and validate every single returned IP."""
    normalized = host.strip().lower().rstrip(".")
    if not normalized:
        raise LedgerSecurityError("Peer-Hostname fehlt.")

    if not allow_private_network:
        if normalized == "localhost":
            raise LedgerSecurityError("Sicherheitsrichtlinie: localhost ist für diesen Peer nicht erlaubt.")
        for suffix in _BLOCKED_HOST_SUFFIXES:
            bare = suffix[1:]
            if normalized == bare or normalized.endswith(suffix):
                raise LedgerSecurityError(
                    f"Sicherheitsrichtlinie: interne Domain-Endung '{suffix}' ist für diesen Peer nicht erlaubt."
                )

    try:
        literal = ipaddress.ip_address(normalized)
    except ValueError:
        literal = None

    if literal is not None:
        if not allow_private_network and is_ip_non_public(str(literal)):
            raise LedgerSecurityError(
                f"Sicherheitsrichtlinie: nicht-öffentliche IP '{literal}' ist für diesen Peer nicht erlaubt."
            )
        return (str(literal),)

    try:
        addrinfo = socket.getaddrinfo(normalized, port, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise LedgerSecurityError(f"DNS-Auflösung für Peer '{normalized}' fehlgeschlagen: {exc}") from exc

    addresses: list[str] = []
    for _family, _socktype, _proto, _canonname, sockaddr in addrinfo:
        if not sockaddr:
            continue
        ip_str = str(sockaddr[0])
        if not allow_private_network and is_ip_non_public(ip_str):
            raise LedgerSecurityError(
                f"Sicherheitsrichtlinie: Peer '{normalized}' löst auf nicht-öffentliche IP '{ip_str}' auf."
            )
        if ip_str not in addresses:
            addresses.append(ip_str)

    if not addresses:
        raise LedgerSecurityError(f"Keine zulässige IP-Adresse für Peer '{normalized}' gefunden.")
    return tuple(addresses)


@dataclass(frozen=True)
class TrustedLedgerPeer:
    peer_id: str
    public_key_bytes: bytes
    url: str | None = None
    allow_private_network: bool = False
    scopes: frozenset[str] = field(
        default_factory=lambda: frozenset({SCOPE_LEDGER_BLOCK_BROADCAST, SCOPE_LEDGER_SYNC_SERVE})
    )
    audience: str = DEFAULT_LEDGER_AUDIENCE
    revoked: bool = False
    auth_token: str | None = None

    def normalized_origin(self) -> tuple[str, str, int, str]:
        if not self.url:
            raise LedgerSecurityError(f"Peer '{self.peer_id}' hat keine konfigurierte Sync-URL.")
        return normalize_peer_base_url(self.url)


class LedgerPeerTrustStore:
    """Server-side allowlist and Ed25519 trust registry for federated MCP ledger peers."""

    def __init__(self, peers: dict[str, TrustedLedgerPeer] | None = None) -> None:
        self._peers: dict[str, TrustedLedgerPeer] = dict(peers or {})

    def has_peers(self) -> bool:
        return bool(self._peers)

    def get_peer(self, peer_id: str) -> TrustedLedgerPeer | None:
        return self._peers.get(str(peer_id or "").strip())

    def find_peer_by_origin(self, url: str) -> TrustedLedgerPeer | None:
        target = normalize_peer_base_url(url)
        for peer in self._peers.values():
            if peer.revoked or not peer.url:
                continue
            try:
                if peer.normalized_origin() == target:
                    return peer
            except LedgerSecurityError:
                continue
        return None

    @classmethod
    def from_raw_config(cls, raw_config: Any, *, default_audience: str | None = None) -> LedgerPeerTrustStore:
        audience_default = default_audience or get_ledger_audience()
        peers: dict[str, TrustedLedgerPeer] = {}
        entries: list[tuple[str, dict[str, Any]]] = []

        if isinstance(raw_config, dict):
            if "peers" in raw_config and isinstance(raw_config["peers"], (list, dict)):
                return cls.from_raw_config(raw_config["peers"], default_audience=audience_default)
            for pid, entry in raw_config.items():
                if isinstance(entry, dict):
                    entries.append((str(pid), entry))
        elif isinstance(raw_config, list):
            for entry in raw_config:
                if isinstance(entry, dict) and entry.get("peer_id"):
                    entries.append((str(entry["peer_id"]), entry))
        else:
            raise LedgerSecurityError("Ungültige COMPUTEMESH_LEDGER_TRUSTED_PEERS Konfiguration.")

        for raw_pid, item in entries:
            peer_id = str(item.get("peer_id") or raw_pid).strip()
            if not peer_id:
                raise LedgerSecurityError("Peer-Eintrag ohne peer_id.")
            pub_raw = item.get("public_key_b64") or item.get("public_key") or item.get("ed25519_public_key")
            pub_bytes = _decode_key_bytes(str(pub_raw or ""), 32, f"public_key für Peer '{peer_id}'")
            url_val = str(item.get("url") or "").strip() or None
            if url_val is not None:
                scheme, host, port, base_path = normalize_peer_base_url(url_val)
                url_val = format_peer_origin(scheme, host, port, base_path)
            raw_scopes = item.get("scopes")
            if raw_scopes is None:
                scopes = frozenset({SCOPE_LEDGER_BLOCK_BROADCAST, SCOPE_LEDGER_SYNC_SERVE})
            elif isinstance(raw_scopes, (list, tuple, set)):
                scopes = frozenset(str(s).strip() for s in raw_scopes if str(s).strip())
            else:
                raise LedgerSecurityError(f"Ungültige scopes für Peer '{peer_id}'.")
            peers[peer_id] = TrustedLedgerPeer(
                peer_id=peer_id,
                public_key_bytes=pub_bytes,
                url=url_val,
                allow_private_network=bool(item.get("allow_private_network", False)),
                scopes=scopes,
                audience=str(item.get("audience") or audience_default).strip() or audience_default,
                revoked=bool(item.get("revoked", False)),
                auth_token=(str(item["auth_token"]).strip() or None) if item.get("auth_token") else None,
            )
        return cls(peers)

    @classmethod
    def from_environment(cls) -> LedgerPeerTrustStore:
        default_audience = get_ledger_audience()
        env_json = os.environ.get("COMPUTEMESH_LEDGER_TRUSTED_PEERS", "").strip()
        env_file = os.environ.get("COMPUTEMESH_LEDGER_TRUSTED_PEERS_FILE", "").strip()
        if not env_json and not env_file:
            return cls({})
        if env_json:
            try:
                parsed = json.loads(env_json)
            except json.JSONDecodeError as exc:
                raise LedgerSecurityError(f"Ungültiges JSON in COMPUTEMESH_LEDGER_TRUSTED_PEERS: {exc}") from exc
            return cls.from_raw_config(parsed, default_audience=default_audience)
        try:
            raw_text = Path(env_file).read_text(encoding="utf-8")
            parsed = json.loads(raw_text)
        except (OSError, json.JSONDecodeError) as exc:
            raise LedgerSecurityError(f"COMPUTEMESH_LEDGER_TRUSTED_PEERS_FILE konnte nicht geladen werden: {exc}") from exc
        return cls.from_raw_config(parsed, default_audience=default_audience)


def canonical_block_signing_bytes(
    block: LedgerBlock,
    *,
    signer_peer_id: str,
    audience: str | None = None,
) -> bytes:
    payload = {
        "domain": LEDGER_BLOCK_SIGNATURE_DOMAIN,
        "audience": audience or get_ledger_audience(),
        "signer_peer_id": str(signer_peer_id),
        "block": {
            "index": int(block.index),
            "timestamp": float(block.timestamp),
            "prev_hash": str(block.prev_hash),
            "merkle_root": str(block.merkle_root),
            "receipt_count": int(block.receipt_count),
            "receipt_leaf_hashes": list(block.receipt_leaf_hashes),
            "node_id": str(block.node_id),
            "block_hash": str(block.block_hash),
        },
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sign_ledger_block(
    block: LedgerBlock,
    *,
    signer_peer_id: str,
    private_key_bytes: bytes,
    audience: str | None = None,
) -> str:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    priv = Ed25519PrivateKey.from_private_bytes(private_key_bytes)
    msg = canonical_block_signing_bytes(block, signer_peer_id=signer_peer_id, audience=audience)
    return _b64u_encode(priv.sign(msg))


def verify_ledger_block_signature(
    block: LedgerBlock,
    *,
    signer_peer_id: str,
    signature_b64: str,
    public_key_bytes: bytes,
    audience: str | None = None,
) -> bool:
    try:
        sig_bytes = _decode_key_bytes(signature_b64, 64, "block_signature")
    except LedgerSecurityError:
        return False
    msg = canonical_block_signing_bytes(block, signer_peer_id=signer_peer_id, audience=audience)
    return verify_ed25519_signature(public_key_bytes, msg, sig_bytes)


def canonical_http_request_signing_bytes(
    *,
    method: str,
    path: str,
    audience: str,
    scope: str,
    peer_id: str,
    timestamp: str,
    nonce: str,
    raw_body: bytes,
) -> bytes:
    body_sha256 = hashlib.sha256(raw_body).hexdigest()
    canonical = (
        f"{LEDGER_HTTP_AUTH_DOMAIN}\n{method.upper()}\n{path}\n{audience}\n"
        f"{scope}\n{peer_id}\n{timestamp}\n{nonce}\n{body_sha256}"
    )
    return canonical.encode("utf-8")


def sign_ledger_http_request(
    *,
    method: str,
    path: str,
    peer_id: str,
    private_key_bytes: bytes,
    raw_body: bytes,
    scope: str = SCOPE_LEDGER_BLOCK_BROADCAST,
    audience: str | None = None,
    timestamp: float | None = None,
    nonce: str | None = None,
) -> dict[str, str]:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    aud = audience or get_ledger_audience()
    ts_str = f"{(time.time() if timestamp is None else float(timestamp)):.6f}"
    req_nonce = nonce or _b64u_encode(os.urandom(18))
    msg = canonical_http_request_signing_bytes(
        method=method,
        path=path,
        audience=aud,
        scope=scope,
        peer_id=peer_id,
        timestamp=ts_str,
        nonce=req_nonce,
        raw_body=raw_body,
    )
    priv = Ed25519PrivateKey.from_private_bytes(private_key_bytes)
    sig_b64 = _b64u_encode(priv.sign(msg))
    return {
        HEADER_PEER_ID: peer_id,
        HEADER_TIMESTAMP: ts_str,
        HEADER_NONCE: req_nonce,
        HEADER_AUDIENCE: aud,
        HEADER_SCOPE: scope,
        HEADER_SIGNATURE: sig_b64,
    }


def authenticate_ledger_http_request(
    *,
    method: str,
    path: str,
    headers: Any,
    raw_body: bytes,
    peer_store: LedgerPeerTrustStore,
    replay_consumer: Callable[[str, str, float, float], bool],
    expected_scope: str = SCOPE_LEDGER_BLOCK_BROADCAST,
    expected_audience: str | None = None,
    max_clock_skew_seconds: float = DEFAULT_MAX_CLOCK_SKEW_SECONDS,
    nonce_ttl_seconds: float = DEFAULT_NONCE_TTL_SECONDS,
    now: float | None = None,
) -> tuple[bool, TrustedLedgerPeer | None, str | None, HTTPStatus]:
    """Verify Ed25519 peer request authentication with scope, audience, skew, and replay checks."""

    def _hdr(name: str) -> str:
        if hasattr(headers, "get"):
            return str(headers.get(name, "") or "").strip()
        return ""

    peer_id = _hdr(HEADER_PEER_ID)
    ts_str = _hdr(HEADER_TIMESTAMP)
    nonce = _hdr(HEADER_NONCE)
    audience = _hdr(HEADER_AUDIENCE)
    scope = _hdr(HEADER_SCOPE)
    sig_b64 = _hdr(HEADER_SIGNATURE)

    if not any((peer_id, ts_str, nonce, audience, scope, sig_b64)):
        return False, None, "Peer authentication headers required for ledger endpoint", HTTPStatus.UNAUTHORIZED

    if not peer_store.has_peers():
        return False, None, "Ledger peer federation is not configured", HTTPStatus.SERVICE_UNAVAILABLE

    if not all((peer_id, ts_str, nonce, audience, scope, sig_b64)):
        return False, None, "Incomplete peer authentication headers", HTTPStatus.UNAUTHORIZED

    if len(nonce) < 16 or len(nonce) > 128 or any(ch.isspace() for ch in nonce):
        return False, None, "Invalid peer authentication nonce", HTTPStatus.UNAUTHORIZED

    aud_expected = expected_audience or get_ledger_audience()
    if audience != aud_expected:
        return False, None, "Peer authentication audience mismatch", HTTPStatus.FORBIDDEN

    if scope != expected_scope:
        return False, None, "Peer authentication scope mismatch", HTTPStatus.FORBIDDEN

    peer = peer_store.get_peer(peer_id)
    if peer is None:
        return False, None, "Unknown ledger peer", HTTPStatus.FORBIDDEN
    if peer.revoked:
        return False, None, "Ledger peer is revoked", HTTPStatus.FORBIDDEN
    if expected_scope not in peer.scopes:
        return False, None, "Ledger peer lacks required scope", HTTPStatus.FORBIDDEN
    if peer.audience != aud_expected:
        return False, None, "Ledger peer audience policy mismatch", HTTPStatus.FORBIDDEN

    try:
        ts_val = float(ts_str)
    except ValueError:
        return False, None, "Invalid peer authentication timestamp", HTTPStatus.UNAUTHORIZED

    current_time = time.time() if now is None else float(now)
    if abs(current_time - ts_val) > max_clock_skew_seconds:
        return False, None, "Expired or future peer authentication timestamp", HTTPStatus.UNAUTHORIZED

    try:
        sig_bytes = _decode_key_bytes(sig_b64, 64, "X-Ledger-Signature")
    except LedgerSecurityError:
        return False, None, "Invalid peer signature encoding", HTTPStatus.UNAUTHORIZED

    msg = canonical_http_request_signing_bytes(
        method=method,
        path=path,
        audience=audience,
        scope=scope,
        peer_id=peer_id,
        timestamp=ts_str,
        nonce=nonce,
        raw_body=raw_body,
    )
    # Cryptographic verification MUST happen before recording replay nonce
    if not verify_ed25519_signature(peer.public_key_bytes, msg, sig_bytes):
        return False, None, "Invalid peer Ed25519 signature", HTTPStatus.UNAUTHORIZED

    expires_at = current_time + max(nonce_ttl_seconds, max_clock_skew_seconds * 2)
    if not replay_consumer(peer_id, nonce, expires_at, current_time):
        return False, None, "Replayed ledger request nonce", HTTPStatus.UNAUTHORIZED

    return True, peer, None, HTTPStatus.OK


class _PinnedHTTPConnection(http.client.HTTPConnection):
    """HTTPConnection pinned to an already-validated IP address to prevent DNS rebinding."""

    def __init__(self, pinned_ip: str, host: str, port: int, timeout: float) -> None:
        super().__init__(host=host, port=port, timeout=timeout)
        self._pinned_ip = pinned_ip

    def connect(self) -> None:
        self.sock = socket.create_connection((self._pinned_ip, self.port), self.timeout, self.source_address)
        if self._tunnel_host:
            self._tunnel()


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPSConnection pinned to an already-validated IP while preserving TLS SNI & cert verification."""

    def __init__(self, pinned_ip: str, host: str, port: int, timeout: float) -> None:
        ctx = ssl.create_default_context()
        super().__init__(host=host, port=port, timeout=timeout, context=ctx)
        self._pinned_ip = pinned_ip

    def connect(self) -> None:
        raw_sock = socket.create_connection((self._pinned_ip, self.port), self.timeout, self.source_address)
        try:
            self.sock = self._context.wrap_socket(raw_sock, server_hostname=self.host)
        except Exception:
            raw_sock.close()
            raise


def perform_pinned_peer_http_request(
    *,
    peer: TrustedLedgerPeer,
    method: str,
    endpoint_path: str,
    query_string: str = "",
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 8.0,
    max_response_bytes: int = DEFAULT_MAX_SYNC_RESPONSE_BYTES,
) -> tuple[int, bytes]:
    """Perform an SSRF-hardened HTTP(S) request strictly against a configured trusted peer.

    - Enforces normalized peer origin (HTTP/HTTPS only, no fragment/userinfo).
    - Resolves DNS and validates every IP against ``peer.allow_private_network``.
    - Connects directly to the validated IP (anti-DNS-rebinding).
    - Rejects all HTTP 3xx redirects (no redirect SSRF, no credential forwarding).
    - Caps response size incrementally to prevent memory exhaustion / OOM DoS.
    """
    if peer.revoked:
        raise LedgerSecurityError(f"Peer '{peer.peer_id}' ist widerrufen.")

    scheme, host, port, base_path = peer.normalized_origin()
    if not endpoint_path.startswith("/"):
        raise LedgerSecurityError("Endpoint-Pfad muss mit '/' beginnen.")
    if "#" in endpoint_path or "?" in endpoint_path or any(ord(c) < 32 for c in endpoint_path):
        raise LedgerSecurityError("Ungültiger Endpoint-Pfad.")

    resolved_ips = resolve_peer_addresses(host, port, allow_private_network=peer.allow_private_network)
    pinned_ip = resolved_ips[0]

    bounded_timeout = min(MAX_PEER_HTTP_TIMEOUT_SECONDS, max(MIN_PEER_HTTP_TIMEOUT_SECONDS, float(timeout)))
    bounded_max_bytes = max(1024, int(max_response_bytes))

    full_path = f"{base_path}{endpoint_path}"
    if query_string:
        full_path = f"{full_path}?{query_string}"

    req_headers: dict[str, str] = {
        "User-Agent": "ComputeMesh-LedgerSync/2.0",
        "Accept": "application/json",
        "Connection": "close",
    }
    if headers:
        req_headers.update(headers)
    if peer.auth_token and "Authorization" not in req_headers:
        req_headers["Authorization"] = f"Bearer {peer.auth_token}"

    conn: http.client.HTTPConnection
    if scheme == "https":
        conn = _PinnedHTTPSConnection(pinned_ip=pinned_ip, host=host, port=port, timeout=bounded_timeout)
    else:
        conn = _PinnedHTTPConnection(pinned_ip=pinned_ip, host=host, port=port, timeout=bounded_timeout)

    try:
        conn.request(method.upper(), full_path, body=body, headers=req_headers)
        resp = conn.getresponse()
        if 300 <= resp.status < 400:
            raise LedgerSecurityError(
                f"Sicherheitsrichtlinie: HTTP-Weiterleitung ({resp.status}) von Peer '{peer.peer_id}' blockiert."
            )

        content_length_hdr = resp.getheader("Content-Length")
        if content_length_hdr is not None:
            try:
                declared_len = int(content_length_hdr.strip())
            except ValueError as exc:
                raise LedgerSecurityError("Peer lieferte ungültigen Content-Length Header.") from exc
            if declared_len < 0 or declared_len > bounded_max_bytes:
                raise LedgerSecurityError(
                    f"Peer-Antwort überschreitet das zulässige Byte-Limit ({bounded_max_bytes} Bytes)."
                )

        chunks: list[bytes] = []
        total_read = 0
        chunk_size = 16384
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            total_read += len(chunk)
            if total_read > bounded_max_bytes:
                raise LedgerSecurityError(
                    f"Peer-Antwort überschreitet das zulässige Byte-Limit ({bounded_max_bytes} Bytes)."
                )
            chunks.append(chunk)
        return resp.status, b"".join(chunks)
    finally:
        conn.close()


def load_local_ledger_signer() -> tuple[str, bytes] | None:
    """Optionally load local node signing identity for outbound ledger broadcasts/sync."""
    key_b64 = os.environ.get("COMPUTEMESH_LEDGER_SIGNING_KEY_B64U", "").strip()
    if not key_b64:
        return None
    node_id = os.environ.get("COMPUTEMESH_LEDGER_NODE_ID", "").strip() or "node_mesh_primary"
    priv_bytes = _decode_key_bytes(key_b64, 32, "COMPUTEMESH_LEDGER_SIGNING_KEY_B64U")
    return node_id, priv_bytes
