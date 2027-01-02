# SPDX-License-Identifier: Apache-2.0
"""P0 Security Regression Tests for Gateway MCP Ledger (H1, H2) and Content-Length Hardening.

Covers real local HTTP servers, raw TCP sockets, Ed25519 peer cryptography,
concurrent ingestion races, redirect/byte-cap SSRF defenses, and isolated
SQLite CompactLedger databases without stubs or mocks.
"""

from __future__ import annotations

import base64
import json
import os
import socket
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)
from services.gateway.server import GatewayHandler
from services.mcp.ledger import compact_chain, sync
from services.mcp.ledger.block import LedgerBlock, ProofOfExecutionReceipt
from services.mcp.ledger.merkle_tree import MerkleTree, sha256_hash
from services.mcp.ledger.peer_security import (
    HEADER_PEER_ID,
    SCOPE_LEDGER_BLOCK_BROADCAST,
    SCOPE_LEDGER_SYNC_SERVE,
    LedgerPeerTrustStore,
    LedgerSecurityError,
    TrustedLedgerPeer,
    is_ip_non_public,
    resolve_peer_addresses,
    sign_ledger_block,
    sign_ledger_http_request,
)


def _generate_ed25519_keypair() -> tuple[bytes, bytes, str]:
    priv = Ed25519PrivateKey.generate()
    priv_bytes = priv.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption())
    pub_bytes = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    pub_b64u = base64.urlsafe_b64encode(pub_bytes).rstrip(b"=").decode("ascii")
    return priv_bytes, pub_bytes, pub_b64u


def _make_block_and_receipts(
    *,
    index: int,
    prev_hash: str,
    receipt_ids: list[str],
    tool_name: str = "verified_tool",
    node_id: str = "peer_alpha",
    timestamp: float = 1700000001.0,
) -> tuple[LedgerBlock, list[ProofOfExecutionReceipt]]:
    receipts: list[ProofOfExecutionReceipt] = []
    leaf_hashes: list[str] = []
    for idx, rid in enumerate(receipt_ids):
        r = ProofOfExecutionReceipt(
            receipt_id=rid,
            timestamp=timestamp + idx * 0.001,
            tool_name=tool_name,
            task_hash=sha256_hash(f"task:{rid}:{idx}"),
            code_ast_hash=sha256_hash(f"ast:{rid}:{idx}"),
            inputs_hash=sha256_hash(f"in:{rid}:{idx}"),
            outputs_hash=sha256_hash(f"out:{rid}:{idx}"),
            elapsed_seconds=0.01,
            node_id=node_id,
            status="verified_success",
            block_index=index,
        )
        receipts.append(r)
        leaf_hashes.append(r.compute_leaf_hash())

    root = MerkleTree(leaf_hashes).root
    block = LedgerBlock(
        index=index,
        timestamp=timestamp,
        prev_hash=prev_hash,
        merkle_root=root,
        receipt_count=len(receipts),
        receipt_leaf_hashes=leaf_hashes,
        node_id=node_id,
        block_hash=LedgerBlock.compute_block_hash(index, timestamp, prev_hash, root, len(receipts), node_id),
    )
    return block, receipts


