# SPDX-License-Identifier: Apache-2.0
"""P1 Security Hardening Tests: Ledger GET Validation/Auth, Archive Safety, Subprocess Injection & Owner-Only Gating."""

from __future__ import annotations

import io
import json
import os
import stat
import tarfile
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any

from services.gateway.server import GatewayHandler
from services.mcp.builtin.adb_bridge_tools import (
    adb_capture_screenshot,
    adb_get_system_log,
    adb_install_app,
)
from services.mcp.builtin.archive_and_data_transform import (
    convert_structured_data,
    create_archive,
    unpack_archive,
)
from services.mcp.builtin.tool_installer import install_dev_tool
from services.mcp.ledger import compact_chain, sync
from services.mcp.tool_registry import ToolRegistry


class TestP1SecurityHardening(unittest.TestCase):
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
        ):
            os.environ.pop(key, None)

        self.ledger = compact_chain.CompactLedger(str(self.work_dir / "ledger.db"))
        compact_chain._global_ledger = self.ledger
        self.sync_engine = sync.LedgerSyncEngine(self.ledger)
        sync._global_sync_engine = self.sync_engine

        self.gateway = ThreadingHTTPServer(("127.0.0.1", 0), GatewayHandler)
        self.gateway_port = self.gateway.server_address[1]
        threading.Thread(target=self.gateway.serve_forever, daemon=True).start()

    def tearDown(self) -> None:
        self.gateway.shutdown()
        self.gateway.server_close()
        compact_chain._global_ledger = self._orig_global_ledger
        sync._global_sync_engine = self._orig_global_sync
        os.environ.clear()
        os.environ.update(self._orig_env)
        self.temp_dir.cleanup()

    def _http_get(self, path: str, headers: dict[str, str] | None = None) -> tuple[int, dict[str, Any]]:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.gateway_port}{path}",
            headers=headers or {},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            raw = err.read()
            try:
                return err.code, json.loads(raw.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                return err.code, {"raw": raw.decode("utf-8", errors="replace")}

    # ------------------------------------------------------------------
    # P1.1: Ledger GET Query Validation & /sync Fail-Closed Auth
    # ------------------------------------------------------------------

    def test_ledger_get_blocks_rejects_malformed_and_out_of_range_query_params(self) -> None:
        for bad_path in (
            "/v1/mcp/ledger/blocks?offset=abc",
            "/v1/mcp/ledger/blocks?limit=notanint",
            "/v1/mcp/ledger/blocks?offset=-5",
            "/v1/mcp/ledger/blocks?limit=0",
            "/v1/mcp/ledger/blocks?limit=5000",
            "/v1/mcp/ledger/blocks/-1",
        ):
            status, _ = self._http_get(bad_path)
            self.assertEqual(status, 400, f"{bad_path} must return 400 Bad Request, got {status}")

        # Public status explorer routes still work for valid queries
        st_ok, data_ok = self._http_get("/v1/mcp/ledger/blocks?offset=0&limit=6")
        self.assertEqual(st_ok, 200)
        self.assertIn("blocks", data_ok)

    def test_ledger_get_sync_requires_auth_and_validates_query_params(self) -> None:
        for path in ("/v1/mcp/ledger/sync?since=0", "/api/v1/mcp/ledger/sync?since=0"):
            status, _ = self._http_get(path)
            self.assertEqual(status, 401, f"{path} must require auth, got {status}")

        admin_key = "cm_admin_p1_sync_secret_key_0123456789"
        os.environ["COMPUTEMESH_ADMIN_KEY"] = admin_key
        admin_hdrs = {"Authorization": f"Bearer {admin_key}"}

        st_bad, _ = self._http_get("/v1/mcp/ledger/sync?since=abc", headers=admin_hdrs)
        self.assertEqual(st_bad, 400)
        st_bad2, _ = self._http_get("/v1/mcp/ledger/sync?since=-2", headers=admin_hdrs)
        self.assertEqual(st_bad2, 400)
        st_bad3, _ = self._http_get("/v1/mcp/ledger/sync?limit=9999", headers=admin_hdrs)
        self.assertEqual(st_bad3, 400)

        st_ok, payload = self._http_get("/v1/mcp/ledger/sync?since=-1&limit=10", headers=admin_hdrs)
        self.assertEqual(st_ok, 200)
        self.assertGreaterEqual(payload.get("count", 0), 1)

    # ------------------------------------------------------------------
    # P1.3: Archive Extraction Hardening (Zip-Slip, Tar-Slip, Symlinks, Zip-Bomb, Workspace Confinement)
    # ------------------------------------------------------------------

    def test_unpack_archive_blocks_zip_slip_symlinks_and_zip_bomb(self) -> None:
        ws = self.work_dir / "workspace"
        ws.mkdir()
        outside_marker = self.work_dir / "escaped.txt"

        # 1. Zip-Slip traversal
        slip_zip = ws / "slip.zip"
        with zipfile.ZipFile(slip_zip, "w") as zf:
            zf.writestr("../../escaped.txt", "pwned")
        res_slip = unpack_archive("slip.zip", extract_to="out_slip", workspace_root=str(ws))
        self.assertFalse(res_slip.get("success"), f"Zip-Slip must fail: {res_slip}")
        self.assertFalse(outside_marker.exists())

        # 2. Zip Unix symlink entry
        sym_zip = ws / "sym.zip"
        with zipfile.ZipFile(sym_zip, "w") as zf:
            zi = zipfile.ZipInfo("evil_link")
            zi.create_system = 3
            zi.external_attr = (stat.S_IFLNK | 0o777) << 16
            zf.writestr(zi, str(outside_marker))
        res_sym = unpack_archive("sym.zip", extract_to="out_sym", workspace_root=str(ws))
        self.assertFalse(res_sym.get("success"), f"Zip symlink must fail: {res_sym}")

        # 3. Zip-Bomb exceeding byte budget
        bomb_zip = ws / "bomb.zip"
        with zipfile.ZipFile(bomb_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("zeros.bin", b"\x00" * (2 * 1024 * 1024))
        res_bomb = unpack_archive(
            "bomb.zip",
            extract_to="out_bomb",
            workspace_root=str(ws),
            max_uncompressed_bytes=65536,
        )
        self.assertFalse(res_bomb.get("success"), f"Zip-Bomb must be rejected: {res_bomb}")

        # 4. Workspace escape via archive_path / extract_to
        res_esc = unpack_archive("slip.zip", extract_to="../outside_dir", workspace_root=str(ws))
        self.assertFalse(res_esc.get("success"))
        res_abs = unpack_archive(str(self.work_dir / "outside.zip"), workspace_root=str(ws))
        self.assertFalse(res_abs.get("success"))

    def test_unpack_archive_blocks_tar_slip_and_symlinks_and_allows_safe_archive(self) -> None:
        ws = self.work_dir / "workspace_tar"
        ws.mkdir()
        outside_marker = self.work_dir / "tar_escaped.txt"

        # 1. Tar-Slip traversal
        slip_tar = ws / "slip.tar"
        with tarfile.open(slip_tar, "w") as tf:
            data = b"pwned"
            info = tarfile.TarInfo(name="../../tar_escaped.txt")
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
        res_slip = unpack_archive("slip.tar", extract_to="out_tar", workspace_root=str(ws))
        self.assertFalse(res_slip.get("success"), f"Tar-Slip must fail: {res_slip}")
        self.assertFalse(outside_marker.exists())

        # 2. Tar symlink entry
        sym_tar = ws / "sym.tar"
        with tarfile.open(sym_tar, "w") as tf:
            info = tarfile.TarInfo(name="link_out")
            info.type = tarfile.SYMTYPE
            info.linkname = str(outside_marker)
            tf.addfile(info)
        res_sym = unpack_archive("sym.tar", extract_to="out_sym_tar", workspace_root=str(ws))
        self.assertFalse(res_sym.get("success"), f"Tar symlink must fail: {res_sym}")

        # 3. Safe archive creation + extraction + structured data conversion inside workspace
        src_file = ws / "sample.csv"
        src_file.write_text("col1,col2\n1,hello\n", encoding="utf-8")
        res_pack = create_archive("safe.zip", ["sample.csv"], archive_type="zip", workspace_root=str(ws))
        self.assertTrue(res_pack.get("success"), f"Safe create_archive failed: {res_pack}")
        res_unpack = unpack_archive("safe.zip", extract_to="extracted", workspace_root=str(ws))
        self.assertTrue(res_unpack.get("success"), f"Safe unpack_archive failed: {res_unpack}")
        self.assertTrue((ws / "extracted" / "sample.csv").is_file())

        # 4. Path escape in convert_structured_data & create_archive blocked
        res_conv_esc = convert_structured_data("../outside.csv", workspace_root=str(ws))
        self.assertFalse(res_conv_esc.get("success"))
        res_pack_esc = create_archive("../escape.zip", ["sample.csv"], workspace_root=str(ws))
        self.assertFalse(res_pack_esc.get("success"))

    # ------------------------------------------------------------------
    # P1.4: Subprocess Injection Hardening & Owner-Only Gating
    # ------------------------------------------------------------------

    def test_adb_and_tool_installer_reject_shell_injection_inputs(self) -> None:
        res_adb1 = adb_get_system_log(device_id="emulator-5554 && echo pwned")
        self.assertFalse(res_adb1.get("success"))
        res_adb2 = adb_capture_screenshot(device_id="-malicious-flag")
        self.assertFalse(res_adb2.get("success"))
        res_adb3 = adb_install_app(apk_path="-r", device_id="emulator-5554")
        self.assertFalse(res_adb3.get("success"))

        res_inst1 = install_dev_tool("pytest && echo pwned", package_manager="pip")
        self.assertFalse(res_inst1.get("success"))
        res_inst2 = install_dev_tool("--index-url=http://127.0.0.1", package_manager="pip")
        self.assertFalse(res_inst2.get("success"))

    def test_privileged_tools_are_owner_only_and_blocked_for_non_owners(self) -> None:
        registry = ToolRegistry()
        public_names = {t.name for t in registry.list_tools(is_owner=False)}
        privileged_tools = (
            "run_terminal_command",
            "adb_list_devices",
            "adb_capture_screenshot",
            "adb_install_app",
            "adb_get_system_log",
            "install_dev_tool",
            "run_doctor_diagnostics",
            "unpack_archive",
            "create_archive",
            "convert_structured_data",
        )
        for name in privileged_tools:
            self.assertNotIn(name, public_names, f"{name} must never appear in public (non-owner) tool catalog")
            res = registry.execute_tool(name, {}, is_owner=False)
            self.assertIn("error", res, f"{name} must fail closed when is_owner=False")


if __name__ == "__main__":
    unittest.main()