class TestGatewayLedgerP0Security(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.work_dir = Path(self.temp_dir.name)
        self._orig_env = dict(os.environ)
        self._orig_global_ledger = compact_chain._global_ledger
        self._orig_global_sync = sync._global_sync_engine

        for key in (
            "COMPUTEMESH_ADMIN_KEY",
            "COMPUTEMESH_MASTER_ADMIN_KEY",
            "COMPUTEMESH_LEDGER_TRUSTED_PEERS",
            "COMPUTEMESH_LEDGER_TRUSTED_PEERS_FILE",
            "COMPUTEMESH_LEDGER_AUDIENCE",
            "COMPUTEMESH_LEDGER_SIGNING_KEY_B64U",
            "COMPUTEMESH_LEDGER_NODE_ID",
            "COMPUTEMESH_GATEWAY_READ_TIMEOUT_SECONDS",
        ):
            os.environ.pop(key, None)

        self.db_path = str(self.work_dir / "ledger.db")
        self.ledger = compact_chain.CompactLedger(self.db_path)
        compact_chain._global_ledger = self.ledger
        self.sync_engine = sync.LedgerSyncEngine(self.ledger)
        sync._global_sync_engine = self.sync_engine

        self.gateway = ThreadingHTTPServer(("127.0.0.1", 0), GatewayHandler)
        self.gateway_port = self.gateway.server_address[1]
        self._gw_thread = threading.Thread(target=self.gateway.serve_forever, daemon=True)
        self._gw_thread.start()

    def tearDown(self) -> None:
        self.gateway.shutdown()
        self.gateway.server_close()
        compact_chain._global_ledger = self._orig_global_ledger
        sync._global_sync_engine = self._orig_global_sync
        os.environ.clear()
        os.environ.update(self._orig_env)
        self.temp_dir.cleanup()

    def _http_post_raw(
        self,
        path: str,
        raw_body: bytes,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        req_headers = {"Content-Type": "application/json"}
        if headers:
            req_headers.update(headers)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.gateway_port}{path}",
            data=raw_body,
            headers=req_headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            body_bytes = err.read()
            try:
                body_obj = json.loads(body_bytes.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                body_obj = {"raw": body_bytes.decode("utf-8", errors="replace")}
            return err.code, body_obj

    def _http_post(
        self,
        path: str,
        payload: dict[str, Any],
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        return self._http_post_raw(path, json.dumps(payload).encode("utf-8"), headers=headers)

    # ------------------------------------------------------------------
    # H1: Ledger Block Broadcast Auth, Ed25519 Provenance & Atomicity
    # ------------------------------------------------------------------

    def test_h1_unauthenticated_broadcast_and_genesis_overwrite_rejected(self) -> None:
        genesis = self.ledger.get_block_by_index(0, include_receipts=False)
        assert genesis is not None
        block, receipts = _make_block_and_receipts(
            index=1,
            prev_hash=genesis["block_hash"],
            receipt_ids=["poe_genesis_anchor_00000000"],
            tool_name="forged_tool",
        )
        payload = {"block": block.to_dict(), "receipts": [r.to_dict() for r in receipts]}

        for path in ("/v1/mcp/ledger/blocks/broadcast", "/api/v1/mcp/ledger/blocks/broadcast"):
            status, _ = self._http_post(path, payload)
            self.assertEqual(status, 401, f"{path} must fail-closed with 401 without peer auth")

        # Even if arbitrary headers are sent when no peers are configured -> 503 fail-closed
        status_unconf, _ = self._http_post(
            "/v1/mcp/ledger/blocks/broadcast",
            payload,
            headers={HEADER_PEER_ID: "peer_fake", "Authorization": "Bearer fake_token"},
        )
        self.assertEqual(status_unconf, 503)

        genesis_after = self.ledger.get_receipt("poe_genesis_anchor_00000000")
        assert genesis_after is not None
        self.assertEqual(genesis_after["receipt"]["tool_name"], "genesis_init")
        self.assertEqual(genesis_after["receipt"]["block_index"], 0)
        self.assertIsNone(self.ledger.get_block_by_index(1, include_receipts=False))

    def test_h1_peer_auth_signature_scope_audience_revocation_and_persistent_replay(self) -> None:
        priv_ok, _, pub_ok_b64 = _generate_ed25519_keypair()
        priv_revoked, _, pub_revoked_b64 = _generate_ed25519_keypair()
        priv_rogue, _, _ = _generate_ed25519_keypair()

        os.environ["COMPUTEMESH_LEDGER_TRUSTED_PEERS"] = json.dumps(
            {
                "peer_alpha": {
                    "public_key_b64": pub_ok_b64,
                    "scopes": [SCOPE_LEDGER_BLOCK_BROADCAST, SCOPE_LEDGER_SYNC_SERVE],
                    "revoked": False,
                },
                "peer_revoked": {
                    "public_key_b64": pub_revoked_b64,
                    "scopes": [SCOPE_LEDGER_BLOCK_BROADCAST],
                    "revoked": True,
                },
            }
        )

        genesis = self.ledger.get_block_by_index(0, include_receipts=False)
        assert genesis is not None
        block, receipts = _make_block_and_receipts(
            index=1,
            prev_hash=genesis["block_hash"],
            receipt_ids=["poe_valid_block1_0001"],
            node_id="peer_alpha",
        )
        block_sig = sign_ledger_block(block, signer_peer_id="peer_alpha", private_key_bytes=priv_ok)
        valid_payload = {
            "block": block.to_dict(),
            "receipts": [r.to_dict() for r in receipts],
            "signer_peer_id": "peer_alpha",
            "block_signature": block_sig,
        }
        raw_valid = json.dumps(valid_payload).encode("utf-8")
        path = "/v1/mcp/ledger/blocks/broadcast"

        # 1. Forged request signature (rogue key claiming peer_alpha) -> 401
        bad_sig_headers = sign_ledger_http_request(
            method="POST", path=path, peer_id="peer_alpha", private_key_bytes=priv_rogue, raw_body=raw_valid
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=bad_sig_headers)
        self.assertEqual(st, 401)

        # 2. Unknown peer -> 403
        unk_headers = sign_ledger_http_request(
            method="POST", path=path, peer_id="peer_unknown", private_key_bytes=priv_rogue, raw_body=raw_valid
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=unk_headers)
        self.assertEqual(st, 403)

        # 3. Revoked peer -> 403
        rev_headers = sign_ledger_http_request(
            method="POST", path=path, peer_id="peer_revoked", private_key_bytes=priv_revoked, raw_body=raw_valid
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=rev_headers)
        self.assertEqual(st, 403)

        # 4. Wrong audience -> 403
        aud_headers = sign_ledger_http_request(
            method="POST",
            path=path,
            peer_id="peer_alpha",
            private_key_bytes=priv_ok,
            raw_body=raw_valid,
            audience="wrong-cluster",
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=aud_headers)
        self.assertEqual(st, 403)

        # 5. Wrong scope -> 403
        scope_headers = sign_ledger_http_request(
            method="POST",
            path=path,
            peer_id="peer_alpha",
            private_key_bytes=priv_ok,
            raw_body=raw_valid,
            scope="ledger:read:only",
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=scope_headers)
        self.assertEqual(st, 403)

        # 6. Expired timestamp -> 401
        exp_headers = sign_ledger_http_request(
            method="POST",
            path=path,
            peer_id="peer_alpha",
            private_key_bytes=priv_ok,
            raw_body=raw_valid,
            timestamp=time.time() - 3600,
        )
        st, _ = self._http_post_raw(path, raw_valid, headers=exp_headers)
        self.assertEqual(st, 401)

        # 7. Valid request auth but missing block_signature -> 400
        unsigned_raw = json.dumps({"block": block.to_dict(), "receipts": [r.to_dict() for r in receipts]}).encode("utf-8")
        unsigned_headers = sign_ledger_http_request(
            method="POST", path=path, peer_id="peer_alpha", private_key_bytes=priv_ok, raw_body=unsigned_raw
        )
        st, _ = self._http_post_raw(path, unsigned_raw, headers=unsigned_headers)
        self.assertEqual(st, 400)

        # 8. Valid authorized request + valid Ed25519 block signature -> 200 OK
        good_headers = sign_ledger_http_request(
            method="POST", path=path, peer_id="peer_alpha", private_key_bytes=priv_ok, raw_body=raw_valid
        )
        st, res = self._http_post_raw(path, raw_valid, headers=good_headers)
        self.assertEqual(st, 200, f"Authorized signed broadcast failed: {res}")
        self.assertEqual(res.get("status"), "ok")
        self.assertIsNotNone(self.ledger.get_block_by_index(1, include_receipts=False))
        self.assertEqual(self.ledger.verify_chain_integrity(), (True, None))

        # 9. Exact replay of the same signed HTTP request (reused nonce) -> 401
        st_replay, res_replay = self._http_post_raw(path, raw_valid, headers=good_headers)
        self.assertEqual(st_replay, 401, f"Replayed request must fail with 401, got {res_replay}")

        # 10. Replay remains blocked after engine/ledger restart on same SQLite DB
        restarted_ledger = compact_chain.CompactLedger(self.db_path)
        restarted_engine = sync.LedgerSyncEngine(restarted_ledger)
        compact_chain._global_ledger = restarted_ledger
        sync._global_sync_engine = restarted_engine
        st_after_restart, _ = self._http_post_raw(path, raw_valid, headers=good_headers)
        self.assertEqual(st_after_restart, 401)

    def test_h1_authorized_peer_cannot_overwrite_existing_or_duplicate_receipts(self) -> None:
        priv_ok, _, pub_ok_b64 = _generate_ed25519_keypair()
        os.environ["COMPUTEMESH_LEDGER_TRUSTED_PEERS"] = json.dumps(
            {"peer_alpha": {"public_key_b64": pub_ok_b64}}
        )
        genesis = self.ledger.get_block_by_index(0, include_receipts=False)
        assert genesis is not None
        path = "/api/v1/mcp/ledger/blocks/broadcast"

        def send_signed(block: LedgerBlock, receipts: list[ProofOfExecutionReceipt], override_count: int | None = None) -> tuple[int, dict[str, Any]]:
            b_dict = block.to_dict()
            if override_count is not None:
                b_dict["receipt_count"] = override_count
            sig = sign_ledger_block(block, signer_peer_id="peer_alpha", private_key_bytes=priv_ok)
            raw = json.dumps(
                {
                    "block": b_dict,
                    "receipts": [r.to_dict() for r in receipts],
                    "signer_peer_id": "peer_alpha",
                    "block_signature": sig,
                }
            ).encode("utf-8")
            hdrs = sign_ledger_http_request(
                method="POST", path=path, peer_id="peer_alpha", private_key_bytes=priv_ok, raw_body=raw
            )
            return self._http_post_raw(path, raw, headers=hdrs)

        # Case A: Attempt to overwrite existing Genesis receipt -> 409 Conflict
        blk_overwrite, rcpts_overwrite = _make_block_and_receipts(
            index=1,
            prev_hash=genesis["block_hash"],
            receipt_ids=["poe_genesis_anchor_00000000"],
            tool_name="malicious_overwrite",
        )
        st, _ = send_signed(blk_overwrite, rcpts_overwrite)
        self.assertEqual(st, 409)
        genesis_receipt = self.ledger.get_receipt("poe_genesis_anchor_00000000")
        assert genesis_receipt is not None
        self.assertEqual(genesis_receipt["receipt"]["tool_name"], "genesis_init")
        self.assertEqual(genesis_receipt["receipt"]["block_index"], 0)
        self.assertIsNone(self.ledger.get_block_by_index(1, include_receipts=False))

        # Case B: Duplicate receipt_id inside same block -> 409 Conflict
        blk_dup, rcpts_dup = _make_block_and_receipts(
            index=1,
            prev_hash=genesis["block_hash"],
            receipt_ids=["poe_dup_001", "poe_dup_001"],
        )
        st_dup, _ = send_signed(blk_dup, rcpts_dup)
        self.assertEqual(st_dup, 409)
        self.assertIsNone(self.ledger.get_block_by_index(1, include_receipts=False))

        # Case C: receipt_count mismatch -> 400 Bad Request
        blk_cnt, rcpts_cnt = _make_block_and_receipts(
            index=1,
            prev_hash=genesis["block_hash"],
            receipt_ids=["poe_cnt_001"],
        )
        st_cnt, _ = send_signed(blk_cnt, rcpts_cnt, override_count=5)
        self.assertEqual(st_cnt, 400)
        self.assertIsNone(self.ledger.get_block_by_index(1, include_receipts=False))

    def test_h1_concurrent_conflicting_block_ingestion_is_atomic(self) -> None:
        priv_ok, _, pub_ok_b64 = _generate_ed25519_keypair()
        os.environ["COMPUTEMESH_LEDGER_TRUSTED_PEERS"] = json.dumps(
            {"peer_alpha": {"public_key_b64": pub_ok_b64}}
        )
        genesis = self.ledger.get_block_by_index(0, include_receipts=False)
        assert genesis is not None

        blk_a, rcpts_a = _make_block_and_receipts(
            index=1, prev_hash=genesis["block_hash"], receipt_ids=["poe_race_a"], timestamp=1700000010.0
        )
        sig_a = sign_ledger_block(blk_a, signer_peer_id="peer_alpha", private_key_bytes=priv_ok)

        blk_b, rcpts_b = _make_block_and_receipts(
            index=1, prev_hash=genesis["block_hash"], receipt_ids=["poe_race_b"], timestamp=1700000020.0
        )
        sig_b = sign_ledger_block(blk_b, signer_peer_id="peer_alpha", private_key_bytes=priv_ok)

        barrier = threading.Barrier(8)

        def worker(i: int) -> tuple[bool, str]:
            barrier.wait()
            if i % 2 == 0:
                return self.sync_engine.ingest_remote_block(
                    blk_a.to_dict(), [r.to_dict() for r in rcpts_a], signer_peer_id="peer_alpha", block_signature=sig_a
                )
            return self.sync_engine.ingest_remote_block(
                blk_b.to_dict(), [r.to_dict() for r in rcpts_b], signer_peer_id="peer_alpha", block_signature=sig_b
            )

        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(worker, range(8)))

        winner_block = self.ledger.get_block_by_index(1, include_receipts=True)
        assert winner_block is not None
        self.assertIn(winner_block["block_hash"], (blk_a.block_hash, blk_b.block_hash))
        self.assertEqual(len(winner_block["receipts"]), 1)
        # Exactly one family (4 threads) succeeded/idempotently matched; the opposing 4 failed with conflict
        ok_count = sum(1 for ok, _ in outcomes if ok)
        fail_count = sum(1 for ok, _ in outcomes if not ok)
        self.assertEqual(ok_count, 4)
        self.assertEqual(fail_count, 4)
        self.assertEqual(self.ledger.verify_chain_integrity(), (True, None))

    # ------------------------------------------------------------------
    # H2: Sync-Trigger Auth, Peer Allowlist, SSRF, Redirect & Byte Cap
    # ------------------------------------------------------------------

    def test_h2_unauthenticated_and_arbitrary_url_sync_trigger_blocked(self) -> None:
        observed_paths: list[str] = []

        class SpyPeerHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                observed_paths.append(self.path)
                data = b'{"blocks":[]}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args: Any) -> None:
                pass

        peer = ThreadingHTTPServer(("127.0.0.1", 0), SpyPeerHandler)
        threading.Thread(target=peer.serve_forever, daemon=True).start()
        try:
            # Unauthenticated calls on both aliases -> 401
            for path in ("/v1/mcp/ledger/sync-trigger", "/api/v1/mcp/ledger/sync-trigger"):
                status, _ = self._http_post(
                    path,
                    {"peer_url": f"http://127.0.0.1:{peer.server_port}/secret/internal#"},
                )
                self.assertEqual(status, 401, f"{path} must reject unauthenticated sync-trigger")

            # Authenticated admin STILL cannot pass arbitrary peer_url or auth_token -> 400
            admin_key = "cm_admin_test_super_secret_key_0123456789"
            os.environ["COMPUTEMESH_ADMIN_KEY"] = admin_key
            admin_headers = {"Authorization": f"Bearer {admin_key}"}

            st_url, _ = self._http_post(
                "/v1/mcp/ledger/sync-trigger",
                {"peer_url": f"http://127.0.0.1:{peer.server_port}/secret/internal#"},
                headers=admin_headers,
            )
            self.assertEqual(st_url, 400)

            st_tok, _ = self._http_post(
                "/v1/mcp/ledger/sync-trigger",
                {"peer_id": "peer_alpha", "auth_token": "leaked_token"},
                headers=admin_headers,
            )
            self.assertEqual(st_tok, 400)

            self.assertEqual(observed_paths, [], f"Spy peer must never be contacted, saw: {observed_paths}")
        finally:
            peer.shutdown()
            peer.server_close()

    def test_h2_ssrf_schemes_fragments_private_ips_redirects_byte_cap_and_unsigned_sync(self) -> None:
        priv_ok, pub_ok, pub_ok_b64 = _generate_ed25519_keypair()

        # Verify IP classifier catches loopback, RFC1918, link-local, CGNAT, and IPv4-mapped IPv6
        for blocked_ip in (
            "127.0.0.1",
            "::1",
            "10.0.0.1",
            "172.16.5.1",
            "192.168.1.1",
            "169.254.169.254",
            "100.64.0.1",
            "fe80::1",
            "fc00::1",
            "::ffff:127.0.0.1",
            "::ffff:169.254.169.254",
            "0.0.0.0",
        ):
            self.assertTrue(is_ip_non_public(blocked_ip), f"{blocked_ip} must be classified non-public")

        with self.assertRaises(LedgerSecurityError):
            resolve_peer_addresses("127.0.0.1", 8080, allow_private_network=False)
        with self.assertRaises(LedgerSecurityError):
            resolve_peer_addresses("localhost", 8080, allow_private_network=False)

        # Direct sync_from_peer blocks file://, ftp://, # fragment, and non-allowlisted loopback
        res_file = self.sync_engine.sync_from_peer(peer_url="file:///etc/passwd")
        self.assertFalse(res_file["success"])
        res_ftp = self.sync_engine.sync_from_peer(peer_url="ftp://127.0.0.1/data")
        self.assertFalse(res_ftp["success"])
        res_frag = self.sync_engine.sync_from_peer(peer_url="http://127.0.0.1:9999/admin#")
        self.assertFalse(res_frag["success"])

        # Controlled servers: redirect target, redirecting peer, oversized peer, unsigned peer
        redirect_target_hits: list[str] = []

        class RedirectTargetHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                redirect_target_hits.append(self.path)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"secret":"never_reach"}')

            def log_message(self, *args: Any) -> None:
                pass

        target_srv = ThreadingHTTPServer(("127.0.0.1", 0), RedirectTargetHandler)
        threading.Thread(target=target_srv.serve_forever, daemon=True).start()

        peer_mode = {"mode": "redirect"}
        genesis = self.ledger.get_block_by_index(0, include_receipts=False)
        assert genesis is not None
        unsigned_blk, unsigned_rcpts = _make_block_and_receipts(
            index=1, prev_hash=genesis["block_hash"], receipt_ids=["poe_unsigned_sync_1"]
        )

        class MaliciousPeerHandler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                mode = peer_mode["mode"]
                if mode == "redirect":
                    self.send_response(302)
                    self.send_header("Location", f"http://127.0.0.1:{target_srv.server_port}/leaked")
                    self.end_headers()
                elif mode == "oversized":
                    payload = b"A" * 16384
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                elif mode == "unsigned_block":
                    data = json.dumps(
                        {"blocks": [{"block": unsigned_blk.to_dict(), "receipts": [r.to_dict() for r in unsigned_rcpts]}]}
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                elif mode == "signed_block":
                    sig = sign_ledger_block(unsigned_blk, signer_peer_id="peer_sync_1", private_key_bytes=priv_ok)
                    data = json.dumps(
                        {
                            "blocks": [
                                {
                                    "block": unsigned_blk.to_dict(),
                                    "receipts": [r.to_dict() for r in unsigned_rcpts],
                                    "signer_peer_id": "peer_sync_1",
                                    "block_signature": sig,
                                }
                            ]
                        }
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)

            def log_message(self, *args: Any) -> None:
                pass

        mal_peer = ThreadingHTTPServer(("127.0.0.1", 0), MaliciousPeerHandler)
        threading.Thread(target=mal_peer.serve_forever, daemon=True).start()
        try:
            # First test: configured peer with allow_private_network=False MUST reject 127.0.0.1
            store_public_only = LedgerPeerTrustStore(
                {
                    "peer_pub_only": TrustedLedgerPeer(
                        peer_id="peer_pub_only",
                        public_key_bytes=pub_ok,
                        url=f"http://127.0.0.1:{mal_peer.server_port}",
                        allow_private_network=False,
                    )
                }
            )
            eng_pub_only = sync.LedgerSyncEngine(self.ledger, peer_store=store_public_only)
            res_priv = eng_pub_only.sync_from_peer(peer_id="peer_pub_only")
            self.assertFalse(res_priv["success"])
            self.assertIn("nicht-öffentliche IP", res_priv["error"])

            # Configure peer with explicit allow_private_network=True for controlled local test
            os.environ["COMPUTEMESH_LEDGER_TRUSTED_PEERS"] = json.dumps(
                {
                    "peer_sync_1": {
                        "public_key_b64": pub_ok_b64,
                        "url": f"http://127.0.0.1:{mal_peer.server_port}",
                        "allow_private_network": True,
                        "auth_token": "server_side_secret_token",
                    }
                }
            )
            admin_key = "cm_admin_test_super_secret_key_0123456789"
            os.environ["COMPUTEMESH_ADMIN_KEY"] = admin_key
            admin_headers = {"Authorization": f"Bearer {admin_key}"}

            # 1. Redirect blocked -> 403 and redirect target never hit!
            peer_mode["mode"] = "redirect"
            st_redir, res_redir = self._http_post(
                "/v1/mcp/ledger/sync-trigger", {"peer_id": "peer_sync_1"}, headers=admin_headers
            )
            self.assertEqual(st_redir, 403, f"Redirect must be blocked with 403: {res_redir}")
            self.assertEqual(redirect_target_hits, [])

            # 2. Oversized response blocked by byte cap!
            peer_mode["mode"] = "oversized"
            res_big = self.sync_engine.sync_from_peer(peer_id="peer_sync_1", max_response_bytes=2048)
            self.assertFalse(res_big["success"])
            self.assertIn("Byte-Limit", res_big["error"])

            # 3. Unsigned block from peer rejected (closes 2nd H1 path)!
            peer_mode["mode"] = "unsigned_block"
            st_unsig, res_unsig = self._http_post(
                "/v1/mcp/ledger/sync-trigger", {"peer_id": "peer_sync_1"}, headers=admin_headers
            )
            self.assertNotEqual(st_unsig, 200, f"Unsigned synced block must fail: {res_unsig}")
            self.assertIsNone(self.ledger.get_block_by_index(1, include_receipts=False))

            # 4. Validly Ed25519-signed block from allowlisted peer succeeds!
            peer_mode["mode"] = "signed_block"
            st_ok, res_ok = self._http_post(
                "/v1/mcp/ledger/sync-trigger", {"peer_id": "peer_sync_1"}, headers=admin_headers
            )
            self.assertEqual(st_ok, 200, f"Authorized signed sync failed: {res_ok}")
            self.assertTrue(res_ok.get("success"))
            self.assertEqual(res_ok.get("synced_count"), 1)
            self.assertIsNotNone(self.ledger.get_block_by_index(1, include_receipts=False))
            self.assertEqual(self.ledger.verify_chain_integrity(), (True, None))
        finally:
            mal_peer.shutdown()
            mal_peer.server_close()
            target_srv.shutdown()
            target_srv.server_close()

    # ------------------------------------------------------------------
    # Negative & Conflicting Content-Length + Bounded Read Timeout
    # ------------------------------------------------------------------

    def _send_raw_http(self, raw_request: bytes, timeout: float = 2.5) -> bytes:
        with socket.create_connection(("127.0.0.1", self.gateway_port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(raw_request)
            return sock.recv(4096)

    def test_negative_conflicting_content_length_and_bounded_read_timeout(self) -> None:
        # 1. Content-Length: -1 -> immediate 400 without hanging for EOF
        resp_neg1 = self._send_raw_http(
            b"POST /v1/mcp/ledger/verify-receipt HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: -1\r\n\r\n"
        )
        self.assertTrue(
            resp_neg1.startswith((b"HTTP/1.0 400", b"HTTP/1.1 400")),
            f"Expected 400 for Content-Length: -1, got: {resp_neg1[:120]!r}",
        )

        # 2. Content-Length: -999999 -> immediate 400
        resp_neg_big = self._send_raw_http(
            b"POST /v1/mcp/ledger/verify-receipt HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: -999999\r\n\r\n"
        )
        self.assertTrue(resp_neg_big.startswith((b"HTTP/1.0 400", b"HTTP/1.1 400")))

        # 3. Duplicate / conflicting Content-Length headers -> 400
        resp_dup = self._send_raw_http(
            b"POST /v1/mcp/ledger/verify-receipt HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 5\r\n"
            b"Content-Length: 10\r\n\r\n"
            b"{}"
        )
        self.assertTrue(resp_dup.startswith((b"HTTP/1.0 400", b"HTTP/1.1 400")))

        # 4. Conflicting Transfer-Encoding + Content-Length -> 400
        resp_te = self._send_raw_http(
            b"POST /v1/mcp/ledger/verify-receipt HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Transfer-Encoding: chunked\r\n"
            b"Content-Length: 2\r\n\r\n"
            b"{}"
        )
        self.assertTrue(resp_te.startswith((b"HTTP/1.0 400", b"HTTP/1.1 400")))

        # 5. Controlled read timeout on stalled incomplete body -> 408 Request Timeout
        os.environ["COMPUTEMESH_GATEWAY_READ_TIMEOUT_SECONDS"] = "0.4"
        t0 = time.monotonic()
        resp_timeout = self._send_raw_http(
            b"POST /v1/mcp/ledger/verify-receipt HTTP/1.1\r\n"
            b"Host: 127.0.0.1\r\n"
            b"Content-Type: application/json\r\n"
            b"Content-Length: 100\r\n\r\n"
            b"{}",
            timeout=3.0,
        )
        elapsed = time.monotonic() - t0
        self.assertTrue(
            resp_timeout.startswith((b"HTTP/1.0 408", b"HTTP/1.1 408")),
            f"Expected 408 Request Timeout on stalled body, got: {resp_timeout[:120]!r}",
        )
        self.assertLess(elapsed, 2.5)

    def test_auth_runs_before_db_init_and_default_path_outside_source_tree(self) -> None:
        # 1. Default path must never live inside the read-only source package dir
        os.environ.pop("COMPUTEMESH_MCP_LEDGER_DB_PATH", None)
        default_path = Path(compact_chain.resolve_default_ledger_db_path()).resolve()
        source_dir = Path(compact_chain.__file__).resolve().parent
        self.assertFalse(
            default_path.is_relative_to(source_dir),
            f"Default ledger DB path must be outside source tree, got: {default_path}",
        )

        # 2. Explicit env override is honored
        custom_db = str(self.work_dir / "nested" / "custom_mcp_ledger.db")
        os.environ["COMPUTEMESH_MCP_LEDGER_DB_PATH"] = custom_db
        self.assertEqual(compact_chain.resolve_default_ledger_db_path(), custom_db)

        # 3. Unauthenticated broadcast & sync return 401 BEFORE opening SQLite
        #    (even if DB path points to an existing regular file used as parent dir -> would raise OSError/OperationalError)
        blocker_file = self.work_dir / "not_a_dir"
        blocker_file.write_text("x", encoding="utf-8")
        os.environ["COMPUTEMESH_MCP_LEDGER_DB_PATH"] = str(blocker_file / "ledger.db")
        compact_chain._global_ledger = None
        sync._global_sync_engine = None

        st_bcast, _ = self._http_post(
            "/v1/mcp/ledger/blocks/broadcast",
            {"block": {"index": 1}, "receipts": []},
        )
        self.assertEqual(st_bcast, 401)
        self.assertIsNone(compact_chain._global_ledger)

        req_sync = urllib.request.Request(
            f"http://127.0.0.1:{self.gateway_port}/v1/mcp/ledger/sync?since=0",
            method="GET",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx_sync:
            urllib.request.urlopen(req_sync, timeout=5)
        self.assertEqual(ctx_sync.exception.code, 401)
        self.assertIsNone(compact_chain._global_ledger)


if __name__ == "__main__":
    unittest.main()
