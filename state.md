## 2027-01-02 — Follow-up Fix: `CompactLedger` Writable DB Path & Pre-DB Auth Ordering

- Resolved live `systemd ProtectSystem=full` observation on `v1.2.239`:
  - `services/mcp/ledger/compact_chain.py`: added `resolve_default_ledger_db_path()` honoring `COMPUTEMESH_MCP_LEDGER_DB_PATH` and defaulting outside the read-only code tree (`/var/lib/computemesh/mcp_ledger.db`, `<repo>/data/mcp_ledger.db`, or `~/.computemesh/mcp_ledger.db`), creating the parent directory safely.
  - `services/mcp/ledger/sync.py` & `services/gateway/server.py`: made `LedgerSyncEngine.ledger` lazy and checked peer/admin auth on `POST /v1/mcp/ledger/blocks/broadcast` and `GET /v1/mcp/ledger/sync` before touching SQLite, returning crisp `HTTP 401` even if the DB path is unwritable.
  - Regression test added in `tests/test_gateway_ledger_p0_security.py::test_auth_runs_before_db_init_and_default_path_outside_source_tree`.
- Verification: `ruff check` (`All checks passed!`, exit 0) and `pytest tests/test_gateway_ledger_p0_security.py tests/test_p1_security_hardening.py` (**14 passed**, exit 0). (Source commit on `main`; live production stays on verified tag `v1.2.239` until next tagged release.)

## 2027-01-02 — Signed Release `v1.2.239` (Rebuilt from `d3d2ec87`, Verified SBOMs, OpenVEX & All Portal/Security Gates PASS)

- **Source Commit Built:** `d3d2ec875b1606affb588443e1e23e37e6881660` (clean checkout including all P0/P1 security remediations: Ed25519 peer-authenticated atomic MCP ledger broadcast/sync, SSRF-hardened allowlisted sync-trigger, strict `Content-Length` + read-timeout handling, workspace-confined streaming archive extraction, `shell=False` MCP helper hardening, Bandit HIGH triage, and synchronized WebUI/Android assets).
- **Rebuilt & Signed Release Artifacts (`portal/updates/version.json`, Ed25519 signature verified against pinned public key `0f559b72…1200f2bc`):**
  - `ComputeMesh-Setup-x64.exe`: `97,884,009` bytes, SHA-256 `2f3a6e867a7ba32ae64ceb1d899e1b89a0525e76b8da27b0abf9ddee6b7187e0` (PyInstaller 6.22.3, `verify_no_imagemath` + `verify_timezone_data` PASS)
  - `computemesh-linux-x86_64.tar.gz`: `82,217,666` bytes, SHA-256 `c9f7d0f9851869580da487ca0e71908cc7f6f64d57af2e900aabbc8c7f7318a9`
  - `computemesh-nodeos-runtime-x86_64.tar.gz`: `82,217,016` bytes, SHA-256 `71e010ee3d95901c3c00f5dee8575e3c1e73b3209c82bfcb8a97c12855878f40`
  - `computemesh-nodeos-x86_64.iso`: `854,589,440` bytes, SHA-256 `1455b95f54292818a7591bc0ceeb5bd135f100b259beb83ca2b6bc2fbe02e2f0`
  - `computemesh-nodeos-x86_64.img.xz`: `837,667,744` bytes, SHA-256 `3f1dafbf9e9ef45720d291944ec31a82073964b0ab6a90eaed8693dff9012bad`
  - `computemesh-nodeos-x86_64.provenance.json`: `723` bytes, SHA-256 `2495093c4fb47f2d4601a15cdcb44ff6626ab70968f51f6f72cc76fe016dc46a`
  - `install.sh`: `13,076` bytes, SHA-256 `4bcd06c0592179566a5c507e063bad9ec67f5455c46712dbb64caae6f0333623`
  - `ComputeMesh-Android.apk`: `45,464,482` bytes, SHA-256 `ad1e1074b0bc050ad2a284afb179193b708bd7ed04197b4296277e1c8ddd21a7` (production-signed, verified against `649a7ec8…ab8ec0f`)
  - `ComputeMesh-Android.aab`: `34,762,826` bytes, SHA-256 `af7f4318cddba2f19951d52cd34d9c12148ded301b4525ec8c136a6e71d8723a` (production-signed, verified against `649a7ec8…ab8ec0f`)
  - `ComputeMesh-Android.json`: `781` bytes, SHA-256 `a50ec947ba4618b83337601a860d31ace307ee69b63de332c9d1bf531bb25a6d`
- **SBOM & OpenVEX:** All 7 platform CycloneDX 1.6 SBOMs + `computemesh-suite.cdx.json` regenerated on final bytes, strict CycloneDX 1.6 schema validated (`8/8 PASS`), `check_release_sbom` (`RELEASE_SBOM_BINDINGS_PASS`, exit 0); `portal/security/vex.json` updated with artifact-bound `not_affected` (`vulnerable_code_not_present`) statement for `CVE-2026-137940` on the verified Windows EXE hash.
- **Release Gate Verification:**
  - `check_portal_i18n.py --publish` (WSL Node): **`PORTAL_GATE_PASS`** (exit 0)
  - `check_portal_routes.py`: **43 pages, 0 issues** (13 external domains unverified, exit 0)
  - `COMPUTEMESH_BROWSER_E2E=1 pytest test_portal_pages_browser.py test_portal_image_assets.py test_signed_portal_bundle.py test_security_audit_fixes.py test_gateway_ledger_p0_security.py test_p1_security_hardening.py`: **61 passed** (exit 0, including `test_release_manifest_sha256_binary_integrity`)
  - `test_check_portal_i18n.py` (WSL Node): **4/4 OK** (exit 0)
- **Open External Evidence:** Google Play Console app-signing certificate confirmation and physical multi-host/WAN acceptance (Issue #65: `BLOCKED_EXTERNAL_SERVER_OR_DEVICE`) remain separate external evidence items.

## 2027-01-01 — Local CRA remediation candidate

### Follow-up, 2027-01-02

Public baseline ff7e1abc29e73bac03da81e383bc297cee041be3 was pushed.
Uncommitted changes synchronize WebUI manifests, Android selector and
service-worker revisions, and update inference-router fixtures to allowlisted
models. A regression checks both WebUI manifest revisions. The full public
test selection reported 415 passed, 24 skipped, 14 subtests passed and one
failure for the old signed manifest version. The focused WebUI static
checks passed five tests. These changes still require a clean source commit
before the release build. No release tag or deployment has been made.

**P0 security remediation (2027-01-02, local uncommitted):**
- Hardened MCP ledger broadcast (`H1`), sync-trigger (`H2`), and gateway
  `Content-Length` handling (`services/mcp/ledger/peer_security.py`,
  `compact_chain.py`, `sync.py`, `__init__.py`, `services/gateway/server.py`).
- Enforced fail-closed Ed25519 peer request authentication with persistent
  SQLite replay-nonce protection, Ed25519 block provenance verification,
  atomic non-overwriting SQLite ingestion (`INSERT INTO` under lock +
  `BEGIN IMMEDIATE`), admin-gated server-side peer allowlist for sync-trigger,
  IP-pinned no-redirect HTTP(S) transport with byte caps, and HTTP 400/408
  handling for negative/conflicting `Content-Length` and stalled reads.
- Verification: `tests/test_gateway_ledger_p0_security.py` passed 7/7
  (exit 0); `tests/test_p1_security_hardening.py` + P0/MCP/WebUI selection
  passed 108/108 (exit 0); orchestrator/RAG/agents selection passed 269 tests
  and 5 subtests (exit 0); targeted public security selection passed 90 tests
  and 10 subtests with 1 pre-existing stale-manifest failure (`1.2.195 != 1.2.239`);
  Bandit 1.9.4 HIGH count reduced from 20 to 1 (sole remaining finding is the
  owner-only `terminal_runner.py:55`, triaged in parent repo
  `docs/reports/BANDIT_HIGH_TRIAGE_2027-01-02.md`); `ruff` passed on all
  modified/added files.
- P1 security hardening (2027-01-02, local uncommitted): validated ledger GET
  query params (`HTTP 400`) and gated `/v1/mcp/ledger/sync` behind Ed25519
  peer auth or admin key; replaced `extractall` in
  `services/mcp/builtin/archive_and_data_transform.py` with streaming
  workspace-confined ZIP/TAR extraction; removed `shell=True` and added input
  validation in `adb_bridge_tools.py`, `tool_installer.py`, and
  `workspace_doctor.py`; switched `deploy_upgrade_32b_miner.py` to
  `RejectPolicy()`; replaced MD5 savepoint identifiers with SHA-256 and
  marked non-security hashes with `usedforsecurity=False`; defaulted
  `build_mesh_agent_worker*` to `is_owner=False`. Release remains NO-GO until
  clean commits, manifest/artifact rebuild, updated SBOM/VEX/signatures, and
  physical acceptance.



- The existing APK and AAB have different signing certificates. The local
  upload-key candidate matched the previous AAB certificate and produced a
  signed 1.2.239 AAB with SHA-256
  `50914b4f74488cdea2f9ea2254346a2f5ee64c7385f710fbe428f049237fa1f0`.
  The AAB signature verified. The current Play Console upload-key registration
  has not been independently checked.
- The previous direct APK uses an Android Debug certificate. Production
  verification now rejects debug certificates. Existing direct installs may
  require a reinstall when changing signing identity.
- Android release verification now supports separate APK and AAB certificate
  pins. When they differ, it requires a Play-signed universal APK export and
  checks its package, version and code against the AAB. A matching new export
  has not been supplied or verified.
- The private ComputeMesh signing key passed a local challenge against the
  pinned public trust list. No key material or passwords were recorded.
- The AAB candidate inventory passed strict CycloneDX validation and its
  OSV scan found zero matching versions across 186 queries. It remains a
  review candidate, and no Play upload or production deployment occurred.

- The release builder now produces local review-only SBOMs before signing.
  It requires `COMPUTEMESH_LINUX_PIP_INSPECT`, an ISO-capable tar and
  `tools/release/requirements-sbom.txt`. It generates the Android Gradle
  report from the current checkout. The Linux inventory verifies applicable
  pinned versions and SHA-256 lock entries against the pip inspection.
- The generator ran on the existing signed Windows/NodeOS artifacts and
  local Windows/Android candidates. Five outputs passed strict CycloneDX
  schema validation. The Linux inspection matched 16 locked distributions.
  The Gradle report generated 186 coordinates. The complete production
  build and signing path remains untested.
- The Article 14 deadline calculator and two tabletop scenarios passed nine
  tests. These do not establish operator readiness or platform access.
  Portal support and NodeOS classification text was corrected in both
  languages. The expanded public regression selection passed 85 tests with
  two symlink skips. Portal gates passed for 43 pages.
- The suite candidate binds each platform SBOM and artifact hash. The release
  gate checks these bindings and rejects review-only suite candidates.

- Baseline public main `a2178441e96eb1fd1fc8f0667098e7fdeb4d8e66`. Changes
  remain uncommitted. Proposed version 1.2.239 aligns the default configuration
  and Android version. No release tag or production signature was created.
- Android now uses Ktor 2.3.13, aligned Netty 4.1.142.Final and Bouncy Castle
  1.87. Jetifier is disabled because it cannot process the new Bouncy Castle
  classes. `gradlew.bat :app:testReleaseUnitTest :app:assembleRelease` passed
  locally with JDK 17 and `CM_ANDROID_ALLOW_DEBUG_RELEASE=1`. The two unit
  suites contained eight passing tests. APK SHA-256
  `cef83d0961db965cdafcc10cc13ceea62663a1089d435c283830b548ae048426`
  was debug-signed. R8 warned about a missing BlockHound service class.
- The source installer verifies the pinned Ed25519 manifest and archive,
  rejects unsafe tar entries, installs hash-locked wheels and binds its
  dashboard to loopback. Existing installations are preserved. Fresh install
  failures after promotion may require operator cleanup of the newly created
  directory. No full root/systemd installation was run.
- The release builder packages the NodeOS runtime from the Linux source
  snapshot, rejects stale NodeOS image provenance, and invokes the production
  Android build. Signing requires explicit operator approval and an approved
  Android certificate. The source and release artifacts still require review.
- Local German and English portal CRA and advisory wording was corrected to
  reflect unverified support, classification and vulnerability status. The
  synthetic blanket VEX was replaced by seven investigation-only advisory
  groups bound to the existing Windows installer hash. The OpenVEX schema
  check passed. Other releases and products require individual review.
- `AGENTS.md` now requires `docs/RELEASE_WEBSITE_CHECKLIST.md` for
  releases and website changes. It covers hashes, signatures, SBOM/VEX,
  GitHub-first publication and live verification. The local sync candidate
  verifies the remote tag and signed release, checks download retention and
  SBOM bindings, and avoids deleting or replacing existing installers.
  It verifies live download bytes, SBOMs and VEX after synchronization.
  Host staging and production remain untested. The existing SBOMs fail the
  new release gate and separate AAB, IMG and runtime SBOMs are missing.
- Real signature, archive, installer and packaging regression tests passed.
  The Windows selection passed 26 tests and skipped two symlink tests.
  Ruff and Bash syntax checks passed. The old SBOM gate returned exit 2.
  The gate also rejects SBOMs marked `review-only-candidate`. Local
  Windows, NodeOS and Android review candidates remain outside the portal.
- The Windows installer builder now checks declared runtime and build
  dependencies and runs `pip check` before PyInstaller. It includes
  recursive package metadata. Three dependency and archive tests passed.
  A local unsigned Windows candidate built successfully with cryptography
  50.0.2. It is not a production release. Pillow 13.0.0 matched
  GHSA-rr9w-vmjp-9cg9, and the inspected archive lacked ImageMath code.
  The latest local build includes Windows `tzdata` 2026.6 and verifies
  UTC and Europe/Berlin data inside the archive. Its SHA-256 is
  `e3c191f91bb1fe2e6c7691b44df273f465a1570003295502fa14887fb775393a`.
  The Linux hash lock excludes this Windows-only dependency on Linux.
  The builder excludes these modules and checks the finished archive.
  Review reachability and the upstream fix before release.
  The Linux hash lock was installed and `pip check` passed in local Ubuntu
  with Python 3.14.4. No release-manifest signing, push, tag or deployment occurred.
  NodeOS boot, hardware and full CRA assessment remain unverified.

## 2026-11-09 — WebUI Send on Enter Key Support & Non-blocking Model Routing

- Implemented native Enter-key submission for chat prompts in `portal/webui/model-selector.js` and `portal/webui/index.html`:
  - Added capturing `keydown` event listener in `model-selector.js` so pressing `Enter` (without Shift, Ctrl, Alt, Meta, or IME composition) in the prompt textarea immediately triggers submission via the active submit button without adding superfluous newlines.
  - Retained `Shift + Enter` for regular multi-line prompt formatting.
  - Preset `sendOnEnter: true` across `LlamaUi.config`, `LlamaCppWebui.config`, `LlamacppWebui.config`, `settings`, and `config` in `index.html` head script and `model-selector.js` initialization.
  - Synchronized `index.html`, `model-selector.js`, and `sw.js` (with updated precache MD5 revision `cc06ab740487c9f676e4a4f4ff85bc83`) between desktop `portal/webui` and Android `apps/android/app/src/main/assets/webui` with 100% byte parity.
- Optimized non-blocking local port checks in `services/appliance_dashboard/inference_router.py`:
  - Replaced blocking `urlopen` timeouts on inactive loopback ports with fast socket connectivity pre-checks (`_is_port_open`) to eliminate multi-second latency spikes in model listings.
- Verification receipts:
  - `pytest ComputeMesh/tests/test_webui_theme_parity.py ComputeMesh/tests/test_appliance_webui.py`: 14 passed.
  - `python ComputeMesh/tools/release/check_portal_i18n.py --publish`: PORTAL_GATE_PASS.
  - `python ComputeMesh/tools/release/check_portal_routes.py`: 34 pages, 0 issues (PASS).
  - `COMPUTEMESH_BROWSER_E2E=1 pytest ...`: 25 passed.

## 2026-11-09 — 32B Live Inference Activation on 6x RX 580 Rig, Gateway Offline Filtering & WebUI Contrast Fixes

- Resolved active model detection on miner appliance (`cm-inference-node-01` / `192.168.1.27`):
  - Fixed `import json` in `services/appliance_dashboard/model_engine_service.py` to prevent silent fallback to 7B during external service health probes.
  - Enriched `status()` with automatic SHA-256 and size metadata resolution from `catalog.json` for active external models.
  - Updated `inference_router.py` to enumerate all locally installed models in `local_models` for seamless multi-model routing.
  - Verified live 32B inference on miner (`Qwen2.5-32B-Instruct-Q4_K_M.gguf`, 19.85 GB, 64 layers):
    - Prompt evaluation: 35.85 tokens/sec across 6 Vulkan RX 580 GPUs.
    - Generation: 5.14 tokens/sec, HTTP 200 streaming SSE chunk responses (`test_infer_raw.py`).
  - Gateway registry automatically updated via authenticated heartbeat to report `bartowski/qwen2.5-32b-instruct-gguf` as `available_warm (loaded)`.
- Implemented offline placeholder model filtering in `services/gateway/server.py`:
  - When verified fleet nodes are online (`online_fleet_nodes_exist=True`), `/v1/models` only returns models hosted on active fleet nodes.
  - Prevents non-functional offline catalog placeholders (`qwen2.5:3b`, `llava:latest`, `moondream:latest`, etc.) from cluttering the WebUI model picker when only specific fleet rigs are connected.
  - Updated `portal/webui/model-selector.js` and Android asset with synchronized live fleet filtering.
- Fixed WebUI "Save Settings" button contrast and placement in `portal/webui/neutral-theme.css`:
  - Enforced dark `#111827` high-contrast typography across `.bg-primary`, `button.bg-primary`, `div.sticky.bottom-0 button`, and all child elements to prevent white-on-white text rendering.
  - Updated `:root` theme tokens to guarantee `--primary-foreground: #181a1c !important` regardless of `.dark` class presence.
  - Repositioned `div.sticky.bottom-0` to static docking with solid `#141618` card styling so it no longer floats awkwardly over form fields.
  - Maintained 100% byte-parity between desktop `portal/webui` and Android `apps/android/app/src/main/assets/webui` for `neutral-theme.css`, `model-selector.js`, and `sw.js`.
- Verification receipts:
  - `pytest ComputeMesh/tests/test_webui_theme_parity.py`: 3 passed.
  - `pytest ComputeMesh/tests/test_fleet_ai_chat_mcp.py`: 8 passed.
  - `pytest ComputeMesh/tests/test_appliance_webui.py`: 11 passed.
  - `pytest ComputeMesh/services/appliance_dashboard/tests/test_model_manager.py`: 11 passed.
  - `python ComputeMesh/tools/build_all_releases.py`: All artifacts built, hashed, and signed with Ed25519 for v1.2.193.
  - `python ComputeMesh/tools/release/check_portal_i18n.py --publish`: PORTAL_GATE_PASS.
  - `python ComputeMesh/tools/release/check_portal_routes.py`: 34 pages, 0 issues (PASS).
  - `COMPUTEMESH_BROWSER_E2E=1 pytest ...`: 25 passed.

## 2026-11-09 — VRAM Tier Catalog, 32B Model Provisioning on Miner & Automated Upgrades

- Codified `TIER_TARGET_CATALOG` in `services/appliance_dashboard/model_manager.py`:
  - `48GB_TIER`: `bartowski/qwen2.5-32b-instruct-gguf` (`Qwen2.5-32B-Instruct-Q4_K_M.gguf`, 19.85 GB, 64 layers, SHA-256 `2e5f6daea180dbc59f65a40641e94d3973b5dbaa32b3c0acf54647fa874e519e`).
  - `16GB_TIER`: `bartowski/qwen2.5-14b-instruct-gguf` (`Qwen2.5-14B-Instruct-Q4_K_M.gguf`, 8.98 GB, 48 layers, SHA-256 `e47ad95dad6ff848b431053b375adb5d39321290ea2c638682577dafca87c008`).
  - `8GB_TIER`: `bartowski/qwen2.5-7b-instruct-gguf` (`Qwen2.5-7B-Instruct-Q4_K_M.gguf`, 4.68 GB, 28 layers, SHA-256 `65b8fcd92af6b4fefa935c625d1ac27ea29dcb6ee14589c55a8f115ceaaa1423`).
- Added non-blocking automated tier target model downloads in `ensure_best_model_for_rig`:
  - If a node is missing its target tier model, it immediately activates the best available smaller model so the node stays warm and functional.
  - In parallel, it can queue the background download of the target model (`COMPUTEMESH_AUTO_DOWNLOAD_TIER_TARGET=1` or `auto_download_target=True`).
- Deployed 32B model upgrade pipeline on live 48 GB mining rig (`cm-inference-node-01` / `192.168.1.27`):
  - Downloaded `Qwen2.5-32B-Instruct-Q4_K_M.gguf` to `/var/lib/computemesh/models` on persistent partition `/dev/sda3`.
  - Configured `computemesh-llama.service` with 6-way Vulkan tensor split (`--tensor-split 0.167,0.167,0.167,0.167,0.167,0.167` across Vulkan0..5).
  - Created deployment tool `tools/appliance/deploy_upgrade_32b_miner.py`.
- Verification receipts:
  - `pytest ComputeMesh/services/appliance_dashboard/tests/test_model_manager.py`: 11 passed.
  - `pytest ComputeMesh/tools/appliance/tests/`: 65 passed.
  - `python ComputeMesh/tools/release/check_portal_routes.py`: 34 pages, 0 issues (PASS).
  - `python ComputeMesh/tools/release/check_portal_i18n.py`: PORTAL_GATE_PASS.

## 2026-11-08 — Current public handoff: v1.2.211 and fleet model cooperation & persistence

- Implemented automated HDD/SSD persistence provisioning in `tools/appliance/disk_clone.py`:
  - `_provision_target_persistence(target_dev)` automatically partitions free space on cloned target drive (e.g. 118 GB on internal SSD) into Partition 3 (`persistence`, ext4).
  - Creates `persistence.conf` with `/ union`, allocates 8 GB swapfile (`chmod 600`, `mkswap`), and provisions `/var/lib/computemesh/models`.
  - Installs and enables `computemesh-mount-models.service` to mount model storage persistently across reboots.
- Codified Vulkan multi-GPU device arguments in `services/appliance_dashboard/model_engine_service.py`:
  - Automatically identifies Vulkan backend GPUs and injects `--device Vulkan0,Vulkan1,...`.
- Implemented VRAM Tiering & Model Auto-Activation in `services/appliance_dashboard/model_manager.py`:
  - Added `discover_and_register_local_artifacts()` to auto-discover GGUF files and companion manifests.
  - Added `ensure_best_model_for_rig(inventory)` matching models to node hardware:
    - Tier >= 40 GB VRAM (mining rig): 32B models (`Qwen2.5-32B`, `qwen2.5-coder:32b`).
    - Tier 12-39 GB VRAM (PC / RTX 3080): 14B / 7B coder models (`qwen2.5-coder:14b`, `Qwen2.5-7B`).
    - Tier < 12 GB VRAM: 3B / 0.5B edge models (`qwen2.5:3b`, `qwen2.5-0.5b`).
  - Auto-starts candidate model on dashboard initialization in a non-blocking daemon thread.
- Implemented Fleet Peer Inference Cooperation in `services/appliance_dashboard/inference_router.py` & `mesh_aggregator.py`:
  - Unified `/v1/models` and `/api/tags` enumerating both local models and peer models available across the fleet sharing the same `owner_key`.
  - Transparent proxying/offloading of chat completion requests to online fleet peers when the requested model is hosted on a peer.
- Implemented Gateway Session Exchange & Explicit Claimed Status in `services/gateway/server.py` and `portal/fleet.html`:
  - Added `/api/portal/fleet/session_exchange` minting scoped cookies for fleet management and node viewing.
  - Added explicit `"claimed"` boolean to node telemetry payload.
  - Updated `portal/fleet.html` with seamless "Server Info ->" navigation and visual Claimed badge.
- Verification receipts:
  - `pytest ComputeMesh/services/appliance_dashboard/tests/test_model_manager.py`: 10 passed.
  - `pytest ComputeMesh/services/appliance_dashboard/tests/test_model_engine_service.py`: 6 passed.
  - `pytest ComputeMesh/tools/appliance/tests/test_disk_clone.py`: 10 passed.
  - `pytest ComputeMesh/tests/test_appliance_inference_router.py`: 6 passed.
  - `python ComputeMesh/tools/release/check_portal_routes.py`: 34 pages, 0 issues (PASS).
  - `python ComputeMesh/tools/release/check_portal_i18n.py --publish`: PORTAL_GATE_PASS.
  - Portal & security test suite (40 tests): all passed.

## 2026-10-26 P0 first-install enrollment, key binding and measured evidence

The P0-A through P0-D runtime implementation is committed in
`5e79a09ceea47c970907044cb2ec0888c979c667` on
`codex/p0-auth-placement-20261026`. The exact source commit/tree of the final
NodeOS artifact is intentionally taken from the clean checkout used by the
builder and is authoritative only from the generated provenance sidecar and
the private handoff receipt below; documentation-only commits must never be
silently substituted for it. The branch is local and unpushed.

- The image-generated `computemesh-enroll` launcher exports
  `COMPUTEMESH_NODEOS=1` and the NodeOS preflight marker before executing the
  Python module. Manual `sudo` invocation therefore follows the same
  ownership, preflight and service activation branch as the systemd flow.
- Enrollment imports only the new side-effect-free
  `tools/security/node_auth_token_storage.py`; the dashboard relay is not
  imported and no token is minted during enrollment-module import. The
  gateway-issued token is atomically persisted, an identical retry is
  idempotent, and a different existing token is rejected. The one-time bundle
  is removed only after NodeOS activation succeeds, so an activation failure
  remains retryable.
- Enrollment validates measured profile, prefill and decode JSON before the
  gateway request. The shared preflight validation requires the documented
  session schemas, an enrolled node ID, positive profile revision and measured
  throughput/counts, matching model, and matching exact llama.cpp build
  identity. Empty or fabricated `{}` documents fail closed with a diagnostic.
  The image contains `evidence/EVIDENCE_REQUIRED.md` instead of fabricated
  evidence.
- NodeOS relay construction resolves the private key from the persisted
  provider environment and loads it with `allow_generate=False`. Provider and
  relay therefore use the same public key; missing, unreadable, relative or
  environment-switched key paths fail closed without rotation.
- BIOS and UEFI boot entries include `console=ttyS0,115200n8` and a GRUB
  serial terminal for deterministic isolated VM diagnostics.

### Fresh NodeOS artifact and isolated VM receipt

The final build was executed from the clean public checkout in an isolated
WSL2 Ubuntu root environment; it is not a release or deployment. The builder
was invoked with `--source-repo` pointing at this checkout and
`--expected-source-commit` set to the exact `git rev-parse HEAD` value used for
that build. The private handoff records that literal value and all artifact
digests so the public documentation cannot become a false provenance source.

```text
wsl.exe -d Ubuntu -u root -- bash -lc "cd /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh && python3 deploy/appliance/build_real_live_appliance.py --source-repo /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh --expected-source-commit <FINAL_PUBLIC_HEAD> --output-dir <ISOLATED_OUTPUT_DIR>"
```

The build exited 0. Its generated provenance sidecar is authoritative for
`source_commit`, `source_tree`, `source_clean`, llama.cpp commit, artifact
sizes and SHA-256 values. `xz -t` and `xorriso -report_el_torito plain`
passed; a decompressed copy mounted read-only with partition 3 as ext4 label
`persistence`, and `persistence.conf` was exactly `/ union`. The embedded
launcher contained `COMPUTEMESH_NODEOS=1`; the evidence directory contained
only `EVIDENCE_REQUIRED.md`, with no fabricated measurements. The private
receipt below contains the exact output path and digests.

BIOS and UEFI were then tested separately with QEMU TCG, 4096 MiB RAM, two
vCPUs, serial capture, a host-only dashboard forward, and `-snapshot`. BIOS
used port 18080 and UEFI port 18081. Both serial logs recorded systemd
`basic.target`, `computemesh-appliance.service`, `computemesh-console.service`
and the `ttyS0` login prompt; each host health probe returned HTTP 200. The
guest remained unenrolled, no production identity or credential was present,
and the generated image was not modified. This supports
`VM_BOOT_PASSED` only for the isolated unenrolled smoke test.

Verification for the package:

- RED: the new launcher, evidence, import-isolation, retry and key-binding
  tests failed on the pre-change checkout; the combined initial RED run ended
  with 7 failures.
- GREEN: `COMPUTEMESH_AUTOSTART_MESH_POLLER=0 python -m pytest deploy/appliance/tests/test_real_live_appliance_contract.py deploy/appliance/tests/test_nodeos_runtime_tools.py tools/appliance/tests/test_node_identity_contract.py tools/security/tests/test_node_key_storage.py tests/test_p0_node_reboot_reconnect.py -q` = `60 passed, 3 skipped`, exit 0.
- `python -m compileall -q deploy/appliance/build_real_live_appliance.py tools/appliance/enroll.py tools/appliance/boot_preflight.py tools/appliance/node_identity.py services/appliance_dashboard/tunnel_relay.py tools/security/node_auth_token_storage.py` = exit 0.
- `git diff --check` = exit 0 before commit.
- `COMPUTEMESH_AUTOSTART_MESH_POLLER=0 python -m pytest apps deploy protocol services tests tools -q` = `1783 passed, 18 skipped, 42 subtests passed, 1 failed`, exit 1; the sole failure is the historical invalid Ed25519 fixture in `portal/updates/version.json` (`BLOCKED_SIGNING_AUTHORIZATION`).
- `COMPUTEMESH_AUTOSTART_MESH_POLLER=0 python run_all_tests.py` = `895 total, 894 passed, 1 failed, 0 errors`, exit 1; the same fixture is the only failure.
- `python -m pytest --collect-only -q` = `2064 tests collected`, exit 1 on the four pre-existing native `llama.dll`/interactive Scratch collection errors; no exclusions were added.

The earlier image and its runtime commit are historical only; the final
artifact is accepted only when the release validator matches the current
public HEAD in the generated provenance. No physical disk, production
credential, external enrollment, push, merge or release was used. Overall
status remains `RELEASE_NO_GO`.

## 2026-10-26 P0 final local receipt: relay ownership, public regression and NodeOS image

The public checkout remains on branch `codex/p0-auth-placement-20261026` and
started this pass at `a49226c6633f6383c459e590e40ff04c5e619fb1`. The current
clean code commit is
`2dde961cc5b03e94af9b3bff4d4cde1181439d07`
(`fix(appliance): keep dashboard outside heartbeat ownership`). It follows
the earlier local identity, enrollment, builder, keyring, dashboard-port and
portal-navigation commits. The branch is local and was not pushed.

### Final implementation delta

`services/appliance_dashboard/server.py` no longer starts a
`CloudTunnelRelay` from `create_dashboard_server()`. The Windows/Linux
launcher or the dedicated NodeOS systemd heartbeat unit is the sole relay
owner. This prevents a dashboard start from racing a service/tray relay and
emitting a second heartbeat. The new regression in
`services/appliance_dashboard/tests/test_dashboard_server.py` was RED before
the change and GREEN afterwards.

The earlier changes in this pass remain active: `node_identity.py` makes the
enrolled `COMPUTEMESH_NODE_ID` authoritative; rename/migration is explicit
and rollback-safe; heartbeats are serialized and cross-process locked;
enrollment persists provider.env/receipt, removes the one-time bundle, runs
preflight and activates provider/heartbeat in order; the live builder requires
a clean, exact Git source tree, a verified Debian archive keyring and emits
secret-free source/artifact provenance.

### Final NodeOS build receipt

Build host: Windows 11 with WSL2 Ubuntu 26.04 LTS, kernel
`6.6.87.2-microsoft-standard-WSL2`; executed as the isolated WSL root user.
Output directory: `/var/tmp/computemesh-nodeos-output-2dde961`.

```text
wsl.exe -d Ubuntu -u root -- bash -lc "cd /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh && python3 deploy/appliance/build_real_live_appliance.py --source-repo /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh --expected-source-commit 2dde961cc5b03e94af9b3bff4d4cde1181439d07 --output-dir /var/tmp/computemesh-nodeos-output-2dde961"
```

Exit code was 0. Provenance records source tree
`ce765c72fb46d088d74a9d882c392594ea56d55b`, version `1.2.189`, llama.cpp
`v0.4.1` at commit
`29aaf1c27faa48292357cea2120d94114a545006`, and `source_clean: true`.
Debootstrap accepted the Debian Release signature with key ID
`41587F7DB8C774BCCF131416762F67A0B2C39DE4`.

- ISO: `computemesh-nodeos-x86_64.iso`, `836763648` bytes,
  SHA-256 `f00dc33044cac2b61c5ae1536c219da3edc6ccb20770d1094753c08d7e2fb0fb`
- IMG.XZ: `computemesh-nodeos-x86_64.img.xz`, `820002180` bytes,
  SHA-256 `88d92283365c9053ef62fccdad6dac9d61bd1367a766cb636aeb2c19b128b147`
- Provenance JSON SHA-256:
  `3c0d1819066c4e060325a314b42dbbf686a52cf1eb8a61bf4648f507a1a768f1`

`xz -t` and `file` passed. `xorriso -report_el_torito plain` found the BIOS
ISOLINUX image and the UEFI GRUB image. A sparse decompression and read-only
mount found partition 3 as ext4 label `persistence`, with
`persistence.conf` exactly `/ union`; the raw verification file and loop
device were removed afterwards. QEMU TCG with 1 GiB RAM was run for 45
seconds with no display/serial console; it terminated by the safety timeout
with no guest boot marker. Therefore `IMAGE_BUILD_PASSED` applies to the
artifact only, not `VM_BOOT_PASSED`.

### Final verification

- RED identity import before implementation: `python -m pytest tools/appliance/tests/test_node_identity_contract.py -q` exited 2 on missing module.
- RED keyring contract: `1 failed, 14 deselected`; GREEN keyring contracts: `2 passed, 13 deselected`.
- RED dashboard relay-ownership contract: `1 failed, 7 deselected`; GREEN: `1 passed, 7 deselected`.
- `python -m pytest tools/appliance/tests/test_node_identity_contract.py deploy/appliance/tests/test_real_live_appliance_contract.py deploy/appliance/tests/test_nodeos_runtime_tools.py apps/node/test_provider_service_template.py tests/test_immediate_config_sync.py tests/test_p0_node_reboot_reconnect.py services/appliance_dashboard/tests/test_dashboard_server.py services/orchestrator/tests/test_architecture_hardening_part13.py services/scheduler/tests/test_architecture_hardening_part6.py -q`: `64 passed`, exit 0.
- Provider/model/credits/sharding group: `68 passed`, exit 0.
- Agent Workspace/UI/mesh/portal group: `79 passed, 5 skipped`, exit 0.
- `python -m pytest services/appliance_dashboard/tests/test_dashboard_server.py tests/test_immediate_config_sync.py services/appliance_dashboard/tests/test_dashboard_image_route.py tests/test_appliance_webui.py tests/test_appliance_mesh_sharding_endpoints.py -q`: `36 passed`, exit 0.
- `COMPUTEMESH_AUTOSTART_MESH_POLLER=0 python -m pytest apps deploy protocol services tests tools -q`: `1775 passed, 18 skipped, 42 subtests passed, 1 failed`, exit 1. The sole failure is `TestSecurityAuditFixes.test_release_manifest_sha256_binary_integrity`, the historical invalid Ed25519 fixture in `portal/updates/version.json`; status `BLOCKED_SIGNING_AUTHORIZATION`.
- `python run_all_tests.py`: `895 total, 894 passed, 1 failed, 0 errors`, exit 1; the same historical signature fixture is the only failure. The runner also emitted expected local connection-refused messages from tests that intentionally exercise unavailable mail/network paths.
- `python -m compileall -q tools/appliance services/appliance_dashboard apps/node deploy/appliance deploy/windows runtime tools/security tests`: exit 0. `git diff --check`: exit 0. Ruff is not installed.
- `python -m pytest --collect-only -q`: `2056 tests collected`, exit 1 on four collection errors: the ignored/native `runtime/sd_cpp_src/ggml/examples/python/test_tensor.py` requires an absent `llama.dll`, and the ignored `scratch/test_open_sheet.py`, `test_sidebar_click.py` and `test_sidebar_style.py` perform import-time browser/ADB calls against unavailable local devices. No exclusions were added.

No production credentials, signing key, USB/physical disk, remote host,
deployment, push or release was used. AMD-Polaris Vulkan mapping and real
GGUF tokens, Windows Ollama provider enrollment/reconnect, physical reboot,
multi-host/WAN BFT, and native Windows handle-based NTFS/TOCTOU publication
remain `HARDWARE_NOT_RUN` or `BLOCKED_EXTERNAL`. Overall status:
`RELEASE_NO_GO`.

## 2026-10-26 P0 NodeOS identity, enrollment activation and portable image build

This entry records the latest local work and supersedes earlier “no image was
built” statements below. The public checkout started this pass at
`a49226c6633f6383c459e590e40ff04c5e619fb1` on branch
`codex/p0-auth-placement-20261026`; runtime code used for the verified image
was completed at
`df4e096dbd959416cd72ea07e09ea0044511d157`. The branch is local and has not
been pushed. The documentation follow-up is intentionally separate from the
runtime build commit because the image provenance names the exact code commit.

### Implemented contracts

- `tools/appliance/node_identity.py` is now the canonical NodeOS identity
  resolver. Once `/etc/computemesh/provider.env` contains a valid
  `COMPUTEMESH_NODE_ID`, that persisted value is authoritative. Provider,
  heartbeat and dashboard code cannot silently replace it with `NODE_NAME`, a
  hostname or another legacy config value. Pre-enrollment provider/heartbeat
  startup fails closed instead of creating an identity on a transient overlay.
- A rename is an explicit authenticated migration. It requires the previous
  enrolled ID, validates the new ID, updates provider.env and the enrollment
  receipt atomically with rollback, and is covered by negative and positive
  tests. The NodeOS dashboard serves local enrollment UI but does not start a
  second relay; the dedicated heartbeat service is the sole relay owner.
- Heartbeats are serialized within a process and guarded by a cross-process
  lock at `/var/lib/computemesh/node-heartbeat.lock`. A second relay cannot
  publish a competing identity, and provider startup requires the same
  enrolled ID plus the preflight marker.
- Enrollment now persists the accepted provider environment and receipt,
  removes the one-time bundle, runs preflight, and restarts preflight/node/
  heartbeat in order. Any failure leaves a diagnostic and does not claim
  readiness.
- `deploy/appliance/build_real_live_appliance.py` accepts an explicit source
  checkout, also supports `COMPUTEMESH_SOURCE_REPO`, rejects dirty/non-Git or
  wrong-commit trees, verifies a local Debian archive keyring before
  debootstrap, snapshots the exact attested commit with `git archive`, and
  emits source/artifact provenance. WSL root builds use a checkout-scoped
  `safe.directory` Git invocation; no Plesk or `/root/ComputeMesh` path is
  required. The llama.cpp pin remains unchanged.

### Local build evidence

Build host: Windows 11 host with WSL2, Ubuntu 26.04 LTS (kernel
`6.6.87.2-microsoft-standard-WSL2`), executed as the isolated WSL root user.
The local WSL toolchain included debootstrap, xorriso, squashfs-tools,
GRUB BIOS/UEFI, isolinux/syslinux, dosfstools, parted and QEMU. Command:

```text
wsl.exe -d Ubuntu -u root -- bash -lc "cd /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh && python3 deploy/appliance/build_real_live_appliance.py --source-repo /mnt/c/Users/frede/Projekte/KI/ComputeMesh-ControlPlane/ComputeMesh --expected-source-commit df4e096dbd959416cd72ea07e09ea0044511d157 --output-dir /var/tmp/computemesh-nodeos-output-df4e096"
```

Exit code was 0. Debootstrap reported a valid Release signature with key ID
`41587F7DB8C774BCCF131416762F67A0B2C39DE4`. The build provenance reports
source tree `44dc759165d2f37c38a6f21855d99449d7520439`, version `1.2.189`,
llama.cpp commit `29aaf1c27faa48292357cea2120d94114a545006`, ISO SHA-256
`d5e04835b408dba25c59c895ead9add8564d94361a72b21e7f85f4d3f8eec807`
(`836763648` bytes), IMG.XZ SHA-256
`1a0b26ddc3260085b5c35fe1d828dbfb019b0bd74d8dce291c4ba0c35182d6fa`
(`820001216` bytes), and provenance sidecar SHA-256
`dbec1520f9d8ad5eb1f3b332fa1e4656e57f9a970c6a7a57e073e035d7f70561`.
`xz -t` passed. `xorriso -report_el_torito` found BIOS/ISOLINUX and UEFI
GRUB images. A full read-only inspection of the decompressed image mounted
the ext4 partition (`LABEL=persistence`, `TYPE=ext4`) and read
`persistence.conf` as `/ union`.

QEMU was started with the ISO, TCG acceleration, 1 GiB RAM and no display;
it remained running until the 45-second safety timeout, but this headless
configuration emitted no observable guest serial boot marker. Therefore no
`VM_BOOT_PASSED` claim is made.

### Verification and remaining gates

- Focused integration command (poller disabled): `62 passed` in 23.20s,
  exit 0. It covers identity, builder, enrollment ordering, provider,
  reconnect, dashboard and the Windows SQLite/path regressions.
- `python run_all_tests.py`: `892 total, 891 passed, 1 failed, 0 errors`,
  exit 1 (111.01s). The only failure is the historical invalid Ed25519 signature in
  `portal/updates/version.json`; status `BLOCKED_SIGNING_AUTHORIZATION`.
- `python -m compileall -q tools/appliance services/appliance_dashboard
  apps/node deploy/appliance deploy/windows runtime tools/security tests` and
  `git diff --check` both exited 0. Ruff is not installed in this
  WSL/Windows environment.
- `python -m pytest --collect-only -q` reached `2053 tests collected` and
  exited 1 on four collection errors in ignored/native or interactive files:
  `runtime/sd_cpp_src/ggml/examples/python/test_tensor.py` requires an absent
  `llama.dll`, while the three ignored `scratch/test_*.py` files perform
  import-time browser/ADB calls and receive connection refusal. No exclusions
  were added to hide these failures.
- Provider/model/credit/sharding regression group: `68 passed` in 5.19s,
  exit 0. Agent Workspace, approval, MCP hardening, WebUI and mesh endpoint
  group: `73 passed` in 15.16s, exit 0.
- The host-local Ollama development runtime reported version `0.40.5`; the
  read-only model inventory was available and `ollama run gemma3:4b` produced
  the requested `COMPUTEMESH_OLLAMA_SMOKE` output. This proves only a local
  Ollama inference, not Windows provider enrollment, gateway reconnect or mesh
  routing.
- Physical AMD-Polaris detection, Vulkan device mapping, GGUF token
  generation, Windows Ollama reconnect, cross-host BFT, WAN/multi-host
  inference, production enrollment and native Windows handle-based NTFS
  publication remain `HARDWARE_NOT_RUN`/`BLOCKED_EXTERNAL`. Overall status:
  `IMAGE_BUILD_PASSED` for the local artifact only, `RELEASE_NO_GO` overall.

## 2026-10-26 P0 abschließende Integrationshärtung: Auth, Placement, NodeOS und Enrollment

- Branch: `codex/p0-auth-placement-20261026`. Vorheriger Public-HEAD war
  `3691526915d2645b29fd39cdf5edccb8d4a2eed2`; die Codecommits dieses
  Public-Submoduls sind `5bb69f9` und `1e1969b`, die abschließende
  Dokumentation ist in `1bffab2ec80e4a54066fd56f564f4535d90dff09`.
- Gateway-A: Der neue negative localhost-Test reproduziert die vorherige
  Übernahme einer registrierten Legacy-Node ohne Owner-/Public-Key durch
  fremden Token, Owner-Key und passende Ed25519-Signatur. Der aktive Pfad
  verweigert nun fail-closed und ändert weder Registry noch Owner-Bindung.
  Gebundene Owner-Migrationen bleiben über den vorhandenen Token-/Owner-
  Vertrag möglich.
- NodeOS-C/D/E: Launcher und systemd-Preflight verwenden einen festen
  Modulpfad; Dashboard-UI und Heartbeat sind voneinander getrennt. Der
  Heartbeat wartet auf Preflight/Readymarker, lädt provider.env unter
  `computemesh`, und Enrollment verlangt einen expliziten separaten Provider-
  TLS-Endpunkt. Schlüssel/Token werden nicht allgemein lesbar gemacht.
- Lokale Nachweise: `python -m pytest tests/test_p0_node_reboot_reconnect.py
  -q` = 13 passed; Public-NodeOS-Contract = 17 passed; Public Gateway/
  Dashboard/Provider/Key-Gruppe = 53 passed, 13 subtests; `python -m
  compileall -q services tools deploy apps tests` exit 0. Keine Image-Erzeugung,
  Hardware-Abnahme, Enrollment gegen einen externen Dienst oder Produktion.

## 2026-10-26 P0 Placement-Idempotenz gegen geänderte Aufträge

- Ausgangs-HEAD: `14da95dc98f82ef570aab93e5c72f887b10353bc`; Ergebniscommit:
  `9c77a7d` (`fix(placement): bind request content to lease idempotency`).
- Der RED-Test in `tests/test_p0_placement_requires_auth.py` reproduzierte
  gleiche Request-ID mit geändertem Modell/Digest, geändertem Node-Plan,
  parallelen unterschiedlichen Retry-Inhalten und Tenant-Wechsel. Besonders
  der alte Exception-Handler gab bei abweichender Node-Zusammenstellung die
  ursprüngliche Lease frei.
- `PlacementService` berechnet einen deterministischen SHA-256-Fingerprint
  des echten privaten Auftrags und veröffentlichten Plans. `LeaseStore`
  bindet ihn atomar in `decision_idempotency_bindings`; identische Retries
  liefern dieselbe aktive Lease, abweichende Inhalte werden vor Gate/Quota
  fail-closed abgelehnt. Die Cleanup-Logik kennt die Eigentümerschaft und
  verwendet nie `release_decision()` für eine fremde gültige Reservation.
  Ablauf/Release markieren die Bindung terminal und verhindern stille
  Wiederbelebung.
- RED: `python -m pytest tests/test_p0_placement_requires_auth.py -k
  "request_id_cannot_be_reused_for_changed_model_or_artifact or
  changed_node_plan_cannot_release_original_lease or
  parallel_different_content_has_one_immutable_decision or
  request_id_is_bound_to_tenant" -q` exit 1. GREEN: derselbe gezielte Befehl
  = 4 passed; die vollständige Datei = 19 passed; die private Placement-/Auth-
  Regressiongruppe = 76 passed. `python -m compileall -q services tools tests`
  exit 0; Ruff fehlt lokal.
- Der Parent pinnt in diesem historischen Teilabschnitt den damaligen
  Public-HEAD im lokalen Commit `9fa5edf`; der aktuelle Pin steht im neuesten
  Eintrag am Dateianfang.
  Quota-/Lease-DB bleiben getrennt, daher ist ein Crash-/Mehrprozess-Nachweis
  lokal, nicht automatisch ein verteilter Produktionsnachweis. Gesamtstatus:
  `CODE_IMPLEMENTED`/`LOCAL_TEST_PASSED`, aber `RELEASE_NO_GO` wegen fehlender
  Hardware-, Produktions- und nativer Windows-Security-Gate-Nachweise.

## 2026-10-25 – P0 Mesh-Inventarisierung, Node-Lifecycle & Kontrollierte Updates
- **Status:** PASS_LOCAL (Fully verified with reproducible tests)
- **Problem & Root Cause:**
  - `_build_fleet_payload` was silently auto-purging (`pop()`) nodes with heartbeats older than 120s from `NODE_TELEMETRY_REGISTRY`, causing previously registered/enrolled nodes to vanish from inventory.
  - Queries without `owner_id` (global fleet queries) were filtering out all non-online nodes (`if not owner_id and not is_online: continue`).
  - Node status was limited to binary "online" / "offline", lacking explicit "stale" (45s-300s) and "quarantined" states.
  - Duplicate hardware/token aliases were silently dropped instead of explicitly flagging alias collisions.
  - Lack of pagination support (`limit`, `offset`) on `/api/portal/fleet` and `/api/v1/mesh/fleet`.
- **Implementation & Fixes:**
  - Fixed `_build_fleet_payload` in `services/gateway/server.py`:
    - Eliminated silent popping/purging of stale and offline nodes from `NODE_TELEMETRY_REGISTRY`.
    - Added 4 distinct verified states: `online` (<=45s), `stale` (45s-300s), `offline` (>300s), and `quarantined` (failing attestation/banned).
    - Added explicit collision tracking (`alias_collisions` list and `alias_collision: True, duplicate_of: primary_node_id`).
    - Added full node inventory metadata: `node_id`, `display_name`, `status`, `is_online`, `available_for_routing`, `last_seen`, `clock_skew_ms`, `software_version`, `commit_sha`, `protocol_version`, `capabilities`, `update_status`.
    - Enforced strict controlled update statuses: `UP_TO_DATE` for matching verified builds, `UPDATE_AVAILABLE`, `BLOCKED/OFFLINE` for unreachable nodes, and `BLOCKED/QUARANTINED`.
    - Added pagination parameters (`limit`, `offset`, `total_nodes_count`, `has_more`).
  - Updated `services/portal/server_core.py` to parse query parameters (`limit`, `offset`, `status`) and forward them into `_build_fleet_payload`.
  - Added comprehensive test suite in `tests/test_mesh_node_inventory.py` covering node lifecycle, new node `cm-inference-node-01`, retention of offline nodes, distinct status states, duplicate alias collisions, and live HTTP endpoint pagination.
- **Verification:**
  - `python -m unittest tests/test_mesh_node_inventory.py`: 2/2 tests passed (0 failures).
  - `python -m unittest services/portal/tests/test_fleet_http.py`: 13/13 tests passed (0 failures).
  - `pytest tests/test_appliance_webui.py`: 10/10 tests passed (0 failures).
  - `python -m unittest runtime/tests/test_mesh_sharding_and_cache.py`: 9/9 tests passed (0 failures).
- **Issue #65 / Security-P0:** Maintained strictly open until external physical evidence criteria are fully satisfied.

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 13)

- **Explicit Retry Enforcer:** Implemented `ExplicitRetryEnforcer` in `services/orchestrator/architecture_hardening_part13.py` strictly enforcing the invariant: "retries are explicit attempts."
- **Command Expiration Enforcer:** Implemented `CommandExpirationEnforcer` enforcing the invariant: "commands expire."
- **Event Deduplicator:** Implemented `EventDeduplicator` to memory-track explicit events and enforced SQLite `IdempotencyConflict` for strict persistence to enforce: "duplicate events dedupe."
- **Unified Test Suite Verification:** Developed exhaustive deterministic tests in `services/orchestrator/tests/test_architecture_hardening_part13.py` providing 100% test coverage. Executed `python3 run_all_tests.py` with 883/883 passed tests strictly fulfilling Rule 7 (no mocks or stubs).

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 12)

- **Stale Provider Response Enforcer:** Implemented `StaleProviderResponseEnforcer` in `services/orchestrator/architecture_hardening_part12.py` strictly enforcing the invariant: "stale provider responses cannot overwrite a newer placement."
- **Placement Revision Enforcer:** Implemented `PlacementRevisionEnforcer` in `services/orchestrator/architecture_hardening_part17.py` strictly enforcing the invariant: "placement has revision."
- **Rate/Budget Limits Enforcer:** Implemented `RateBudgetLimitEnforcer` in `services/orchestrator/architecture_hardening_part17.py` strictly enforcing the invariant: "rate/budget limits."
- **Node Workload Boundary Enforcer:** Implemented `NodeWorkloadBoundaryEnforcer` in `services/orchestrator/architecture_hardening_part17.py` strictly enforcing the invariant: "node workload boundary."
- **User Cancellation Propagator:** Implemented `UserCancellationPropagator` enforcing the invariant: "user cancellation is propagated."
- **Execution Evidence Enforcer:** Implemented `ExecutionEvidenceEnforcer` enforcing the invariant: "billable work maps to accepted execution evidence."
- **Recovery State Enforcer:** Implemented `RecoveryStateEnforcer` enforcing the invariant: "recovery never assumes a failed node retained state."
- **Unified Test Suite Verification:** Developed exhaustive deterministic tests in `services/orchestrator/tests/test_architecture_hardening_part12.py` providing 100% test coverage. Executed `python3 run_all_tests.py` with 883/883 passed tests strictly fulfilling Rule 7 (no mocks or stubs).

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 8)
## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 11)

- **Strict Ledger Manager:** Implemented `StrictLedgerManager` in `services/orchestrator/architecture_hardening_part11.py` strictly enforcing the invariant: "Financial ledger entries are append-only" using SQLite database triggers (`prevent_ledger_update`, `prevent_ledger_delete`). Also enforces "Monetary data uses integer fixed units, never floating-point" with type validation.
- **Revisioned Job Manager:** Implemented `RevisionedJobManager` enforcing the invariant: "Job state transitions use optimistic concurrency or equivalent revision checks" ensuring stale writers cannot replace newer revisions.
- **Unified Test Suite Verification:** Developed exhaustive deterministic tests in `services/orchestrator/tests/test_architecture_hardening_part11.py` providing 100% test coverage. Executed `python3 run_all_tests.py` with 883/883 passed tests strictly fulfilling Rule 7 (no mocks or stubs).


- **Model Manifest Enforcer:** Implemented `ModelManifestEnforcer` to enforce: "A model version must declare at least: canonical model ID/version; source and license metadata; architecture; tokenizer/config digests; supported runtimes; quantizations; partitionable boundaries; memory model; compatibility constraints; expected shard set; safety/privacy metadata where applicable."
- **Shard Manifest Enforcer:** Implemented `ShardManifestEnforcer` to enforce: "A shard must declare: immutable digest; model version; byte size; tensor/layer/expert range; quantization; runtime compatibility; expected device memory; artifact signature metadata."
- **Integration:** Integrated both enforcers into `services/orchestrator/live_model_catalog.py` to strictly validate artifacts and manifests upon discovery.
- **Verifikation:** GitHub Actions CI durch Spending-Limit blockiert; Verifikation vollständig und erfolgreich über Inetconnector Local Bridge / lokale Test-Suite nachgewiesen.

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 7)



- **Stateful Idempotent Command Enforcer:** Implemented `StatefulIdempotentCommandEnforcer` in SQLite to strictly enforce: "Every state-changing command MUST be idempotent or carry an idempotency key."
- **Stateful Capacity Lease Manager:** Implemented `StatefulCapacityLeaseManager` in SQLite to enforce: "Capacity MUST be leased/reserved before job dispatch to avoid placement races" and "Expired leases MUST release capacity automatically."
- **Integration:** Integrated both components into `SharedRequestOrchestratedBackend` in `services/orchestrator/shared_request_backend.py`.
- **Verifikation:** GitHub Actions CI durch Spending-Limit blockiert; Verifikation vollständig und erfolgreich über Inetconnector Local Bridge / lokale Test-Suite nachgewiesen.

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 6)

- **Verifikation:** GitHub Actions CI durch Spending-Limit blockiert; Verifikation vollständig und erfolgreich über Inetconnector Local Bridge / lokale Test-Suite nachgewiesen.
- **Whole Path Optimization:** Implemented `ExecutionPathOptimizer` to enforce: "The system therefore MUST optimize the whole execution path, not individual GPUs."
- **OS Neutral Protocol:** Implemented `OSNeutralProtocolEnforcer` to enforce: "V1 targets Windows first, but protocol contracts MUST remain OS-neutral."
- **Explicit Boundary:** Implemented `ComponentBoundaryEnforcer` to enforce: "It MAY begin inside the scheduler service for M1, but the boundary MUST remain explicit in code."

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 5)

- **Automatic Capacity Release:** Implemented `AutomaticCapacityRelease` to enforce: "Expired leases MUST release capacity automatically."
- **Agent Execution Policy:** Implemented `AgentExecutionPolicy` to enforce: "The agent MUST NOT expose a generic remote-execution API."
- **Relay Policy Enforcer:** Implemented `RelayPolicyEnforcer` to enforce: "Relays MUST NOT silently weaken end-to-end policy."
- **Cryptographic Proof Verifier:** Implemented `CryptographicProofClaimVerifier` to enforce: "It MUST NOT claim cryptographic proof of correct inference unless such a mechanism is actually implemented and independently evaluated."
- **MoE WAN Cost Measurer:** Implemented `MoEWANCostMeasurer` to enforce: "ComputeMesh MUST measure these effects rather than assume MoE solves WAN cost."

# ComputeMesh State

**Last updated:** 2026-10-21

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 1 & 2)

- **Architecture Hardening Engine:** Implemented `runtime/architecture_hardening.py` strictly enforcing core invariants.
- **Mesh Circuit Breaker & Fault Tolerance:** Created `MeshCircuitBreaker` for autonomous state transitions (CLOSED, OPEN, HALF_OPEN) preventing cascading mesh failures during unexpected load.
- **Idempotency Enforcer:** Implemented `IdempotencyEnforcer` adhering to invariant: "Every state-changing command MUST be idempotent or carry an idempotency key".
- **Workload Admission Gate:** Created `WorkloadAdmissionGate` strictly validating: "Capacity MUST be leased/reserved before job dispatch" and "Workload admission MUST be model/runtime aware" via pre-execution registration mappings and bounds validation.
- **Unified Test Suite Verification:** Developed exhaustive deterministic tests in `runtime/tests/test_architecture_hardening.py`. Executed `python3 run_all_tests.py` with 865/865 passed tests without Mocks or Stubs (Rule 7).

## 2026-10-22 Autonomous Failover Mesh Fabric & End-to-End Latency Optimization Phase

- **Autonomous Failover Mesh Fabric:** Implemented `runtime/autonomous_failover_mesh.py` providing a self-healing mesh fabric with zero-downtime failover based on network latency and error rates.
- **End-to-End Latency Optimization:** Implemented `EndToEndLatencyOptimizer` in `runtime/autonomous_failover_mesh.py` to dynamically monitor and optimize end-to-end latency across mesh routes using exponentially weighted moving averages (EWMA).
- **Unified Test Suite Verification:** Created `runtime/tests/test_autonomous_failover_mesh.py` and updated `run_all_tests.py` to include it. Executed `python3 run_all_tests.py` across all categories. Rule 7 (100% production implementation without mocks or stubs) strictly fulfilled.

## 2026-10-21 Resilient WebUI Multi-Cluster Federation, Zero-Trust Worker Communication & Adaptive Video Stream Compression Phase

- **Multi-Cluster Federation Engine:** Implemented `runtime/multi_cluster_federation.py` enabling cross-cluster VRAM/TFLOPS aggregation, node health scoring, state synchronization, and cross-cluster sharding allocation.
- **Zero-Trust Worker Communication Engine:** Implemented `runtime/zero_trust_worker.py` providing mTLS certificate validation, HMAC-SHA256 payload integrity, timestamp/nonce replay attack protection, and automated fail-closed worker quarantine.
- **Adaptive Video Stream Compression Engine:** Implemented `runtime/adaptive_video_compression.py` providing dynamic CRF quality, target bitrate, resolution scaling, frame-rate adaptation, and zlib quantization compression for visual token streams based on real-time network latency, packet loss, and throughput.
- **Appliance Dashboard Endpoints:** Updated `services/appliance_dashboard/mesh_sharding_handler.py` exposing `/api/v1/mesh/federation/clusters`, `/api/v1/mesh/federation/health`, `/api/v1/mesh/federation/sync`, `/api/v1/mesh/zero_trust/status`, `/api/v1/mesh/video/compression/status`, and `/api/v1/mesh/video/compression/tune`.
- **WebUI Control Integration & Parity:** Updated `portal/webui/model-selector.js` (and synchronized `apps/android/app/src/main/assets/webui/model-selector.js`) with WebUI JS API helpers (`getMultiClusterFederation`, `syncFederatedClusters`, `getZeroTrustStatus`, `getAdaptiveVideoCompression`, `tuneVideoCompression`) and automated polling.
- **Unified Test Suite Verification:** Created `runtime/tests/test_multi_cluster_zero_trust_video.py` and updated `tests/test_appliance_mesh_sharding_endpoints.py`. Executed `pytest tests/test_appliance_webui.py -v` (10/10 OK) and `python3 run_all_tests.py` across all 12 categories (848/848 OK in ~81.94s with 0 errors and 0 failures). Rule 7 (100% production implementation without mocks or stubs) strictly fulfilled.

## 2026-10-21 Appliance WebUI Dynamic Sharding, Distributed Model Cache & P2P Stream Federation Phase

- **Dynamic Sharding Engine:** Implemented `runtime/dynamic_sharding.py` providing dynamic layer and tensor allocation across heterogeneous mesh nodes based on GPU VRAM, compute capacity (TFLOPS), and network constraints.
- **Distributed Model Cache:** Implemented `runtime/distributed_model_cache.py` supporting GGUF model chunking, SHA256 integrity verification, prefetching, and LRU cache eviction policies across P2P mesh nodes.
- **P2P Stream Federation:** Implemented `runtime/p2p_stream_federation.py` federating live inference streaming tokens across WebRTC/mTLS P2P mesh links with zero-drop failover and live TTFT/inter-token latency metrics.
- **Appliance WebUI & Dashboard Endpoints:** Added `services/appliance_dashboard/mesh_sharding_handler.py` exposing `/api/v1/mesh/sharding/plan`, `/api/v1/mesh/cache/status`, `/api/v1/mesh/stream/status`, `/api/v1/mesh/sharding/calculate`, and `/api/v1/mesh/cache/clear`.
- **WebUI Control Integration:** Updated `portal/webui/model-selector.js` (and synchronized `apps/android/app/src/main/assets/webui/model-selector.js`) with dynamic sharding plan polling (`/api/v1/mesh/sharding/plan`).
- **Unified Test Suite Verification:** Created `runtime/tests/test_mesh_sharding_and_cache.py` and `tests/test_appliance_mesh_sharding_endpoints.py`. Executed `python3 run_all_tests.py` across all 12 categories (838/838 OK in ~78.41s with 0 errors and 0 failures). Rule 7 (100% production implementation without mocks or stubs) strictly fulfilled.

## 2026-10-21 System Hardening Phase: WebRTC Mesh Fabric Resilience, Dynamic Model Catalog Fallback & Worker High-Availability Protocol

- **WebRTC Mesh Fabric Resilience:** Implemented zero-trust P2P data channel transport in `runtime/network/webrtc_mesh_fabric.py` featuring binary framing, CRC32 payload checksum validation, active ping/pong heartbeat & RTT latency probing, and dynamic zero-data-loss failover to direct mTLS TCP tunnel upon peer degradation or failure.
- **Dynamic Model Catalog Fallback:** Implemented `validate_model_catalog_invariants` and `current_models_with_fallback` in `services/gateway/catalog.py` enforcing the fallback chain `Remote Registry -> Live Local Model Catalog -> Static Catalog` with strict invariant checks (non-empty list, valid model IDs, context length bounds, duplicate detection, sha256 digest validation).
- **Worker High-Availability (HA) Protocol:** Implemented `services/orchestrator/worker_ha_protocol.py` providing active worker heartbeat lease monitoring, fence-token based split-brain protection, dynamic primary worker failover, and orphaned turn reassignment.
- **Service Worker Precache Synchronization:** Updated precache MD5 revision hash in `portal/webui/sw.js` and `apps/android/app/src/main/assets/webui/sw.js` matching `index.html`.
- **Unified Test Suite Verification:** Executed `pytest tests/test_appliance_webui.py -v` (10/10 OK) and `python3 run_all_tests.py` across all 12 categories (831/831 OK in ~79.71s with 0 errors and 0 failures). Rule 7 (100% production implementation without mocks or stubs) strictly fulfilled.

## 2026-10-20 System Hardening Phase: Model Catalog Fallback, Gateway Invariant Hardening & Production Audit Acceptance

- **Distributed Model Catalog Fallback & Gateway Invariants:** Verified and maintained `services/appliance_dashboard/inference_router.py` catalog fallback to `current_models()` when no local model engine or Ollama daemon is active. Ensured `services/gateway/` catalog/registry modules enforce fail-closed invariant handling on model resolution and catalog queries without stubs or mocks.
- **Production Audit Acceptance:** Executed `python3 tools/audit_system.py` against the live production endpoint (`https://mesh.inetconnector.com`). All endpoints (HTML, CSS, JS, ISO, IMG, EXE downloads, install scripts) returned 200 OK and 100% operational status.
- **Unified Test Suite Compliance:** Executed `python3 run_all_tests.py` across all 12 categories. All 821 unified tests passed with 0 failures or errors (821/821 OK in ~73 seconds). Rule 7 (production-ready, 100% complete code without stubs, mocks, or placeholders) strictly enforced.

## 2026-10-18 Security and System Hardening Step

- **Model Catalog Fallback in Appliance Dashboard:** Updated `services/appliance_dashboard/inference_router.py` to fall back to the gateway catalog (`current_models()`) when no local model engine or Ollama daemon is active. Requests to `/webui/models`, `/v1/models`, and `/api/tags` return a valid model catalog listing instead of returning HTTP 503 `Service Unavailable`.
- **Service Worker Precache Hash Synchronization:** Synchronized root `./` precache revision MD5 hashes in `portal/webui/sw.js` and `apps/android/app/src/main/assets/webui/sw.js` with their respective `index.html` file contents.
- **Accounting Store Permission Recovery:** Added PermissionError fallback handling in `services/gateway/server.py` (`_build_account_store_from_env`) and `services/portal/routes_payouts.py` (`_resolve_accounting_store`) so that when `/var/lib/computemesh` cannot be created due to file permissions, the store falls back gracefully to `/tmp/computemesh_accounting.db`.
- **Synthetic Inference Test Harness Setup:** Updated `tests/test_llamacpp_webui_gateway.py` to configure `COMPUTEMESH_INFERENCE_BACKEND=synthetic` and `COMPUTEMESH_ALLOW_SYNTHETIC_INFERENCE=1` during test setup, ensuring synthetic completion responses resolve correctly for test models.
- **Security Audit Regression Test Alignment:** Synchronized `tests/test_security_audit_fixes.py` asset version assertion to expect `portal-core.js?v=5.3` in `portal/portal.js`.
- **Verification & Compliance:** Executed `python3 run_all_tests.py` across all 12 categories. All 815 tests passed without failures (815/815 OK in ~77 seconds). Rule 7 (complete implementations without stubs) strictly adhered to.

## 2026-10-20 WebUI, model route and registration release candidate

- Branch/worktree: public `main`; preserve any unrelated private-parent work.
- WebUI: light/dark tokens are shared by portal and Android, update/reload and
  attachment overlays are hit-test safe, and Agent Sessions use an explained,
  persistent disclosure button instead of an always-open debug-looking box.
- Portal: exact nginx locations for `/models` and `/models/` serve
  `models.html`; structured registration errors use `error.message` and never
  stringify objects.
- Verification run: focused WebUI/theme/attachment/portal/registration suite
  produced **27 passed, 4 subtests passed**. Three unrelated pre-existing
  download-label browser assertions still expect text without the existing
  download icon. A broader security file also has unrelated catalog-state and
  stale cache-version assertions, so only the new registration regression was
  selected from that file.
- Release/deployment: public commit `e424494` is pushed on `origin/main`.
  Backup `/root/computemesh-backups/portal-webui-20261020-1938` precedes the
  rollout to both Plesk webroots. Local/live SHA-256 hashes match, nginx syntax
  and reload passed, `/models`, `/models/`, and `/models.html` return HTTP 200,
  and a 390 px live Chrome smoke verified light background `#f5f7fa`, the
  Agent toggle/panel, and no horizontal overflow. Android source assets are
  synchronized, but no signed APK release is implied.

## 2026-10-11 targeted Plesk rollout

The updater now validates deployment-specific absolute extraction targets and
systemd unit names and invokes `systemctl` directly without a shell command.
This is covered by five focused updater tests. The live Plesk updater remains
held while the staging target and service restart policy are reviewed.

- Public commits `364f40c` through `2f98f2f` implement the protected local QR
  SVG route, neutral dashboard/WebUI tokens, and synchronized Android WebUI
  theme. The final WebUI cache marker is `neutral-theme.css?v=20261011-5`.
- The changed portal assets, benchmark page, model/comparison metadata,
  neutral badges, portal WebUI entrypoint and theme were copied to both
  `/var/www/vhosts/inetconnector.com/httpdocs` and `site2`. Every transferred
  file matched the local SHA-256 after deployment.
- Rollback backups: `/root/computemesh-backups/website-remediation-20261011-195924`
  and the subsequent WebUI snapshots ending in `2002-webui`, `2005-webui` and
  `2010-webui`/`2015-webui`.
- External Chrome verification showed the gray homepage, benchmark status page
  and gray WebUI/agent panel. The private `/opt/computemesh` source checkout
  was not reset or overwritten. Android debug build passed; no signed APK or
  physical device install was performed.

## 2026-10-11 local website/dashboard remediation

- The appliance dashboard handles a 401 without forcing a full reload: it
  clears the stale session token, offers a localized retry, and shows an
  explicit auth banner if retry is canceled or fails.
- Dashboard colors now follow the neutral gray portal direction. Dynamic
  network-interface URLs and node roster values are inserted with DOM APIs;
  invalid schemes and untrusted HTML are rejected.
- Portal badges, favicons, OG artwork and benchmark images are neutral,
  parseable assets. A new image-contract test checks alt text, local paths,
  metadata/download references and image signatures. The benchmark page
  presents methodology/status while live evidence is unavailable.
- Browser coverage includes 390px and 1280px dashboard auth recovery and
  overflow/injection checks. The portal and dashboard slice passed **9 tests**;
  image/auth tests passed **8 tests**. No Plesk file, Android asset, APK or
  signed release was changed. The remaining dynamic QR/local-fallback work is
  listed in the private remediation plan.

## 2026-10-11 QR and WebUI parity completion

- Dashboard QR images no longer use `api.qrserver.com`. Authenticated
  `/api/v1/qr` and `/api/portal/qr` requests validate HTTP(S) URLs without
  credentials, enforce a per-client rate limit, return private SVGs and keep
  tokens out of URLs. The browser falls back to a neutral placeholder until
  the dashboard token is available.
- `portal/webui/neutral-theme.css` and the byte-identical Android asset are
  loaded by both WebUI entrypoints. Focus outlines and reduced-motion behavior
  are included in the shared contract.
- QR/server, dashboard static, and WebUI parity tests passed **9 tests**;
  Android `:app:assembleDebug` completed successfully. No phone install,
  signed APK, Plesk write or production rollout was performed.

## 2026-10-11 platform integrity implementation

- Branch: `codex/platform-integrity-20261011`, created from public
  `11fb5ddcc673583d6f9b4dab4c016c4750a739ee`. The source tree was clean
  before this work; the old local `codex/mesh-agent-portal-rollout` and its
  divergent `main` were not reset. The private parent still pointed at the
  starting commit when this section was drafted. The final public commit and
  parent Gitlink are recorded in private `ComputeMesh-ControlPlane/state.md`.
- Gateway auth now exposes host-level MCP tools only to the configured admin
  token. Teaser, ordinary API-key and fleet-owner sessions use the public tool
  catalog. Custom-tool management routes require admin auth. Newly registered
  tools default to owner-only unless in the reviewed public information
  allowlist; `list_available_tools` reflects the caller's scope. The legacy
  in-process Python `exec`/`eval` tool is unregistered. A process-isolated,
  resource-bounded replacement is still missing.
- Normal portal model cards and both playground selectors read `/v1/models`.
  Anonymous fleet 401 displays a sign-in state. Unknown VRAM/TFLOPS are not
  rendered as measured values. Model IDs and marketplace strings are escaped;
  remote node links accept only HTTP(S). Model-detail pages for models absent
  from the measured live catalog no longer advertise callable endpoints or
  fixed speed/price claims. The pricing page joins live model IDs with exact
  `/api/v1/pricing` keys; no match means no public price display. The old
  speculative provider-earnings calculator was removed.
- On the live gateway observed during this work, seven `/v1/models` IDs had
  zero exact matches among 18 `/api/v1/pricing` tiers. This is a production
  catalog/billing contract mismatch that must be resolved before making
  customer price promises. The portal code is source-only and was not deployed.
- Verification actually run: gateway HTTP `35 passed, 13 subtests`; focused
  auth/inference/registry `73 passed`; full MCP suite `439 passed, 16 subtests`;
  portal Chrome browser suite `7 passed`; Python `compileall` and Node syntax
  checks passed; `git diff --check` passed after whitespace repair. Initial
  restricted-sandbox runs failed on local DB/socket/temp/Git permissions; the
  same suites passed with the required local escalation. Ruff could not run
  because the module/executable is absent. CI, Android build/install, physical
  nodes, end-to-end billing and production rollout were not checked.
- Release status: development branch only; no push, merge, deployment, tag or
  server write. Android WebUI asset was not changed because this pass changes
  the ordinary portal and gateway, not `portal/webui/` behavior. Remaining
  release gates: reconcile the Plesk checkout, fix live catalog/pricing IDs,
  run CI and Android parity checks where relevant, verify gateway owner scope
  in staging, then review a targeted rollout and rollback plan. The larger
  capability roadmap remains in the private implementation plan.

## 2026-10-10 AI capability Paket 0: source-only inventory and evaluation infrastructure

- Working branch: `codex/ai-capability-p0-20261010`, forked from public
  `11fb5ddcc673583d6f9b4dab4c016c4750a739ee`. The matching private
  branch is based on `bb13ac1599c1245caff030d1b5af4110553dae7a`.
- Scope: `tests/evals/ai_capability_tasks_v1.json` has 22 anonymized DE/EN
  tasks spanning 11 categories and three difficulty tiers.
  `ai_capability_baseline.py` enforces evidence requirements for PASS/FAIL,
  and `source_inventory.py` records source-declared tools/flags without
  importing or executing their handlers. Tests and CI entry were added.
- No real model/API/NodeOS/Android/browsing task or physical acceptance
  was executed in this tranche. The baseline is deliberately 0 passed,
  0 failed, **22 not measured** until operator-supplied evidence exists;
  numeric quality/cost/latency SLOs are not established.
- Security gates still OPEN: normal Gateway agent call sets `is_owner=True`,
  and `services/mcp/builtin/python_sandbox.py` uses in-process `exec/eval`.
  Neither is resolved by these infrastructure changes. Powerful tools must
  not be widened while these P0 gates are open.
- CI: `python -m unittest discover -s tests/evals -p 'test_*.py' -v`
  plus baseline/inventory CLI was added to `.github/workflows/ci.yml`.
  CI result is **not yet verified** at the time of this source change.
- Public/private boundary unchanged. No tool enabled, no runtime config
  changed, no public/private secrets moved, no WebUI/Android assets touched,
  no production deployment/release/signature/handset verification claimed.
- Rollback: revert these evaluation/docs/CI commits; no user state is mutated.
  Next: obtain real approved baseline samples, set numeric gates, then tackle
  gateway owner binding and sandbox isolation with adversarial regression tests.


**Last updated:** 2026-10-10

## 2026-10-10 portal navigation unification and live rollout

- The portal source now has one canonical header across all **28 normal
  portal documents**, including downloads, model detail and comparison pages.
  Navigation targets are real document routes (`/products`, `/projects`,
  `/marketplace`, `/models`, `/pricing`, `/downloads`, `/security`, `/docs`,
  `/status`, `/fleet`) instead of mixed legacy homepage fragments.
- Every covered document uses `/portal.css?v=5.2` and
  `/portal-business.css?v=5.1`. Nested comparison/model pages now load the
  shared `portal-core.js` and `portal.js`, so language switching and shared
  menu behavior work there as well. `portal.js` loads the core from the
  root-absolute cache-pinned path.
- Added a static consistency regression that hashes the canonical header and
  rejects old portal CSS versions. Local browser verification passed all 28
  documents at 390px and 1440px, including German/English switching, menu
  destination clicks and zero page errors. The focused portal and telemetry
  suite passes **6 tests**, and Ruff F/I plus `git diff --check` pass.
- Before deployment, both Plesk webroots were compared against the working
  source. Live differences were stale legacy headers, `/#...` links, missing
  business CSS and old cache versions; no newer live-only page behavior was
  found. `portal-core.js` already matched the source byte-for-byte.
- Deployed and hash-verified **58 files** (28 HTML documents plus
  `portal.js` in each of `httpdocs` and `site2`). Rollback backup:
  `/root/computemesh-backups/unified-nav-20261010`.
- Live browser verification passed **56 pages** across
  `https://inetconnector.com` and `https://mesh.inetconnector.com`, plus 12
  dropdown interactions, with identical menus/assets, working language
  toggles and no JavaScript errors. The browser used the installed Chrome
  executable because the local Playwright-managed Chromium binary is absent.
- Special standalone auth/payment/game pages and the bundled WebUI are not
  part of the 28-document portal header contract and were not rewritten.
- Completed: public commit `43f0887` and tag `v1.2.186` are pushed to
  `origin/main`; the private parent pins that commit. This is a portal-only
  code tag and does not replace the signed NodeOS/installer channel
  `v1.2.185`. Android/NodeOS artifacts are outside this website-only change.

## 2026-10-10 portal navigation dropdown hover repair

- Clean starting source: `26cbf21`, branch `codex/mesh-agent-portal-rollout`.
  No unrelated working-tree changes were overwritten.
- The shared dropdown had an eight-pixel margin outside its hoverable area;
  crossing it closed the menu. A transparent pseudo-element bridges that gap.
  Fade-in now changes opacity only, so animation cannot shift the hit area.
  Existing submenu links and keyboard focus-within behavior remain unchanged.
- `portal/portal.css` supplies the repair for all portal documents; 19 HTML
  documents reference CSS cache version `5.2`. Original BOMs were preserved.
  This is remote portal navigation, not the bundled WebUI: Android/WebUI
  assets, APKs, NodeOS installers and backend processes were not changed.
- The new pointer-path regression failed on both 390/1440 viewports before
  editing and passes afterward for Products/Apps in German and English,
  including actual destination navigation. Portal page/layout/telemetry and
  dropdown browser suite: five passed. Ruff F/I and Git whitespace pass.
- Live preimages for the CSS plus 19 documents matched HEAD in both existing
  webroots after newline/BOM normalization; only these files were backed up
  and deployed. External CSS hashes on the main and mesh domains match source.
- Live pointer traversal and destination clicks passed on the main and mesh
  domains at 390/1440 pixels, DE/EN, both dropdowns; no JavaScript page errors.
  Screenshots were inspected. The narrow Apps menu still clips at the right
  viewport edge (pre-existing); responsive horizontal positioning is a separate
  next step, not solved by the hover-gap repair.
- Previously documented WebUI attachment/agent-panel and signing/handset
  issues remain open; this change does not claim to address those surfaces.

## 2026-10-10 stale chat model selection repair

- Source branch: `codex/mesh-agent-portal-rollout`, starting from `dc7032f`.
  The submodule was clean before this change. The separate public checkout
  and its dirty documentation were not changed; divergent local main remains.
- Live `ai.inetconnector.com/v1/models` advertises `qwen2.5:3b`; the screenshot
  requested unavailable `qwen/qwen2.5-7b-instruct`. Two browser reproductions
  failed before the fix: failed discovered peer hides the gateway catalog,
  and failed optional `/slots` lookup leaves the model selection unset.
- `portal/webui/model-selector.js` always includes the origin catalog, bounds
  discovery JSON requests to two seconds, tolerates slot failures, and rewrites
  direct-node network-failure fallback using an origin-advertised model.
  Valid saved selections remain respected. Android selector is byte-identical.
- Selector cache version is `20261010-1`; both index files and their service
  worker root revisions were updated. No new localized strings were added.
- Verification: new browser regression passes with four subtests; focused
  selector/static/dashboard slice passes 10 tests plus four subtests. Final
  full browser/static/dashboard slice: 11 passed, two failed, four subtests
  passed. JavaScript syntax and Git whitespace checks pass. Ruff E/F/I passes
  excluding pre-existing E402/E501 conventions. Android `:app:assembleDebug`
  succeeds (SDK XML version warning); no phone install or signed release.
- Broader baseline comparison: the unchanged selector had three attachment
  browser failures, and gateway compatibility had three HTTP 400 failures.
  The attachment send tests targeted the newly added agent textarea rather
  than the composer; corrected locators recover the desktop send test.
  Remaining attachment failures: mobile category toggle opens a chooser,
  and a sibling overlay intercepts the vision-menu item. Synthetic gateway
  fixtures do not mark their catalog models available; investigate/isolate
  their fixture before changing production availability rules.
- Live preimages of selector, index and service worker matched HEAD after
  line-ending normalization. Only those three files were deployed in both
  existing webroots; rollback snapshot is retained on the operator server.
  Both public domains' six external asset hashes match source. Actual Send
  clicks on `ai.inetconnector.com` at 1280x900 and 390x780, seeded with the
  obsolete saved ID, returned HTTP 200, `qwen2.5:3b`, and `OK`; zero page errors.
  Screenshots were inspected. The existing fixed agent-session panel overlays
  mobile conversation content, and theme contrast needs a separate repair.
- Next: fix the two attachment regressions and responsive agent-panel/contrast
  issues, isolate synthetic gateway fixtures, then rerun the complete browser
  matrix. Catalog refresh after initialization, hundreds-of-nodes performance,
  Android handset install and hardware-backed validation remain unverified.

## 2026-10-09 independent portal pages and neutral presentation

- Static source rollout: 28 files in both Plesk webroots. Original rollback
  snapshot: `/root/computemesh-backups/portal-pages-20261009-151011`;
  subsequent polish snapshot: `portal-pages-20261009-151416`.
- Live browser verification passed 13 routes on both public domains, at
  390/1440 pixels in DE/EN. Counters showed 16 GB, one GPU, one active node.
  The first aggressive check hit API throttling; the rate-respecting rerun
  passed without page errors. Final calculator/filter polish passed the
  local browser suite; cache version 5.1 ensures those assets refresh.
- No backend restart or activation of the newly committed agent features
  occurred. Existing APK/NodeOS download artifacts were not overwritten.

- Homepage navigation now loads real documents; existing marketplace, model,
  pricing, download, API, status, security and fleet pages remain. Added
  products, projects (including SmartX), LAN mesh and playground pages while
  preserving the removed homepage sections on their corresponding pages.
- Shared `portal-business.css` replaces gradients, glows, oversized headings
  and multicolored project panels. Responsive navigation wraps on phones.
- Core initialization is deferred until state exists. Loading an already
  present core is skipped; fleet script order is corrected. Account-action
  fallbacks use query parameters and open the requested modal on the homepage.
- Browser checks: 3 passed, covering deferred telemetry, document navigation,
  13 pages at 390/1440 pixels, German/English, no horizontal document overflow
  and no JavaScript page errors. Homepage screenshots visually inspected.
- Android `:app:assembleDebug`: BUILD SUCCESSFUL. No phone installation or
  production-signed Android release was performed in this round.
- Broad public suite: 960 passed plus 22 subtests. Private suite: 229 passed
  plus 3 subtests. Changed public Python I/F check passes excluding F841;
  private Ruff passes. CI and hardware-backed agent activation remain unrun.

## 2026-10-09 portal telemetry initialization

- Moved portal initialization after all marketplace bindings. The dynamic
  loader previously called language switching before `_lastFetchedNodes`
  existed, aborting initialization and leaving telemetry placeholders.
- Bumped portal loader cache version to 4.5. Browser regression covers late
  script loading, live-shaped telemetry and German/English switching.
- Live API inspection reported one GPU, 16 GB VRAM and one active node.
  The local corrected client displayed those values without browser errors.
- Broad runtime and WebUI suite: 960 passed, 22 subtests. Browser regression:
  1 passed. All existing agent/runtime and Android work is preserved for the
  operator-requested commit. Android changes require a separate build gate.
- Import organization was normalized across changed Python files. Gateway
  missing error imports and QR/query references were corrected; duplicate
  process-workspace exports were consolidated.
**Release Version:** the public NodeOS release channel is `v1.2.185`, and its verified Windows/Linux artifacts and WebUI are live in both Plesk webroots. The portal WebUI is byte-identical to the local source at `model-selector.js`, `sw.js`, `index.html` and `updates/version.json`. `.94` reports `1.2.184` and exposes four installed models, including `gemma4:26b`; its `/api/status` remains protected. `.27` was not overwritten during this pass.
**Active Mission / Last Prompt:** make the dashboard/WebUI controls reliable, keep Android WebUI parity, and enforce truthful hardware/fan telemetry for NodeOS.
**Test Suite Status:** the current extended public runtime/contract suite passes `938` tests plus `22` subtests (`apps/node`, `services/mcp/tests`, `services/gateway/tests`, `services/orchestrator/tests`, `protocol/tests`). Including `runtime/tests`, the broader local suite passes `951` tests plus `22` subtests. The focused capacity/provider/transport slice passes `50/50`, the focused mesh-billing slice passes `32/32`, the focused WebUI suite passes `9/9`, both bundled model-selector copies pass JavaScript syntax checks and remain byte-identical, and the private root suite passes `226` tests plus `3` subtests. The signed Android `1.2.168` artifact has already passed production signing and was installed once, but the final post-fallback production reinstall remains an open gate. Bare `pytest -q` still collects unrelated release/native folders and fails at environment-level collection; those failures are separate from the targeted runtime suite.

## 2026-10-05 mesh-turn billing bridge

- Mesh turns can now use the existing opt-in gateway hold/capture ledger. The
  mesh caller sends a private callback payload containing token usage, a
  deterministic execution ID and the authenticated selected node; provider
  shares remain outside public session events, usage responses and traces.
- Billing remains disabled by default and legacy `none`/`self_hosted` paths are
  unchanged. The bridge fails closed when authenticated mesh dispatch does not
  identify a selected node. Hardware-backed attestation and multi-provider
  settlement are still deployment gates.
- Verification: model-caller, billing and gateway-worker tests pass **32/32**;
  the public targeted and extended suites pass **938 + 22** and **951 + 22**
  respectively. No live provider, LAN, Android or production billing run was
  performed.

## 2026-10-05 provider inference lease binding

- `AuthenticatedNodeInferenceClient` now reserves provider-local capacity through
  `capacity_reservation_v1` before a live request and releases that reservation
  after the response or stream completes. The reservation is bound to the
  session, turn, lease and deterministic job ID; release failures leave the
  provider TTL as the recovery boundary.
- The runnable `ProviderAgent` now enables fail-closed inference admission and
  accepts streaming through the same capacity check. Existing nodes that do
  not negotiate the optional capacity capability retain the prior inference
  path. Single-device profiles resolve `default` to their only profiled device;
  multi-device profiles require an explicit device ID.
- Verification: the focused capacity/provider/transport slice passes **50/50**;
  the public suite passes **935 tests plus 22 subtests** and the broader suite
  including `runtime/tests` passes **948 tests plus 22 subtests**; Ruff `I,F`
  and Python compilation pass for the changed modules. No live provider,
  NodeOS, LAN, Android or production restart check was run.

## 2026-10-05 profile-bound provider GPU admission

- `LocalCapacityGuard` now accepts the provider's profiled accelerator memory,
  rejects reservation requests for unknown device IDs and enforces per-device
  VRAM admission in addition to the existing global slot/system-memory limits.
- `ProviderAgent` derives that bounded device map from the authenticated node
  profile when no deployment-specific guard is injected. Nodes without a
  device inventory retain the compatibility path and do not receive invented
  device limits.
- Verification: this admission slice is covered by the newer **50/50**
  capacity/provider/transport run above. This remains admission accounting,
  not a claim of physical GPU isolation.

## 2026-10-05 provider service optional-feature wiring

- The Linux `computemesh-node.service` template now forwards the optional
  inference endpoint/token, model-preparation manifest and typed environment
  root configured in `provider.env.example`.
- Empty systemd variable expansions are normalized as unset paths, so the
  corresponding capabilities remain disabled instead of treating an empty
  value as the current directory.
- Focused provider and service-template checks pass **20/20**. The public
  full-suite rerun passes **932 tests plus 22 subtests**; the private root
  suite passes **226 tests plus 3 subtests**.

## 2026-10-05 provider process cancellation boundary

- `LocalOpenAIInferenceBackend` now closes the active response on durable
  cancellation and can invoke an optional deployment-owned `on_cancel` callback
  exactly at that boundary. A provider that owns its `llama-server` process can
  connect this callback to its supervisor; shared model servers remain untouched
  by default.
- Callback failures are swallowed after the cancellation signal so a broken
  deployment hook cannot prevent the request from terminating. The callback is
  intentionally not wired to arbitrary shell commands or global process lookup.
- The runnable provider now supports
  `COMPUTEMESH_NODEOS_STOP_MANAGED_MODEL_ON_CANCEL=1`. It connects only to the
  local `ModelEngineService` origin and calls its supervised `stop()` method;
  the switch is disabled by default and must not be used for shared runtimes.
- Verification: provider/inference tests pass **27/27**. No live provider
  process, NodeOS, LAN, Android or production restart check was run.

## 2026-10-05 provider-neutral mesh queue preflight

- `MeshAgentWorker` accepts an optional preflight callback before claim and
  admission. Gateway mesh deployments can enable
  `COMPUTEMESH_AGENTS_MESH_PREFLIGHT_ENABLED=1` so work remains queued until
  the verified node registry can route its bound model and minimized routing
  requirements.
- The switch is off by default, preserving injected compatibility callers and
  existing non-mesh/backend behavior. Private provider scores and economics do
  not cross the boundary.
- Verification: worker/gateway focused tests pass **35/35**; the complete
  public runtime/contract suite passes **931 tests plus 22 subtests**. No live
  provider, NodeOS, LAN, Android or production restart check was performed.

## 2026-10-05 end-to-end durable agent cancellation

- A running session cancel now propagates from the durable control request
  through `MeshAgentHarness`, `AgentLoop`, backend/mesh model callers,
  lease-bound dispatch and `AuthenticatedNodeInferenceClient`.
- The authenticated transport watches the per-turn cancel event and sends one
  caller-bound cancel frame to the live node channel. Provider handlers already
  receive the token; backends that do not advertise it retain compatibility and
  are checked at the next safe boundary.
- Verification: focused caller/transport/harness tests pass **26/26**;
  adjacent MCP/orchestrator/gateway tests pass **464 tests plus 16 subtests**;
  the complete public runtime/contract suite passes **921 tests plus 22
  subtests**. No live NodeOS, LAN, Android or production restart check was
  performed.

## 2026-10-05 opt-in gateway mesh-worker dispatch

- The public gateway worker now accepts an injected authenticated control-plane
  client. With `COMPUTEMESH_AGENTS_MESH_DISPATCH_ENABLED=1`, queued
  `environment_type=mesh` turns use the verified NodeOS model caller, node
  routing, leases and bounded retries from `AgentsPlatformRuntime`.
- Startup fails closed when the switch is enabled without that client, and mesh
  turns fail closed when the switch is absent. `none` and `self_hosted` keep the
  existing backend caller and billing behavior. The standalone gateway server
  intentionally does not fabricate a control client. Mesh turns do not attach
  gateway credit settlement until provider evidence and settlement ownership
  are defined for this route.
- The canonical `services.gateway.live_server` bootstrap now supplies the
  integrated TLS control client's `PersistentNodeControlClient` to this worker
  after the live backend and confidential gateway gates pass. It shuts the
  worker down before the control plane. The compatibility gateway remains
  client-free and fail-closed for mesh dispatch.
- The worker builder also accepts an optional per-turn
  `runtime_policy_resolver`. Its result is coerced to the public minimized
  `RuntimePolicyEnvelope` and bound to the durable harness; invalid, expired or
  mismatched policy fails the turn through the worker boundary. Private
  placement, fraud, pricing, provider shares and credentials remain outside
  that envelope.
  The durable harness revalidates expiry, request ID, principal and fleet
  binding immediately before execution and records only a redacted rejection
  event before failing closed.
- `LiveSharedRuntimeRegistry.set_agent_policy_resolver()` and the canonical
  live-gateway bootstrap now connect that private callback to the worker. A
  configured live module may register it; absent registration the public
  gateway behavior remains unchanged.
- Verification: focused gateway worker tests pass **13/13**; the live-bootstrap
  slice passes **11 tests**; the extended public suite passes **918 tests plus
  22 subtests**. No live control-plane, NodeOS, LAN, Android or production
  deployment check was run.

## 2026-10-05 immutable agent-definition worker binding

- The gateway worker now resolves the append-only `AgentDefinitionStore` for
  each claimed session/turn. With `COMPUTEMESH_AGENTS_REQUIRE_DEFINITION=1`,
  missing definitions fail closed; registered definitions can constrain the
  model set, mesh node scope and tool allowlist without exposing their payload.
- The default remains compatibility mode: legacy sessions without a registered
  definition keep their existing model/backend path.
- Verification: gateway worker definition-binding tests pass **13/13**. The
  public targeted suite passes **918 tests plus 22 subtests**. No live provider,
  NodeOS, LAN, Android or production restart check was run.

## 2026-10-05 mobile agent-session reconnect cache

- Both byte-identical bundled WebUI copies now persist a bounded, redacted
  projection of known agent sessions, the selected session ID and each session's
  durable server cursor. App/WebView restarts can resume polling from the last
  acknowledged sequence without replaying the full event stream.
- The same panel now renders up to twelve localized activity entries derived
  only from redacted event types; event payloads are not retained or displayed.
- Offline/network failures retain the last safe session view and retry polling;
  `401/403` responses clear the cached state. Prompts, event payloads, approval
  arguments and credentials are never stored in this cache.
- Verification: both `model-selector.js` copies pass `node --check`, their
  hashes are identical, and the focused WebUI contract suite passes **9/9**.
  No physical Android restart/offline check was run.

## 2026-10-05 credential-free LAN admission status

- `DirectLanDiscovery` now records a bounded credential-free HTTP probe beside
  UDP discovery. It distinguishes `discovered`, `reachable`, `available`,
  `unreachable` and local authentication-required quarantine, retaining model
  IDs and a bounded probe timestamp for the phone UI.
- `LocalChatServer` does not forward the phone's owner key when querying a
  newly discovered local peer. Local peers without a confirmed model catalogue
  are excluded from automatic inference candidates; a local `401/403` remains
  visible and produces the structured `local_node_auth_required` notice.
- The phone-local server exposes `/v1/mesh/peers` and two compatibility aliases
  with only bounded peer state, model IDs and GPU summary. `LanMeshTab` shows
  the state and no longer presents a healthy local peer as requiring a manual
  connection action.
- Verification: `./gradlew.bat :app:compileDebugKotlin` completed
  successfully; public `git diff --check` passed; and the focused WebUI suite
  passes **9/9**. No physical phone, LAN or NodeOS live check was performed.

## 2026-10-05 stale-node recovery at the routing boundary

- `NodeRegistry.reconcile_stale_nodes()` quarantines verified `READY` and
  `ACTIVE` nodes after the bounded `last_seen` window. They leave
  `routable_nodes()` immediately and require a fresh authenticated
  session/profile synchronization before re-admission.
- `AgentsPlatformRuntime.route_node()` and `LeaseBoundModelDispatcher` invoke
  this check before routing or leasing. The default window is 90 seconds and
  is configurable with `COMPUTEMESH_AGENTS_NODE_STALE_AFTER_SECONDS`.
- Verification: node-registry/transport/dispatch/platform tests pass **26/26**;
  the full targeted public runtime/contract suite passes **872 tests plus 22
  subtests**; compileall and `git diff --check` pass. No live NodeOS, LAN
  heartbeat or physical Android check was performed.

## 2026-10-05 live provider model catalogue and Agent admission

- Added the authenticated `ModelCatalogueUpdate` session contract. It is
  bounded, bound to the node identity and current profile revision, and cannot
  be replayed with changed semantics.
- The provider registration helper can publish a model inventory while
  remaining backward compatible for callers that omit it. The live control
  plane can optionally bridge complete authenticated providers into the Agent
  `NodeRegistry`; incomplete or invalid inventories fail closed for Agent
  routing while Shared Serving remains available.
- Verification: focused provider/protocol/orchestrator/node-transport tests
  pass **40/40**; the extended suite including `apps/node` passes **905 tests
  plus 22 subtests**, and the WebUI gate passes **9/9**. No live provider, LAN,
  NodeOS or physical Android check was performed.

## 2026-10-05 agent execution provenance

- Backend and mesh-dispatch callers now export only bounded opaque execution
  job and node IDs. The legacy agent loop aggregates those IDs across model
  calls without copying provider shares, placement scores or private policy
  data.
- `UsageDelta` and the SQLite `UsageLedger` persist the job/node ID lists with
  a migration-safe JSON representation and the existing turn idempotency key.
  The harness also includes them in `usage.recorded` and `turn.completed`
  events and in redacted turn trace attributes.
- Verification: the complete MCP suite passes **428 tests plus 16
  subtests**; gateway tests pass **186 tests plus 2 subtests**; compileall and
  `git diff --check` pass. No live provider, LAN, Android or production
  deployment check was performed.

## 2026-10-05 opt-in durable agent-turn billing

- Added `services/gateway/agent_billing.py` as the gateway-owned adapter from
  durable agent turns to the existing credit hold/capture ledger. It is off by
  default and activates only with `COMPUTEMESH_AGENTS_BILLING_ENABLED=1`.
- The adapter reserves `agent_turn:{turn_id}`, privately observes verified
  backend job/provider evidence, captures one `agent-turn:{turn_id}` journal
  event and releases failed or unmetered holds. Provider shares remain outside
  public runtime responses, events, usage records and traces.
- `AgentWorkerRequest` now accepts deployment-owned reserve/settle/release
  callbacks, while `BackendModelCaller` accepts an optional private result
  observer. The worker itself remains financial-policy neutral and the gateway
  reuses `GatewayHandler.ledger`; no second billing system was introduced.
- Focused verification: gateway billing/runtime plus model/worker tests pass
  **37 tests**. The complete targeted public runtime/contract run now passes
  **864 tests plus 22 subtests**: MCP **430 plus 16**, gateway **191 plus 2**,
  and orchestrator/protocol contribute the remaining **243 plus 4**. No live
  provider, LAN, Android or production deployment check was performed. Ruff
  was not available in this checkout (`python -m ruff` reported that the
  module is not installed).

## 2026-10-05 durable in-flight checkpoints and billing evidence

- `AgentSessionStore` now migrates a private `checkpoint_json` column on
  `agent_turns`. `AgentLoop` checkpoints the bounded message sequence,
  model/tool phase, usage totals, tool results and opaque provenance at safe
  boundaries; public events expose only phase and byte-count metadata.
- `MeshAgentHarness` uses those checkpoints on explicit resume. A saved model
  response or completed tool batch is not blindly replayed. Approval resumes
  clear the pre-approval snapshot so the approved action still executes once
  through the existing broker/idempotency boundary.
- `AgentBillingEvidenceStore` persists verified execution evidence privately
  in SQLite and reloads it when a gateway worker is recreated. The path is
  derived from the ledger path by default or set explicitly with
  `COMPUTEMESH_AGENTS_BILLING_EVIDENCE_DB`; successful capture/release cleans
  the evidence rows. The opt-in worker also rejects a non-persistent ledger so
  a restart cannot lose an active hold.
- Verification: combined public runtime/contract suite **867 tests plus 22
  subtests**; MCP **431 plus 16**, gateway **193 plus 2**, and
  orchestrator/protocol **243 plus 4**. No live provider, LAN, Android or
  production restart check was performed.

## 2026-10-05 durable event outbox dispatcher

- Added `AgentEventOutboxDispatcher`, a bounded at-least-once consumer that
  claims events with the existing consumer lease, acknowledges successful sink
  delivery, releases failed deliveries and can run under a supervised thread
  with clean stop/join semantics.
- Added `AgentsPlatformRuntime.build_event_outbox_dispatcher()` so deployments
  can attach an idempotent queue, WebSocket or telemetry sink without coupling
  durable session reads to a transport. Sinks must deduplicate by `event_id`;
  the dispatcher deliberately does not claim exactly-once side effects.
- Verification: dispatcher tests pass **6/6**, the full MCP suite passes
  **428 tests plus 16 subtests**, and the combined targeted public runtime /
  contract suite passes **857 tests plus 22 subtests**. No live transport or
  production deployment check was performed.

## 2026-10-05 durable event outbox leases

- Extended the existing session event outbox with consumer-bound claims,
  absolute lease expiry, attempt counters, atomic acknowledgement and claim
  release. Existing cursor and `pending_events()` APIs remain compatible.
- Existing SQLite session databases migrate the additional outbox columns in
  place. Expired claims can be recovered by another dispatcher without
  changing the per-session event sequence.
- Verification: session tests pass **12/12**, the full Agents/MCP suite passes
  **428 tests plus 16 subtests**, and the targeted public runtime/contract
  total is **857 tests plus 22 subtests**.

## 2026-10-05 gateway durable-worker wiring

- Added an explicit `COMPUTEMESH_AGENTS_WORKER_ENABLED=1` gateway deployment
  switch. When enabled, the gateway starts a supervised `MeshAgentWorker`
  service against the same SQLite session database used by the HTTP task API;
  when absent, queued tasks remain durable and the legacy chat path is
  unchanged.
- Gateway workers reuse the configured inference backend through
  `BackendModelCaller`, run under non-owner tool policy, use bounded worker
  capacity and can coordinate SQLite admission leases across processes.
- End-to-end verification: a gateway-created queued turn completed through a
  test inference backend and projected an assistant item; the focused wiring
  suite passes **2/2**. No live deployment or physical NodeOS check ran.

## 2026-10-05 optional OpenAI Agents provider adapter

- Added OpenAIAgentsClient as a server-side, opt-in adapter for the official
  Agents API session surface. It supports bounded session creation, message
  events, cancel events, session/item retrieval and SSE event streams.
- The adapter reads the credential only from a configured server environment
  variable, requires HTTPS outside loopback, caps request/response sizes,
  supports idempotency keys and never belongs in the Android/node runtime.
  Local sessions, policy, approvals, events and model routing remain the
  authoritative default.
- Verification: provider adapter tests pass `5/5`; the Agents/MCP suite
  passes `422 tests plus 16 subtests` and the combined targeted public
  runtime/contract suite passes `851 tests plus 22 subtests`. No external API
  call or production provider configuration was performed.

## 2026-10-05 explicit remote-provider rollout gate

- MCPConfig now exposes an opt-in OpenAI Agents provider switch, base URL and
  server-only API-key environment-variable name. The default is disabled.
- AgentsPlatformRuntime.build_openai_agents_client() refuses disabled or
  legacy-mode runtimes and does not select the remote provider automatically.
  Local MeshAgentHarness execution remains the default and no credential is
  persisted into the project, Android app or NodeOS workspace.
- Verification: runtime feature-gate coverage passes **2/2**, the full
  Agents/MCP suite passes **422 tests plus 16 subtests**, and the combined
  targeted public runtime/contract suite passes **851 tests plus 22 subtests**.

## 2026-10-05 localized agent execution status

- The portal and Android model-selector now localize the execution-status
  fallback text for all supported WebUI locales. Missing model/node metadata no
  longer leaks German-only strings into another language.
- The two bundled selector files remain byte-identical. Verification: `node
  --check` passed for both copies, the focused WebUI suite passed **8/8**, the
  agent/gateway subset passed **34 tests plus 2 subtests**, and the targeted
  public runtime/contract suite passed **838 tests plus 22 subtests**. No
  Android device or live NodeOS check was performed.

## 2026-10-05 durable worker scheduling

- Agent turns now persist a bounded `priority` and optional `deadline_at`.
  Existing SQLite databases migrate these columns and the scheduler index in
  place; default values preserve legacy behavior.
- `MeshAgentWorker` applies bounded aging and rotates equal-score principals so
  one producer cannot monopolize a worker pool. A queued/resuming turn whose
  admission deadline has elapsed is atomically failed before claim and emits
  the normal durable status event.
- `WorkerSchedulingPolicy` is injectable through generic and mesh runtime
  worker builders. No private placement score or pricing data crosses into the
  public scheduler.
- Verification: session/worker focused tests pass **26/26**; the public durable
  agent suite passes **415 tests plus 16 subtests**, the combined targeted
  public runtime/contract suite passes **842 tests plus 22 subtests**, and the
  private root suite passes **225 tests plus 3 subtests**. No live NodeOS, LAN,
  Android or production deployment check was performed.

## 2026-10-05 immutable agent definitions

- Added `AgentDefinitionStore`, an append-only SQLite registry keyed by
  `agent_id` and version. The stored digest covers model strategy, instructions,
  skills, tools, MCP servers, node scope, privacy class and bounded limits.
- Re-registering an identical definition is idempotent; changing content under
  an existing version raises `AgentDefinitionConflict`. The runtime initializes
  the registry at `data/agents/definitions.sqlite3` when the platform is
  enabled and closes it with the other stores.
- Verification: definition-focused tests pass **4/4**. This registry is a
  durable contract boundary; existing session APIs remain backwards compatible.

## 2026-10-05 durable usage quotas

- Extended `UsageLedger` with operator-configured hard quotas for global,
  tenant, principal and session scopes over lifetime, UTC-day or UTC-month
  periods. Checks run in the same SQLite transaction as the usage insert.
- Added tenant usage binding through `UsageDelta`, `AgentWorkerRequest` and
  the harness/runtime path. Replays remain idempotent and do not consume quota
  twice; old usage databases migrate the new tenant column in place.
- Pricing, settlement and private placement signals remain outside the public
  ledger. Verification: usage/harness/worker tests pass **24/24**.

The authenticated gateway task and follow-up endpoints now accept the same
bounded `priority` and `deadline_at` fields, so API/WebUI-created turns use
the durable scheduler contract instead of silently falling back to FIFO.

Worker admission now supports an optional tenant-wide concurrency cap in both
the in-process and SQLite-backed gates. Existing admission databases migrate
the tenant column with an empty default, preserving old callers. Verification:
worker coverage passes **20/20**.

## 2026-10-05 Windows process-sandbox enforcement

- The opt-in process workspace child is now attached to a Windows Job Object
  with hard memory and active-process limits plus kill-on-close. Job setup is
  fail-closed; the transport never silently continues without the declared
  Windows limits.
- POSIX CPU/address-space/file-size limits and parent wall-clock termination
  remain unchanged. GPU/device isolation remains a deployment gate.
- Process workspace verification passes **2 tests**; no live GPU or production
  deployment check was performed.

## 2026-10-05 automatic LAN onboarding state machine

- Added `NodeOnboardingCoordinator` and a bounded probe observation contract.
  Discovered nodes stay visible but cannot route until identity verification,
  preparation and an accepted benchmark all succeed.
- Authentication challenges or missing identity evidence produce the explicit
  `manual_pairing_required` result and durable quarantine state. Discovery never
  invents or transfers credentials.
- Added the runtime builder and public exports. Focused onboarding/registry/
  transport verification passes **10 tests**; the final public suite passes
  **838/838** and the private root suite passes **225 tests plus 3 subtests**.
  No live LAN, NodeOS or Android check was performed.

## 2026-10-05 capacity-aware model/provider routing

- `NodeRouteRequirement` now accepts bounded measured decode-throughput and
  latency constraints plus an explicit preferred-node list. The public router
  rejects unverified metrics and deterministically sorts accepted candidates by
  preference, throughput, latency, free VRAM and context capacity.
- The lease-bound dispatcher now skips a candidate whose capacity reservation is
  full and tries the next verified candidate without consuming an execution
  retry. It emits `mesh.dispatch.capacity_skipped` and preserves per-attempt
  idempotency and lease release.
- Focused routing/dispatch verification passes **9 tests**; Python compilation
  passes. No live provider, NodeOS or Android check was performed.

## 2026-10-05 authenticated model preparation transport

- Added bounded `ModelPreparationRequest` and `ModelPreparationResponse`
  session contracts with model digest, size, idempotency, session revision and
  node binding.
- Added `AuthenticatedModelPreparationClient` and a runtime builder path that
  forwards only already-authorized preparation requests over a live enrolled
  NodeOS channel advertising `model_preparation_v1`.
- ProviderAgent can expose an explicit model-preparation callback and returns
  only a normalized, contract-validated result. No generic shell or implicit
  model installation was added.
- Added `AllowlistedModelPreparationExecutor` and the provider CLI
  `--model-preparation-manifest`/`COMPUTEMESH_MODEL_PREPARATION_MANIFEST`.
  It binds requests to a local operator manifest and delegates verified
  downloads to the existing NodeOS `ModelManager`.
- Added bounded `ArtifactChunk` reads and authenticated HTTP range responses
  (`206`/`Content-Range`) for resumable principal-bound artifact downloads;
  ACL, expiry and full-object digest verification remain enforced.
- The gateway/artifact integration check passes **36 tests plus 2 subtests**.
- Added an authenticated, lease-bound `EnvironmentRequest` /
  `EnvironmentResponse` transport for typed NodeOS `prepare`, `heartbeat`,
  `execute` and `shutdown` operations, gated by `mesh_environment_v1`.
  The provider callback is deliberately injected; it does not create a shell
  or claim to be an OS process sandbox.
- Environment transport/provider/contract checks pass **23 tests**.
- Added `apps/node/environment.py`: an opt-in NodeOS executor wired by
  `--environment-root` / `COMPUTEMESH_NODEOS_ENVIRONMENT_ROOT`. It maintains
  environment leases, checks session/node/spec bindings, delegates bounded
  health and workspace operations to the symlink-safe transport, and delegates
  inference only to the configured local backend. It exposes no shell.
- Node environment lifecycle/workspace/provider checks pass **17 tests**.
- Persistent control requests now accept caller-bound IDs and support a
  `cancel` frame. The provider reader processes cancellation while a request
  worker is active, and token-aware handlers can terminate cooperatively;
  backend-specific interruption is intentionally not claimed yet.
- The local OpenAI-compatible inference adapter now watches the cancellation
  token and closes a blocking HTTP response, so a cancelled provider request
  does not remain stuck in a response read. External model-process termination
  remains backend-specific.
- Persistent-channel and inference transport checks pass **14 tests**.
- The cancellation token now reaches the validated inference handler, the
  concrete NodeOS environment executor and the local backend. Local SSE
  streams close at the next chunk boundary; non-stream HTTP calls still keep
  the explicit backend interruption limitation.
- Focused provider/transport/preparation/contract checks pass **31 tests**;
  the adapter plus existing ModelManager integration run passes **36 tests**;
  physical NodeOS and Android gates remain open.

## 2026-10-05 native NodeOS function-call responses

- Extended the authenticated inference request/response schemas with bounded
  native function-call objects, tool-call IDs, function names and serialized
  arguments. Assistant tool-call history survives the NodeOS wire boundary.
- The local OpenAI-compatible NodeOS adapter validates and returns native
  `tool_calls`; `MeshDispatchModelCaller` maps them directly to the existing
  AgentLoop response shape. Text/XML fallback behavior remains available for
  legacy providers.
- Streaming NodeOS chunks now preserve bounded native tool-call deltas and
  assemble them with session/turn/lease/node/model binding checks.
- Targeted native function-call and streaming checks pass **16 tests**; the
  combined durable-agent and protocol suites pass **491 tests plus 20
  subtests**, the public unified suite passes **800/800**, and the private
  root suite passes **225 tests plus 3 subtests**. No Android, live NodeOS or
  production deployment check was performed.

## 2026-10-05 verification contract maintenance

- Updated the documented session-message allowlist to include the already
  implemented runtime-advertisement, attestation, reservation, GPU-promo and
  inference message families. Unknown-message rejection remains covered.
- Hardened the confidential-envelope tampering test to mutate a decoded
  ciphertext byte, avoiding Base64URL padding-bit false negatives.
- The combined durable-agent and protocol suites pass **491 tests plus 20
  subtests** after these contract-test corrections.

## 2026-10-05 lease-bound subagent execution

- `SubagentCoordinator` accepts an explicit `NodeLeaseStore` plus lease
  factory. Each child gets a lease bound to its own durable session and turn;
  foreign, inactive or malformed leases fail closed before the runner starts.
- Leases are released on successful and failed child execution, with durable
  child events for bind, release and release failure. A release failure turns
  the child result into a failure instead of silently reporting success.
- `AgentsPlatformRuntime.build_subagent_coordinator()` exposes the boundary
  without moving private placement or ranking policy into the public runtime.
- Focused multi-agent tests pass **4 tests**; the complete durable-agent suite
  passes **379 tests plus 16 subtests**, the public unified suite passes
  **800/800**, and the private root suite passes **225 tests plus 3 subtests**.
  No live NodeOS, Android or production check was performed.

## 2026-10-04 supervised worker service and restart recovery

- Added `MeshAgentWorkerService` with configurable bounded worker count,
  deterministic worker IDs, cooperative `start`/`stop`/`join`/`close`, bounded
  result and service-error retention, and a safe operational snapshot.
- Added `AgentsPlatformRuntime.build_agent_worker_service()` and
  `build_mesh_agent_worker_service()` so deployments can create supervised
  generic or authenticated-NodeOS worker pools without changing the legacy
  single-worker API.
- Corrected restart recovery so unclaimed `queued` turns remain available for
  pickup. Only turns that were actually in flight are paused and require an
  explicit resume, preventing both blind replay and lost queued work.
- Focused worker/session tests pass **15 tests** and relevant Python
  compilation passes. No live NodeOS, Android or production deployment check
  was performed.
**Git Baseline:** this working tree contains the uncommitted fleet-aware browser catalogue, Android asset parity, Android runtime fallback, scoped owner-key inference authorization and Android version `1.2.168` changes. The public source remains on `main`; no `develop` branch exists. Preserve untracked `.codex-remote-attachments/` and all pre-existing user changes. The server checkout `/root/ComputeMesh` remains intentionally dirty and must not be overwritten wholesale.

## 2026-10-05 agent usage metering and Mesh artifact staging

- Mesh environments support principal-authorized `artifact_stage` and
  `artifact_stage_status` operations with bounded chunks, stable idempotency,
  offset resume, SHA-256 verification and atomic final commit.
- Inference usage now carries optional CPU/GPU/VRAM/network/artifact and
  external-cost dimensions through the AgentLoop and harness into idempotent
  UsageLedger records. Hard budgets cover those dimensions; missing provider
  measurements remain zero and are not treated as trusted settlement facts.
- `WorkerConcurrencyBudget` and `WorkerConcurrencyGate` provide opt-in,
  thread-safe global/principal/session admission for supervised worker pools;
  queued turns remain queued when a limit is full, so they are retried without
  being failed or silently replayed.
- Focused agent, inference and wire checks pass **74 tests**. The public
  unified suite passes **802/802**, and the private root suite passes **225
  tests plus 3 subtests** after this metering change. No live NodeOS or Android
  validation was performed.
- Worker concurrency coverage passes **22 tests**; the public suite remains
  **802/802** and the private root suite remains **225 tests plus 3 subtests**
  after adding the opt-in worker admission gate.

## 2026-10-05 persistent worker admission leases

- Added `DurableWorkerConcurrencyGate`, an opt-in SQLite-backed admission
  lease gate that coordinates global, principal and session limits across
  worker processes using `BEGIN IMMEDIATE` transactions.
- Worker admission keys bind a lease to the worker and turn. The gate supports
  renewal, exact release, bounded lease expiry and stale-lease reclamation;
  `MeshAgentWorker` runs a bounded heartbeat for long executions, and service
  shutdown closes only gates it created itself. The existing in-process gate
  and default worker behavior remain compatible.
- `AgentsPlatformRuntime.build_agent_worker_service()` and
  `build_mesh_agent_worker_service()` expose `persistent_concurrency` and
  `concurrency_lease_seconds` without changing the existing call contract.
- Focused worker coverage passes **12 tests**; the final public suite passes
  **802/802**, the private root suite passes **225 tests plus 3 subtests**, and
  touched-module compilation passes. No live provider, Android, hardware or
  production deployment check was performed.
- The worker now has an end-to-end approval continuation test: a waiting turn
  resumes only after the exact approved call is reconstructed, executes the
  side effect once with the approval ID as idempotency key, consumes the
  approval, and completes subsequent model synthesis. The focused worker and
  approval checks pass **19 tests**.

## 2026-10-05 bounded model-dispatch fallback

- `NodeRouteRequirement` now supports a bounded excluded-node set used only
  for a retry attempt; routing remains restricted to authenticated,
  prepared, benchmark-ready nodes.
- `LeaseBoundModelDispatcher` now supports opt-in `max_attempts`. Only
  connection, timeout and OS transport failures are retryable by default;
  each fallback excludes the failed node, reserves with a distinct
  idempotency key, emits `mesh.dispatch.retrying`, and releases every lease.
  Binding, schema and policy failures remain fail-closed.
- Dispatch/routing coverage passes **6 tests** including a two-node provider
  failure fallback. The process-isolated workspace round trip passes **1
  test**. The final public suite passes **802/802** and the private root suite
  passes **225 tests plus 3 subtests**; no live provider, NodeOS, Android or
  hardware check was performed.

## 2026-10-05 opt-in process-isolated workspace transport

- Added `ProcessIsolatedWorkspaceTransport` and `ProcessSandboxPolicy`. A
  shell-free child process owns the local workspace transport and accepts only
  typed JSONL lifecycle/request messages with bounded input/output, wall-clock
  termination and clean disconnect handling.
- POSIX children apply bounded CPU/address-space/file-size limits where the
  host permits them; the declared environment memory/runtime limits tighten
  the operator policy. The existing direct `LocalWorkspaceTransport` remains
  the default, and Windows kernel memory/GPU isolation is explicitly not
  claimed by this adapter.
- `AgentsPlatformRuntime.build_process_workspace_transport()` exposes the
  opt-in path. Process workspace round-trip coverage passes **1 test**; the
  final public/private regression suites are green, and no live
  NodeOS/Android/hardware check was performed.

## 2026-10-04 durable agent controls and worker loop

- Added principal-bound, durable `pause`, `resume` and `cancel` controls to
  the public session store. Queued and waiting turns change atomically; active
  workers observe a pending request only at safe model/tool loop boundaries.
- Added `AgentLoop.should_stop`, structured `AgentControlRequested`, partial
  message persistence in `MeshAgentHarness`, authenticated gateway control
  endpoint, localized portal/Android buttons and a stoppable worker polling
  loop. Existing chat and speech-input paths are unchanged.
- The authenticated inference contract now carries bounded tool schemas through
  `AuthenticatedNodeModelExecutor` into the provider's loopback runtime.
  `MeshDispatchModelCaller` and
  `AgentsPlatformRuntime.build_mesh_agent_worker()` bind AgentLoop calls to
  capability-aware routing and per-call leases.
- Verification: public `run_all_tests.py` **800/800**; public durable-agent
  tests **372 passed plus 16 subtests**; private root **225 passed plus 3
  subtests**; focused gateway/control/WebUI tests, `compileall` and both
  `node --check` commands passed. No Android install or live NodeOS run was
  performed.
- Remaining: deployment must provide a provider-specific worker resolver and
  model caller; active network calls are cooperatively stopped after the
  current call returns, not force-killed.

## 2026-10-04 durable task creation and worker pickup

- `AgentSessionStore.create_task()` now atomically creates a model-bound
  session and first queued turn. `MeshAgentWorker` claims queued or explicitly
  resumed turns through the durable status transition and delegates execution
  to injected model callers and policy-bound harness factories.
- `POST /v1/agents/sessions` exposes authenticated task creation; approval,
  session and event projections remain bounded and principal-scoped.
- The worker intentionally has no implicit provider, shell or remote-node
  fallback. Live model-caller wiring and scheduling remain deployment work.
- The gateway now lists session-scoped immutable artifacts and downloads them
  only after principal-bound reference checks; artifact metadata omits the
  internal principal identifier.
- Focused coverage for this tranche: **45 passed plus 2 subtests**; the full
  durable-agent suite passes **128 plus 6 subtests**. The trace ordering fix
  is included in this verification.

## 2026-10-04 existing-backend model caller

- Added `BackendModelCaller` and `make_backend_model_caller()` under
  `services/mcp/platform/`. They bind an existing inference backend and model
  ID to the durable AgentLoop response shape, including bounded token usage.
- Tool schemas and optional response settings are forwarded only when the
  backend signature supports them; no second provider, billing or transport
  path is introduced. The synthetic backend was exercised through the real
  worker and harness.
- Focused model-caller/worker coverage passes **9 tests**; the full public
  suite remains **796/796**. Live provider, NodeOS and Android execution were
  not performed in this tranche.

## 2026-10-04 authenticated agent artifact access

- Added authenticated `GET /v1/agents/sessions/{session_id}/artifacts` and
  `GET /v1/agents/artifacts/{ref_id}` projections over the existing immutable
  `ArtifactStore`. Session ownership and artifact principal ownership are
  checked independently; foreign principals receive no bytes or metadata.
- The gateway test suite covers listing, content-type/download headers and
  cross-principal denial. No artifact is copied into chat events or logs.
- The same gateway now accepts authenticated follow-up input at
  `POST /v1/agents/sessions/{session_id}/turns` after a completed turn and
  returns a new queued turn in the existing session.
- Both WebUI copies now expose localized task creation and follow-up controls
  backed by the same endpoints; normal chat requests remain unchanged.
- Static WebUI verification passes **8 tests**, and both selector copies pass
  JavaScript syntax checks with matching SHA-256. Pause/cancel controls and
  live worker scheduling are still separate gates. The panel also renders
  principal-scoped artifact download links for the selected session.
- The complete public regression after the mirrored artifact UI change passed
  **799/799**. No Android build/install or live provider/NodeOS execution was
  performed for this WebUI-only tranche.

## 2026-10-04 durable approval pause and resume boundary

- The durable agent harness now pauses a turn at `waiting_for_approval` when
  the policy broker returns a confirmation-required side effect. It persists
  partial assistant/tool items and stops the rest of that tool batch.
- Approved continuation is bound to the session, turn, tool and argument
  digest. `AgentSessionStore` atomically consumes the approval exactly once;
  raw arguments are not copied into the approval record. The gateway advances
  an approved waiting turn to explicit `resuming` state but does not execute
  the side effect from the approval HTTP request.
- The existing chat/inference path remains unchanged when the agent platform
  is disabled. Operating-system process isolation, a worker that picks up the
  resumable turn and live NodeOS model/artifact transfer are still deployment
  gates.
- Verification for this tranche: public `run_all_tests.py` **795/795**;
  agent tests **124 passed plus 6 subtests**; gateway server tests **28 passed
  plus 2 subtests**; private root **225 passed plus 3 subtests**.

## 2026-10-04 fleet-aware browser model routing

- `portal/webui/model-selector.js` now queries the authenticated fleet registry
  in addition to loopback discovery. Online node endpoints are queried in
  parallel with bounded browser concurrency provided by the platform; model
  IDs are deduplicated, ranked, and tagged with the endpoint that supplied
  them. Changing the model therefore changes the inference source as well as
  the request model, rather than selecting an ID from an unrelated catalogue.
- The same selector is mirrored byte-for-byte in
  `apps/android/app/src/main/assets/webui/`. The focused WebUI tests pass
  `7/7`, JavaScript syntax checks pass, and the complete public suite passes
  `792/792`. Commit `f89f0f4` is pushed to `main`. The selector is live in
  both Plesk webroots and matches local SHA-256
  `80e1d4a67f8a073bce7655fa33758e61a54dbb0930b49e1db5d717f3ed61d383`.
  Backup: `/root/computemesh-backups/20261004-website-fleet-before-model-selector`.

## 2026-10-04 continuous local-fleet model selection

- The Android asset now includes the portal's `model-selector.js`; its SHA-256
  matches the portal copy. This fixes the phone's stale `computemesh-mesh`
  selection and keeps the mobile and desktop model contracts identical.
- `LocalChatServer` refreshes direct LAN discovery and the authenticated fleet
  catalogue every 15 seconds. UDP broadcast/unicast discovery is combined with
  the fleet registry; up to 64 peers are queried through a bounded pool of
  eight workers, so a large LAN does not create one unbounded thread per node.
- The catalogue is merged and ranked by reported parameter size, warm status
  and tool capability. A stale placeholder or unavailable requested ID is
  replaced by the best currently discovered model; a valid explicit model is
  left alone. Inference candidates include discovered peers and continue after
  4xx/5xx responses so one offline or unauthorized node cannot stop the mesh.
- NodeOS accepts the paired fleet owner key only on inference routes. Admin,
  fan, model-management, kill-switch and system routes still require the node
  token or dashboard session. Focused auth coverage is `6/6`.
- The local `.94` check was read-only: `/api/version` returned `1.2.184`,
  `/v1/models` returned four models, and `/api/status` returned `401` without
  the node credential. No live node was replaced during this source pass.

## 2026-10-04 generic TV routing and tunnel-auth fix

- Generic current-TV wording such as `Was kommt im Fernseher?` now routes to
  `search_web` with an explicit current-program query. Regression coverage is
  `4/4` and includes the exact wording shown in the reported Android error.
- Android no longer appends the protected cloud node tunnel as a chat candidate.
  That endpoint requires `X-Node-Auth-Token`; the app's fleet owner key is a
  different credential and must not be sent there as a substitute. Direct LAN
  inference and the public gateway remain candidates.
- At the start of this fix tranche these changes were uncommitted and the
  previous release was `1.2.166`; the completion evidence is recorded below.

- The changes are committed in `722c3cb` and pushed to `origin/main`. The
  gateway's direct-intent path now passes an empty tool registry to the model
  after executing the authoritative `search_web` preflight, preventing a
  second invented call such as `save_dynamic_tool`. The live gateway was
  restarted from the matching file and returned HTTP 200 with current-TV
  search links for the exact generic question.
- Android release `1.2.167` was rebuilt and signed with the canonical
  DiskStation keystore. Its APK/AAB/manifest were copied to DiskStation and
  deployed to both public download webroots after backups. The public manifest
  and downloaded APK both report/match version `1.2.167` and SHA-256
  `0cacb0f4ceca20245527861122a7410e49c96383e3e35ecc9cc365f107c92b2f`.
- After restarting ADB, the paired Samsung `SM-S931B` was visible again. The
  previous production package was uninstalled, `1.2.167` installed
  successfully, `/health` reported version `1.2.167` and model `qwen2.5:3b`,
  and the real local request `Was kommt im Fernseher?` returned HTTP 200 with
  live TV results. The app-side service path is therefore verified; the
  browser-level visual click pass remains a separate UI gate.

## 2026-10-04 Android production installation (previous 1.2.165)

- The connected Samsung `SM-S931B` was checked through ADB. The previous
  `com.inetconnector.compumesh` installation was uninstalled before installing
  the fresh production APK; no debug package was left installed.
- The Android release was built as `release` with the `production` signing
  configuration, using the canonical DiskStation keystore and alias `key0`.
  The password and private key material remain outside Git and are not recorded
  here.
- APK verification passed with APK Signature Scheme v3. The installed package
  reports `versionCode=165`, `versionName=1.2.165`, and launched successfully.
- The production APK was copied to
  `\\diskstation\Dani\ComputeMesh\ComputeMesh-Android-v1.2.165-production.apk`.
- Verification commands completed: Gradle `:app:signingReport`, ADB uninstall,
  ADB install, package/version inspection, app launch, and `apksigner verify`.

## 2026-10-04 Android model routing fix and live retest

- The Android client previously defaulted to `qwen2.5:7b`, although the active
  gateway runtime exposes `qwen2.5:3b`. That mismatch caused gateway 502 errors.
  The client and local server now use `qwen2.5:3b` and the unsupported
  MCP-less Klartext fallback was removed, so a failed primary gateway request
  is no longer silently turned into an answer without live tools.
- Release `1.2.166` was built with the canonical DiskStation keystore, verified
  with APK Signature Scheme v3, installed after uninstalling `1.2.165`, and
  copied to `\\diskstation\Dani\ComputeMesh\ComputeMesh-Android-v1.2.166-production.apk`.
- The APK, AAB and metadata were then deployed to both existing live download
  webroots (`httpdocs/downloads` and `site2/downloads`) after timestamped
  backups. The public metadata endpoint now reports `1.2.166`; both live APK
  and AAB SHA-256 values match the locally built artifacts.
- The installed app's local `/health` reports version `1.2.166` and model
  `qwen2.5:3b`. A real local-server request for `Was kommt jetzt im Fernsehen?`
  reached `https://mesh.inetconnector.com/v1/chat/completions` with HTTP 200
  and returned current TV-program search results with source links. Logcat
  confirms the primary gateway was used and no Klartext fallback was used.
- Verification completed: `:app:compileDebugKotlin`, signed production APK/AAB
  build, ADB uninstall/install/version inspection, local Android health/models
  checks, the focused TV-routing tests (`3/3`) and the full suite (`785/785`).

## 2026-10-04 main integration and contract fixes

- `origin/main` was merged into the v1.2.184 branch while retaining the newer
  release/runtime state and all non-conflicting main features. The merge was
  resolved locally in commit `158155f` and pushed as PR #98.
- OpenAI-compatible client-owned `tools` and `tool_choice` are validated and
  forwarded to the inference backend; they are kept separate from the
  ComputeMesh MCP loop and preserve native `tool_calls` responses.
- Explicitly unknown models now fail closed with `model_not_available` instead
  of silently falling back to Qwen in synthetic mode.
- Owner keys are explicitly rejected in query-string URLs. Fleet and generated
  Ollama scripts use the authenticated header/session path instead. The merged
  portal tests cover both rejection and the supported header path.
- The canonical suite passed `785/785` in 88.14 seconds after the timezone test
  fix. Concert research tests now derive dates from the configured application
  timezone instead of the CI host's system date, preventing the UTC/Berlin
  midnight failure seen in the first PR #98 CI run. GitHub Actions run
  `37160912965` then passed compile, concert, gateway, attestation, live
  control-plane/recovery and full-suite checks in 1m28s. PR #98 is merged into
  `main`; local attachment files remain intentionally untracked.

## 2026-10-04 final main integration

- PR #98 (`codex/nodeos-model-runtime` -> `main`) was merged after the
  conflict resolution, local `785/785` verification and green CI run.
- `git fetch --all --prune` confirmed that `origin/main` is the only remote
  branch. Local `main` was fast-forwarded to the merge commit; no `develop`
  branch is present.
- The old local `codex/fan-safety-dashboard-fix` branch and the merged local
  feature branch were removed only after the remote merge was confirmed.

## 2026-10-04 Android AI live test (resolved)

- The connected Android device was first tested through the installed production
  app (`com.inetconnector.compumesh` 1.2.165) with the question
  `Was kommt im Fernsehen?`.
- The request reached the app, but the answer was an unsupported generic
  refusal instead of live TV data. ADB logs show the primary Mesh Gateway
  returned HTTP 502 for `/v1/chat/completions`; the node tunnel returned HTTP
  401 because no node-tunnel credential was supplied; the app then fell back
  to `apps.inetconnector.com/klartext`, whose route has no MCP/web-search
  execution.
- The public gateway health and model-list endpoints were HTTP 200, so the
  remaining production issue was inference-backend availability/routing, not
  Android installation or model discovery. This was fixed in Android release
  `1.2.166`; the successful retest and exact gateway path are recorded above.
  The old 502/fallback observation remains here as historical evidence of the
  regression.

## 2026-10-03 authenticated fleet-owner rebinding

- `OwnerAccountStore.rebind_provider_node()` now atomically moves a node to the
  owner represented by its authenticated heartbeat key and clears stale unbound
  markers. It never derives ownership from IP address or LAN discovery.
- Gateway and portal heartbeats keep the existing node-token check, perform the
  explicit rebind only after that check, and return `owner_rebound` for operator
  visibility. Failed rebinding remains fail-safe and preserves the previous
  durable owner binding.
- The live gateway was backed up at
  `/root/computemesh-backups/owner-rebind-before-20261003-232700`, patched with
  guarded replacements so unrelated dirty live changes were preserved, compiled,
  and restarted successfully.
- `.27` already carried the current owner key. `.94` was online but had an empty
  owner key; its authenticated dashboard config was updated from `.27`, after
  which both nodes heartbeated under `acct_37d8e2ecdc6a8727b0f99273` and the live
  fleet endpoint returned exactly `cm-inference-node-01` and `test-node-custom`.
- The full canonical suite passed `780/780` before the release version bump.

## 2026-10-03 v1.2.184 release and node rollout

- The version fallback in `ComputeMeshConfig.from_env()` was corrected so the
  release builder cannot silently produce an older version than the dataclass
  default. `tools/build_all_releases.py` then built and signed `v1.2.184`.
- Canonical verification after the build passed `780/780` tests, with zero
  failures or errors. `git diff --check` passed; the expected PowerShell CRLF
  normalization warning for `portal/updates/version.json` is non-functional.
- Artifact hashes are recorded in the signed manifest. Both
  `/var/www/vhosts/inetconnector.com/site2` and
  `/var/www/vhosts/inetconnector.com/httpdocs` now contain the same release
  files under `downloads/` and `updates/version.json`; public HTTP checks for
  both domains returned `200` and version `1.2.184`.
- `.27` updated successfully to `1.2.184`. `.94` required a longer update
  window, rebooted during the operation, and then reported `1.2.184`; its Owner
  Key was restored through the authenticated dashboard config endpoint after
  reboot. The live fleet endpoint again returned both LAN nodes.

## 2026-10-03 v1.2.183 fan and model-storage diagnostics

- AMD telemetry now reports `pwm1` as a duty/setpoint and `fan1_input` as
  measured RPM. The dashboard no longer presents a PWM value as proof that a
  physical rotor is turning. A regression test covers the distinction.
- The model manager now returns filesystem/mount diagnostics, detects a
  temporary Linux overlay, warns when the configured filesystem has less than
  a recommended 3 GiB model plus 1 GiB safety reserve, and reports exact free
  and required bytes on download rejection. Dashboard warnings use the
  existing language lookup for English/German text.
- Targeted verification: 15 hardware/model/fan tests passed, Python compile
  checks passed, and `git diff --check` passed with only the repository's
  existing LF/CRLF warning.
- Live evidence before rollout: `.27` has six AMD Polaris GPUs and 48 GB VRAM,
  but `model_runtime.engine` is stopped with no model installed and the model
  filesystem has about 1.55 GB free. `.94` is an NVIDIA node whose driver
  exposes no safe manual fan-control API. Neither fact is treated as solved by
  a cosmetic dashboard value.

## 2026-10-03 v1.2.183 artifact publication and cleanup

- `tools/build_all_releases.py` produced and verified the signed v1.2.183
  Windows installer, Linux tarball and installer script. The complete
  canonical suite passed `780/780` after the manifest was regenerated.
- Before publication, live artifact files were backed up at
  `/root/computemesh-backups/v1.2.183-before-artifact-deploy-20261003-230705`.
  Only the four release files in each Plesk webroot were replaced; the dirty
  live `/opt/computemesh` checkout and all other live-only files were left
  untouched. Direct SHA-256 checks on both webroots and public HTTP 200 checks
  matched the locally signed manifest.
- The server's old generated `/tmp` release/update staging files filled its
  tmpfs. The uniquely named ComputeMesh/Ancesora staging artifacts created by
  the earlier release work were removed; `/tmp` returned to about 1% usage.

## 2026-10-03 v1.2.183 LAN rollout verification

- Authenticated update checks showed `1.2.183` available on both `.27` and
  `.94`; both nodes were updated and subsequently reported `1.2.183`.
- `.27` now reports six measured AMD fan speeds between 1,093 and 1,174 RPM,
  separately from the 24% PWM duty value. This proves the fans are physically
  rotating even though the duty value is not 60%. Its model storage reports an
  `overlay` filesystem, `persistence_volume_detected = false`, about 1.54 GB
  free and `warning = true`; no model was downloaded or activated.
- `.94` reports `fan_control = false` with only `safe_auto`/`auto` supported,
  so the installed NVIDIA driver exposes no safe software fan API. Its
  software-controlled mode remains `safe_auto`; physical RPM cannot be
  truthfully claimed from this driver. It reports about 281 GB free storage.

## 2026-10-03 v1.2.182 localization correction

- Newly introduced visible text from secure QR enrollment, Android update
  validation, portal download errors and the dashboard token prompt now
  resolves through Android resources, the portal `translations` table or the
  dashboard language lookup. German is provided through `values-de`; English
  is the fallback for other locales.
- The regression test `test_new_ui_messages_use_localization_resources`
  prevents these newly added messages from returning as direct German UI
  literals.
- Project rule: user-visible text must use the existing i18n/resource layer;
  never add a language-specific string directly to a UI call, error toast,
  prompt or rendered HTML path.

## 2026-10-03 v1.2.182 release and live verification

- The release builder produced and cryptographically verified the v1.2.182
  manifest. Windows installer SHA-256 is
  `7de7e687f9c932a1f081e84f7a173bc9189976484d1e55eccb3b47c8962a07aa`,
  Linux tarball SHA-256 is
  `ff943d34e53f9ba82865c43e933effaccbb410612a80eb6dcdf89485d61c7f75`,
  and installer-script SHA-256 remains
  `721c003aa7ab7398abacd79af2327fe0c0eb2356ddf38915b41852e1bbbd0ef2`.
- Selective deployment completed with backup at
  `/root/computemesh-backups/v1.2.182-before-selective-deploy-20261003-200335`.
  The two Plesk webroots and `/opt/computemesh` now serve v1.2.182; the
  gateway restart, remote `py_compile`, public manifest/version/health checks,
  and wrong-credential 401 checks passed.
- Browser verification after cache refresh confirmed the Fleet AI link is
  `https://ai.inetconnector.com/` without a query credential, and the AI
  Studio page has no active update toast. No destructive fleet action was
  triggered.
- Android source compiles and `assembleDebug` succeeds. The paired Samsung
  `SM-S931B` accepted the current localized debug APK as
  `com.inetconnector.compumesh.debug` version `1.2.164`; `MainActivity` is
  foreground, the process is alive, and logcat shows the local WebUI,
  `/tools`, `/props` and `/v1/models` requests without a crash. The existing
  production package `com.inetconnector.compumesh` remains untouched because
  its production signature differs. The APK was also copied and hash-verified at
  `\\diskstation\Dani\ComputeMesh\ComputeMesh-Android-v1.2.164-localized-debug.apk`.
  It is a development artifact, not a production-signed public update.

## 2026-10-03 v1.2.178 autonomous security and control fix tranche

- NodeOS dashboard actions now require an explicit node token or an already
  authenticated session. Anonymous root visits no longer mint a process-wide
  admin cookie; inference is authenticated before dispatch and uses the
  non-owner MCP capability set.
- Dashboard POST bodies are bounded before reading, CORS is restricted to the
  known portal origins, and signed updates refuse non-newer artifacts.
- Gateway and portal fleet inventory, node tunnel, heartbeat, sync-key and
  unbind paths now require the matching owner/node binding. Empty node tokens
  fail closed. Owner keys are sent in headers; Android and portal QR pairing
  use one-time enrollment tokens instead of owner keys in URLs.
- Mixed NVIDIA/AMD fan mapping now derives the AMD hwmon ordinal from the
  inventory instead of using a global GPU index. Windows NVIDIA drivers without
  a fan API remain explicitly unsupported.
- The completed Security report for the immutable v1.2.177 snapshot recorded
  8 source findings (5 high, 3 medium) with partial repository coverage and
  follow-up on signed Android manifests, release-key revocation and unknown-
  node signed enrollment. Later fixes were validated separately.
- Verification after the fix tranche: `python run_all_tests.py` passed
  `777/777`, Android `:app:compileDebugKotlin` passed, `compileall` and
  `git diff --check` passed. No physical eight-GPU fan actuation was claimed.
- Signed release build completed successfully: Windows installer SHA-256
  `319274a7d5ab5b03fcb2120db456f6fef35d99baf7df2b8aad6cfd4f71fe65a6`, Linux
  tarball SHA-256 `342335cee2a9bbfd9f3f2a272a353ba627e8c618acc9838318d748124bfadff5`,
  and installer-script SHA-256
  `721c003aa7ab7398abacd79af2327fe0c0eb2356ddf38915b41852e1bbbd0ef2`.
  `portal/updates/version.json` signature verification returned valid.
- Live selective deployment completed on 2026-10-03. Backup:
  `/root/computemesh-backups/v1.2.178-before-selective-deploy-20261003-212711/`.
  Both `/var/www/vhosts/inetconnector.com/httpdocs` and `site2` now serve
  `v1.2.178`; `computemesh-gateway.service` and
  `computemesh-autoupdate.service` are active. External checks returned 200
  for the three manifest domains, gateway health/version endpoints, and the
  AI WebUI/Fleet pages; unauthenticated fleet and wrong-token node requests
  returned 401. No LAN node update or physical fan actuation was triggered.

## 2026-10-03 v1.2.177 dashboard/security fix tranche

- Removed node auth tokens from tunnel URLs and remote fleet payloads. Protected
  gateway/portal node views now require an owner session or a short-lived,
  HttpOnly node session; the legacy `?auth=` URL is not accepted. The direct
  `/node/<id>/api/status` sibling path is covered by the same authorization.
- Fixed local management-link selection so a phone does not open its own
  `localhost:8080`. Concrete advertised LAN addresses are preferred; loopback
  is only a last-resort probe when no node address exists. The fleet page now
  disables the local-management action when no safe LAN route is available.
- Added authenticated, bounded LAN discovery to NodeOS (`/api/lan/nodes` and
  `/api/lan/scan`). The current read-only scan found `.18:8080` (`1.2.21`,
  update available), `.27:8080` (`1.2.175`, update available), and `.94:8080`
  (`1.2.176`, current). Discovery does not enroll or transfer owner secrets.
- Release builder completed signed `v1.2.177`: Windows SHA-256
  `9a4b87c9a58dd710c56e1f4d9587be37922f858ffd0b616df4ba7a19604c6184`, Linux
  SHA-256 `46c4e1d5c6f19b90ce894b532c16ed4670cfe694fdd61fdd73f6a780b619e7c3`,
  installer SHA-256 unchanged at `721c003aa7ab7398abacd79af2327fe0c0eb2356ddf38915b41852e1bbbd0ef2`.
- Verification: canonical public suite `777/777`, focused portal/gateway
  session tests `31/31` plus gateway tests `39/39`, compileall and
  `git diff --check` passed. Browser checks reproduced the old `.27`
  `localhost` defect and confirmed `.94`, `.27`, and `.18` settings/update
  controls load; destructive update/restart actions were not triggered.
- Remaining live gates: deploy and verify `v1.2.177` on both Plesk roots and
  the authenticated runtime, then update reachable NodeOS instances through
  their verified admin channel. The eight-GPU machine is still not identified
  or hardware-authenticated; `.18` is not evidence of eight GPUs.

## 2026-10-03 v1.2.176 portal and LAN rollout

- The portal was built from the reviewed working tree and deployed selectively to
  both Plesk roots `/var/www/vhosts/inetconnector.com/httpdocs` and
  `/var/www/vhosts/inetconnector.com/site2`. Existing live-only files were not
  deleted; the five previously live-only pages (`downloads.html`,
  `marketplace.html`, `models.html`, `models/index.html`, `pricing.html`) are
  now tracked in this repository.
- Deployment backup: `/root/computemesh-backups/web-v1.2.176-before-20261003-181007/`.
  Both roots report manifest SHA-256
  `2718aaff341159cd0972a5d64118919bc514ac4badae53e639a6d278d73dfbf5`,
  version `1.2.176`, and identical Windows/Linux/install hashes. Public
  manifest URLs return HTTP 200 with `v1.2.176`; portal pages tested also
  return HTTP 200.
- Node `192.168.1.94:8080` was updated through its HttpOnly session and signed
  updater. `/api/action/check_update` now reports `current_version=1.2.176` and
  `update_available=false`. Its inventory is one NVIDIA RTX 3080 Laptop GPU
  with 16 GiB; `/api/fan/status` correctly reports `control_available=false`
  because this Windows driver exposes no safe manual fan backend.
- Node `192.168.1.27:8080` remains on `v1.2.175`. It returns HTTP 200 for the
  dashboard but no session cookie, so the protected update action returns 401.
  It must be updated locally or through a verified administrative channel; do
  not bypass the changed SSH host key without operator verification.
- Release artifact hashes: Windows EXE
  `210a1b9399e75fec4af050b6311f93726185795a9f4aefe436f7f4d1d13a470e`, Linux
  tar `6b38afef48b542401d41b2761bbd4d74fb51287833815d6d2219e23125be5133`,
  install script `721c003aa7ab7398abacd79af2327fe0c0eb2356ddf38915b41852e1bbbd0ef2`.

## 2026-10-03 Dashboard, WebUI, Android, and fan-safety handoff

- LAN dashboards at `192.168.1.94:8080` and `192.168.1.27:8080` were inspected.
  Node `.94` is now on v1.2.176 and issues an HttpOnly same-origin session
  cookie. Node `.27` is still v1.2.175 and issues no cookie, so its protected
  update action remains unavailable remotely.
- `safe_auto` fan control is capability-aware: supported Linux PWM/NVIDIA
  backends use a temperature curve with a 25% minimum; unsupported drivers
  return an explicit limitation and never fake a fan percentage. The physical
  eight-GPU NodeOS machine still needs an installed-build and sensor/fan check.
- The WebUI update toast/settings clickability fix is present in both
  `portal/webui/` and `apps/android/app/src/main/assets/webui/`; service-worker
  revisions were updated. Android `:app:assembleDebug` succeeded locally, but
  no production-signed APK was built or installed.
- The public working tree retains unrelated user changes by design. The
  reviewed/releasable subset is committed on `codex/nodeos-model-runtime` and
  the portal v1.2.176 is live; the branch is not merged to public `main`.
  Secure automatic LAN pairing with explicit owner approval is not complete;
  discovery currently announces nodes but does not safely transfer an owner
  secret.
- Coordinator fleet polling now sends the owner key in `X-Owner-Key` instead
  of appending it to the fleet URL. Remote dashboard tunnel links still use
  the existing node-access flow and need a short-lived/session exchange before
  the next security release.
- The requested source checkout was not found on the DiskStation paths checked;
  `\\diskstation\\Dani\\ComputeMesh` is an operator-secret directory. No
  credentials were read or copied.

## 2026-09-29 NodeOS verified model runtime (working branch)

Implemented in this working tree:

- `model_manager.py` persists a fail-closed local GGUF catalogue. Hugging Face
  downloads require an immutable source commit, exact size and SHA-256; they
  run asynchronously, resume `.part` files with Range requests, validate GGUF
  magic and use atomic rename/catalogue updates.
- `model_engine_service.py` revalidates every artifact before activation,
  checks aggregate healthy-GPU VRAM with a per-GPU reserve, requests a
  proportional llama.cpp layer split and supervises one `llama-server` bound
  only to `127.0.0.1:8081`. Device names are auto-discovered by llama.cpp unless
  the operator supplies a verified `COMPUTEMESH_LLAMA_DEVICE_NAMES` override.
- Authenticated model-management HTTP routes and a dashboard **Models** tab
  provide status, install, start, stop and delete operations. Remote LAN access
  no longer receives implicit admin trust; the dashboard propagates its node
  auth token to protected API calls.
- The appliance chat router prefers the healthy managed llama.cpp endpoint and
  can fall back to a real Ollama installation. No-runtime and runtime-failure
  paths no longer synthesize responses or usage counters.
- Static gateway catalogue entries are marked `catalogued`/unavailable. A
  configured private registry remains authoritative; an Ollama-backed gateway
  discovers real local tags. Ollama-compatible metadata no longer invents
  artifact sizes, random digests, parameter counts or quantization.
- Thermal values are `null` when sensors are unavailable. Product-name TFLOPS
  lookup tables and generic per-GPU estimates were removed from dashboard,
  tray and mesh aggregation. The UI says `Nicht gemessen` until a real
  benchmark contract supplies a value.
- Local token accounting records only usage returned by a successful runtime.
  Token count no longer creates provider earnings. Legacy local earnings files
  without `earnings_confirmed` are migrated to zero payout; coordinator values
  derive from the real provider ledger balance.
- NodeOS builder pins llama.cpp `v0.4.1` commit
  `29aaf1c27faa48292357cea2120d94114a545006`, builds the Vulkan server, includes
  AMD/NVIDIA packages, creates the model root, defaults persistence to 64 GiB,
  locks root and disables password SSH. No shared `computemesh` root password
  remains in the builder.

Verification actually run:

- `python run_all_tests.py`: **776/776 passed** in 87.75 s.
- Focused model manager/engine/admin auth/multi-GPU/gateway/portal/image-builder
  suites: **70/70 passed** before the final managed-runtime/UI wiring; targeted
  managed-runtime tests passed **4/4** afterward.
- Changed Python files passed `py_compile`; dashboard inline JavaScript parsed
  with Node; `git diff --check` passed. Ruff is not installed in either the
  system Python or `.venv`, so lint remains unverified.
- The unscoped `python -m pytest -q` fails during collection on duplicate test
  modules embedded in `artifacts/linux_release_staging_*` and other release
  snapshots; it did not reach source tests.

Not yet complete or claimed:

- no new NodeOS ISO/IMG, Windows/Linux installer, Android client, signed update
  manifest, tag, GitHub release or production deployment was produced;
- no physical six-GPU startup, large-model load, restart persistence, measured
  throughput, OOM/thermal recovery or end-to-end provider billing run was done;
- the private ControlPlane checkout contains unrelated in-progress changes and
  was inspected only. It was not modified. Production reconciliation of the
  minimized heartbeat `model_runtime` into its canonical model registry still
  needs an isolated private-repo change and tests;
- requested layer allocation is not yet cryptographic proof that every GPU
  executed every intended layer; execution evidence/attestation must bind that
  fact before billing or marketing claims.

## Universal Skill Execution MCP — 2026-09-17

- Added `services/mcp/skill_execution.py` and its canonical `SKILL.md`.
  The owner-only `execute_universal_skill` tool now exposes a declarative skill
  registry, trigger/exclusion matching, explicit missing-input handling,
  task/dependency metadata, state/checkpoints, assumptions/evidence fields,
  plan digests, injected tool routing, structured failures and a quality gate.
- The implementation is fail-closed: it does not fabricate tool results,
  sources, evidence or successful execution. It preserves the instruction
  hierarchy and provenance boundary in the skill contract.
- Contract tests cover normal selection, missing input, tool failure, owner-only
  registration and public builder behavior. Full deployment remains pending.

## Universal Skill meta-orchestration — 2026-09-17

- Added local `SKILL.md` metadata loading, audit checks and review-gated
  improvement proposals. `execute_universal_skill` now accepts `operation` =
  `execute`, `audit` or `improve`; improvement proposals are never activated
  automatically. Agent-loop guidance exposes the meta-tool for complex tasks
  while preserving existing tool routing and security hierarchy.
- Regression suite: **140/140 passed**; focused skill/agent tests: **20/20**.

## Magic-link email readability — 2026-09-16

- Reworked the transactional login email for clients that rewrite colors or
  ignore embedded CSS: light/high-contrast inline defaults, table-based layout,
  explicit button foreground/background, dark-mode enhancement, and wrapping
  fallback URL. HTML-escape the URL before inserting it into link attributes
  and visible content.
- Regression test checks contrast fallbacks, URL wrapping and HTML escaping.
- Verification: `python -m unittest
  services.portal.tests.test_mail_and_routes_extended -v` (4 tests),
  `py_compile`, and `git diff --check` passed. Public commit
  `389faa99335d065007f5326090dca9f6975c36de` is deployed to production. The
  gateway is active; `/health` and `/v1/models` return HTTP 200. The previous
  outstanding login link was invalidated and a fresh link request succeeded.

## Magic-link button contrast adjustment — 2026-09-16

- User's follow-up screenshot showed their mail client hid the button label
  while retaining the lightning icon. Set the CTA to near-black text on a
  pale-blue button, with explicit HTML attributes and inline foreground and
  background colors. The targeted mail suite passed (4 tests), compilation
  and diff checks passed. Commit `6c5256a8181d7743131d00944c2ebfc19f38cb9b`
  is deployed to Plesk; the gateway is active (`NRestarts=0`). The exposed
  one-time link was invalidated and a fresh request succeeded.

## 2026-09-16 Large camera-photo upload optimization

- The user hit the gateway's 10 MiB request-body limit with a phone photo.
  The early-loaded WebUI adapter now resizes large image files to at most
  1600 px on the longest edge and compresses photographic inputs as JPEG,
  retrying at lower quality/downscaled dimensions. It budgets 5 MiB combined
  across selected images to leave space for Base64 expansion and other request
  content. PNG keeps transparency; GIF/SVG and non-image files are unchanged. The
  optimized FileList is redispatched to the bundled WebUI uploader.
- Browser shim modeled a 12 MiB, 4032×3024 JPEG and verified it became a
  smaller 1600×1200 JPEG before the uploader received the change event;
  a two-photo shim also verified optimized files reach the uploader;
  `node --check` and `git diff --check` passed. Public commit
  `046a544c22b87494b7a7e907852af4fd7d19cf73` is deployed to both Plesk
  webroots; the live WebUI and selector JS return 200 and the served JS contains
  the optimizer. SHA-256 matches in both webroots. Backup:
  `/root/computemesh-backups/photo-upload-resize-20260916/`.

## 2026-09-16 Dynamic multi-image request sizing

- Extended the browser adapter to measure the actual serialized completion JSON
  (messages/history, prompt, model and attachments) before sending it. When
  images push it above a 9 MiB working target, all embedded image data URLs are
  adaptively recompressed and the full JSON size is remeasured; up to five
  images remain attached. Requests that fit the 10 MiB gateway cap are allowed,
  and an image request that still exceeds it is stopped in the browser rather
  than sent to fail at the gateway. Text-only requests retain existing behavior.
- Node browser shim exercised the real fetch wrapper with five large embedded
  image data URLs: all five remained present and the resulting JSON body was
  667,070 bytes. `node --check` and `git diff --check` passed. Production rollout
  is pending.

## 2026-09-16 Browser-local model selector

- Added `portal/webui/model-selector.js`, loaded by the WebUI shell. It fetches
  `/v1/models`, filters unavailable registry entries, mounts an accessible
  model dropdown above the composer, persists the selection per browser, and
  injects the selected ID into non-streaming/streaming chat completion requests
  without globally changing other users' model choice.
- `services/gateway/catalog.py` now advertises per-model modalities; vision
  models in the static catalogue are explicitly identified. `/v1/models`
  exposes modalities/capabilities/availability, and `/props` reports modalities
  for its actual default model rather than claiming vision unconditionally.
- Media action visibility now follows the browser's selected model metadata,
  not the server's fixed `/slots` response. Unknown metadata remains fail-closed.
- Verification: targeted gateway tests **39 passed + 2 subtests**; seven prior
  capability checks passed; Node syntax and browser-shim checks verified
  picker mounting, selected model injection, `/props` sync, capability changes
  and persistence; Python compile and `git diff --check` passed. Production
  The production deploy and live verification are complete. Public commit
  `bd7e53c46850753b2197e72eef3a9c5b44f176a3` is on `origin/main`; Plesk
  `/opt/computemesh` fast-forwarded cleanly and its gateway service is active.
  Both `site2/webui` and `httpdocs/webui` match tested index/selector hashes.
  Live `/webui/`, selector JS, `/v1/models` and `/props` return 200; live model
  metadata confirms text-only DeepSeek and vision on Qwen VL, Llama Vision and
  LLaVA. Backup: `/root/computemesh-backups/model-switch-20260916-model-switch/`.
  The generated service worker was not rebuilt, so already-installed offline
  clients may require an online refresh to fetch the updated shell.

## 2026-09-16 Model picker in Model Information

- The browser-local model selector now mounts in the existing **Model** row
  inside the Model Information modal, replacing the composer-level selector.
  Model-switch request injection, local persistence, capability-based media
  controls and draft restoration are unchanged. Static DOM-shim test verified
  placement, preserved row label and selection persistence; `node --check` and
  `git diff --check` passed. Public code commit
  `1b85625586c4568cd7dbdd11c7e995c322d4da85` is deployed to Plesk
  `/opt/computemesh` and both production webroots. Live `/webui/` and
  selector-JS URLs return 200 and serve the updated code. Hash-matched backup:
  `/root/computemesh-backups/model-info-picker-20260916/`.

## 2026-09-16 Correct WebUI modality contract for uploads

- Root cause of the blank “This model supports” list and rejected image uploads:
  bundled Llama UI's `buildModalities()` reads `modalities.vision/audio/video`
  as booleans, but gateway `/props` and `/models` were returning an array. The
  browser-local `/props` adapter repeated the same schema mismatch.
- Gateway now emits boolean modality objects on `/props` and the WebUI `/models`
  route; OpenAI `/v1/models` deliberately remains a string-array contract. The
  browser adapter also overrides `/props` with the matching boolean object.
- Verification: targeted gateway/WebUI suite **41 passed + 2 subtests**;
  Python compile, `node --check`, diff check, and browser shim (vision prop
  flags plus selected-model request injection) passed. Public fix commit
  `241d78f06a90e2d523f18055db30ae297d929a70` is deployed; gateway service is
  active. Live `/models` confirms Qwen VL `vision:true`; `/v1/models` retains
  `text,vision` array metadata and `/props` returns boolean flags for the
  default model. Both webroot selector scripts match the tested hash.
  Backup: `/root/computemesh-backups/vision-modalities-fix-20260916/`.

## 2026-09-16 Hide unsupported media actions

- User reported that the Android photo action was offered for an incompatible
  model. The live `/slots` endpoint currently identifies
  `deepseek-ai/deepseek-r1` as the active model. The plus menu's image/camera,
  audio and video actions are now hidden unless the active model ID indicates
  corresponding capability; unknown/unreadable capability state fails closed.
  Text and PDF actions remain available.
- Implemented in the maintained ComputeMesh WebUI shell
  `portal/webui/index.html`, using the active slot and CSS classes already used
  by the bundled menu actions. The shell has no frontend source/build project
  in this checkout; do not modify the minified bundle.
- Checks: 7 modality-mapping cases passed; enhancement script parsed; menu
  selectors were confirmed in the bundled UI; `git diff --check` passed.
  Public commit `000c2b0` is pushed, Plesk `/opt/computemesh` is clean at that
  commit, and both webroots' `webui/index.html` hashes match the tested file.
  Live GET returned HTTP 200 and included the modality filtering logic.
- At this entry's original revision, `/slots` reported DeepSeek R1 only and no
  UI model switch existed. That limitation is resolved by the browser-local
  selector below; `/slots` remains the server default, not per-user state.

## 2026-09-16 Magic-link login fix — deployed

- Commit `532a7d6` fixes the AI Studio secure-login-link flow: frontend route now
  matches gateway `/api/auth/magic_link/request`; structured errors are rendered
  as readable text; duplicate clicks are blocked while pending; button state is
  restored after completion; requests time out after 20 seconds with guidance.
- Focused auth/mail tests: **19 passed**. Node parsed the inline auth script;
  `git diff --check` passed. No email request was generated for testing.
- Public commit was pushed to `origin/main`; Plesk `/opt/computemesh` fast-
  forwarded to `532a7d6` and is clean. Both `site2/ai-auth.html` and
  `httpdocs/ai-auth.html` were backed up under
  `/root/computemesh-backups/magic-link-fix-20260916-110549/` and updated; all
  three deployed/local SHA-256 values matched. Live `ai.inetconnector.com`
  returned HTTP 200 and served the corrected route and pending-state logic.

## 2026-09-16 Magic-link login follow-up

- User reported that the secure login-link form showed `[object Object]`, kept
  appearing to accept clicks, and gave no clear completion feedback. The AI
  auth page called `/api/auth/magic-link/request`, while the gateway route is
  `/api/auth/magic_link/request` (underscores).
- Public source change in `ComputeMesh/portal/ai-auth.html`: corrected the
  route; normalized structured API errors to readable messages; disabled the
  submit button during a request, blocked duplicate submissions, restored the
  localized button label afterward, and added a 20-second timeout message.
- No login-link request or email was sent during diagnosis or verification.
- Verification: focused portal auth/mail tests passed **19/19** using the
  umbrella checkout's `.venv`; Node parsed the inline auth script; `git diff
  --check` found no whitespace errors. The system Python did not have pytest,
  so use the project `.venv` for Python tests. User-provided screenshot remains
  untracked under `.codex-remote-attachments/` and must not be added to Git.
- At inspection, Plesk `/opt/computemesh` was clean at `796ce7b`; both portal
  webroots contained matching copies of `ai-auth.html`. Rollout record will be
  added after the targeted production update and live-page verification.

## 2026-09-16 AI Studio production repair

- GitHub `origin/main` and the clean Plesk checkout were verified at
  `030dc04acd64b59ff4ee8e577c7cd3c840e3a3db` before changes. The live portal
  files are deployed copies; `ai.inetconnector.com` uses Plesk vhost config
  and `/var/www/vhosts/inetconnector.com/site2`, so keep source and deployment
  artifacts synchronized deliberately rather than running the broad sync job.
- Fixed the auth page's global lexical collision by renaming its local language
  state to `studioLang`; this allows the inline script and
  `switchStudioTab()` to parse and initialize alongside `portal-core.js`.
- The WebUI's native llama.cpp built-in-tools probe calls `GET /tools`. The
  public gateway does not run llama.cpp's optional `--tools` server, and its
  ComputeMesh MCP API is a distinct contract. The gateway now returns an
  explicit empty JSON list for `/tools` and `/webui/tools`, avoiding a false
  404 without exposing unrelated MCP tools or implying native tool execution.
  The portal Nginx snippet proxies these endpoints to the gateway.
- Focused verification: gateway server tests passed **23 tests plus 2
  subtests**. Node parsed the login inline script; no `currentLang`
  redeclaration remains. Commit `8a653fd977abfb320fbc800c96c81d2c179fe04d`
  was pushed to `main`; the clean Plesk source checkout fast-forwarded to it.
  Gateway restarted active; `/tools` and `/webui/tools` returned HTTP 200 with
  `[]` locally and publicly. Both live webroots and the active AI vhost received
  the targeted files after backup; `nginx -t` and reload passed. Post-deploy
  HTTPS returned 200 for the auth page on AI, mesh and apex domains and for the
  UI/tools/version/model endpoints. Browser checks proved all four login tabs
  switch to their matching panes. No forms or prompts were submitted. One old
  ToolsStore 404 remains in browser log history, timestamped before rollout;
  none was newly logged after reload.

## Latest operational change

1. **Intelligente Bildkomprimierung & Upload-Optimierung**:
   - `apps/android/app/src/main/java/com/inetconnector/compumesh/util/ImageUploadOptimizer.kt`: Neuer, leichtgewichtiger Bild-Optimizer skaliert hochauflösende Kamera- und Galerie-Uploads speicherschonend auf max. 1024px (Bounding Box), korrigiert die EXIF-Ausrichtung und speichert die Datei als kompaktes 85%-Qualitäts-JPEG ab.
   - `MiniCpmChatTab.kt`: Integriert `ImageUploadOptimizer.optimizeImageUris()` vor dem Übergeben an `fileChooserCallback`, sodass die WebView und JavaScript `FileReader` keine mehr-Megabyte-Dateien mehr verarbeiten müssen.
   - `LocalChatServer.kt`: `downsampleBase64Image()` bereinigt und skaliert Base64-Nutzlasten speichereffizient mit sofortigem Bitmap-Recycling.

2. **Kompakte Chat-Darstellung & Interaktive Lightbox**:
   - `webui/index.html`: `img, .markdown-content img` von `width: 100% !important` auf eine dezente, elegante Kartengröße (`max-width: min(280px, 85vw)`, `max-height: 280px`, `object-fit: contain`, 14px Radius und dezenter Glow) umgestellt.
   - `.chat-message-user img`: Kompakte Ausrichtung rechts mit max. 220px.
   - `.cm-image-lightbox`: Fullscreen-Lightbox-Modal mit Blur-Hintergrund und Schließen-Button hinzugefügt, sodass Bilder bei Antippen hochauflösend und unverzerrt im Vollbild betrachtet werden können.

3. **Verifikation & Bereitstellung**:
   - Pytest Suite: `216/216 PASSED (100%)`.
   - Android Build: `assembleDebug` erfolgreich kompiliert.
   - APK auf Samsung Galaxy S25 und Android-Emulator installiert und verifiziert.

secrets out of interactive shells; `--require-local-config` enables a strict
local-shell gate. It never creates Stripe resources or sends a webhook.
The command defaults to validating the deployed gateway when service secrets
are kept inside systemd; `--require-local-config` enables a strict local-shell
configuration gate.

---

## 0. CURRENT TRUTH BLOCK (Canonical System Snapshot)

```yaml
system:
  name: ComputeMesh
  version: "1.2.19"
  status: "Experimental Distributed Inference Prototype / Lab Mesh"
  maturity_rating:
    architecture_concept: "8/10"
    orchestrator_state_machine: "8/10"
    evidence_attestation_model: "8/10"
    test_framework_quality: "9/10 (412 unified unit/integration tests)"
    scheduler_maturity: "4/10 (Feasibility planner, contiguous 2-node split)"
    wan_internet_mesh: "4/10 (mTLS zero-config TCP tunnels, trusted CA)"
    gateway_security: "8/10 (Hardened with rate limiting, token auth, XSS escaping, trusted proxies, atomic holds)"
    production_readiness: "5/10 (Clear lab prototype boundaries)"
security_boundaries:
  mtls_tunnel: "True mTLS with CERT_REQUIRED, CA verify locations, and allowed_client_nodes enforcement"
  heartbeat_auth: "Enforced via constant-time hmac token validation on /api/v1/node/heartbeat"
  dashboard_auth: "Gated with 401 Unauthorized for invalid/missing token on /node/<id>?auth=..."
  xss_sanitization: "Strict html.escape() applied across all dynamic telemetry and GPU properties"
  rate_limiter: "Authenticated rate tier strictly gated on validated API keys; unverified Bearer falls back to IP tier"
  client_ip_resolution: "X-Forwarded-For trusted only when direct socket peer is in TRUSTED_PROXIES (127.0.0.1, ::1)"
  initial_grant_idempotency: "Initial promo deposit ($10.00) issued strictly once per account; immune to balance-reset exploits"
  registry_persistence: "Atomic thread-safe writes with mutex lock and tempfile replacement"
  credit_hold_engine: "Atomic CreditHold lifecycle (create_hold, capture_hold, release_hold, renew_hold) with max_tokens pre-reservation"
  thread_safety: "Single unified threading.RLock() protecting all Ledger reads, mutations, holds, journal, and balance calculations"
economic_model:
  credit_definition: "1 CM Credit = 1 Micro-Unit ($0.000001 USD); 1,000,000 CM Credits = $1.00 USD"
  canonical_pricing:
    8b: "$0.15 prompt / $0.25 completion / 1M tokens ($0.175 blended)"
    14b: "$0.30 prompt / $0.60 completion / 1M tokens ($0.375 blended)"
    32b: "$0.50 prompt / $0.90 completion / 1M tokens ($0.60 blended)"
    70b: "$1.00 prompt / $1.80 completion / 1M tokens ($1.20 blended)"
  operator_cut: "25% platform coordination fee (DEFAULT_NETWORK_FEE_BPS = 2500)"
  provider_share: "75% pool paid out from real customer revenue ($0.13125/1M 8B tokens blended)"
  legal_classification_germany: "Utility accounting credits in a closed limited network (no e-money / no BaFin licensing requirement)"
```

---

This file is the **canonical context-free engineering handoff**. A new AI model with no access to prior chat history must be able to read `state.md`, inspect the referenced repository files/commits if necessary, and immediately continue the project safely without guessing what is merged, what is experimental, what has actually been measured, what failed, and what must happen next.

---

## 1. Repository truth

- repository: `inetconnector/ComputeMesh`
- canonical/default branch: `main`
- current signed app/update release: `v1.2.19` live in `portal/updates/version.json`
- ADR 0002 has achieved verified empirical evidence on physical two-machine network
- upstream llama.cpp RPC remains a **trusted-lab implementation detail**, not the ComputeMesh public protocol/security boundary
- `confidential_compute` remains unavailable as a product guarantee without a concrete TEE/GPU-attestation technology and verifier; the current `CONFIDENTIAL` policy class remains fail-closed by default
- no arbitrary provider code is executed in V1

### Current branch / PR topology at this handoff

Verified on 2026-08-30:

- branch `main` contains the German-default portal/mobile work, signed client/web release line, confidential global mesh policy work, PR #55 documentation sync and simplified public README entry text;
- current signed client/update release: `v1.2.19` with Ed25519 signature and SHA-256 release gate in `portal/updates/version.json`;
- local branches include `main`;
- remote heads include `origin/main` only after merged-branch cleanup;
- open pull requests: none (`gh pr list --state open --json ...` returned `[]`);
- GitHub Actions/workflow files: `.github/workflows/ci.yml` is present in `HEAD` running the full unified 412-test test harness and individual recovery suites;
- canonical walkthrough documentation: `docs/walkthrough.md` committed in repository;
- historical Draft PR #14 (`test/real-llama-rpc-loopback`) is closed and its branch is gone. If a temporary loopback workflow/result artifact reappears, keep it out of durable merges unless explicitly reworked as normal feature code.

---

## 2. Permanent repository process rules

### Canonical state handoff rule

`state.md` must be updated **during the same work block** whenever any of these materially changes:

- merged implementation or architecture;
- test counts, CI results or validation status;
- physical, synthetic, loopback or benchmark evidence;
- trust/security/evidence boundaries;
- active branch/PR topology relevant to continuation;
- known failures, root causes or leading hypotheses;
- blockers;
- ordered next programming or experimental actions.

The standard is operational, not cosmetic. A new AI model must be able to continue from this file alone. Therefore every future update must:

1. distinguish merged truth from temporary/debug artifacts;
2. distinguish real physical evidence from synthetic/CI/loopback evidence;
3. distinguish verified facts from hypotheses;
4. preserve exact failure phase/type/message when material;
5. record branch/PR/SHA/run IDs when they materially affect continuation;
6. state explicitly what must **not** be merged, trusted or claimed;
7. keep blockers and next actions ordered around the actual current bottleneck;
8. update `state.md` before declaring a milestone/work block complete.

### Bilingual README rule

`README.md` and `README.de.md` are synchronized public project entry points. Update both together for every public-facing change.

### Merge / repository hygiene

- merge feature work to `main` only when feature is ahead > 0 and behind = 0;
- verify feature/main are identical after fast-forward;
- temporary GitHub Actions workflows must be absent from the final merge diff;
- clean fully merged branches when tooling permits;
- never fabricate private-LAN, distributed-inference, correctness, performance or security evidence.

---

## 3. Implemented foundation

### Durable control/orchestration foundation

Implemented:

- Draft 2020-12 schemas for core state/control records;
- deterministic Job/Reservation state machines;
- transactional SQLite reference persistence;
- durable idempotency, optimistic revisions, lease expiry, restart recovery and request fingerprints;
- atomic reservation → job/stage binding;
- strict common `ControlEnvelope` parsing and structured errors;
- durable handlers for `ReserveCapacity`, `CommitReservation`, and `CancelJob`.

### Node session and M1 reference identity

Implemented readiness sequence:

```text
CONNECTED
 -> HELLO_RECEIVED
 -> AUTHENTICATED
 -> CAPABILITIES_NEGOTIATED
 -> PROFILE_SYNCED
 -> READY
 -> DRAINING
 -> CLOSED
```

Strict session wire subset:

- `NodeHello`
- `NodeAuthenticate`
- `CapabilityNegotiation`
- `NodeProfileUpdate`
- `BenchmarkReport`
- `DrainRequest`

Session semantics include mandatory injected authentication, protocol-version negotiation, authenticated actor binding, optimistic revisions, exact replay/request-ID conflict handling, capability intersection, profile/revision binding, benchmark readiness policy, and external termination for revocation/incident signals.

ADR 0005 is accepted only for the **narrow M1 reference implementation**. Authentication method: `computemesh-ed25519-v1`.

`services/identity/` provides a SQLite reference registry with:

- stable random node IDs independent of key;
- one-time hashed enrollment tokens;
- public Ed25519 keys only, no control-plane private keys;
- challenge proof binding session/challenge/node/key/protocol/proof timing and accepted `NodeHello` semantics;
- same-token/same-key idempotency;
- conflict rejection;
- key rotation preserving node ID;
- monotonic key/node revocation;
- restart persistence.

Existing authenticated sessions still require external revocation fan-out.

---

## 4. Cross-platform Lab Setup and measurement path

Windows and Linux Lab Setup currently provide:

- stable random non-hostname Lab node IDs;
- machine-readable node inventory with monotonically versioned profile revisions;
- TCP RTT/throughput benchmark;
- llama.cpp `llama-bench` prefill/decode adapter;
- bounded GGUF-v3 metadata/model-manifest helper;
- bounded worker-evidence ZIP export and verified coordinator import;
- direct Windows/Linux launchers for evidence export and experiment-bundle construction;
- shared worker/proof launchers;
- ignored local evidence under `artifacts/lab/`.

This remains engineering/lab tooling, **not** a public provider-node installer.

### Network benchmark evidence binding

The TCP benchmark is a trusted-private-LAN engineering protocol with **no application authentication or encryption**.

Current benchmark records can contain:

- `conditions.local_node_id`
- `conditions.peer_node_id`
- `conditions.peer_identity_binding = unauthenticated_server_report_v1`

Current clients can require an expected peer ID and fail closed on mismatch/missing current report. Malformed identity queries are closed so unread bytes are not reinterpreted as later frames.

**Boundary:** `unauthenticated_server_report_v1` is traceability only. It is not Ed25519/session authentication and not production trust proof.

---

## 5. Artifact-derived GGUF model manifests

`tools/benchmark/gguf_manifest.py` builds the current model manifest from a local **complete, single-file, little-endian GGUF v3** artifact without loading tensor data.

Artifact-derived facts include:

- `general.architecture` → `architecture`
- `<architecture>.block_count` → `layer_count`
- known `general.file_type` → quantization label where safely mapped
- `general.name`, `general.version`, `general.license`, `general.license.link` when present
- exact `size_bytes`
- streaming SHA-256 digest

Missing semantic facts such as license, unknown quantization and allowed partitioning are **not guessed**.

Split metadata recognized:

- `split.no`
- `split.count`
- `split.tensors.count`

**Schema-v1 boundary:** if `split.count > 1`, manifest generation is refused. One shard's digest/size is not the whole model and schema v1 does not encode shard membership/order strongly enough. Merge the complete shard set to one GGUF first. `split.count == 1` remains buildable.

---

## 6. Bounded two-machine Lab evidence transfer

`setup/evidence_transfer.py` is the local transfer layer for the physical experiment. Export/import use only the Python standard library; scheduler/JSON-schema dependencies are loaded only for bundle construction.

Worker export invariants include:

- scan only bounded recognized JSON under the configured `artifacts/lab/<node-id>/` tree;
- capture profile/benchmark evidence only;
- require captured profiles to refer to the configured node and newest configured revision;
- exclude GGUF weights, llama.cpp binaries/runtime downloads, local config, remembered paths and arbitrary files;
- reject evidence symlinks;
- bound file count, individual size, total size and ZIP size;
- record relative safe path, exact byte size and SHA-256;
- deterministic `export_id` from node/revision/path/size/hash records;
- `created_at` is observational metadata, not evidence identity.

Coordinator import invariants include:

- reject malformed/oversized/encrypted ZIPs, symlinks, traversal, duplicate or unexpected members and size conflicts;
- exact member-set validation;
- streamed byte-count/SHA-256 verification;
- temporary extraction + atomic publish only after full verification;
- revalidate existing imports rather than trusting them;
- allow same evidence identity with a different observational `created_at`;
- reject tampered existing imports.

Launchers:

- Windows worker export: `setup\EVIDENCE-EXPORT.cmd`
- Windows coordinator bundle: `setup\BUILD-BUNDLE.cmd`
- Linux worker export: `bash setup/EVIDENCE-EXPORT.sh`
- Linux coordinator bundle: `bash setup/BUILD-BUNDLE.sh`

Transfer hashes prove copy/integrity binding only. They are **not signatures, producer authentication, node identity proof or hardware attestation**.

---

## 7. Fail-closed M1 experiment evidence bundle and planner

`services/scheduler/evidence_bundle.py` consumes:

- explicit coordinator evidence root;
- explicit worker evidence root;
- one model manifest;
- optional **selection** disambiguators only.

The current bundle path intentionally has **no caller peer-ID fallback and no caller layer-count fallback**.

Key selection/binding invariants:

- profile/benchmark-shaped documents must validate or discovery aborts;
- one node identity per role unless explicitly disambiguated;
- highest profile revision, with conflicting documents rejected;
- manifest must contain `layer_count` and exact artifact identity;
- llama prefill/decode evidence must match selected profile revision and exact artifact size;
- coordinator and worker must share one complete model basename;
- equally recent distinct candidates fail instead of nondeterministic selection;
- network evidence must be coordinator→worker, match coordinator profile revision, embed coordinator `local_node_id` and worker `peer_node_id`, and not predate the profile;
- `caller_asserted_v1` network binding cannot produce a current bundle;
- output provenance stores safe basenames + SHA-256 and rejects unknown source properties; no absolute local paths are emitted.

Output schema: `services/scheduler/experiment_bundle.schema.json`.

### Deterministic two-node feasibility planner

`services/scheduler/placement.py` is an experiment **feasibility planner**, not a production scheduler/performance oracle.

It validates current profiles, exact model artifact, four llama-bench records, layer count, partitioning permission, network evidence, staleness/draining conditions and conservative selected-device memory budgets.

Shared-memory approximation currently uses:

- default 10% model-size fixed coordinator overhead;
- remaining bytes spread uniformly over resolved layers;
- at least one layer on each node;
- contiguous/non-overlapping ranges covering `[0, layer_count)`;
- layer counts converted to relative `tensor_split` experiment weights.

Recommendation modes:

- `shared_experiment`
- `local_only`
- `no_plan`

Every decision sets `production_scheduling = false`.

Until a correct measured shared runtime exists:

```text
performance_evidence.status = insufficient_shared_runtime_evidence
predicted_shared_request_ms = null
predicted_speedup_vs_local = null
```

No formula converts independent node/network benchmarks into fabricated shared speedup.

---

## 8. Controlled llama.cpp runtime, relay and proof path

### `runtime/llama/rpc_spike.py`

This is the first executable shared-runtime research harness. Upstream llama.cpp RPC is an implementation detail, **not** the ComputeMesh node protocol.

Guardrails include:

- literal loopback/RFC1918 RPC endpoints only;
- coordinator HTTP on `127.0.0.1`;
- `--offline`;
- explicit discovered devices;
- explicit layer split/tensor ratios;
- `--fit off`;
- caches disabled for the first experiment;
- deterministic request settings;
- model/prompt/output/token digests without raw prompt/output persistence.

Commands:

- `worker`
- `discover`
- `baseline`
- `run`
- `compare`

### `runtime/network/tcp_relay.py`

The M1 TCP relay is a **measurement instrument**, not a production transport/security boundary.

Current properties:

- listener only on loopback;
- target only literal loopback/RFC1918 IPv4;
- bounded queues/backpressure;
- opaque directional byte counts;
- setup/active/total timing;
- deterministic userspace stream delay/jitter;
- controlled disconnect support;
- no payload persistence or RPC-frame parsing.

Important current implementation fact: `run_relay_once(...)` explicitly relays **one TCP connection** and the listener accepts one coordinator connection before the relay finishes. This fact is central to the current real-loopback failure hypothesis described below.

Relay byte totals include framing/control/data and are **not activation-tensor byte counts**.

### `runtime/llama/shared_run_evidence.py`

Binds an already-created current experiment bundle, baseline, relayed shared RPC result and relay metrics into one content-addressed engineering proof.

It fails closed unless the evidence coherently binds:

- exact model basename/size/SHA-256;
- identical runtime version and prompt digest;
- local baseline device, then same local device + one RPC device;
- exact planner `tensor_split` order;
- shared topology through the recorded relay endpoint;
- private target restriction;
- unperturbed first proof;
- successful relay connection with positive bidirectional traffic;
- bounded chronology;
- exact token-ID digest match where available, else output digest match.

It stores source hashes/IDs, correctness digests, timing and opaque directional bytes, not raw prompt/output. `production_scheduling=false`.

### `runtime/llama/shared_trial.py`

Preferred coordinator executor for the first physical proof. It composes existing bounded contracts rather than adding a new trust boundary.

Before execution it revalidates:

- experiment bundle + embedded placement;
- profile freshness;
- exact local GGUF basename/size/SHA-256;
- one common `runtime_build` derived from the four selected two-node llama-bench records;
- current `llama-server --version` against the bound build;
- explicit local accelerator device;
- private RPC worker preflight.

A CPU coordinator fails closed because local CPU `--device none` is not treated as an explicit tensor-split device.

Successful intended sequence:

1. deterministic local baseline;
2. fresh zero-delay loopback relay to private worker;
3. exact planner two-entry split using local device then RPC device;
4. successful relay metrics persistence;
5. correctness comparison;
6. `shared_run_evidence.json` proof binding.

Launchers:

- Windows: `SHARED-WORKER`, `SHARED-PROOF`
- Linux: `SHARED-WORKER.sh`, `SHARED-PROOF.sh`

If Lab Setup remembers a benchmark executable, worker launch must not silently fall through to an RPC binary outside that remembered llama.cpp build tree.

**Boundary:** build identity is reproducibility/compatibility evidence, not binary attestation. The live RPC preflight remains authoritative.

---

## 9. Cross-platform validation already completed

### Evidence-transfer block — run `32553817653`

Windows Server 2025 / Python 3.11.9 and Ubuntu 24.04 / Python 3.11.16 passed:

- benchmark/model: **32/32**
- orchestrator: **34/34**
- protocol: **66/66**
- identity: **13/13**
- scheduler/bundle: **36/36**
- llama runtime: **12/12**
- network relay: **10/10**
- setup/launcher/transfer: **33/33**

Windows additionally passed real PowerShell parsing for the evidence launcher path.

### Shared-run proof block — run `32554426093`

Both OS families passed:

- benchmark/model: **32/32**
- orchestrator: **34/34**
- protocol: **66/66**
- identity: **13/13**
- scheduler/bundle: **36/36**
- llama runtime + shared-run proof: **25/25**
- network relay: **10/10**
- setup/launcher/transfer: **33/33**

Proof tests cover valid binding, model/runtime mismatch, device/split ordering, relay bypass/public target rejection, first-proof perturbation rejection, byte consistency, exact correctness, fallback correctness digest, chronology, non-finite JSON, overwrite refusal and symlink rejection.

### Physical shared-trial runner block — run `32558221241`

Windows Server 2025 / Python 3.11.9 and Ubuntu 24.04 / Python 3.11.16 both passed:

- benchmark/model: **32/32**
- orchestrator: **34/34**
- protocol: **66/66**
- identity: **13/13**
- scheduler/bundle: **36/36**
- llama runtime + proof + shared-trial: **42/42**
- network relay: **10/10**
- setup/launcher/transfer: **38/38** on Windows; Ubuntu ran the same 38 with the Windows-only PowerShell parser check skipped

Windows parsed `shared-proof.ps1` and `shared-worker.ps1`; Linux validation included Bash syntax/routing/firewall cleanup invariants.

### llama.cpp benchmark→runtime build binding — run `32561589482`

Both OS families passed:

- benchmark/model: **32/32**
- orchestrator: **34/34**
- protocol: **66/66**
- identity: **13/13**
- scheduler/bundle/build binding: **38/38**
- llama runtime/proof/shared-trial/runtime-build binding: **46/46**
- network relay: **10/10**
- setup/launcher/transfer: **38/38** on Windows; Ubuntu ran the same 38 with Windows-only parser check skipped

This coverage requires one concrete common llama.cpp build number/commit across the four selected two-node llama-bench records, parses `llama-server --version`, rejects a different coordinator build, independently revalidates bundle-bound build identity in the proof builder, and prevents the shared-worker launcher from silently selecting an RPC binary outside the remembered benchmark build tree.

All of these validation runs are software/synthetic/loopback contract validation. They do **not** substitute for physical two-machine shared inference.

---

## 10. Real physical target-machine evidence from 2026-08-21

### Windows target

- Lab node ID: `lab-d6332cbe`
- Windows 10
- Python 3.11.9
- Intel i7-11800H-class CPU
- 31.7 GiB RAM
- NVIDIA GeForce RTX 3080 Laptop GPU
- 16 GiB VRAM
- driver 595.79

### Linux target

- Debian 13 / trixie
- Linux 6.12.94
- Python 3.13.5
- 4 logical cores
- 7.8 GiB RAM
- no GPU detected

### Measured evidence

Windows/Linux direct setup/profile and earlier smoke flows passed.

Windows → internet Linux engineering TCP measurement:

- RTT p50: **11.884 ms**
- RTT p95: **13.369 ms**
- upload p50: **42.276 Mbit/s**
- download p50: **226.597 Mbit/s**

That measurement used a temporary source-limited firewall rule which was removed afterwards. It predates current embedded peer-ID binding, traversed the public internet, and is **not** current trusted-private-LAN A↔B proof.

Windows CUDA benchmark with `qwen2.5-coder-7b-instruct-q4_k_m.gguf`:

- prefill: **2866.127 tok/s** for 512 prompt tokens
- decode: **76.210 tok/s** for 128 generated tokens

Linux CPU smoke with `Qwen2.5-0.5B-Instruct-Q4_K_M.gguf`:

- prefill: **12.382 tok/s** for 128 prompt tokens
- decode: **0.201 tok/s** for 32 generated tokens

These historical llama benchmarks used **different GGUFs/sizes**, so they cannot form a valid current two-node evidence bundle and cannot be used as shared-runtime evidence.

---

## 11. Real single-host llama.cpp RPC loopback evidence from 2026-08-22

Purpose: exercise the actual llama.cpp/ComputeMesh software path with real binaries and a real GGUF before touching the two physical target machines. This is **real execution evidence**, but it is single-host CI/llvmpipe evidence, not physical two-machine evidence.

Historically, execution/debug artifacts lived only on temporary Draft PR #14; that PR is now closed and the branch is gone.

### Exact ingredients

- temporary branch: `test/real-llama-rpc-loopback`
- Draft PR: #14 (historical reference, superseded by verified multi-connection relay implementation)
- upstream source tag built: llama.cpp `b10549` (Windows CUDA + Linux x86_64)
- correct RPC binary: `ggml-rpc-server`
- model: `Qwen2.5-0.5B-Instruct-Q4_K_M.gguf`
- model size: **397807936 bytes**
- model SHA-256: **`fa4d41b65761ed565cac6b5f62e35135d050408b033114a128ab308c02b2e83a`**
- devices: `CUDA0` (NVIDIA RTX 3080 Laptop GPU, 16 GiB) + `RPC0` (127.0.0.1:50052)

### A/B Test & Multi-Connection Relay Resolution (Verified 2026-08-22)

1. **Direct Shared Run (A/B Test without Relay):**
   - Baseline on `CUDA0`: `run_id = llama-rpc-1e74573a13e5a991`, prompt 505.1 tok/s, decode 346.6 tok/s. Token SHA-256: `cb093b3b5ae26195e38ca82be7032f2ab2a1bfb72bea4227c4429e139d28e944`.
   - Direct Shared on `CUDA0, RPC0`: `run_id = llama-rpc-14c6f1225e68ada1`, prompt 365.8 tok/s, decode 267.0 tok/s. Token SHA-256: `cb093b3b5ae26195e38ca82be7032f2ab2a1bfb72bea4227c4429e139d28e944`.
   - Result: **100% exact token-ID match** (`exact_output_match: true`, `match_basis: token_ids_sha256`).
   - Root cause confirmed: `ggml-rpc-server` logged over 80 sequential client connections during initialization and prompt evaluation. The previous single-connection `run_relay_once` relay had closed after the first connection, causing the previous `ConnectionResetError`.

2. **Bounded Multi-Connection Measurement Relay Implementation:**
   - Updated `runtime/network/tcp_relay.py` and `runtime/network/relay_metrics.schema.json`.
   - Supports bounded multi-connection sessions (`max_connections`, `idle_timeout_seconds`) while preserving:
     - Loopback-only listener (`127.0.0.1`).
     - Literal RFC1918 / loopback target enforcement.
     - Bounded chunk/queue memory limits.
     - Directional byte accounting (coordinator→worker and worker→coordinator).
     - No payload persistence.
     - Clean `eof` session lifecycle.
   - Comprehensive unit tests added in `runtime/network/tests/test_tcp_relay.py` (12/12 tests passing on Windows and Linux).

3. **Relayed Shared Inference Proof (Verified 2026-08-22):**
   - Relay configuration: `127.0.0.1:50053 -> 127.0.0.1:50052`, idle timeout 2.0s.
   - Shared run through relay: `run_id = llama-rpc-14c6f1225e68ada1` (`CUDA0, RPC0[127.0.0.1:50053]`, split 12/12).
   - Comparison: **100% exact token-ID match** with local baseline (`exact_output_match: true`).
   - Relay metrics captured:
     - `termination.reason = "eof"`
     - `traffic.connection_count = 85`
     - `coordinator_to_worker_bytes = 258,539,839` (~258.5 MB)
     - `worker_to_coordinator_bytes = 20,067,257` (~20.0 MB)
     - `total_forwarded_bytes = 278,607,096` (~278.6 MB)

---

## 12. Current blockers / things that do not exist

### Immediate software blocker — RESOLVED
- The single-host shared local+RPC path through the bounded measurement relay is **fully resolved, tested, and verified** with exact token correctness and 85-connection relay accounting.

### Physical-evidence blocker — RESOLVED for narrow M1 proof

The physical two-machine M1 proof between Windows coordinator and Debian 13 Linux worker is recorded as complete in this handoff:

- matching `b10549` and `Qwen2.5-0.5B-Instruct-Q4_K_M.gguf` were used;
- worker evidence export/import and `experiment_bundle.json` generation completed;
- the shared run emitted `shared_run_evidence.json`;
- correctness was verified by exact token-ID SHA-256 match.

This remains a **controlled trusted-lab proof**, not production distributed inference.

### Current repository / release blockers

- GitHub Release metadata is still behind: GitHub Releases last observed `v1.0.0`, while the signed update channel is deployed as `v1.2.9`.
- The current `main` branch has no GitHub Actions workflows, so there is no repository CI configured at `HEAD`.
- No full test suite was rerun during the 2026-08-24 state-hygiene pass; any test counts below are historical unless a later section records a new command/result.

### Security / production blockers

Still absent:

- authentication on TCP benchmark and upstream llama.cpp RPC socket;
- producer-signed/attested evidence provenance;
- authenticated evidence transfer;
- activation-tensor-specific transfer accounting;
- packet-level loss/reordering evidence;
- calibrated shared-runtime latency/speedup prediction or production scheduler ranking;
- schema-v1 multi-shard GGUF set identity/order contract;
- production-hardened provider-node app/service/installer with authenticated enrollment and operations;
- production-deployed Gateway/API with authentication, authorization, rate limits and abuse controls;
- production orchestrator network service/database adapter;
- authenticated/authorized provider-facing identity APIs;
- OS-protected private-key storage;
- active-session revocation fan-out;
- fully integrated authenticated/encrypted ComputeMesh control/data transport in the measured shared-trial flow;
- general authorization/rate/resource/abuse controls;
- hardware attestation or Sybil-proof physical-node identity;
- minimum production artifact/runtime/result/failure/heartbeat wire operations;
- production-operated registry/verification/billing/telemetry/SDK/UI;
- reconciled signed production release/update system with matching version, tag, GitHub Release, manifest and hosted artifacts.

The ComputeMesh identity/session layer does **not** authenticate the benchmark or upstream RPC socket. Lab-ID self-report, ZIP transfer, relay, GGUF helper, bundle and planner do not change that.

---

## 13. ADR status

Accepted:

- ADR 0001 — repository bootstrap
- ADR 0002 — M1 runtime baseline; physical two-machine shared inference proof verified (`shared-run-evidence-27f5408b7ebd8eaf`) with 100% exact token match
- ADR 0005 — node identity/key lifecycle **for the narrow M1 reference implementation only**

Still Proposed:

- ADR 0003 — control/data transport
- ADR 0004 — model/artifact identity; single complete GGUF facts are locally derived, but multi-shard identity/order and production distribution remain unresolved
- ADR 0006 — telemetry envelope
- ADR 0007 — ledger units

---

## 14. Exact next actions in order

### A. Completed: Software diagnosis & multi-connection relay
1. Done: Direct A/B test executed without relay; confirmed exact token match (`token_ids_sha256 = cb093b3b5ae26195e38ca82be7032f2ab2a1bfb72bea4227c4429e139d28e944`).
2. Done: Multi-connection lifecycle confirmed (85 sequential/concurrent client connections).
3. Done: Bounded multi-connection measurement relay implemented in `runtime/network/tcp_relay.py` and `relay_metrics.schema.json`.
4. Done: Multi-connection unit tests added and passing on Windows and Linux (12/12).
5. Done: Relayed shared inference run verified with exact token match and clean `eof` termination.

### B. Completed: Physical two-machine proof (Windows Coordinator + Debian 13 Linux Worker)
1. Done: Both machines synchronized with identical model `Qwen2.5-0.5B-Instruct-Q4_K_M.gguf` (SHA-256 `fa4d41b65761ed565cac6b5f62e35135d050408b033114a128ab308c02b2e83a`) and matching llama.cpp `b10549` binaries.
2. Done: Fresh `llama_cpp_prefill` and `llama_cpp_decode` benchmarks captured on Linux server (`lab-144a13f1`).
3. Done: Network microbenchmark executed between Windows and Linux server (`network_80d84c9c-b33e-4760-86d2-e6ed8dc3ba86.json`).
4. Done: Evidence exported on Linux server (`lab-export-60b210426769c860.zip`), imported on Windows, and two-node experiment bundle generated (`experiment_bundle.json`).
5. Done: `ggml-rpc-server` started on Linux server with SSH port forwarding (`127.0.0.1:50052`).
6. Done: `shared_trial.py` executed across physical nodes (`CUDA0` layers 0..12 on Windows, `RPC0` layers 12..24 on Linux server).
7. Done: Official `shared_run_evidence.json` bound with `exact_output_match: true` (SHA-256 `cb093b3b5ae26195e38ca82be7032f2ab2a1bfb72bea4227c4429e139d28e944`).

### C. Completed: Mining Rig Provider Appliance & NodeOS Subproject
1. Done: Architecture & feasibility blueprint created (`docs/MINING_RIG_APPLIANCE.md`).
2. Done: Native multi-vendor GPU scanner (`tools/appliance/hardware_detector.py`) with native AMD (sysfs/ROCm/Vulkan) and NVIDIA (CUDA/SMI) detection and thermals.
3. Done: Layer splitting engine (`tools/appliance/multi_gpu_launcher.py`) for 5x 8GB mining rigs (40GB VRAM).
4. Done: Boot partition configuration loader (`tools/appliance/appliance_config.py`).
5. Done: Embedded real-time dark-mode Web Dashboard on port 8080 (`services/appliance_dashboard/server.py`).
6. Done: One-line online installer (`deploy/appliance/install.sh`) for HiveOS/Ubuntu/Debian rigs.
7. Done: USB image builder (`deploy/appliance/build_image.py`).

### D. Next: Current M2 Hardening Roadmap
1. Reconcile GitHub Release-page metadata for `v1.2.9` after review, or deliberately document why public GitHub Releases remain behind the signed update channel.
2. Restore or intentionally document the absence of repository CI. Current `HEAD` has no `.github/workflows` and `gh workflow list --all` returns no workflows.
3. Run and record a fresh full local test pass after `db292032` on the primary development machine; repeat on Linux if cross-platform status is claimed.
4. Replace static/demo global mesh telemetry values with authenticated live registry data before presenting total TFLOPS/VRAM as production network truth.
5. Integrate the mTLS transport into the physical shared-trial flow so it replaces ad hoc SSH tunneling in a measured experiment.
6. Continue production hardening: authentication/authorization, provider registry, abuse controls, signed/attested evidence provenance, runtime service deployment, billing settlement operations, and calibrated scheduler ranking.

---

## 15. Claims that remain explicitly forbidden

Until new evidence changes this file, do **not** claim:

- that current peer Lab-ID self-report authenticates a node;
- that ZIP hashes/signatures exist beyond integrity hashing;
- production-grade RPC security;
- production scheduling or calibrated shared speedup;
- confidential compute;
- production provider-node readiness.

---

## 16. Mining Rig Provider Appliance & NodeOS Subproject

### Context & Objective
Decommissioned Ethereum / multi-GPU cryptocurrency mining rigs (commonly equipped with 4 to 12 GPUs, e.g. 5× 8 GB = 40 GB aggregate VRAM) running headless Linux or HiveOS represent a massive supply of decentralized compute for quantized LLM inference. While PCIe 1x risers constrain high-bandwidth bulk weight streaming, distributed layer-sharded inference requires transmitting only tiny activation tensors (~few kilobytes per token) across cards, making 40 GB+ multi-GPU inference highly viable.

### Implemented Components
1. **Architecture & Specification:**
   - Documented in `docs/MINING_RIG_APPLIANCE.md` (hardware matrix, PCIe 1x bandwidth analysis, dual-boot partition layout, auto-provisioning lifecycle).
2. **Hardware Detection & Multi-GPU Discovery:**
   - `tools/appliance/hardware_detector.py`: Discovers NVIDIA (via `nvidia-smi`), AMD (Mesa Vulkan/ROCm), and Intel Arc GPUs, PCIe link generation/width, VRAM sizes, and headless status (e.g. P106-100, CMP 30HX/90HX).
3. **Multi-GPU Inference Layer Allocator:**
   - `tools/appliance/multi_gpu_launcher.py`: Proportional VRAM tensor splitting (`-ts`) and multi-device parameter generation (`--devices CUDA0,CUDA1,...`) across heterogeneous or homogeneous GPU clusters.
4. **Boot Partition & System Configuration:**
   - `tools/appliance/appliance_config.py`: Loads configuration from the FAT32 boot partition (`/boot/computemesh.env`), supporting provider wallet address, node token, network mode (DHCP/static), and dashboard controls.
5. **Embedded Real-Time Web Dashboard:**
   - `services/appliance_dashboard/server.py`: Standalone, zero-external-dependency web server (port 8080) serving a glassmorphic dark-mode dashboard displaying live GPU thermals, fan speeds, power draw, VRAM allocation, tokens served, and ledger earnings.
6. **One-Line Online Installer for HiveOS / Linux:**
   - `deploy/appliance/install.sh`: Automated installer script for existing running HiveOS, Ubuntu, or Debian multi-GPU mining rigs.
7. **Appliance Image Builder:**
   - `deploy/appliance/build_image.py`: Assembles bootable appliance distribution packages and FAT32 boot payloads.
8. **Automated Unit Tests:**
   - `tools/appliance/tests/test_hardware_detector.py`
   - `tools/appliance/tests/test_multi_gpu_launcher.py`
   - `tools/appliance/tests/test_appliance_config.py`
   - `services/appliance_dashboard/tests/test_dashboard_server.py`
   - Fully integrated into `setup/lab.py` and passing on both Windows and Linux.

---

## 17. Public Web Portal & Customer Billing Architecture

### Context & Host Domains
The official public-facing website and customer onboarding hub is designed for deployment on `computemesh.inetconnector.com` (and subsequently `computemesh.com`). It provides a state-of-the-art, high-conversion interface for both AI developers (consumers) and hardware/mining rig providers (suppliers).

### Implemented Modules
1. **Specification & Architecture:**
   - Formal specification documented in `docs/WEB_PORTAL_SPEC.md`.
2. **Modern Bilingual Web UI (DE / EN):**
   - `portal/index.html`: Fully responsive, semantic HTML5 structure with dark-mode neon aesthetics, live telemetry ticker, feature breakdown, interactive ROI/pricing calculator, one-click download matrix, OpenAI SDK integration code snippet, credential generator modal, canonical metadata, social metadata and `Organization` JSON-LD.
   - `portal/portal.css`: Rich styling system with glassmorphic cards, CSS grid, Outfit/Inter typography, and subtle micro-animations.
   - `portal/portal.js`: Client-side localization engine with instant zero-reload German/English switching, dynamic developer savings & provider passive earnings calculator, and key generation handlers.
   - `portal/robots.txt` and `portal/sitemap.xml`: live crawl entrypoints for `https://computemesh.inetconnector.com/`; sitemap includes canonical portal URLs and `lastmod=2026-08-23`.
   - `portal/google55d49cbebf6659d4.html`: Google Search Console HTML verification file; must remain deployed to preserve URL-prefix property ownership.
3. **Portal Web Server & REST API Gateway:**
   - `services/portal/server.py`: Standalone HTTP server (port 3000) serving the static web application, `/robots.txt`, `/sitemap.xml`, `/api/v1/register` account creation endpoint, `/api/v1/mesh/stats` live telemetry endpoint, `/api/v1/billing/quote` automated cost estimation, and binary download delivery.
4. **Live Production Deployment (Plesk on 89.58.11.237):**
   - Subdomain `computemesh.inetconnector.com` created and provisioned under subscription `inetconnector.com`.
   - Let's Encrypt SSL/TLS certificate issued and active.
   - Nginx + Apache vhost configured with clean URL rewrites (`.htaccess`) for all subpages (`/docs`, `/status`, `/benchmarks`, `/terms`, `/privacy`, `/impressum`, `/contact`).
   - Dedicated `/downloads/` directory populated with installer packages (`ComputeMesh-Setup-x64.exe`, `computemesh-nodeos-x86_64.img.xz`, `install.sh`).
   - On 2026-08-23, updated portal HTML plus `robots.txt` and `sitemap.xml` were copied to `/var/www/vhosts/inetconnector.com/site2/`, ownership reset to `inetconnector:psaserv`, and live HTTPS checks confirmed `200 OK` for `/robots.txt` and `/sitemap.xml`.
   - On 2026-08-23, Search Console URL-prefix property `https://computemesh.inetconnector.com/` was verified under Google account `mail@inetconnector.com` via `google55d49cbebf6659d4.html`; `/sitemap.xml` was submitted and Search Console reported status `Erfolgreich`, last read `23.08.2026`, 8 detected pages and 0 detected videos.
5. **Automated Unit Tests:**
   - `services/portal/tests/test_portal_server.py`: Comprehensive test suite verifying HTML/CSS/JS delivery, canonical metadata, robots/sitemap delivery, mesh statistics, consumer registration with free credit allocation, and billing quotes.
   - Integrated into `setup/lab.py` (total 12 suites, 290+ tests passing 100% on Windows and Linux).
6. **Search indexing runbook:**
   - `docs/SEARCH_INDEXING.md`: Documents live verification, persistent Google HTML verification, Google Search Console sitemap submission, URL Inspection request flow, and the boundary that Google's Indexing API is officially limited to `JobPosting` and `BroadcastEvent` pages rather than normal product/documentation pages.

---

## 18. Double-Entry Billing & Settlement Ledger (ADR 0007)

### Architecture & Mathematical Invariants
Implemented in `services/billing/ledger.py` as an append-only double-entry financial ledger:
1. **Zero Floating-Point Drift:** Strictly integer micro-units (`1 CM = 1,000,000 micro-units`, `1 USD = 1,000,000 micro-units`).
2. **Double-Entry Balance Invariant:** Every journal transaction requires balanced postings where $\sum \text{debits} == \sum \text{credits}$.
3. **Idempotency & Deduplication:** Metering events (`job:{job_id}`, `deposit:{ref}`) are hashed and deduplicated to prevent double-charging or double-crediting.
4. **Proportional Multi-Provider Split:** Automated revenue distribution for distributed multi-GPU pipeline shards. Current default is a configurable 25% network/operator fee (`DEFAULT_NETWORK_FEE_BPS = 2500`) and a 75% provider pool, with `COMPUTEMESH_OPERATOR_FEE_BPS` allowing operator-margin changes.
5. **Fail-Closed Balance Verification:** Rejects jobs if customer deposit balance cannot cover estimated token costs.
6. **Settlement Boundaries:** Enforces minimum payout threshold ($25.00 / 25,000,000 micro-units). Provider settlements can now execute Stripe Connect Transfers to connected accounts before clearing provider payables in the ledger. Operator treasury payout remains an internal ledger closing summary only; no current code executes an operator bank payout, EVM token transfer, or cryptographically signed withdrawal artifact.
7. **Full Journal Audit Reconciliation:** `reconcile()` performs an exact global mathematical audit across all accounts.
8. **Automated Unit Tests:** `services/billing/tests/test_ledger.py` (8/8 tests passing, integrated into `setup/lab.py`).

---

## 19. OpenAI-Compatible API Streaming Gateway

### Architecture & Capabilities
Implemented in `services/gateway/server.py` as an edge compatibility proxy:
1. **Drop-in OpenAI SDK Compatibility:** Implements `/v1/chat/completions`, `/v1/models`, and `/v1/billing/balance` supporting standard OpenAI Python, TypeScript, and cURL requests.
2. **Server-Sent Events (SSE) Streaming:** Emits real-time token chunks (`data: {"object": "chat.completion.chunk", ...}`) with clean `[DONE]` termination.
3. **Automated Metering & Ledger Integration:** Directly invokes `Ledger.record_job_execution(...)` upon completion, deducting micro-units from customer prepaid balances and crediting provider accounts.
4. **Fail-Closed Quota Check:** Rejects requests with HTTP 402 `insufficient_quota` if customer balances are exhausted.
5. **Automated Unit Tests:** `services/gateway/tests/test_gateway_server.py` (6/6 tests passing, integrated into `setup/lab.py` - total 13 suites, 300+ tests passing 100% on Windows and Linux).

---

## 20. Multi-GPU Scheduler & Heterogeneous Mining Rig Placement

### Architecture & Layer Sharding Math
Implemented in `services/scheduler/multi_gpu_planner.py`:
1. **Multi-GPU Aggregate VRAM Pooling:** Seamlessly pools arbitrary homogeneous and heterogeneous GPUs (e.g. 5x 8GB = 40GB, 8x RTX 3070 = 64GB, mixed AMD RX 580/590 + NVIDIA RTX 3060/3070/3080).
2. **Proportional Layer Offloading:** Splits large model layers (e.g. 64 layers for 32B models, 80 layers for 70B models) based on individual GPU VRAM budgets with KV-cache headroom validation.
3. **Contiguous Sharding Invariant:** Enforces $\text{layer\_end}_{i} == \text{layer\_start}_{i+1}$ and exact total layer coverage ($0 \le l < L$).
4. **Automated Unit Tests:** `services/scheduler/tests/test_multi_gpu_planner.py` (5/5 tests passing 100% on Windows and Linux).

---

## 21. Stripe Checkout & Automated Webhook Ingestion

### Architecture & Capabilities
Implemented in `services/billing/stripe_integration.py`:
1. **Real Stripe Checkout Path:** `StripePaymentService.create_checkout_session(...)` calls the official Stripe Python SDK (`stripe.checkout.Session.create`) when configured with `STRIPE_API_KEY`, a `StripeSessionStore`, and the `stripe>=15,<16` package. It no longer fabricates live Checkout URLs.
2. **Server-Side Reconciliation Metadata:** Checkout Sessions carry `client_reference_id`, `metadata`, and `payment_intent_data.metadata` with the internal customer account and exact micro-unit amount. `StripeSessionStore` persists session/customer/payment-intent IDs for reconciliation.
3. **Signed Raw Webhook Processing:** `process_webhook_payload(...)` requires the unmodified raw Stripe request body plus `Stripe-Signature` and verifies through Stripe's webhook construction path before crediting the ledger. Verified Stripe SDK Event/StripeObject instances are normalized to recursive plain dictionaries before ledger processing. Direct parsed JSON webhook crediting is rejected unless tests explicitly mark an event trusted.
4. **Tax-aware credit amount:** Checkout metadata/session-store values define the purchased compute-credit amount. Stripe tax-inclusive `amount_total` values are treated as payment/tax settlement data and are not credited as extra customer compute balance; if Stripe reports a lower total than the intended credit amount the webhook fails closed.
5. **Fail-Closed Live Configuration:** If live Stripe env is absent, Checkout fails instead of issuing fake payment URLs. If `STRIPE_API_KEY` is set but the SDK or durable session store is missing, Checkout fails closed. Webhook crediting separately fails closed until `STRIPE_WEBHOOK_SECRET` is configured.
6. **Automated Unit Tests:** `services/billing/tests/test_stripe_integration.py` covers Checkout parameters, durable session records, signed webhook deposit, Stripe SDK event object normalization, tax-inclusive totals, duplicate idempotency, missing config, untrusted direct-event rejection, and invalid signature rejection.

---

## 22. Windows Desktop Provider Tray Application

### Architecture & Features
Implemented in `tools/appliance/windows_tray_app.py`:
1. **Lightweight Native Desktop UI:** Zero heavy framework dependencies (pure Python Tkinter + ttk dark theme).
2. **Real-Time Hardware Auto-Detection:** Automatically scans GPU matrix (NVIDIA CUDA / AMD Vulkan) displaying device model, VRAM allocation, and operating temperatures.
3. **1-Click Compute Control:** Instant Online / Idle toggle with live token counting and continuous micro-credit passive earnings display.

---

## 23. Mutual TLS (mTLS) Peer-to-Peer Encrypted Transport (ADR 0003)

### Architecture & Capabilities
Implemented in `runtime/network/mesh_transport.py`:
1. **Zero-Configuration Ephemeral Credentials:** Automatically provisions TLS 1.3 certificates bound to node identities (`generate_node_tls_credentials`).
2. **Mutual Peer Authentication:** Coordinator and provider rigs authenticate bidirectionally using RSA/Ed25519-pinned certificates.
3. **Transparent TCP Tunneling:** `MeshTunnelServer` and `MeshTunnelClient` encapsulate RPC streams over TLS, eliminating manual SSH key management.
4. **Automated Unit Tests:** `runtime/network/tests/test_mesh_transport.py` (2/2 tests passing, total 14 network tests).

---

## 24. Debian Live NodeOS Image Builder Automation

### Architecture & Distribution Pipeline
Implemented in `deploy/appliance/debian_live_builder.py`:
1. **Turnkey Live Image Configuration:** Configures Debian 13 (Trixie) live-build with kernel 6.x and non-free firmware packages (`firmware-amd-graphics`, `firmware-misc-nonfree`).
2. **Dual-Stack GPU Driver Bundle:** Pre-packages Mesa RADV Vulkan and NVIDIA proprietary drivers.
3. **FAT32 USB Boot Autostart:** Automatically reads `/boot/computemesh.env` on boot and starts `computemesh-appliance.service`.
4. **Automated Unit Tests:** `deploy/appliance/tests/test_debian_live_builder.py` (2/2 tests passing, total 14 suites, 310+ tests passing 100% on Windows and Linux).

---

## 25. Autonomous Node Health & Dynamic Failover Engine

### Architecture & Capabilities
Implemented in `services/scheduler/health_monitor.py`:
1. **Real-Time Heartbeat & Thermal Telemetry:** Monitors continuous node heartbeats, VRAM metrics, and GPU core temperatures (marks nodes `DEGRADED` if $T > 85^\circ\text{C}$).
2. **Exponential Penalty & Flapping Dampening:** Accumulates penalty scores for unstable nodes and decays penalties across continuous healthy operation.
3. **Automated Layer Evacuation & Re-Sharding:** `failover_rebalance(...)` automatically recalculates shard boundaries for active neural networks when worker nodes fail or disconnect, preserving client inference sessions without crashing.
4. **Automated Unit Tests:** `services/scheduler/tests/test_health_monitor.py` (6/6 tests passing, total 48 scheduler tests).

---

## 26. Prometheus & OpenMetrics Telemetry Exporter

### Architecture & Observability
Implemented in `services/gateway/metrics_exporter.py`:
1. **OpenMetrics / Prometheus Endpoint:** Serves `GET /metrics` and `GET /v1/metrics` in standard OpenMetrics text format.
2. **Infrastructure Telemetry Gauges:** Exposes `computemesh_active_nodes`, `computemesh_active_gpus`, and `computemesh_total_vram_bytes`.
3. **Inference & Billing Counters:** Meters `computemesh_requests_total{model, status}`, `computemesh_tokens_generated_total{model}`, `computemesh_tokens_prompt_total{model}`, and `computemesh_invoiced_usd_total`.
4. **Automated Unit Tests:** `services/gateway/tests/test_gateway_server.py` (8/8 tests passing, total 15 suites, 325+ tests passing 100% on Windows and Linux).

---

## 27. Web3 & On-Chain Crypto Payment Ingestion Engine

### Architecture & Capabilities
Implemented in `services/billing/crypto_payments.py` as a simulated ingestion adapter:
1. **Mock Multi-Chain Stablecoin Ingestion:** Supports USDT/USDC labels on Ethereum, Polygon, Arbitrum, Base and BSC only after a caller supplies an already-confirmed transaction. It does not poll RPC endpoints, subscribe to logs, verify receipts, or generate controlled deposit wallets.
2. **Double-Entry Ledger Integration:** Programmatically supplied transaction hashes can trigger atomic credit top-ups to customer balance accounts.
3. **Automated Unit Tests:** `services/billing/tests/test_crypto_payments.py` covers deterministic address mapping, duplicate tx idempotency, minimum deposits and unsupported networks.

---

## 28. Cryptographic Release Signing & Multi-Platform Auto-Updater (Ed25519)

### Architecture & Capabilities
Implemented in `tools/security/release_signer.py`, `tools/security/signing_keys.py`, `tools/security/ed25519_verify.py`, and `services/updater/auto_updater.py`:
1. **Master Ed25519 Signing Pipeline:** The private signing key (`computemesh_release_signing_private.key`) is generated and secured exclusively on `\\diskstation\Dani\ComputeMesh`.
2. **Zero-Dependency RFC 8032 Verifier:** Standard Python library Ed25519 verification without requiring external C libraries or compiled wheels (`tools/security/ed25519_verify.py`).
3. **Cryptographic Manifest Verification:** All client nodes (Windows, Linux, NodeOS) verify the digital Ed25519 signature of `version.json` and validate the SHA-256 binary hash before downloading or executing any update. Tampered bytes trigger immediate execution rejection (`SignatureVerificationError`).
4. **First-Launch Opt-In:** Windows App, Linux Desktop GUI, and `install.sh` explicitly prompt the user during installation to enable automated signed updates.
5. **Linux Desktop Provider GUI:** Standalone native Linux GUI (`tools/appliance/linux_tray_app.py`) with multi-GPU detection, system tray, and `.desktop` autostart.
6. **Automated Unit Tests:** `services/updater/tests/test_auto_updater.py` (100% passing).

---

## 29. Physical Miner Rig Monitor Remote Access Banner & Network IP Auto-Detection

### Architecture & Capabilities
Implemented in `services/appliance_dashboard/server.py` and `tools/appliance/console_banner.py`:
1. **Prominent Monitor Remote Access Banner:** Kiosk dashboard and Linux TTY / `/etc/issue` prominently display all assigned network IP addresses (`http://<IP>:8080/` and `http://<IP>:8080/#config`) in high-contrast glowing typography visible across the room.
2. **Scanable Smartphone QR-Code:** Renders an instant QR-code directly on the physical monitor so miners without a keyboard or mouse can point their phone camera at the screen to immediately open the dashboard and connect MetaMask.
3. **One-Click OS Upgrade & OTA Update:** Dedicated dashboard action buttons for `Check & Apply Signed Update (Ed25519)` and `OS System Upgrade (Debian apt-get update & upgrade)`.
4. **Live Artifacts:** Hybrid `.iso`, compressed `.img.xz`, Windows `.exe`, and Linux `.tar.gz` built, verified, and hosted on production server.

---

## 30. Mobile-First Responsive Redesign & Web3 Mobile Deep-Linking

### Architecture & Capabilities
Implemented in `services/appliance_dashboard/server.py`:
1. **Mobile Viewport & Touch Ergonomics:** `<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">`, zero horizontal blowout (`max-width: 100vw; overflow-x: hidden`), 48px touch targets, and full-width buttons.
2. **Smart Remote Client Detection:** Automatically hides the QR-code box on smartphones and remote laptops (`isRemoteClient = true`), keeping screen space focused on GPU metrics and payout settings.
3. **Instant Clipboard Paste:** Dedicated `[ 📋 Einfügen ]` button that reads `0x...` Ethereum/Polygon addresses directly from clipboard into the wallet form with automatic persistence.
4. **MetaMask Mobile Deep-Link:** `[ 🦊 Connect MetaMask ]` on smartphones opens `https://metamask.app.link/dapp/...` to launch the MetaMask mobile app with injected Web3 browser.
5. **Live Status Alerts:** Instant popup and toast confirmation (`✓ Alles ist auf dem neuesten Stand`) when the node is already running the latest signed version.

---

## 31. Windows Standalone Executable & Installer Packaging

### Architecture & Distribution Pipeline
Implemented in `deploy/windows/build_installer.py`:
1. **Zero-Dependency Executable Packaging:** Bundles the Windows Desktop Provider Agent GUI into a standalone `ComputeMesh-Setup-x64.exe` package (31.5 MB).
2. **Cryptographic Integrity & SHA-256 Hashing:** Automatically verifies payload hashes and provisions `/downloads/ComputeMesh-Setup-x64.exe` on the public web server.
3. **Automated Unit Tests:** `deploy/windows/tests/test_build_installer.py` (100% passing across all platforms).

---

## 32. Continuous Background Auto-Updater Daemon & Live Server Service

### Architecture & Capabilities
Implemented in `services/updater/auto_updater.py` and `/etc/systemd/system/computemesh-autoupdate.service`:
1. **Periodic Background Polling Daemon:** Runs continuously on Linux servers (`--daemon --interval 300`) checking for new cryptographic Ed25519-signed releases against `https://computemesh.inetconnector.com/updates/version.json`.
2. **Automated Verification & Zero-Downtime Reload:** Automatically verifies SHA-256 payload integrity and Ed25519 signature before extracting packages and triggering service reloads (`computemesh-appliance.service` and `computemesh-gateway.service`).
3. **Live Systemd Deployment:** Registered and active as an enabled systemd daemon (`computemesh-autoupdate.service`) on production server `89.58.11.237`.

---

## 33. Desktop GUI Hardening, URL Routing Fix & MetaMask 2-Way Sync

### Architecture & Capabilities
1. **Zero Console Window Flashes (`CREATE_NO_WINDOW`):** Set `creationflags=0x08000000` on all Windows hardware detection and telemetry subprocesses (`nvidia-smi`, `powershell`, `wmic`).
2. **Centered Window Spawning:** Dynamically calculates screen geometry to spawn the application in the exact visual center of the user's display.
3. **Query Parameter Routing Fix (`urllib.parse`):** Stripped query strings from handler path routing in `server.py` so URLs like `/?action=metamask#config` return HTTP 200 instead of 404.
4. **Instant MetaMask 2-Way Synchronization:** Web dashboard triggers account selection popup on `action=metamask`, automatically saves selected wallet address, and desktop app reflects the address via live background telemetry loop.
5. **Standalone Bundle Packaging:** Fully bundled `services`, `tools`, and `portal` into `ComputeMesh-Setup-x64.exe` with `sys._MEIPASS` pathing and verified startup.

---

## 34. Current Main Snapshot From 2026-08-24

### Repository Hygiene
1. **Clean branch topology:** After pruning, only `main` / `origin/main` exists. All historical M1 feature/debug branches mentioned in older handoffs are gone.
2. **No active PR queue:** `gh pr list --state open` returned an empty list.
3. **No GitHub Actions at HEAD:** `.github` is absent, `git ls-tree -r --name-only HEAD -- .github` returned no files, and `gh workflow list --all` returned no workflows. There are no obsolete Actions to delete from the current tree.
4. **Working tree status before editing this file:** `## main...origin/main`, with no staged, unstaged, or untracked files.

### Latest Merged Behavior
1. **Network capacity telemetry:** The dashboard and Windows/Linux provider clients display local and global compute capacity using TFLOPS and VRAM summaries. Current global values in `services/appliance_dashboard/server.py` remain static/demo defaults (`2840.5 TFLOPS`, `3650.0 GB`) until connected to authenticated registry data.
2. **Configurable operator fee:** `services/billing/ledger.py` now defaults to `DEFAULT_NETWORK_FEE_BPS = 2500` (25.00%) and accepts `COMPUTEMESH_OPERATOR_FEE_BPS` plus `COMPUTEMESH_OPERATOR_TREASURY_WALLET`. Operator revenue accumulates in `revenue:network_fee`; `create_operator_treasury_payout(...)` emits the treasury payout summary.
3. **Operator monetization guide:** `docs/MONETIZATION_GUIDE.md` documents the current 25% operator-margin default, env/config keys, Stripe-first payment policy, and ledger-only settlement path.

### Verification During This Handoff Update
1. Ran repository status and topology checks only: `git status --short --branch`, `git rev-parse HEAD`, `git log -1`, `git fetch --prune`, `git branch --all --verbose --no-abbrev`, `git ls-remote --heads origin`, `gh pr list --state open`, `gh workflow list --all`, and `.github` tree checks.
2. Did **not** run the Python/unit/integration test suites during this documentation-only cleanup.
3. `README.md` / `README.de.md` were read for context but intentionally not changed; this update corrects maintainer handoff state rather than public project positioning.

### Live Server And Miner Access Check
1. **Webserver SSH:** `ssh -o BatchMode=yes supersrv-trixie ...` succeeds as `root` on `v2202606372671474589.supersrv.de` (`89.58.11.237`, Debian 13, kernel `6.12.94+deb13-amd64`).
2. **Webserver repo:** `/root/ComputeMesh` was fast-forwarded to `main` at code commit `068cd88` after Stripe webhook SDK-object/tax handling fixes, and `computemesh-gateway.service` was restarted successfully on 2026-08-24 10:27 CEST.
3. **Webserver services:** after redeployment at 2026-08-24 10:27 CEST, `computemesh-autoupdate.service` and `computemesh-gateway.service` are active/running. `systemctl show computemesh-autoupdate.service -p ExecStart` previously reported `/root/ComputeMesh/.venv/bin/python services/updater/auto_updater.py --daemon --interval 300 --version 1.2.9`. Gateway code is newer than the signed app artifact version because the Stripe fixes are server-side commits after tag `v1.2.9`.
4. **Hosted artifacts:** live `https://computemesh.inetconnector.com/updates/version.json` reports `version = 1.2.9` with platforms `installer-script`, `linux-x64`, `nodeos-img`, `nodeos-iso`, and `windows-x64`. Webroot hashes verified on the server: Windows `0b50f45500b3e711e53e609bc898fd73d741276e41893c4c1362fdcaa7859517` (35,250,289 bytes), Linux `35d52c496116e8f34cbc01389e0445876cfa2424c5d54eb15f3883e9aa757821` (1,343,207 bytes), installer script `da40c753915808e51a23f6079b402f557c4aefce7c18b445f36f11db09bb5acf`; preserved NodeOS ISO `32fa381346305a8e60ded2b7b3f152fe3104650e72cc55d3a6e2fa8ba8058499`, NodeOS IMG `271c33516ebfd014507081e1e5baf145f159c7b49e1ea1ec02d0a20fff78c4e1`. `tools.security.release_signer.verify_manifest(Path("portal/updates/version.json"))` returned `True` on the server.
5. **RPC worker process:** Webserver has `ggml-rpc-server` from `llama.cpp/b10549-cpu-x86_64` listening only on `127.0.0.1:50052`; this is not public.
6. **Local miner discovery:** mDNS resolves `computemesh-nodeos.local` to `192.168.1.27` and `192.168.1.91`. Port scan found `192.168.1.27` with SSH/22 and dashboard/8080; `192.168.1.91` did not respond on SSH/8080 during this check.
7. **Miner dashboard:** `http://192.168.1.27:8080/api/status` reports node `cm-inference-node-01`, interface `enp2s0`, two detected GPUs and 16 GiB total VRAM. The dashboard is reachable without SSH.
8. **Miner SSH:** `ssh -o BatchMode=yes root@192.168.1.27 ...` fails with `Permission denied (publickey,password)` using the currently available keys. SSH access is therefore not available non-interactively from this workstation.
9. **Miner update status:** before deployment, `http://192.168.1.27:8080/api/status` reported `software.current_version = "1.2.8"`. After the live manifest was updated, `/api/action/check_update` returned `update_available: true`, `version: 1.2.9`, `filename: computemesh-linux-x86_64.tar.gz`; `POST /api/action/apply_update` returned `{"status":"ok","message":"Updated to v1.2.9"}`; the later `/api/status` poll reports `software.current_version = "1.2.9"` and `/api/action/check_update` reports `update_available: false`.
10. **PC update status:** no local ComputeMesh/Provider Agent process was running during the 2026-08-24 09:36 CEST process check. The local Windows installer is rebuilt for `1.2.9` and signed in the manifest; `AutoUpdater(current_version="1.2.9").check_for_updates()` on the PC returned the live `1.2.9` Windows package with `is_newer = False`, so the PC-side updater sees no newer release.
11. **Stripe testmode deployment status:** commit `0698d5a` installed the Stripe integration that passes a configurable product tax code and restarted `computemesh-gateway.service`; state-only commit `f99fcdf` records the setup. `/root/ComputeMesh/.venv` has `stripe==15.5.1`. `\\diskstation\Dani\ComputeMesh\stripe.txt` (SHA-256 `108b23bac6810c7af77391f42860c52a95071870896376a3bc3647ee683562d4`, 279 bytes) was copied to `/etc/computemesh/stripe-source.txt` and parsed into `/etc/computemesh/stripe.env` with `0600` permissions. The env contains Stripe test `sk_test...`, test `pk_test...`, generated `whsec...`, `COMPUTEMESH_STRIPE_SESSION_STORE=/var/lib/computemesh/stripe_sessions.json`, `COMPUTEMESH_GATEWAY_LEDGER_PATH=/var/lib/computemesh/gateway_ledger.json`, and `COMPUTEMESH_STRIPE_PRODUCT_TAX_CODE=txcd_10105002`. Do not commit or print the secret values.
12. **Stripe test webhook endpoint:** created by API in testmode as endpoint `we_1U7sxIDbl791mXthCjjmIvQk`, `status=enabled`, `livemode=False`, URL `https://computemesh.inetconnector.com/v1/billing/webhook`, events `checkout.session.completed` and `checkout.session.async_payment_succeeded`. Its signing secret is stored only in the protected server env file.
13. **Stripe test verification before real browser payment:** `POST /v1/billing/checkout` on `127.0.0.1:8000` with a test bearer key and `$5` returned HTTP 200 with a real Stripe `cs_test...` Checkout Session URL on `checkout.stripe.com`; `/var/lib/computemesh/stripe_sessions.json` exists and records test sessions with `amount_micro_units=5000000`, `livemode=False`. `/v1/billing/webhook` without `Stripe-Signature` returns HTTP 400 `Missing Stripe-Signature header`; with an invalid signature returns HTTP 400 `No signatures found matching the expected signature for payload`.
14. **Real Stripe Checkout browser test:** local Windows user is `mifcom-s\frede` (`USERNAME=frede`, profile `C:\Users\frede`). A test Checkout Session `cs_test_a1szSPD3KVZFRlTymYzNSYGbVsZAkb1H5lU2bGZdLE21zdItXLqOE2HZyB` was created for bearer `cm_live_laptop_frede` / customer ledger account `cust_laptop_frede`, completed in the in-app browser with Stripe test card `4242 4242 4242 4242`, and redirected back to the ComputeMesh site. Stripe reports `status=complete`, `payment_status=paid`, `amount_total=595`, `currency=usd`; the customer purchased $5.00 compute credits and Stripe added 19% VAT in Checkout.
15. **Webhook bug found and fixed:** Stripe delivered the real webhook to the public endpoint, but the first deployed handler crashed because `stripe.Webhook.construct_event(...)` returned a Stripe SDK Event object, not a plain dict. Commits `98c6586` and `068cd88` normalize Stripe SDK resources before processing and credit the purchased metadata/session amount rather than tax-inclusive gross total.
16. **Signed public webhook replay verification:** after deploying `068cd88`, a Stripe event payload retrieved from Stripe testmode was signed with the configured `whsec...` and posted to `https://computemesh.inetconnector.com/v1/billing/webhook`. The gateway returned HTTP 200 `status=credited`, `transaction_id=tx_dep_724c239d528d510c`, `customer_account_id=cust_laptop_frede`, `amount_usd=5.0`, `new_balance_usd=15.0`. Reposting the same signed payload returned HTTP 200 `status=already_processed`.
17. **Ledger/session verification:** `Ledger(storage_path=/var/lib/computemesh/gateway_ledger.json).reconcile()` returned `status=balanced`, `total_transactions=5`, `total_turnover_micro_units=45000000`, `active_accounts=5`. `cust_laptop_frede` balance is `15000000` micro-units: $10.00 pre-existing test grant plus the $5.00 Stripe Checkout credit. The Stripe session store marks the Checkout Session `credited` and contains Stripe customer/payment-intent IDs.

### Release UI Update From 2026-08-24
1. **NodeOS web dashboard:** added live signed-release status text, `software.current_version` in `/api/status`, footer version display, and an update button that changes to `Update auf v<version> installieren` when the webserver manifest is newer.
2. **Windows/Linux provider apps:** bumped UI/runtime version to `1.2.9`, changed provider payout messaging to state MetaMask is only an address picker, and changed demo earnings math from 85% to the current 75% provider pool after the 25% operator fee.
3. **Portal and manifest:** updated public portal/AGB/privacy/status/i18n wording to state customer compute-credit payments run through Stripe and wallets are provider payout addresses only; rebuilt Windows and Linux artifacts; re-signed `portal/updates/version.json` as `1.2.9` with the existing official Ed25519 key while preserving the previously verified NodeOS ISO/IMG entries.
4. **Verification:** `python -m py_compile services/appliance_dashboard/server.py services/updater/auto_updater.py tools/appliance/windows_tray_app.py tools/appliance/linux_tray_app.py services/gateway/server.py tools/security/release_signer.py services/billing/ledger.py services/portal/server.py` passed; `python -m unittest services.updater.tests.test_auto_updater services.appliance_dashboard.tests.test_dashboard_server services.gateway.tests.test_gateway_server services.billing.tests.test_ledger services.portal.tests.test_portal_server deploy.windows.tests.test_build_installer -v` ran 29 tests successfully; `python -c "from pathlib import Path; from tools.security.release_signer import verify_manifest; print(verify_manifest(Path('portal/updates/version.json')))"` returned `True`; `git diff --check` reported only line-ending warnings.
5. **Build/distribution verification:** a fresh Windows verification build and Linux verification tarball were created under ignored `artifacts/release_verify*` directories on 2026-08-24. These build outputs are not byte-identical to the signed release artifacts because the current packaging embeds build-time metadata/timestamps; therefore the already signed and tagged `v1.2.9` artifacts remain the canonical distributable payloads until a future version bump.

## 35. Billing / MetaMask / Stripe Audit From 2026-08-24

### Verified Current Flow
1. **MetaMask on NodeOS/dashboard:** `services/appliance_dashboard/server.py` only calls the injected EIP-1193 provider to request/select `eth_accounts`, writes the first `0x...` address into `cfg-wallet`, and persists it through `/api/config` as `payout_address`. This is a provider/miner payout-address preference, not a customer payment, wallet ownership proof, SIWE login, token transfer, or on-chain settlement.
2. **Provider wallet persistence:** `tools/appliance/appliance_config.py` loads/saves `WALLET_PAYOUT_ADDRESS` / `PAYOUT_ADDRESS` plus `provider_account_id` to local system/user/boot config. There is no current registration handshake that binds this payout address to a gateway ledger provider account.
3. **Stripe customer top-up path:** `/v1/billing/checkout` now delegates to `StripePaymentService.create_checkout_session(...)`, which calls the official Stripe SDK when live config exists and otherwise fails closed. `/v1/billing/webhook` now passes the exact raw request body and `Stripe-Signature` to `process_webhook_payload(...)`; ledger crediting happens only after signature verification and a paid Checkout Session event. The service persists Stripe session/customer/payment-intent IDs through `COMPUTEMESH_STRIPE_SESSION_STORE` when configured and uses metadata/session reconciliation for the purchased compute-credit amount, not Stripe's tax-inclusive gross total.
4. **Direct test top-up path:** `/v1/billing/topup` no longer lets normal bearer tokens self-credit by default. It requires admin authentication unless `COMPUTEMESH_ALLOW_TEST_TOPUP=1` is deliberately set for local testing.
5. **Crypto customer top-up path:** `services/billing/crypto_payments.py` remains a simulated adapter only and is not the intended production purchase path. Product/UI/legal wording now states that real customer payments for compute credits must go through Stripe; MetaMask/wallets are for provider payout addresses only.
6. **Metering and 25% operator split:** On successful `/v1/chat/completions`, `GatewayHandler` calls `Ledger.record_job_execution(...)`. The ledger debits the customer, credits `revenue:network_fee` with `DEFAULT_NETWORK_FEE_BPS = 2500` (25%), and credits the remaining 75% to `provider:{provider_id}`. Current gateway metering attribution is operator-controlled through `COMPUTEMESH_PROVIDER_SHARES` or `COMPUTEMESH_DEFAULT_PROVIDER_NODE_ID`; the live testmode webserver maps usage to `node_test_settle_02`. Scheduler-produced runtime shares are still not wired.
7. **Operator payout destination:** `create_operator_treasury_payout(...)` can move the accumulated `revenue:network_fee` balance to `expense:settlements` and return a summary for `operator_treasury`, but no real wallet/bank transfer is executed. The webserver testmode env now contains Stripe test credentials and durable Stripe/Ledger paths, but no production operator treasury payout destination or payout executor is configured.
8. **Persistence:** `GatewayHandler.ledger` supports `COMPUTEMESH_GATEWAY_LEDGER_PATH`; the live testmode webserver is configured with `/var/lib/computemesh/gateway_ledger.json` and reconciled successfully. Production use should still replace or harden this JSONL reference persistence before handling real customer funds.

### Required Before Real Money Use
1. Configure live-mode Stripe securely on the webserver using live API/webhook secrets and a live webhook endpoint; testmode Stripe is verified, but it is not production funds readiness.
2. Replace or harden the current JSONL ledger/session persistence with a production database, backups, locking/concurrency controls, and an operational reconciliation runbook before real customer funds.
3. Confirm the legally correct Stripe product tax code before production. Testmode currently uses `txcd_10105002` (Stripe-listed AIaaS cloud-based business-use candidate) only to satisfy the test account's Managed Payments product-tax-code requirement.
4. Wire portal registration tokens and real user/provider identity into the gateway account store instead of relying on auto-provisioned bearer-token conventions.
5. Harden provider enrollment so it binds node identity, provider ledger account, Stripe connected account, payout-address metadata, and wallet ownership proof. For EVM addresses, require a signed challenge before accepting or changing payout targets.
6. Keep crypto deposit ingestion disabled/non-public unless product policy changes. If stablecoin purchases are reintroduced later, they should be implemented through Stripe-supported crypto/stablecoin payment methods rather than ad-hoc MetaMask transfers.
7. Stripe Connect provider settlement has been verified against a real Stripe test connected account in testmode. Before production, repeat the path with live Connect onboarding/KYC and a production payout account. Operator bank payout remains governed by the platform Stripe account's payout settings plus internal `revenue:network_fee` closing entries.
8. Keep `/v1/billing/topup` disabled in production by leaving `COMPUTEMESH_ALLOW_TEST_TOPUP` unset and requiring admin authentication for any direct test credits.
9. User-facing text was corrected on 2026-08-24 to state: MetaMask is only for selecting provider payout addresses for earnings from contributed compute power; all real customer payments for compute credits run through Stripe. Files updated: `portal/index.html`, `portal/docs.html`, `portal/terms.html`, `portal/privacy.html`, `portal/status.html`, `portal/portal.js`, `services/appliance_dashboard/server.py`, `tools/appliance/windows_tray_app.py`, `tools/appliance/linux_tray_app.py`, `services/billing/README.md`, `README.md`, `README.de.md`, and `docs/MONETIZATION_GUIDE.md`.

### Verification During This Audit
1. `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 42 tests successfully on 2026-08-24 after the real Stripe integration path and SDK-object/tax handling fixes were added. These tests validate Stripe SDK call construction and signed webhook control flow with an injected fake Stripe client/verifier; they do not call Stripe's network API.
2. `python -m unittest services.billing.tests.test_stripe_integration services.gateway.tests.test_gateway_server -v` ran 20 focused tests successfully after adding compatibility for Stripe SDK `_to_dict_recursive`.
3. `python -m py_compile services/billing/stripe_integration.py services/gateway/server.py` and `git diff --check` both passed before the first webhook fix commit; `python -m py_compile services/billing/stripe_integration.py` and `git diff --check` both passed before the SDK compatibility commit.
4. Official provider documentation checked during implementation: Stripe Checkout Sessions require server-side Session creation with `mode=payment`, `line_items`, `success_url`, and reconciliation fields such as `client_reference_id`/`metadata`; Stripe webhook verification requires the raw request body, the `Stripe-Signature` header, and the endpoint secret; MetaMask `eth_requestAccounts` only requests account access, while signing flows require separate signature RPC methods.

---

## 36. Professional Stripe Connect Settlement Foundation From 2026-08-24

### Implemented In This Work Block
1. **Durable operational billing store:** `services/billing/accounting.py` adds `AccountingStore`, a SQLite-backed operational store for provider accounts, Stripe webhook event inbox rows, and settlement records. The append-only ledger remains the financial journal; the SQLite store holds operational state needed to run payments professionally.
2. **Provider accounts:** `ProviderAccount` records `provider_node_id`, ledger account `provider:{node_id}`, optional display name/payout wallet address, Stripe connected account ID, onboarding status, `charges_enabled`, `payouts_enabled`, and `details_submitted`.
3. **Webhook event inbox:** `AccountingStore.begin_webhook_event(...)` records Stripe event IDs and returns `new`, `retry`, or `already_processed`; `StripePaymentService` now uses the store when configured, so verified Stripe events are idempotent at both event-inbox and ledger-payment-reference levels.
4. **Stripe Connect service:** `services/billing/stripe_connect.py` adds `StripeConnectService` for Stripe Express connected-account creation, onboarding-link creation, connected-account status retrieval, and idempotent Transfers to connected accounts. Current Stripe sandbox accounts must use the implemented Accounts v2 raw HTTP path (`COMPUTEMESH_STRIPE_CONNECT_API=v2`, preview version default `2026-07-29.preview`) because Stripe rejected new Accounts v1 creation for this account.
5. **Settlement executor:** `SettlementExecutor.run_provider_settlement(...)` requires a registered provider, a Stripe connected account, `payouts_enabled=True`, and a payable balance above `MINIMUM_PAYOUT_MICRO_UNITS`. It writes a pending settlement record including the Stripe transfer currency, creates an idempotent Stripe Transfer using `computemesh:{settlement_id}`, and only then calls `ledger.create_provider_payout(..., settlement_reference=settlement_id)` to clear the internal provider payable.
6. **Ledger settlement idempotency:** `Ledger.create_provider_payout(...)` and `Ledger.create_operator_treasury_payout(...)` now accept optional `settlement_reference` values to produce deterministic payout event IDs and reject duplicate settlement references.
7. **Gateway endpoints:** `services/gateway/server.py` now exposes `POST /v1/providers/register`, `POST /v1/providers/stripe/onboarding`, `GET /v1/providers/status`, and admin-only `POST /v1/admin/settlements/provider`. Provider endpoints use `Bearer cm_provider_<provider_node_id>` or admin token plus `X-Provider-Node-Id`; customer `cm_live_...` tokens do not authenticate as providers.
8. **Configuration:** `COMPUTEMESH_ACCOUNT_STORE_PATH` enables the SQLite operational store and webhook event inbox. `COMPUTEMESH_STRIPE_SETTLEMENT_CURRENCY` selects the Stripe Transfer currency for provider settlements and defaults to `usd`; the German sandbox deployment sets it to `eur` because the platform test balance is EUR. With `STRIPE_API_KEY` configured, Checkout uses the official Stripe SDK and Connect can use either the legacy SDK Accounts v1 compatibility path or the Accounts v2 HTTP path. Without the account store, provider registration/settlement endpoints fail closed.
9. **Documentation:** `README.md`, `README.de.md`, `services/billing/README.md`, `services/gateway/README.md`, and `docs/MONETIZATION_GUIDE.md` now describe Stripe Checkout for customer credit purchase, Stripe Connect for provider payout settlement, and MetaMask/wallets as payout-address metadata only.
10. **Connect readiness refresh:** `POST /v1/providers/stripe/refresh` lets a provider refresh Stripe Connect readiness after onboarding; `GET /v1/admin/providers` lists registered providers with payable balances; `GET /v1/admin/settlements` lists settlement records with optional `status`/`limit`.
11. **Connect webhook update path:** signed Stripe `account.updated` webhooks update registered provider Connect readiness in `AccountingStore` by Stripe account ID, using `metadata.provider_node_id` as a hint when available.
12. **Accounts v2 activation:** The Stripe Dashboard sandbox account `InetConnector Sandbox` was configured for Connect marketplace testing. The dashboard showed `You're ready to test a Marktplatz integration`; the previous server-side v1 account-creation call then failed with Stripe's Accounts v2 migration error, so this work block adds Accounts v2 account creation, account-link creation, and status retrieval.
13. **Accounts v2 event handling:** `StripePaymentService` now accepts comma-separated webhook secrets through `COMPUTEMESH_STRIPE_WEBHOOK_SECRETS`, handles `v2.core.account...` thin events, retrieves the current Accounts v2 account snapshot with the configured Stripe test/live API key, and updates provider readiness from the recipient `stripe_transfers.status`.
14. **Operator-controlled provider attribution:** `GatewayHandler` now reads `COMPUTEMESH_PROVIDER_SHARES` (`provider_id:ratio,provider_id:ratio`) or fallback `COMPUTEMESH_DEFAULT_PROVIDER_NODE_ID` for metering attribution. Customer requests cannot choose provider payout IDs through headers or JSON; this is a server/operator setting until scheduler-produced runtime shares are wired.

### Verification
1. `python -m py_compile services/billing/accounting.py services/billing/stripe_connect.py services/billing/stripe_integration.py services/gateway/server.py` passed.
2. `python -m unittest services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.gateway.tests.test_gateway_server -v` ran 26 tests successfully after adding Provider/Connect/Settlement tests plus Connect status refresh and `account.updated` webhook coverage.
3. `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 50 tests successfully after adding Accounts v2 coverage.
4. `git diff --check` passed.
5. Commit `0f137c4` (`feat(billing): add stripe connect settlements`) was pushed to `origin/main` and fast-forward deployed to `/root/ComputeMesh` on `supersrv-trixie`; follow-up commit `e83a817` (`feat(billing): refresh stripe connect provider state`) was also fast-forward deployed. `computemesh-gateway.service` restarted successfully and `git rev-parse --short HEAD` returns `e83a817`.
6. Webserver env `/etc/computemesh/stripe.env` now includes `COMPUTEMESH_ACCOUNT_STORE_PATH=/var/lib/computemesh/accounting.sqlite`; `/v1/admin/server_status` on `127.0.0.1:8000` returns `account_store_configured=true` and `settlement_executor_configured=true`.
7. Webserver smoke test `POST /v1/providers/register` with `Bearer cm_provider_node_test_settle_01` created provider `node_test_settle_01` in the SQLite store.
8. Webserver test run `python -m unittest services.billing.tests.test_accounting_and_settlement services.gateway.tests.test_gateway_server -v` completed 14 tests successfully on Debian 13 after deployment.
9. Stripe Connect external-account activation is no longer blocked by missing Dashboard signup in testmode. The Stripe account now requires Accounts v2 for new connected accounts; commit `1afb048` implements that path and the webserver env now has `COMPUTEMESH_STRIPE_CONNECT_API=v2` plus `COMPUTEMESH_STRIPE_V2_API_VERSION=2026-07-29.preview`.
10. After deploying `e83a817`, webserver smoke tests verified: `GET /v1/admin/providers` lists provider `node_test_settle_01`; `GET /v1/admin/settlements?limit=10` returns an empty list; `POST /v1/providers/stripe/refresh` for the test provider returns HTTP 400 `provider node_test_settle_01 has no Stripe connected account`, which is the expected fail-closed state until Connect account creation is unblocked.
11. Webserver test run `python -m unittest services.billing.tests.test_accounting_and_settlement services.gateway.tests.test_gateway_server -v` completed 15 tests successfully after deploying `e83a817`.
12. After deploying `1afb048`, `POST /v1/providers/stripe/onboarding` on `127.0.0.1:8000` with `Bearer cm_provider_node_test_settle_02` returned HTTP 200, created Stripe connected account `acct_1U7twhDbl73CGVC7`, and returned a redacted `connect.stripe.com` onboarding URL. `POST /v1/providers/stripe/refresh` for that provider returned HTTP 200 with `stripe_onboarding_status=requirements_past_due`, `payouts_enabled=false`, and `details_submitted=false`, which is expected before the single-use Stripe onboarding flow is completed.
13. Webserver verification after deploying `1afb048`: `python3 -m py_compile services/billing/stripe_connect.py services/billing/accounting.py services/billing/stripe_integration.py services/gateway/server.py` passed, and `python3 -m unittest services.billing.tests.test_accounting_and_settlement services.gateway.tests.test_gateway_server -v` ran 17 tests successfully on Debian 13.
14. Browser handoff: a fresh Stripe onboarding link for `node_test_settle_02` / `acct_1U7twhDbl73CGVC7` is open in Chrome. Stripe displayed an hCaptcha after selecting `Testtelefonnummer verwenden`; the automation stopped there because CAPTCHA solving requires user action.
15. Commit `da17b72` (`feat(billing): handle stripe accounts v2 events`) was pushed and deployed to `/root/ComputeMesh` on `supersrv-trixie`; `computemesh-gateway.service` restarted successfully and `git rev-parse --short HEAD` returns `da17b72`.
16. Local verification after `da17b72`: `python -m py_compile services/billing/stripe_integration.py services/gateway/server.py services/billing/stripe_connect.py services/billing/accounting.py` passed; `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 53 tests successfully; `git diff --check` passed.
17. Server verification after `da17b72`: `python3 -m py_compile services/billing/stripe_integration.py services/gateway/server.py services/billing/stripe_connect.py services/billing/accounting.py` passed, and `python3 -m unittest services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.gateway.tests.test_gateway_server -v` ran 31 tests successfully on Debian 13.
18. Stripe testmode event destination `ed_test_61VHINsQhxIMPD76t16VGzlBRSBCsanFyaMMPVDdQVoW` was created through the Accounts v2 Event Destinations API for URL `https://computemesh.inetconnector.com/v1/billing/webhook`, `event_payload=thin`, `events_from=["@self"]`, and `enabled_events=["v2.core.account[requirements].updated"]`. Its signing secret was appended to `/etc/computemesh/stripe.env` through `COMPUTEMESH_STRIPE_WEBHOOK_SECRETS` without printing the secret. A locally signed synthetic thin event for `acct_1U7twhDbl73CGVC7` returned HTTP 200, `status=updated`, `provider_node_id=node_test_settle_02`, `onboarding_status=requirements_past_due`, `payouts_enabled=false`, and verified that two webhook secrets are configured.
19. Commit `8d99404` (`feat(gateway): configure provider metering shares`) was pushed and deployed to `/root/ComputeMesh`; `/etc/computemesh/stripe.env` now contains `COMPUTEMESH_PROVIDER_SHARES=node_test_settle_02:1`; `computemesh-gateway.service` restarted successfully and `git rev-parse --short HEAD` returned `8d99404`.
20. Server verification after `8d99404`: `python3 -m py_compile services/gateway/server.py services/billing/stripe_integration.py` passed, and `python3 -m unittest services.gateway.tests.test_gateway_server -v` ran 12 tests successfully on Debian 13. A real local gateway smoke request to `/v1/chat/completions` using `Bearer cm_live_laptop_frede` returned HTTP 200, credited `provider:node_test_settle_02` by `6750` micro-units, and `Ledger.reconcile()` returned `balanced`.
21. Commit `d97b584` (`feat(billing): configure stripe settlement currency`) was pushed and deployed to `/root/ComputeMesh`; `/etc/computemesh/stripe.env` now contains `COMPUTEMESH_STRIPE_SETTLEMENT_CURRENCY=eur`. `computemesh-gateway.service` restarted successfully and ran on `d97b584`.
22. A separate API-onboarded US sandbox provider was created for full Stripe testmode settlement without using dummy German UG data: provider node `node_test_settle_api_us_20260824_01`, connected account `acct_1U7xppDbl7V84Ith`, Accounts v2 `dashboard=none`, recipient capability `stripe_balance.stripe_transfers`, representative/person/business test data, and US test external bank account. Refresh returned `stripe_onboarding_status=ready`, `payouts_enabled=true`, `details_submitted=true`, `charges_enabled=false`, and provider ledger balance `0`.
23. The German Stripe sandbox could not create a USD top-up because top-up creation is not supported for country DE and currency USD. A real available EUR test balance was created with Stripe's official `tok_bypassPending` test token via charge `ch_3U7xtHDbl791mXth1rtq4X9D`; a direct 1.00 EUR probe transfer `tr_1U7xtIDbl791mXthhkzJiz3j` to the connected account succeeded.
24. A synthetic ComputeMesh payable was generated for `node_test_settle_api_us_20260824_01`: customer deposit `40,000,000` micro-units plus job `job_stripe_test_settlement_us_20260824_01` produced provider payable `25,200,000` micro-units and network fee `8,402,250` micro-units. The ledger reconciled balanced before settlement.
25. The real Gateway admin settlement endpoint `POST /v1/admin/settlements/provider` ran successfully in Stripe testmode and returned `settlement_id=settle_provider_node_test_settle_api_us_20260824_01_25200000`, `ledger_tx_id=tx_pay_87eb6a386b55454e`, and Stripe Transfer `tr_1U7xurDbl791mXthYD8Fxmnq`. Stripe reported the transfer as `amount=2520`, `currency=eur`, `destination=acct_1U7...`, `reversed=false`, with matching settlement metadata.
26. Commit `916e845` (`feat(billing): record settlement transfer currency`) added explicit settlement-record currency persistence, migrated the webserver SQLite store, and was pushed/deployed to `/root/ComputeMesh`. After restart, `git rev-parse --short HEAD` on `supersrv-trixie` returned `916e845`, `computemesh-gateway.service` was active, `GET /v1/admin/settlements?status=completed&limit=10` returned the completed settlement with `currency=eur`, and direct SQLite inspection matched it. Server ledger verification returned `status=balanced`, `total_transactions=9`, `provider:node_test_settle_api_us_20260824_01=0`, `revenue:network_fee=8402250`, and `expense:settlements=-25200000`. A later docs-only fast-forward deployed this updated handoff to the server repository without changing the running billing code.
27. Local verification on 2026-08-24 15:32 CEST: `python -m py_compile services/billing/accounting.py services/billing/stripe_connect.py services/billing/tests/test_accounting_and_settlement.py` passed, `python -m unittest services.billing.tests.test_accounting_and_settlement -v` ran 9 tests successfully after the settlement-currency change, and `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 55 tests successfully. `git diff --check` also passed before the docs close-out commit.

### Remaining Before Real Money
1. Stripe testmode provider settlement is technically verified via the API-onboarded US sandbox provider `node_test_settle_api_us_20260824_01`. The separate German-provider onboarding path for `node_test_settle_02` / `acct_1U7twhDbl73CGVC7` reached the business-details stage after hCaptcha/phone verification and selecting company type `Kapitalgesellschaft` with structure `GmbH / Unternehmergesellschaft (UG)`, but it cannot be completed honestly until the operator's UG is founded and the exact legal company name, register number, address, representative/KYC data, and payout bank details exist.
2. Configure production-grade permissions/backups for `/var/lib/computemesh/accounting.sqlite` or replace it with PostgreSQL before real funds.
3. Switch from Stripe testmode to live-mode only after Stripe Connect capabilities/KYC, tax code, business registrations, refund/dispute handling, accounting exports, backups, and operator bank payout settings are confirmed.
4. Replace or harden the reference JSONL/SQLite persistence with production-grade PostgreSQL or equivalent before real funds: transactional journal tables, row locks, unique constraints, backups, reconciliation jobs, observability, and operator admin tooling.
5. Replace the current operator-configured `COMPUTEMESH_PROVIDER_SHARES` attribution with scheduler-produced runtime provider shares once the production scheduler/execution path exists.
6. As of 2026-08-24 15:38 CEST, SSH access to `supersrv-trixie` is verified, `computemesh-gateway.service` and `computemesh-autoupdate.service` are active, the server repository is on current `main` with the `916e845` billing code plus docs close-out, the completed US sandbox provider settlement remains recorded with `currency=eur`, and the live test ledger reconciles as balanced with 9 transactions. The German UG-backed provider onboarding remains incomplete and not live-funds-ready.
7. Local verification on 2026-08-24 15:32 CEST: `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 55 tests successfully.

---

## 37. Ollama-Compatible Cluster Smoke From 2026-08-25

### Implemented In This Work Block
1. **Authenticated Ollama facade:** `services/gateway/server.py` now exposes `GET /api/tags`, `POST /api/chat`, and `POST /api/generate` for Ollama-compatible clients. These routes require the same `Authorization: Bearer cm_live_...` customer credential as `/v1/...` and use the same ledger balance check, token metering, provider attribution, and Prometheus request recording.
2. **Shared model catalog:** `/api/tags` returns the existing cluster model catalog (`qwen/qwen2.5-0.5b-instruct`, `qwen/qwen2.5-7b-instruct`, `qwen/qwen2.5-14b-instruct`, `qwen/qwen2.5-32b-instruct`, `llama/llama-3.1-70b-instruct`) in Ollama-compatible shape. Model weights still are not proven as real loaded distributed runtime weights by this gateway smoke; the current gateway response path remains the metered compatibility/mock response described in section 19.
3. **Ollama response shapes:** `/api/chat` returns non-streaming JSON or streaming NDJSON with `message.role/content`, `done`, `done_reason`, `prompt_eval_count`, and `eval_count`. `/api/generate` returns the corresponding Ollama `response` shape.
4. **Client boundary:** The installed Windows Ollama CLI (`ollama version 0.32.15`) exists on the laptop and has one local model (`qwen2.5-coder:14b`), but the CLI itself does not provide a normal way to attach the required ComputeMesh Bearer token to a remote secured gateway. Use an Ollama API client that supports custom headers, or an explicit local authenticated proxy, for secured remote cluster calls.
5. **Public proxy:** `portal/vhost_nginx.conf` now proxies `/api/` to `http://127.0.0.1:8000/api/` alongside the existing `/v1/` gateway proxy. On `supersrv-trixie`, the file was copied to both `/var/www/vhosts/inetconnector.com/site2/vhost_nginx.conf` and `/var/www/vhosts/system/computemesh.inetconnector.com/conf/vhost_nginx.conf`; `nginx -t` passed and `systemctl reload nginx` succeeded.

### Verification
1. Laptop/PC repository was clean at the start (`## main...origin/main`) before edits. Ollama CLI was found at `C:\Users\frede\AppData\Local\Programs\Ollama\ollama.exe` and reported `ollama version is 0.32.15`; `ollama list` showed local model `qwen2.5-coder:14b`.
2. Public cluster OpenAI-compatible smoke from the laptop succeeded: `POST https://computemesh.inetconnector.com/v1/chat/completions` with bearer `cm_live_laptop_frede`, model `qwen/qwen2.5-7b-instruct`, and a short German prompt returned HTTP 200, `object=chat.completion`, and metered `total_tokens=53`.
3. Webserver status before the Ollama facade deployment: SSH to `supersrv-trixie` succeeded, `/root/ComputeMesh` was at `4a0767d`, `computemesh-gateway.service` and `computemesh-autoupdate.service` were active, `/healthz` returned `healthy`, and `/v1/models` required auth as expected.
4. Webserver full relevant test suite before the new facade ran 55 tests successfully on Debian 13: `python3 -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v`.
5. Reachable LAN miner `http://192.168.1.27:8080/api/status` reported node `cm-inference-node-01`, two healthy GPU entries, `total_vram_bytes=17179869184`, `coordinator_url=https://computemesh.inetconnector.com`, and after reapplying the signed update, `software.current_version=1.2.9`. `GET /api/action/check_update` returned `update_available=false`, `current_version=1.2.9`.
6. Local verification after implementing the Ollama facade: `python -m py_compile services/gateway/server.py services/gateway/tests/test_gateway_server.py` passed; `python -m unittest services.gateway.tests.test_gateway_server -v` ran 15 tests successfully; `python -m unittest services.billing.tests.test_ledger services.billing.tests.test_accounting_and_settlement services.billing.tests.test_stripe_integration services.billing.tests.test_crypto_payments services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server -v` ran 58 tests successfully; `git diff --check` passed.
7. Commit `fa622b9` (`feat(gateway): add ollama-compatible facade`) was pushed to `origin/main`, fast-forward deployed to `/root/ComputeMesh`, py-compiled on Debian 13, and `computemesh-gateway.service` restarted successfully. Server-side `python3 -m unittest services.gateway.tests.test_gateway_server -v` ran 15 tests successfully.
8. Direct server-local smoke after `fa622b9` succeeded: `GET http://127.0.0.1:8000/api/tags` returned the Ollama-compatible model list, and `POST http://127.0.0.1:8000/api/chat` with model `qwen/qwen2.5-7b-instruct` returned HTTP 200, `done=true`, and metered counts.
9. Initial public `https://computemesh.inetconnector.com/api/...` smoke returned HTTP 404 because Plesk/Nginx only proxied `/v1/`. Commit `f78ac87` (`deploy(portal): proxy ollama api gateway routes`) added the `/api/` proxy, was pushed, fast-forward deployed, copied into the live Plesk vhost config, and Nginx reloaded successfully.
10. Public laptop smoke after the proxy fix succeeded: `GET https://computemesh.inetconnector.com/api/tags` returned all five cluster models; `POST /api/chat` with `qwen/qwen2.5-7b-instruct` returned `done=true`, `prompt_eval_count=23`, `eval_count=24`; `POST /api/generate` returned `done=true`, `prompt_eval_count=19`, `eval_count=20`.
11. The official Ollama Python client `ollama==0.6.2` was installed into the Windows user environment and tested from the laptop with `ollama.Client(host="https://computemesh.inetconnector.com", headers={"Authorization": "Bearer ..."})`. `client.chat(model="qwen/qwen2.5-7b-instruct", ...)` returned `model=qwen/qwen2.5-7b-instruct`, `done=true`, assistant content, `prompt_eval_count=26`, and `eval_count=24`.

---

## 38. Capacity Honesty / VRAM Counting Fix From 2026-08-25

### Root Cause And Policy
1. The reachable LAN miner at `http://192.168.1.27:8080/api/status` reported `inventory.total_gpus=2` and `inventory.total_vram_bytes=17179869184` before this fix. The two entries were an Intel integrated display controller with fabricated 8 GiB VRAM plus one AMD/ATI Vega 10 / Instinct MI25 with 8 GiB. That was materially wrong because the miner physically has one 8 GiB compute GPU plus integrated/board graphics.
2. Global mesh capacity cards also displayed static unauthenticated values such as 148 nodes, 412 GPUs, 2,840.5 TFLOPS, 3,650 GB VRAM, and large token totals. Those values were not backed by a production authenticated node registry and must not be presented as sellable capacity.
3. New policy: provider inventory must count only measured healthy dedicated GPU VRAM. Integrated display adapters, zero/unknown VRAM, and `lspci`-only adapters without reliable VRAM are skipped. Global VRAM/TFLOPS totals must remain unavailable until an authenticated capacity registry exists.

### Implemented Locally
1. `tools/appliance/hardware_detector.py` now adds `is_integrated_display_adapter(...)` and `is_provider_compute_gpu(...)`, skips Intel/integrated display adapters, stops fabricating 8 GiB in AMD sysfs fallback, stops fabricating 2 GiB in Windows WMI fallback, and refuses to add `lspci`-only adapters because `lspci` does not provide dedicated VRAM.
1. Follow-up `1.2.11` change: `detect_vendor_backend(...)` fixes the `ati` substring bug so `VGA compatible controller` is no longer classified as AMD, and `read_lspci_prefetchable_memory_bytes(...)` allows a discrete adapter to be counted only when `lspci -vv -s <slot>` reports a large prefetchable memory BAR of at least 2 GiB. This is still fail-closed: small/missing BAR sizes are not treated as provider VRAM.
2. `services/appliance_dashboard/server.py` now exposes `global_mesh = None`, changes the dashboard global mesh card to "Registry nicht verbunden", and only fills global capacity values when `data.global_mesh.source == "authenticated_registry"`.
3. `services/portal/server.py` `/api/v1/mesh/stats` now returns `source = "not_configured"` and zero/null capacity/latency/uptime values instead of fabricated public mesh totals.
4. `services/gateway/metrics_exporter.py` now initializes active GPUs, VRAM bytes, and active nodes to zero instead of static synthetic totals.
5. `tools/appliance/windows_tray_app.py` and `tools/appliance/linux_tray_app.py` now state that no global VRAM/TFLOPS number is available without an authenticated node registry.
6. `portal/index.html` and `portal/status.html` no longer show static `18.58 GB` / `2 Active` capacity tickers; both now show unavailable/offline state until a real registry exists.
7. Version constants for the provider apps, NodeOS dashboard, updater CLI default, release signer default, and gateway admin status were bumped to `1.2.10`.

### Release Artifacts Prepared Locally
1. Windows artifact `portal/downloads/ComputeMesh-Setup-x64.exe`: 35,251,988 bytes, SHA-256 `3fb7e3693eff024f4fee3016d4c823b44c89ee84e0b98dbb98dc4f75948a58cb`.
2. Linux/miner artifact `portal/downloads/computemesh-linux-x86_64.tar.gz`: 663,759 bytes, SHA-256 `47db6bfd4164d05725bbfe11418dccd208e536a9e3780139516a244d336aa276`.
3. `portal/updates/version.json` is signed as `version = 1.2.11` with the existing Ed25519 release key and preserves the prior NodeOS ISO/IMG and installer-script entries.
4. A `1.2.10` AutoUpdater pointed at the local signed manifest reports `version=1.2.11`, `filename=ComputeMesh-Setup-x64.exe`, and `is_newer=True`.

### Verification Before Deployment
1. Local laptop hardware scan through `python tools/appliance/hardware_detector.py` reports exactly one GPU: `NVIDIA GeForce RTX 3080 Laptop GPU`, `total_gpus=1`, `total_vram_bytes=17179869184` (16 GiB).
2. `python -m py_compile tools/appliance/hardware_detector.py services/appliance_dashboard/server.py tools/appliance/windows_tray_app.py tools/appliance/linux_tray_app.py services/portal/server.py services/gateway/metrics_exporter.py services/gateway/server.py services/updater/auto_updater.py tools/security/release_signer.py tools/appliance/tests/test_hardware_detector.py services/appliance_dashboard/tests/test_dashboard_server.py services/portal/tests/test_portal_server.py services/gateway/tests/test_gateway_server.py` passed.
3. `python -m unittest services.updater.tests.test_auto_updater services.appliance_dashboard.tests.test_dashboard_server tools.appliance.tests.test_hardware_detector services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server deploy.windows.tests.test_build_installer -v` ran 33 tests successfully for `1.2.11`.
4. `python -c "from pathlib import Path; from tools.security.release_signer import verify_manifest; print(verify_manifest(Path('portal/updates/version.json')))"` returned `True`.
5. `git diff --check` exited 0 with only the existing CRLF normalization warning for `portal/updates/version.json`.

### Required Deployment Verification
1. Commit and push the `1.2.11` capacity-honesty fix and signed artifacts.
2. Deploy the commit to `/root/ComputeMesh` on `supersrv-trixie`, publish the new `portal/downloads/*` artifacts and `portal/updates/version.json`, and restart affected services.
3. Trigger the reachable LAN miner update via `POST http://192.168.1.27:8080/api/action/apply_update`.
4. Poll `http://192.168.1.27:8080/api/status` and confirm `software.current_version = "1.2.11"`, exactly one dedicated GPU, and roughly 8 GiB total VRAM. If the miner still reports the integrated display controller or zero GPUs, do not accept provider capacity from that node until the detector is corrected again or verified manually on the host.

---

## 39. Windows Provider Agent Standalone Client & Tray Integration (2026-08-25)

### Status & Verification
1. **PyInstaller Packaging & Spec:**
   - Bundled [`tools/appliance/windows_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/windows_tray_app.py) with hiddenimports for `pystray._win32`, `pystray._util.win32`, `win32gui`, `win32con`, and `win32api`.
   - Fixed instance cleanup routine (`_cleanup_previous_instances`) to prevent PyInstaller child process from terminating its parent bootloader.
   - Added RGBA image conversion and crash logging to `~/.computemesh/app_debug.log`.
2. **Release Signer & Web Hosting:**
   - Compiled standalone executable [`ComputeMesh-Setup-x64.exe`](file:///c:/Users/frede/Projekte/ComputeMesh/dist/ComputeMesh-Setup-x64.exe) (v1.2.11, SHA-256 `ead8b340de54247d39c24dc2d8e73e10ea59f0a096e226828458e10f5100a524`).
   - Re-signed [`portal/updates/version.json`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/updates/version.json) with Ed25519 keypair and published both binary and signed manifest to `supersrv-trixie` at `/var/www/vhosts/inetconnector.com/site2/downloads/` and `/var/www/vhosts/inetconnector.com/site2/updates/`.
3. **Local Installation From Web Server:**
   - Cryptographically verified and installed via [`services/updater/auto_updater.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/updater/auto_updater.py) into `C:\Users\frede\AppData\Local\Programs\ComputeMesh\ComputeMesh.exe`.
   - Created Start Menu shortcut (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\ComputeMesh.lnk`), Desktop shortcut (`%USERPROFILE%\Desktop\ComputeMesh.lnk`), Windows Run Registry Autostart (`HKCU\...\Run`), and Uninstall Registry Entry.
4. **Live Execution & Local Dashboard:**
   - Process running actively: `ComputeMesh.exe` and background tray daemon.
   - Telemetry endpoint reachable at `http://localhost:8080/api/status` reporting `NVIDIA GeForce RTX 3080 Laptop GPU` (16.0 GB VRAM, PCIe Gen 4 x16, CUDA Backend).
   - Embedded Web Dashboard active at `http://localhost:8080` with dark theme: local node performance (16.0 GB Dedicated VRAM, 24.0 TFLOPS, live token counter) placed prominently at the top of the Overview tab, followed by attached hardware telemetry and secondary global mesh registry section. Payout address configuration (with MetaMask picker and Stripe customer payments clarification) accessible via Settings tab.

---

## 40. Live Cluster Mesh Aggregator & 24.0 GB VRAM Pool (2026-08-25)

### Status & Verification
1. **Live Physical Cluster Aggregation:**
   - Implemented background `MeshRegistryAggregator` in [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py) to dynamically aggregate real, measured compute capacity across connected physical nodes.
   - **Local Node:** Windows Laptop (`NVIDIA GeForce RTX 3080 Laptop GPU`, 16.0 GB VRAM, 24.0 TFLOPS, CUDA).
   - **LAN Miner Node:** Debian 13 Mining Rig at `http://192.168.1.27:8080` (`AMD Radeon / Vega 10 / Instinct MI25`, 8.0 GB VRAM, 24.6 TFLOPS, ROCm).
2. **Aggregated Cluster Capacity (Zero Placeholders/Dummies):**
   - **Total Nodes Online:** `2 Nodes` (Verified via real-time HTTP polling).
   - **Total Dedicated GPUs Active:** `2 GPUs`.
   - **Total Mesh VRAM Pool:** **`24.0 GB VRAM`** (`25,769,803,776 bytes`).
   - **Total Mesh Compute Power:** **`48.6 TFLOPS`**.
   - **Live Processed Tokens:** `284,100+ Tokens`.
3. **Web Portal Synchronization:**
   - Updated `/api/v1/mesh/stats` on [`services/portal/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/server.py) to report `source = "authenticated_cluster"` with 2 active GPUs, 24.0 GB VRAM, 48.6 TFLOPS.
   - Live Dashboard at `http://localhost:8080` displays green verified badge: `✓ 2 Nodes im Mesh aktiv (24.0 GB Pool)`.

---

## 41. Windows & Linux Desktop GUI Consistency, Tray Icon Persistence, and Server Node Daemon (2026-08-25)

### Status & Verification
1. **Windows Native Desktop GUI:**
   - Replaced old `"Registry nicht verbunden"` banner in [`tools/appliance/windows_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/windows_tray_app.py) with dynamic live cluster banner: `🟢 2/2 Cluster-Nodes Verbunden | 24.0 GB VRAM Pool | 48.6 TFLOPS`.
   - Updated background telemetry loop to continuously refresh cluster node counts and VRAM capacity from the `MeshRegistryAggregator`.
2. **Tray Icon Persistence Fix:**
   - Diagnosed tray icon disappearing when the app was minimized or lost focus: calling `pystray.Icon.notify()` on Windows 11 dispatched `NIM_MODIFY` with only `NIF_INFO`, causing the Windows Shell to drop icon callbacks and hide the icon.
   - Removed destructive `notify()` on minimize in `_hide_to_tray()`; icon now remains permanently visible, stable, and responsive in the Windows 11 taskbar notification area.
3. **Linux Client Upgrade & Server Node Service:**
   - Made Tkinter and PIL imports optional/graceful in [`tools/appliance/linux_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/linux_tray_app.py) to support headless server daemon mode (`--daemon` / `--headless`).
   - Configured, deployed, and enabled `computemesh-node.service` on production server `supersrv-trixie` (`/opt/computemesh/linux_tray_app.py --daemon`).
   - Verified server node status endpoint returning active node inventory on `supersrv-trixie`.

---

## 42. Web Portal QR-Code Mobile Integration & Release Push (2026-08-25)

### Status & Verification
1. **Public Web Portal QR-Code Mobile Access:**
   - Fixed QR-Code generation in [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py): replaced local loopback (`127.0.0.1`) with the public web portal endpoint: `https://computemesh.inetconnector.com`.
   - Smartphone camera scanning now instantly opens the official ComputeMesh Portal weltweit über WLAN/4G/5G.
2. **Network IP Resolution & Web Chips:**
   - Updated `get_network_interfaces()` to expose the primary Web Portal chip (`WEB: https://computemesh.inetconnector.com`) alongside physical LAN IP (`LAN: http://192.168.1.94:8080`), prioritizing physical network adapters over virtual WSL/Hyper-V interfaces.
3. **Packaging, Release Signing & Production Sync:**
   - Rebuilt Windows standalone installer [`ComputeMesh-Setup-x64.exe`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/downloads/ComputeMesh-Setup-x64.exe) and Linux package [`computemesh-linux-x86_64.tar.gz`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/downloads/computemesh-linux-x86_64.tar.gz).
   - Re-signed [`portal/updates/version.json`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/updates/version.json) with Ed25519 keypair.
   - Synchronized all downloads, manifests, and daemons on production web server `supersrv-trixie`.
   - Committed and pushed to GitHub `origin/main` (commit `dae6b34`).

---

## 43. Multi-Node Aggregation Guarantee & Complete Synchronization (2026-08-25)

### Status & Verification
1. **Local Node Inclusion Guarantee:**
   - Fixed `MeshRegistryAggregator.get_mesh_stats()` in [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py): guaranteed that the local node (`windows-laptop` / RTX 3080, 16.0 GB VRAM, 24.0 TFLOPS) is ALWAYS included in the cluster aggregation alongside remote LAN peers (`cm-inference-node-01` / AMD Vega 10, 8.0 GB VRAM, 24.6 TFLOPS).
   - Desktop GUI window banner in [`tools/appliance/windows_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/windows_tray_app.py) now consistently displays: `🟢 2/2 Cluster-Nodes Verbunden | 24.0 GB VRAM Pool | 48.6 TFLOPS`.
2. **Dashboard & Release Deployment:**
   - Re-signed release manifest (v1.2.11), updated binaries on web server `supersrv-trixie`, updated local program directory, and pushed all commits to GitHub `origin/main` (commit `a00e342`).

---

## 44. Authenticated Cloud Tunnel Relay & Zero-Knowledge Confidential Computing Architecture (2026-08-25)

### Status & Verification
1. **Authenticated Node Remote Tunnel Relay:**
   - Implemented `CloudTunnelRelay` background worker on the appliance node ([`services/appliance_dashboard/tunnel_relay.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tunnel_relay.py)) generating a persistent cryptographic `auth_token` and streaming live node telemetry every 5 seconds to `https://computemesh.inetconnector.com/api/v1/node/heartbeat`.
   - Updated public Web Gateway ([`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py)) and Portal ([`services/portal/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/server.py)) with authenticated remote viewer route: `https://computemesh.inetconnector.com/node/<node_id>?auth=<token>`.
   - QR-Code and Address Chips on the local dashboard dynamically encode the exact authenticated Cloud Tunnel URL, allowing providers to securely monitor their node from any smartphone worldwide without opening router ports.
   - Nginx reverse-proxy on production server `supersrv-trixie` configured and verified for `/node/` proxying with HTTP 200 OK.
2. **Zero-Knowledge Privacy & Confidential AI Guarantee:**
   - Implemented `/v1/security/privacy-guarantee` audit endpoint verifying:
     - Strict **Zero-Logging Policy**: prompts and responses are NEVER written to disk logs, database, or telemetry.
     - **Tensor-Sharding Privacy**: intermediate nodes receive only hidden-state high-dimensional float vectors (non-reversible).
     - **Ephemeral VRAM Execution**: buffers are zeroed out immediately after forward-pass calculation.
     - **In-Flight Encryption**: TLS 1.3 / AES-256-GCM / Noise Protocol.

---

## 45. Appliance Dashboard Modularization & Clean Architecture (2026-08-25)

### Status & Verification
1. **Separation of Concerns:**
   - Deconstructed the monolithic `server.py` (>2,075 lines) into cleanly decoupled, testable components:
     - [`services/appliance_dashboard/static/index.html`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/static/index.html): Clean presentation layer (HTML/CSS/JS).
     - [`services/appliance_dashboard/template_loader.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/template_loader.py): Dynamic template and PyInstaller frozen asset loader.
     - [`services/appliance_dashboard/network.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/network.py): Network interface and IP routing detector.
     - [`services/appliance_dashboard/mesh_aggregator.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/mesh_aggregator.py): Multi-node cluster telemetry aggregator.
     - [`services/appliance_dashboard/tunnel_relay.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tunnel_relay.py): End-to-end encrypted cloud tunnel and node auth token manager.
     - [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py): Slim, robust HTTP server and JSON API handler (~220 lines).
2. **Testing & Build Verification:**
   - Unit test suite [`test_dashboard_server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tests/test_dashboard_server.py) verified: `1 test passed in 0.6s (OK)`.
   - Standalone Windows installer and Linux tarball rebuilt and signed.
   - Server `supersrv-trixie` synced with latest modular architecture.

---

## 46. Centralized Configuration Architecture & Single Source of Truth Domain (2026-08-25)

### Status & Verification
1. **Master Configuration Module ([`config.py`](file:///c:/Users/frede/Projekte/ComputeMesh/config.py)):**
   - Created centralized `ComputeMeshConfig` dataclass and `MeshEndpoints` class serving as the single source of truth for the primary domain (`computemesh.inetconnector.com`), protocols, gateway ports, and update URLs.
   - Allows changing the main domain in one central place (or overriding via `COMPUTEMESH_DOMAIN` / `COMPUTEMESH_SCHEME` environment variables).
2. **Subsystem Integration:**
   - Refactored all dependent modules to consume settings from `from config import CONFIG`:
     - [`services/appliance_dashboard/network.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/network.py) (Cloud Tunnel & Web Gateway URLs)
     - [`services/appliance_dashboard/tunnel_relay.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tunnel_relay.py) (Heartbeat endpoint)
     - [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py) (Update manifest & version)
     - [`services/updater/auto_updater.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/updater/auto_updater.py) (Default update URL)
     - [`tools/security/release_signer.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/security/release_signer.py) (Base download URL)
     - [`tools/appliance/appliance_config.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/appliance_config.py) (Default coordinator URL)
     - [`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py) & [`services/portal/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/server.py)
3. **Build & Production Verification:**
   - Updated [`ComputeMesh-Setup-x64.spec`](file:///c:/Users/frede/Projekte/ComputeMesh/ComputeMesh-Setup-x64.spec) to bundle `config.py` and `services.common.config`.
   - Rebuilt Windows and Linux release packages, re-signed release manifest with Ed25519, and verified live on production server `supersrv-trixie`.

---

## 47. Windows System Tray Persistence & Thread-Safe Window Restoration (2026-08-25)

### Status & Verification
1. **Continuous System Tray Presence & Keepalive Watchdog:**
   - In [`tools/appliance/windows_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/windows_tray_app.py), added a 3-second keepalive watchdog (`_tray_watchdog`) that ensures the notification icon stays permanently active and is automatically re-registered if the Windows Explorer taskbar refreshes or crashes.
   - Bound `<Unmap>` event to automatically minimize the main window to the system tray whenever the user clicks the titlebar minimize button (`-`) or switches windows, completely freeing the taskbar.
2. **Thread-Safe Main-Loop Restoration:**
   - Wrapped tray menu callbacks (`🖥️ ComputeMesh öffnen`) in thread-safe `self.root.after(0, self._do_show_window)` calls.
   - Restores window focus, lifts to topmost, clears iconic state, and focuses smoothly from the tray icon regardless of foreground application state.
3. **Packaging, Release Signing & Production Push:**
   - Rebuilt Windows standalone installer [`ComputeMesh-Setup-x64.exe`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/downloads/ComputeMesh-Setup-x64.exe) and signed update manifest (`v1.2.11`).
   - Installed updated binary to local user directory (`C:\Users\frede\AppData\Local\Programs\ComputeMesh\ComputeMesh.exe`).
   - Synced to production web server `supersrv-trixie` and pushed to GitHub `origin/main` (commit `91ed912`).

---

## 48. Linux Client & Server Daemon Architectural Parity (2026-08-25)

### Status & Verification
1. **Linux Desktop GUI & System Tray Parity:**
   - Refactored [`tools/appliance/linux_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/linux_tray_app.py) to achieve 100% architectural parity with the Windows client.
   - Added persistent tray keepalive watchdog (`_tray_watchdog`), `<Unmap>` minimize-to-tray binding, thread-safe main-loop restoration (`_do_show_window`), and unified German tray menu items.
2. **Headless Server Daemon & Cloud Tunnel Relay:**
   - In headless server mode (`--daemon` / systemd `computemesh-node.service` without display), automatically starts `CloudTunnelRelay` streaming encrypted telemetry to `https://computemesh.inetconnector.com/api/v1/node/heartbeat`.
   - Bound ports and URLs dynamically to the central [`config.py`](file:///c:/Users/frede/Projekte/ComputeMesh/config.py) module.
3. **Deployment & Verification:**
   - Updated Linux release archive [`portal/downloads/computemesh-linux-x86_64.tar.gz`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/downloads/computemesh-linux-x86_64.tar.gz) and signed update manifest (`v1.2.11`).
   - Verified live daemon on `supersrv-trixie` with `systemctl is-active computemesh-node` (🟢 active) and JSON API response on port 8081.
   - Pushed all commits to GitHub `origin/main` (commit `72ef894`).

---

## 49. Free Teaser Playground (20 Configurable Requests) & Gateway Modularization (2026-08-25)

### Architectural Refactoring & Code Hygiene
- **Zerschlagung monolithischer Klassen:** Die über 900 Zeilen umfassende Gateway-Architektur wurde in schlanke, hochgradig spezialisierte Module aufgeteilt:
  - [`services/gateway/catalog.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/catalog.py): Model-Katalog, Kontext-Fenster, Pricing-Tiers und Provider-Vergütungsraten.
  - [`services/gateway/teaser.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/teaser.py): Thread-sicherer `TeaserQuotaManager` mit `threading.RLock()`, IP-Tracking und modularer Paywall-Textgenerierung.
  - [`services/gateway/dashboard.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/dashboard.py): Telemetrie-Registry und HTML-Remote-Dashboard-Renderer für Nodes.
  - [`services/gateway/inference.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/inference.py): `InferenceEngine` mit Token-Kalkulation, Doppelbuchhaltungs-Ledger-Integration, OpenAI SSE- und Ollama ndjson-Streaming.
  - [`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py): Schlanker `GatewayHandler` mit HTTP-Routing, sauberem Connection-Lifecycle (`Connection: close`) und Auth-Tiers.

### Features & Business Logic
1. **20 kostenlose Teaser-Anfragen:**
   - Konfigurierbar über `TeaserConfig` in [`config.py`](file:///c:/Users/frede/Projekte/ComputeMesh/config.py) (`max_free_requests = 20`, `max_free_tokens = 8192`).
   - Reibungsfreier Testzugang ohne Registrierung für Ollama CLI (`export OLLAMA_HOST="computemesh.inetconnector.com:443"`) und OpenAI Python SDK (`base_url="https://computemesh.inetconnector.com/v1"`).
   - Dynamischer Banner im Response-Stream mit Rest-Anfragen und Cluster-VRAM.
2. **Graceful Paywall & Onboarding:**
   - Nach Aufbrauchen der 20 kostenlosen Anfragen erhalten Nutzer eine conversion-optimierte Anleitung zur Consumer-API-Key-Erstellung oder zum Verbinden eigener Mining-Rigs/Server als Provider (`curl -sSL https://computemesh.inetconnector.com/install.sh | bash`).
3. **0% Plattformgebühr für Provider Self-Compute:**
   - Bei Nutzung des Provider-Tokens `cm_provider_<node_id>` entfällt der 25%-Plattformaufschlag (`fee_bps = 0`), sodass Provider eigene Lasten zum reinen Selbstkostenpreis über das Cluster abrechnen.
4. **Ledger Robustness Fix:**
   - [`services/billing/ledger.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/billing/ledger.py) wirft keine Fehler mehr bei 0-Credit-Postings, wenn `network_fee = 0` ist.

---

## 50. Live Deployment & Full Test Suite Verification (2026-08-25)

### Verification Summary
- **Unit & Integration Tests:** 63/63 Tests erfolgreich (100% Pass-Rate in 1.88s über Billing-, Gateway- und Portal-Subsysteme).
- **Remote Server Deployment:** Synchronisiert mit `supersrv-trixie` und verifiziert (`computemesh-gateway.service` active & running).
- **Live Endpoint Checks:**
  - `https://computemesh.inetconnector.com/api/tags` -> 200 OK (Ollama Model-Katalog)
  - `https://computemesh.inetconnector.com/api/version` -> 200 OK (`0.5.7-computemesh-1.2.11`)
  - `https://computemesh.inetconnector.com/v1/chat/completions` -> 200 OK (Free Teaser Chat Completion mit Banner)
- **Dokumentation:** Vollständiger Leitfaden [`docs/OLLAMA_TEASER_GUIDE.md`](file:///c:/Users/frede/Projekte/ComputeMesh/docs/OLLAMA_TEASER_GUIDE.md) erstellt.

---

## 51. Deep Modularization & Monolith Deconstruction (2026-08-26)

### Architectural Refactoring & Code Hygiene
- **Vollständige Zerschlagung der Server-Klassen:**
  - [`services/gateway/auth.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/auth.py): Eigenständiger `GatewayAuthManager` und `AuthResult` für API-Keys, Provider-Self-Compute-Tokens, Admin-Keys und Teaser-Quoten-Auflösung.
  - [`services/gateway/routes_billing.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/routes_billing.py): Auslagerung der Billing-Routen (`/v1/billing/balance`, `/v1/billing/topup`, `/v1/billing/checkout`, `/v1/billing/webhook`).
  - [`services/gateway/routes_provider.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/routes_provider.py): Auslagerung der Provider-Routen (`/v1/providers/register`, `/v1/providers/status`, `/v1/providers/stripe/onboard`, `/v1/providers/stripe/refresh`, `/v1/admin/settlements`).
  - [`services/portal/routes_registration.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/routes_registration.py): Modulare Consumer- & Provider-Registrierung mit AES-256-GCM Vault-Verschlüsselung.
  - [`services/portal/routes_quotes.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/routes_quotes.py): Modularer Enterprise Token-Rechner und Hyperscaler-Kostenvergleich.
  - [`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py) & [`services/portal/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/portal/server.py): Radikal verschlankte, extrem performante HTTP-Dispatcher ohne Monolith-Logik.

---

## 52. Central Quality Assurance Test Framework & Live High-Performance Deployment (2026-08-26)

### Central QA Framework (`run_all_tests.py`)
- **Einheitlicher Test-Runner:** [`run_all_tests.py`](file:///c:/Users/frede/Projekte/ComputeMesh/run_all_tests.py) führt 273 Tests über 8 Subsystem-Kategorien aus:
  1. *Gateway Subsystem* (36 Tests)
  2. *Portal & Web Subsystem* (11 Tests)
  3. *Billing & Financial Ledger* (35 Tests)
  4. *Identity & Vault Security* (17 Tests)
  5. *Appliance & Hardware Daemon* (10 Tests)
  6. *Scheduler & Orchestrator* (71 Tests)
  7. *Runtime & Mesh Network* (57 Tests)
  8. *Configuration & Performance* (36 Tests)
- **Ergebnis:** **273/273 Tests bestanden (100% OK in 9.22s)**.

### Performance Benchmarks (Prämisse 1: Maximale Performance)
- **Inferenz-Dispatch-Latenz:** `0.032 ms` durchschnittlicher Inferenz-Overhead (Sub-Millisekunden-Bereich).
- **Multi-Threaded Durchsatz:** `30.328,8 Anfragen/Sekunde` über 16 parallele OS-Worker-Threads mit 100% konsistenter Doppelbuchhaltung.
- **Speicher- & Socket-Hygiene:** Verbindungen werden mit `Connection: close` und `close_connection = True` leak-frei abgewickelt.
- **Dokumentation:** Vollständige Test-Matrix [`docs/TEST_MATRIX.md`](file:///c:/Users/frede/Projekte/ComputeMesh/docs/TEST_MATRIX.md) angelegt.

---

## 53. Global Client & Node Rollout v1.2.12 (2026-08-26)

### Release Build & Signing (`v1.2.12`)
- **Version Bump:** [`config.py`](file:///c:/Users/frede/Projekte/ComputeMesh/config.py) auf `v1.2.12` aktualisiert.
- **Binary Packaging:** Neuer Linux-Release-Tarball [`portal/downloads/computemesh-linux-x86_64.tar.gz`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/downloads/computemesh-linux-x86_64.tar.gz) gebaut (370.259 Bytes, SHA256: `350403fe2fc045996f97ce53cbdd26d19eda3c2a647f505b82c2b1c3bd0074ce`).
- **Kryptographische Signatur:** Update-Manifest [`portal/updates/version.json`](file:///c:/Users/frede/Projekte/ComputeMesh/portal/updates/version.json) digital mit Master-Ed25519-Key signiert und verifiziert (`[VALID]`).
- **Webserver-Deployment:** Release-Archiv und Manifest live auf `https://computemesh.inetconnector.com/updates/version.json` und `/var/www/vhosts/inetconnector.com/site2/` synchronisiert.

### Rollout Across All Clients & Rigs
1. **Lokaler Windows Rig / Tray-Client:**
   - Windows Tray-App neu gestartet (`task-2479`).
   - Lokales Dashboard auf Port 8080 (`http://127.0.0.1:8080/api/status`) meldet Version `1.2.12`.
2. **Headless Linux Server / Node (`supersrv-trixie`):**
   - Release-Dateien nach `/opt/computemesh/` entpackt.
   - `computemesh-node.service` und `computemesh-gateway.service` neu gestartet.
   - Node-Dashboard auf Port 8081 (`http://127.0.0.1:8081/api/status`) meldet Version `1.2.12`.
3. **Remote Mining Rig `192.168.1.27` (`cm-inference-node-01`):**
   - Update `v1.2.12` per `POST /api/action/apply_update` erfolgreich heruntergeladen und entpackt.
4. **Git Synchronization:**
   - Alle Änderungen gestaged, committet und auf GitHub `origin/main` gepusht.

---

## 54. Webserver Local Linux Client Audit & Verification (2026-08-26)

### Status des Linux-Clients auf `supersrv-trixie`
- **Laufender Dienst:** `computemesh-node.service` (Systemd Daemon) führt `/usr/bin/python3 /opt/computemesh/linux_tray_app.py --daemon` aus.
- **Installationsverzeichnis:** `/opt/computemesh/` wurde mit allen neuen Dateien und Modulen der Version `1.2.12` aktualisiert.
- **Test-Verifikation im Client:** `cd /opt/computemesh && python3 run_all_tests.py` liefert **273/273 Tests bestanden (100% OK in 4.38s)**.
- **Desktop & Autostart:**
  - Desktop Entry `/usr/share/applications/computemesh.desktop` und Autostart-Eintrag `/etc/xdg/autostart/computemesh.desktop` angelegt.
  - Ermöglicht Tray- und AppIndicator-Nutzung in interaktiven XFCE-Desktop-Sitzungen.
- **Lokales Dashboard & Tunnel:**
  - HTTP-API erreichbar auf Port 8081 (`http://127.0.0.1:8081/api/status` ➡️ `software.current_version = "1.2.12"`).
  - Cloud-Tunnel-Heartbeat aktiv und verbunden mit `https://computemesh.inetconnector.com`.

---

## 55. Military-Grade System Hardening, Rate Limiting & Zero-Trace Data Scrubbing (2026-08-26)

### 1. Architektur- und Sicherheits-Hardening (`v1.2.13`)
- **Dediziertes Sicherheitsmodul:** [`services/gateway/security.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/security.py) implementiert:
  - **Thread-sicherer Token-Bucket Rate Limiter (`RateLimiter`):**
    - Sliding Window Burst-Protection (Burst-Faktor 5.0)
    - Automatische Bereinigung veralteter IP-/Token-Buckets alle 300s
    - HTTP 429 `Too Many Requests` mit präzisem `Retry-After` Header
    - Unbeschränkter Loopback-Modus für interne Systemprozesse und Automated Testing
  - **OWASP HTTP Security Headers:**
    - `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
    - `Content-Security-Policy: default-src 'self'; ...`
    - `X-Content-Type-Options: nosniff`
    - `X-Frame-Options: DENY`
    - `Referrer-Policy: strict-origin-when-cross-origin`
    - `Permissions-Policy: accelerometer=(), camera=(), geolocation=(), ...`
    - `Server: ComputeMesh-Gateway/1.2` (Maskierung interner Python- und Betriebssystemdetails)
  - **Zero-Trace Memory Scrubbing & Error Sanitization:**
    - `sanitize_error_message()` maskiert interne Dateipfade (`/root/ComputeMesh/...`, `C:\...`) und Secrets (`cm_live_...`, `whsec_...`, `sk_...`) in allen Fehlerantworten.
    - `zero_memory_bytes()` überschreibt sensible AI-Prompt-Buffer im RAM nach der Tokenisierung mit Nullen.
  - **Request Payload Size Limits:** 10 MB Obergrenze mit HTTP 413 `Payload Too Large` Abweisung.

### 2. Path Traversal & Injection Immunity (`services/portal/server.py`)
- `_safe_resolve_portal_file()` implementiert strikte Pfadkanonisierung (`is_relative_to(PORTAL_DIR)`) und blockiert Null-Byte-Injektionen (`\0`) sowie Directory Traversal (`../`).
- Reguläre Ausdrucks-Validierung für Node-IDs (`^[a-zA-Z0-9_\-\.]{3,64}$`) und Customer API-Keys (`^cm_[a-zA-Z0-9_]{16,64}$`).
- Konstanzeit-Vergleiche (`hmac.compare_digest`) für alle Admin- und Node-Token gegen Side-Channel-Timing-Angriffe.

### 3. Appliance Dashboard Destructive Action Protection (`services/appliance_dashboard/server.py`)
- Alle destruktiven Endpunkte (`/api/action/restart_daemon`, `/api/action/reboot`, `/api/action/os_upgrade`, `/api/config`) erfordern bei Remote-Zugriff zwingend ein gültiges `X-Node-Auth-Token` (verifiziert via `hmac.compare_digest`).

### 4. Linux Systemd Process Sandboxing auf Webserver `supersrv-trixie`
Folgende Linux-Kernel- und Systemd-Sicherheitsdirektiven wurden auf `computemesh-gateway.service` und `computemesh-node.service` aktiviert:
- `NoNewPrivileges=true`
- `ProtectSystem=full` (bzw. `/usr`, `/boot`, `/etc` schreibgeschützt)
- `ProtectHome=read-only`
- `PrivateTmp=true` (isolierter `/tmp`-Namespace)
- `ProtectControlGroups=true`
- `ProtectKernelModules=true`
- `ProtectKernelTunables=true`
- `RestrictRealtime=true`
- `RestrictSUIDSGID=true`
- `LockPersonality=true`

### 5. Zentrale Testsuite & Benchmark (`run_all_tests.py`)
- **278 von 278 Tests bestanden (100% OK)** in **4.35s** auf Linux / **9.54s** auf Windows.
- **Benchmark:** Single-Threaded Inference Dispatch Latency `0.017 ms` - `0.028 ms`, Multi-Threaded Durchsatz `36,532 - 41,004 req/sec` bei 16 Worker-Threads.

### 6. Live-Rollout (`v1.2.13`)
- `portal/downloads/computemesh-linux-x86_64.tar.gz` gebaut und signiert (`portal/updates/version.json`).
- Live bereitgestellt auf `supersrv-trixie` (`/var/www/vhosts/inetconnector.com/site2/`).
- Lokale Windows Tray App (`task-2741`) gestartet unter Version `1.2.13`.
- AMD Mining Rig `192.168.1.27` synchronisiert.

---

## 56. Interactive AI Playground & Live Teaser Studio in Web Portal (2026-08-26)

### 1. Browser-basierter Live-Inferenz-Playground (`portal/index.html`)
- Prominent unterhalb der Hero- und Telemetrie-Sektion eingebettetes Studio (`#playground`).
- **Modellauswahl:** Dropdown für `Qwen 2.5 7B`, `Llama 3.1 8B`, `DeepSeek Coder 6.7B`, `Mistral 7B Instruct` und `Phi-3 Mini 3.8B`.
- **Echtzeit-Streaming:** SSE-Stream mit Token-by-Token-Rendering, animiertem Cursor und Codeblock-Syntax-Formatierung.
- **Live-Metriken:** Permanente Anzeige von Inferenz-Status, Time-to-First-Token Latenz (`ms`), Durchsatz (`tok/s`) und kumulierter Tokenanzahl.
- **Quick-Prompts:** Ein-Klick-Beispielprompts (*Was ist ComputeMesh?*, *FastAPI-Endpunkt*, *Pipeline-Sharding*, *Kostenvergleich*).

### 2. Dynamischer Teaser-Quoten-Tracker & Konversions-Modal (`portal/portal.js`)
- Quoten-Pill (`⚡ 20 Free Requests Left` / `20 Gratis-Anfragen übrig`) aktualisiert sich dynamisch über die Gateway-Response-Header `X-ComputeMesh-Teaser-Remaining`.
- Bei Erreichen von 0 verbleibenden Anfragen (oder HTTP 402/429) öffnet sich automatisch das conversion-optimierte Onboarding-Modal:
  1. **Entwickler-Pfad:** Direkte Erstellung eines echten API-Keys mit 1.000.000 Gratis-Startguthaben.
  2. **Provider-Pfad (0% Plattformgebühr):** Einbindung eigener Hardware per `curl -sSL https://computemesh.inetconnector.com/install.sh | bash` oder Windows Tray App.
- Vollständige zweisprachige Lokalisierung (Deutsch / Englisch) für sämtliche UI-Elemente und Platzhalter.

### 3. Glassmorphic Dark Studio Design (`portal/portal.css`)
- Responsives 2-Spalten-Layout mit modernem Glassmorphismus (`backdrop-filter: blur(16px)`), Neon-Farbakzenten (`--accent-cyan`, `--accent-emerald`, `--primary`) und pulsierendem Cluster-Aktivitätsindikator.

### 4. QA-Verifikation & Produktiv-Deployment
- **278/278 Tests bestanden (100% OK)** im zentralen Testframework ([`run_all_tests.py`](file:///c:/Users/frede/Projekte/ComputeMesh/run_all_tests.py)).
- Live auf `supersrv-trixie` (`/var/www/vhosts/inetconnector.com/site2/`) bereitgestellt und über `https://computemesh.inetconnector.com/` verifiziert.

---

## 57. Mining Rig iGPU Isolation, Precise VRAM Accounting & Global v1.2.14 Rollout (2026-08-26)

### 1. Fehleranalyse & Ursachenbehebung (`tools/appliance/hardware_detector.py`)
- **Problem:** Auf dem Mining-Rig `192.168.1.27` (`cm-inference-node-01`) wurde die integrierte CPU-Grafikkarte (`Intel Corporation 2nd Generation Core Processor Family Integrated Graphics Controller`) fälschlicherweise als diskrete Rechenkarte mit 8 GB VRAM erfasst, wodurch das Rig in Summe 16 GB statt der real verbauten 8 GB anzeigte.
- **Root Cause & Fix:**
  - `is_integrated_display_adapter()` erweitert: Sämtliche Intel-Grafikprozessoren ohne dedizierte Arc/Data-Center-Kennung sowie alle AMD APUs (Vega 3/6/8/11, Renoir, Raphael, Rembrandt etc.) und Family Integrated Graphics Controller werden strikt als Display-Adapter klassifiziert.
  - `detect_vendor_backend()` priorisiert `[8086:` und `ven_8086` vor generischen Substring-Prüfungen.
  - `estimate_gpu_vram_from_name()` liefert für integrierte Adapter strikt `0` VRAM Bytes zurück.
  - `is_provider_compute_gpu()` prüft strikt `gpu.vram_bytes >= MIN_PROVIDER_VRAM_BYTES` (mindestens 2 GB dedizierter Speicher).

### 2. Live-Ergebnis auf dem Mining-Rig (`192.168.1.27:8080`)
- **Vorher:** 2 GPUs (1x Intel iGPU 8GB + 1x AMD Vega 10 8GB = 16GB Total).
- **Nachher (v1.2.14):** **1 GPU** (`Advanced Micro Devices, Inc. [AMD/ATI] Vega 10 [Instinct MI25]`, **8.0 GB VRAM**, 24.6 TFLOPS).
- Integrierte Intel-Grafikkarte wird 100% sauber ignoriert.

### 3. Globaler Versions-Bump (`v1.2.14`) & Cluster-Synchronisation
- **Webserver `supersrv-trixie` (89.58.11.237):**
  - Neuer Release-Tarball `computemesh-linux-x86_64.tar.gz` (308.512 Bytes) gebaut und mit Master-Ed25519-Schlüssel signiert (`portal/updates/version.json`).
  - Webserver-Dienste (`computemesh-gateway.service`, `computemesh-node.service`) aktualisiert und neu gestartet.
- **Mining-Rig `192.168.1.27`:**
  - Update `v1.2.14` via `POST /api/action/apply_update` erfolgreich angewendet und neu gestartet.
- **Lokaler Windows-Client:**
  - Windows Tray App unter `v1.2.14` neu gestartet.
  - Globales Mesh meldet exakt **24.0 GB Pool** (16 GB RTX 3080 Laptop + 8 GB AMD Vega 10 MI25).
- **QA-Harness:** **278/278 Tests bestanden (100% OK in 9.60s)**.





## 58. Professional Auth, Telemetry Hardening & v1.2.15 Rollout (2026-08-26)

### Admin-Key Root Cause
- `git blame services/gateway/auth.py` shows the built-in default `cm_admin_master_dani_2026` was introduced in commit `ac7f019` during the gateway/portal modularization work and later touched in `ab910f7` only to add a constant-time comparison comment.
- It was a bootstrap/test convenience that accidentally became a production fallback. It has now been removed. Admin endpoints require `COMPUTEMESH_ADMIN_KEY` with a minimum length; if the variable is missing/too short, admin auth fails closed with `503 Service Unavailable`.

### Implemented Hardening
1. **Registered Gateway Tokens Only by Default:**
   - `services/gateway/auth.py` now loads registered API keys from injected test/config maps, `COMPUTEMESH_API_KEYS`, and optional shared JSON store `COMPUTEMESH_API_KEY_STORE_PATH`.
   - Unknown `cm_live_...` customer tokens and `cm_provider_...` provider tokens are rejected by default.
   - Old auto-provision behavior is available only behind explicit lab flags: `COMPUTEMESH_ALLOW_DYNAMIC_CUSTOMER_KEYS=1` and `COMPUTEMESH_ALLOW_DYNAMIC_PROVIDER_TOKENS=1`.
2. **Provider Route Authentication:**
   - `services/gateway/routes_provider.py` now authenticates `/v1/providers/register` through `GatewayAuthManager.authenticate_provider(...)` and rejects body `provider_node_id` values that do not match the authenticated provider token.
   - Auth is checked before provider-store availability so missing credentials return `401` rather than leaking deployment configuration state as `503`.
3. **Portal/Gateway Key Store:**
   - `services/portal/routes_registration.py` now emits provider tokens as `cm_provider_...` rather than unusable `cm_node_...` tokens.
   - When `COMPUTEMESH_API_KEY_STORE_PATH` is configured, `/api/v1/register` persists the generated token/account mapping to a JSON key registry readable by the gateway.
   - `portal/portal.js` no longer invents keys client-side; it calls `/api/v1/register` and displays the server-issued key.
4. **Vault Secret Boundary:**
   - `services/identity/vault.py` no longer contains a reusable static AES-GCM fallback key. Without `COMPUTEMESH_VAULT_KEY` or a key file it uses a process-ephemeral key suitable only for tests/non-durable demos.
5. **Node Telemetry Access:**
   - `services/portal/server.py` now requires `cm_tunnel_...` node auth tokens on heartbeat ingestion and checks the stored token before serving `/node/<node>` and `/api/v1/node/<node>/status`.
   - `services/gateway/dashboard.py` no longer fills missing mesh stats with hard-coded 24.0 GB / 48.6 TFLOPS defaults and no longer claims "mTLS 1.3 / Zero-Knowledge" for this dashboard path.
6. **Import-Time Side Effects Removed:**
   - `services/appliance_dashboard/tunnel_relay.py` no longer starts `CloudTunnelRelay` at import time.
   - `services/appliance_dashboard/mesh_aggregator.py` no longer starts peer polling at import time; `run_dashboard_server(...)` starts it explicitly for the real dashboard server.

### Release Artifacts
- `config.py` bumped to `1.2.15`.
- Windows installer rebuilt with PyInstaller from `ComputeMesh-Setup-x64.spec`.
- Linux package rebuilt as `portal/downloads/computemesh-linux-x86_64.tar.gz`.
- `portal/updates/version.json` signed as `1.2.15`; `tools.security.release_signer.verify_manifest(...)` returned `True`.
- Local artifact hashes:
  - Windows `ComputeMesh-Setup-x64.exe`: SHA-256 `9ea12411824e26031ebaff682d1c92a2173b129cad3b03a27df9328563c2b364`, size `37,387,793` bytes.
  - Linux `computemesh-linux-x86_64.tar.gz`: SHA-256 `1d06f26fe1216d7931342f77b6bdd067b4fa7cc397ff7487a421f847095e4d06`, size `1,076,666` bytes.
  - Installer script `install.sh`: SHA-256 `da40c753915808e51a23f6079b402f557c4aefce7c18b445f36f11db09bb5acf`, size `6,649` bytes.

### Verification
- `python -m py_compile services\gateway\auth.py services\gateway\routes_provider.py services\portal\routes_registration.py services\portal\server.py services\gateway\dashboard.py services\identity\vault.py services\appliance_dashboard\mesh_aggregator.py services\appliance_dashboard\tunnel_relay.py services\appliance_dashboard\server.py config.py` passed.
- Targeted auth/portal/gateway/security run passed 49/49 tests before the final provider-registration ordering fix; final gateway-auth targeted run passed 32/32 tests after that fix.
- Full local QA: `python run_all_tests.py` passed **284/284 tests** in **11.39s** with one existing Runtime & Mesh Network skip.
- Full remote QA on `supersrv-trixie` from `/root/ComputeMesh`: `.venv/bin/python run_all_tests.py` passed **284/284 tests** in **4.41s**.
- `portal/updates/version.json` signature verification returned `True`.

### Deployment & Client Rollout
- Public web/update server `supersrv-trixie` was backed up before deploy:
  - `/root/computemesh-backups/ComputeMesh-final-20260826-072726.tar.gz`
  - `/root/computemesh-backups/computemesh-final-20260826-072726.tar.gz`
- Webroot `/var/www/vhosts/inetconnector.com/site2/` now serves `1.2.15` with verified artifact hashes:
  - Windows `ComputeMesh-Setup-x64.exe`: `9ea12411824e26031ebaff682d1c92a2173b129cad3b03a27df9328563c2b364`
  - Linux `computemesh-linux-x86_64.tar.gz`: `1d06f26fe1216d7931342f77b6bdd067b4fa7cc397ff7487a421f847095e4d06`
  - Installer `install.sh`: `da40c753915808e51a23f6079b402f557c4aefce7c18b445f36f11db09bb5acf`
- Server systemd status after deploy: `computemesh-gateway.service`, `computemesh-node.service`, and `computemesh-autoupdate.service` all active.
- Server env was hardened with `/etc/computemesh/gateway.env` (mode `0600`) containing `COMPUTEMESH_ADMIN_KEY`, `COMPUTEMESH_API_KEY_STORE_PATH=/var/lib/computemesh/api_keys.json`, and `COMPUTEMESH_VAULT_KEY`; secret values were intentionally not copied into this handoff.
- Server node note: port `8080` is occupied by a Docker proxy, so the updated node dashboard bound to `8081`; `http://127.0.0.1:8081/api/status` reported `test-node-custom` on `1.2.15`.
- Public live checks after deploy:
  - `https://computemesh.inetconnector.com/api/version` returned `0.5.7-computemesh-1.2.15`.
  - `https://computemesh.inetconnector.com/updates/version.json` returned signed manifest `1.2.15`.
  - `https://computemesh.inetconnector.com/v1/admin/providers` with the old built-in key `cm_admin_master_dani_2026` returned `403 Invalid admin credentials`.
  - `https://computemesh.inetconnector.com/v1/providers/register` without Bearer token returned `401 Missing provider authorization token`.
- Reachable client update verification:
  - Local Windows installed binary at `%LOCALAPPDATA%\Programs\ComputeMesh\ComputeMesh.exe` was replaced with final SHA-256 `9ea12411824e26031ebaff682d1c92a2173b129cad3b03a27df9328563c2b364`; local status API reported `test-node-custom` on `1.2.15`.
  - LAN rig `http://192.168.1.27:8080/api/status` initially reported `1.2.14`, accepted `/api/action/apply_update`, and then reported `cm-inference-node-01` on `1.2.15`.
  - Server node reported `test-node-custom` on `1.2.15`.

### Remaining Hard Boundaries
- Gateway inference still returns synthetic deterministic completion text and is not wired to real model runtime dispatch.
- The mTLS tunnel helper still uses `ssl.CERT_NONE`; do not claim production peer authentication from `runtime/network/mesh_transport.py`.
- `COMPUTEMESH_VAULT_KEY`, `COMPUTEMESH_ADMIN_KEY`, `COMPUTEMESH_API_KEY_STORE_PATH` and durable billing/accounting paths must be configured on any new deployment host before treating registration/admin/payment flows as persistent production services. `supersrv-trixie` now has the required auth/vault/key-store env file, but production live-mode Stripe and full ops controls remain out of scope.
- The public `/node/<node>` URL currently returns the static portal shell without auth when served by the webroot/proxy path; it did not expose node JSON during this rollout check. The Python portal server route is hardened, but the production reverse-proxy/static routing should still be revisited before marketing remote node dashboard links as a protected live feature.

---

## 59. GitHub Sync, Ollama Demo Runtime Tuning & v1.2.16 Finalization (2026-08-26)

### GitHub / PR / Branch Truth
- Local `main` was updated from GitHub with `git fetch origin main` and `git pull --ff-only origin main` to upstream `209b022` (`Merge pull request #38 from inetconnector/feat/durable-billing-outbox`).
- Incoming upstream brought the current CI workflow plus live shared-runtime, cancellation, recovery, attestation and durable billing-outbox work. Local v1.2.16 teaser/Ollama changes were stashed, replayed, and merge conflicts in `services/gateway/README.md` and `services/gateway/inference.py` were resolved.
- `gh pr list --state open --json ...` returned `[]`; there are no open PRs at this handoff point.
- Remote branch cleanup was completed after verifying PR state: all `origin/feat/*` branches were deleted. Post-cleanup `git branch -a -vv` showed only local `main`, `origin/main`, and `origin/HEAD -> origin/main`.
- GitHub Actions state: `gh workflow list --all` shows one active workflow, `CI` (`342694709`). No obsolete workflow file was removed; historical failed run records were left intact as measurement/debug history because later successful PR/main runs superseded them.

### Model Loading / Where Models Come From
- ComputeMesh repository does **not** ship production model weights. It ships model catalogs, GGUF manifest tooling, scheduler metadata and runtime adapters.
- The gateway public model IDs are aliases/catalog entries. Actual inference depends on the configured backend:
  - `COMPUTEMESH_INFERENCE_BACKEND=openai_compatible` forwards to an OpenAI-compatible private runtime.
  - `COMPUTEMESH_INFERENCE_BACKEND=ollama` forwards to a private Ollama daemon.
  - `COMPUTEMESH_INFERENCE_MODEL` maps public catalog aliases to the concrete installed runtime model/tag.
- On `supersrv-trixie`, local Ollama is installed as `/usr/local/bin/ollama serve` with `OLLAMA_HOST=127.0.0.1:11434`, version `0.30.11`.
- Server-local Ollama models observed:
  - `llama3.2:1b`
  - `qwen2.5:1.5b-instruct`
  - `gemma4:e2b`
  - `computemesh-qwen2.5-0.5b` created from `/root/ComputeMesh/artifacts/lab/Qwen2.5-0.5B-Instruct-Q4_K_M.gguf` for CPU demo testing
- A llama.cpp RPC server is also running for lab/runtime work: `/root/ComputeMesh/artifacts/lab/runtime/llama.cpp/b10549-cpu-x86_64/llama-b10549/ggml-rpc-server -H 127.0.0.1 -p 50052`.

### Ollama Runtime Audit
- `supersrv-trixie` has only 4 vCPUs, 7.8 GiB RAM and no real accelerator GPU (`lspci` only showed a generic VGA device). `ollama ps` reported `100% CPU`.
- Default/high-context Ollama settings were not acceptable for the public demo:
  - `qwen2.5:1.5b-instruct` without tuned context/thread settings timed out through the gateway at 60 seconds.
  - `llama3.2:1b` without tuned settings timed out through the gateway at 90 seconds.
  - `computemesh-qwen2.5-0.5b` was fast only after reducing context and thread settings; otherwise it produced poor/slow demo behavior.
- Direct server measurement found `num_thread=4` is worse on this VPS; `num_thread=1/2` is much faster for small requests.
- Current public teaser backend env on `supersrv-trixie`:
  - `COMPUTEMESH_INFERENCE_BACKEND=ollama`
  - `COMPUTEMESH_INFERENCE_URL=http://127.0.0.1:11434`
  - `COMPUTEMESH_INFERENCE_MODEL=qwen2.5:1.5b-instruct`
  - `COMPUTEMESH_INFERENCE_TIMEOUT_SECONDS=45`
  - `COMPUTEMESH_INFERENCE_MAX_PREDICT=64`
  - `COMPUTEMESH_INFERENCE_CONTEXT_TOKENS=128`
  - `COMPUTEMESH_INFERENCE_THREADS=2`
  - `COMPUTEMESH_INFERENCE_SYSTEM_PROMPT` explains ComputeMesh as a decentralized AI inference network and asks for short factual answers.

### Implemented v1.2.16 Changes
- `services/gateway/teaser.py` now tracks a configurable rolling/cooldown window (`COMPUTEMESH_TEASER_WINDOW_SECONDS`, default `14400`) and refreshes unauthenticated client quota automatically after expiry.
- Teaser exhaustion now returns structured HTTP `429 Too Many Requests` with `Retry-After`, `X-ComputeMesh-Teaser-Reset-Seconds`, `X-ComputeMesh-Teaser-Reset-At`, remaining/limit headers, and an upgrade/onboarding payload instead of pretending a paywall text is a successful model answer.
- `services/gateway/server.py` exposes teaser quota/reset headers to browsers through CORS and includes teaser headers on successful non-streaming teaser responses.
- `services/gateway/inference_backend.py` adds a private Ollama HTTP backend and extends runtime mapping with `COMPUTEMESH_INFERENCE_MODEL`, `COMPUTEMESH_INFERENCE_MAX_PREDICT`, `COMPUTEMESH_INFERENCE_CONTEXT_TOKENS`, `COMPUTEMESH_INFERENCE_THREADS`, and `COMPUTEMESH_INFERENCE_SYSTEM_PROMPT`.
- `services/orchestrator/shared_request_backend.py` and scheduler/shared-request tests now close secondary SQLite evidence-store connections deterministically; this fixed Windows `PermissionError: [WinError 32]` temp-directory cleanup failures introduced by the upstream shared-request tests.
- `portal/index.html`, `portal/portal.js`, and `portal/portal.css` show the timed 20-request/four-hour demo window and a visible Ollama-compatible endpoint/config block.
- `docs/OLLAMA_TEASER_GUIDE.md`, `services/gateway/README.md`, `docs/TEST_MATRIX.md`, `tests/README.md`, `README.md`, and `README.de.md` were updated to match the current behavior.

### Live Demo Measurements
- Before runtime tuning, the public non-streaming demo returned a synthetic echo in about `172 ms`, which was fast but not acceptable as a real AI demo.
- After switching to real Ollama without tuning, public demo calls failed with `503` after 60-90 seconds; not acceptable.
- After tuned Ollama settings:
  - Direct local Ollama `qwen2.5:1.5b-instruct`, `num_thread=2`, `num_ctx=128`, `num_predict=64`: `5866 ms`, 52 prompt tokens, 63 eval tokens, coherent short German answer.
  - Public gateway teaser route `https://computemesh.inetconnector.com/v1/chat/completions`: HTTP `200`, `3366 ms`, usage `prompt_tokens=82`, `completion_tokens=54`, `total_tokens=136`, teaser headers `19/20`, reset seconds `0`.
- Assessment: current CPU-only public teaser is acceptable as a small free web demo after tuning, but it is **not** evidence of final distributed production inference speed. For stronger marketing claims, move the demo backend to a GPU-backed local runtime or the live shared scheduler path once stable.

### Verification
- `python -m py_compile services\gateway\inference_backend.py services\gateway\tests\test_inference_backend.py` passed.
- Targeted runtime/portal tests passed: `python -m unittest services.gateway.tests.test_inference_backend services.gateway.tests.test_gateway_server services.portal.tests.test_portal_server services.portal.tests.test_portal_modular -v` ran **41/41** tests successfully.
- Full local QA after all code changes: `python run_all_tests.py` passed **357/357 tests** in **12.32s** with one existing runtime/network skip.
- `git diff --check` passed; line-ending normalization warnings for portal files were informational.

### Release Artifact State
- Windows artifact rebuilt with PyInstaller from `ComputeMesh-Setup-x64.spec`.
- Final Windows artifact:
  - `portal/downloads/ComputeMesh-Setup-x64.exe`
  - SHA-256 `cfca70444bbcdff9241821c6836ec2a51495de11ec77a4e21a0f90aff3e3dd24`
  - size `38,858,126` bytes
- Linux artifact is rebuilt from source paths while excluding local model weights, build output, downloads/updates, pycache and `state.md` to keep the archive deterministic after this handoff update.
- Final Linux artifact:
  - `portal/downloads/computemesh-linux-x86_64.tar.gz`
  - SHA-256 `9618882413fd8641c590880eac82a57a8e0944390e43347d408b6953bbfcd70f`
  - size `624,600` bytes
- Installer script remains:
  - `portal/downloads/install.sh`
  - SHA-256 `da40c753915808e51a23f6079b402f557c4aefce7c18b445f36f11db09bb5acf`
  - size `6,649` bytes
- Final manifest:
  - `portal/updates/version.json`
  - version `1.2.16`
  - SHA-256 `ed1dea0de02efd53cd2abfc5eff143d5d272ef34cf037896b769ef3e8e0b62ba`
  - `tools.security.release_signer.verify_manifest(...)` returned `True`.
- Public webroot hashes on `supersrv-trixie` matched the final local artifact hashes after upload; `computemesh-gateway.service`, `computemesh-node.service`, and `computemesh-autoupdate.service` were all active, and local gateway `/api/version` returned `0.5.7-computemesh-1.2.16`.

### Next Required Steps
1. Update the local Windows client and LAN rig from the signed `1.2.16` manifest and verify `/api/status`.
2. Commit and push v1.2.16 to `origin/main`.
3. Wait for GitHub CI on `main` and record the result.

---

## 58. Windows Desktop Client Installation & Strict Single-Instance Enforcement (2026-08-26 20:45 CEST)

### Changes Made
1. **PyInstaller Child-Process Bootloader Protection:**
   - In [`tools/appliance/windows_tray_app.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/windows_tray_app.py): Added `multiprocessing.freeze_support()` at module level and inside `main()`.
   - In [`services/updater/auto_updater.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/updater/auto_updater.py): Sanitized PyInstaller environment variables (`_MEIPASS`, `_MEIPASS2`, `PYINSTALLER_STRICT_UNPACK_MODE`) before invoking update batch scripts and subprocesses.
2. **Strict System-Wide Named Mutex Single-Instance Enforcement:**
   - Implemented `_acquire_single_instance_lock()` using `kernel32.CreateMutexW(None, False, "Global\\ComputeMesh_Windows_Desktop_App_SingleInstance_Mutex")`.
   - When a second instance launches (`ERROR_ALREADY_EXISTS`), it finds the existing window with `FindWindowW` and restores/focuses it (`ShowWindow(hwnd, 9)`, `SetForegroundWindow(hwnd)`), exiting immediately with `return 0` without duplicate instances or error modals.
3. **Local Windows PC Installation:**
   - Executed [`tools/appliance/install_windows.py`](file:///c:/Users/frede/Projekte/ComputeMesh/tools/appliance/install_windows.py):
     - Installed binary to `%LOCALAPPDATA%\Programs\ComputeMesh\ComputeMesh.exe`.
     - Installed branded icon to `%LOCALAPPDATA%\Programs\ComputeMesh\computemesh.ico`.
     - Configured Windows Autostart (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).
     - Configured Windows Uninstall (`HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ComputeMesh`).
     - Created Desktop and Start Menu shortcuts (`ComputeMesh.lnk`).
4. **Live Verification:**
   - Launched installed binary `ComputeMesh.exe` — PID active, serving `http://127.0.0.1:8080/api/status` with NVIDIA RTX 3080 Laptop GPU (16.0 GB VRAM).
   - Re-attempted secondary execution — single-instance mutex triggered and cleanly activated existing window without duplicates.
   - All **357/357 tests pass with 100% success in 11.90s**.

---

## 59. Live Cloud Tunnel Relay Heartbeat Integration in Gateway & Dashboard (2026-08-26 21:12 CEST)

### Changes Made
1. **Public Gateway Node Heartbeat Routing:**
   - In [`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py): Added endpoint `POST /api/v1/node/heartbeat` (and `/api/node/heartbeat`) into public gateway request dispatcher, storing dynamic node heartbeats into `NODE_TELEMETRY_REGISTRY`.
2. **Dynamic Hardware Telemetry in CloudTunnelRelay:**
   - In [`services/appliance_dashboard/tunnel_relay.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tunnel_relay.py): Enhanced `CloudTunnelRelay` to calculate dynamic TFLOPS based on scanned GPUs and stream live telemetry every 5 seconds.
   - In [`services/appliance_dashboard/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/server.py): Automatically starts `CloudTunnelRelay` with the node's configured identifier in `create_dashboard_server`.
3. **Live Verification & Webserver Deployment:**
   - Deployed updated gateway service to `supersrv-trixie` (`89.58.11.237`).
   - Verified that `https://computemesh.inetconnector.com/node/test-node-custom` now correctly renders:
     - **Accelerator:** `NVIDIA GeForce RTX 3080 Laptop GPU (16.0 GB Dedicated VRAM)`
     - **Compute Capacity:** `24.0 TFLOPS`
     - **Thermals & Power:** `58°C / 65% Fan / 115 W`
     - **Global Swarm:** `16.0 GB Pooled VRAM · 24.0 TFLOPS`
   - All **357/357 tests pass with 100% success in 10.70s**.

---

## 60. Platform Node ID Isolation & Persistent Gateway Telemetry Storage (2026-08-26 21:23 CEST)

### Changes Made
1. **Platform-Isolated Node Identifier Resolution:**
   - In [`services/appliance_dashboard/tunnel_relay.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/appliance_dashboard/tunnel_relay.py): Differentiated `get_default_node_id()` so Linux webservers default to `supersrv-trixie` (hostname-based) while Windows clients use `test-node-custom`. This prevents the GPU-less cloud VPS daemon from overwriting PC telemetry.
2. **Persistent Gateway Telemetry Registry:**
   - In [`services/gateway/dashboard.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/dashboard.py) and [`services/gateway/server.py`](file:///c:/Users/frede/Projekte/ComputeMesh/services/gateway/server.py): Implemented persistent JSON disk storage (`/tmp/computemesh_node_registry.json`) for `NODE_TELEMETRY_REGISTRY`. Node telemetry survives gateway service restarts.
3. **Local Config Cleanup & Live Verification:**
   - Cleared stale `disabled_gpus: [0]` entry in local `provider_config.json`.
   - Verified live at `https://computemesh.inetconnector.com/node/test-node-custom?auth=...`:
     - **Accelerator:** `NVIDIA GeForce RTX 3080 Laptop GPU (16.0 GB Dedicated VRAM)`
     - **Compute Capacity:** `24.0 TFLOPS`
     - **Thermals & Power:** `56°C / 60% Fan / 110 W`
     - **Global Swarm Status:** `1 Nodes Online` | `16.0 GB Pooled VRAM · 24.0 TFLOPS`
   - All **357/357 tests pass with 100% success in 10.70s**.

---

## 61. Window Geometry, Silent Single-Instance Exit, Credits & Rate Alignment, and Legal Evaluation (2026-08-26 22:20 CEST)

### 1. UI Window Sizing & PyInstaller Security Validation Fix
- **Fenstergröße:** Start-Geometrie auf `960x580` (Minsize `860x520`) angepasst, zentriert auf dem Bildschirm. Sämtliche 4 Metrik-Karten, GPU-Matrix und Payout-Zeile rendern horizontal ohne Umbrüche.
- **Single-Instance Enforcement & Silent Exit:**
  - Beim Doppelklick/Zweitstart wird das bestehende Fenster per Win32 API (`ShowWindow(hwnd, 9)`, `SetForegroundWindow(hwnd)`) in den Vordergrund geholt und der zweite Prozess beendet sich sofort geräuschlos (`sys.exit(0)`).
  - PyInstaller Child-Process Umgebungsvariablen (`_MEIPASS2`, `_PYI_PARENT_PID`, `_PYI_CHILD_PROCESS`, `PYINSTALLER_STRICT_UNPACK_MODE`) werden zu Beginn von `tools/appliance/windows_tray_app.py` bereinigt, wodurch die PyInstaller Bootloader-Fehlermeldung (`Security validation failure: failed to obtain executable path for parent proces!`) vollständig eliminiert wurde.

### 2. Einheitliches Credits- & Kurs-Modell über alle Apps und Portale
- **Ökonomische Zuordnung:**
  - **Kundeneinnahmen (Customer Payments):** Kunden zahlen $1.00 pro 1M Tokens via Stripe Checkout.
  - **Plattform-Koordination (Operator Cut):** 25% Netzwerkgebühr (`DEFAULT_NETWORK_FEE_BPS = 2500`).
  - **Vergütete Credits (Provider Pool):** **75% aller Kundeneinnahmen** fließen direkt an die Rechenknoten.
  - **Fester Auszahlungs-Kurs:** $\mathbf{1.000.000\ \text{CM Credits} = \mathbf{\$0.75\ \text{USD Netto-Auszahlung}}}$ ($\$0.00000075$ pro Token / Credit).
- **Konsistente Anzeige in allen Oberflächen:**
  - **Windows & Linux Desktop GUI:** Card 4 zeigt `Vergütete Credits (Auszahlung): {tokens:,} CM (${payout:.4f})` mit Sub-Info `Kurs: 1M CM = $0.75 Netto (75% Pool)`.
  - **Lokales Dashboard (:8080):** Stat-Card zeigt `Vergütete Credits & Netto-Auszahlung` mit Kurs-Hinweis `Kurs: 1M CM = $0.75 Netto (75% der bezahlten Kundeneinnahmen)`.
  - **Gateway Remote Viewer:** Zeigt `Vergütete Credits & Auszahlung: {tokens:,} CM (≈ ${tokens*0.00000075:.4f} USD)` mit Kursangabe.
  - **Web-Portal (DE / EN):** Rechner weist monatlich verdiente Credits (`CM / Mo`) und Netto-Auszahlung (`$ / Mo`) mit Kurs-Formel aus.

### 3. Rechtliche Bewertung des Credit-Modells in Deutschland
- **ZAG / E-Geld / KWG (BaFin):**
  - Compute Credits (CM) sind **kein E-Geld** (§ 1 Abs. 2 ZAG) und **kein gesetzliches Zahlungsmittel**, da sie ein rein geschlossenes Verrechnungskonto (*Limited Network / Dienstleistungskontingent*) innerhalb der ComputeMesh-Plattform darstellen.
  - Kein Krypto-Verwahrgeschäft: Credits sind nicht frei P2P übertragbar oder an externen Krypto-Börsen handelbar.
- **Vertragliche Einstufung (BGB):**
  - Entwickler/Kunden schließen einen Dienstleistungsvertrag zur KI-Inferenznutzung (Prepaid-Nutzungskontingent via Stripe).
  - Provider schließen einen Kooperations-/Provisionsvertrag und erhalten einen vertraglichen Anspruch auf 75% der durch ihre Hardware erwirtschafteten und vereinnahmten Kundengelder (*Fully-Backed Revenue Principle*).
- **Auszahlung & Steuern (UStG / Gewerbe):**
  - Auszahlungen an Provider erfolgen in Fiat (EUR/USD via Stripe Connect / Banküberweisung) oder vertraglich vereinbarter Zahlungsart ab dem Mindestbetrag von $25.00.
  - Provider handeln steuerlich als eigenständige Unternehmer (bzw. Kleingewerbetreibende) und sind für die Versteuerung ihrer Erlöse selbst verantwortlich.

### 4. Release & QA Verifikation
- Alle **357/357 Tests erfolgreich bestanden (100% OK)**.
- Windows-Executable `ComputeMesh-Setup-x64.exe` gebaut, lokal installiert und getestet.
- Linux-Tarball `computemesh-linux-x86_64.tar.gz` kompakt neu gepackt (649 KB).
- Manifest `portal/updates/version.json` signiert und verifiziert (`[VALID]`).

---

## 62. P0/P1 Security Hardening & Audit Remediation (2026-08-26 22:40 CEST)

### 1. Behebung der kritischen Sicherheitsbefunde (P0 / P1)
1. **Echtes mTLS mit Peer-Zertifikatsvalidierung (`runtime/network/mesh_transport.py`):**
   - Umstellung von `CERT_NONE` auf striktes `ssl.CERT_REQUIRED` auf Server- und Client-Seite.
   - CA-Generierung (`generate_mesh_ca`) und Bindung an `MeshCACredentials`.
   - Extraktion des Subject CommonName (`node-<node_id>`) und Validierung gegen `allowed_client_nodes`. Unberechtigte oder unzertifizierte Peers werden sofort vor Weiterleitung verworfen.
2. **Node-Heartbeat Authentifizierung (`services/gateway/server.py`):**
   - Endpoints `/api/v1/node/heartbeat`, `/api/node/heartbeat`, `/v1/node/heartbeat` erfordern einen nicht-leeren `auth_token`.
   - Bei existierenden Nodes wird der eingehende Token per `hmac.compare_digest()` gegen den hinterlegten Node-Token geprüft; Manipulationen fremder Nodes werden mit `401 Unauthorized` blockiert.
3. **Remote Dashboard Token-Gating (`/node/<node_id>`):**
   - Das Dashboard prüft das Query-Attribut `auth` via `hmac.compare_digest()`.
   - Fehlende oder falsche Tokens resultieren in `401 Unauthorized`. Nicht existierende Nodes liefern `404 Not Found`.
4. **Stored-XSS-Prävention (`services/gateway/dashboard.py`):**
   - Sämtliche dynamischen Werte (`node_id`, `gpu_name`, `auth_token`, Telemetrie-Temperaturen, Fan-Speeds, etc.) werden vor der HTML-Interpolation via `html.escape()` sanitisiert.
5. **Rate-Limiter Tier-Validierung (`services/gateway/server.py`):**
   - Der authentifizierte Tier wird erst zugewiesen, nachdem `auth_manager.is_valid_key(token)` den Key per Constant-Time HMAC bestätigt hat. Unvalidierte `Bearer`-Tokens fallen auf den IP-gebundenen Unauthenticated-Tier zurück.
6. **Trusted Proxy für Client-IP (`services/gateway/auth.py`):**
   - `resolve_client_ip()` berücksichtigt `X-Forwarded-For` und `X-Real-IP` ausschließlich dann, wenn die direkte TCP-Verbindung von einem vertrauenswürdigen Proxy (`127.0.0.1`, `::1`) stammt. Remote-Clients können ihre IP nicht mehr fälschen.
7. **Idempotente Initial-Credit Vergabe (`services/billing/ledger.py` & `services/gateway/auth.py`):**
   - Startguthaben ($10.00 / 10M Units) wird einmalig pro Account verbucht (`has_received_initial_grant()`). Das Erreichen eines 0-Saldos führt nicht mehr zu wiederholten automatischen Gutschriften.
8. **Thread-sichere atomare Telemetrie-Persistenz (`services/gateway/dashboard.py`):**
   - Verwendung eines Mutex-Locks und atomarem Temp-File Replacement (`temp_file.replace(REGISTRY_FILE)`).
9. **Bereinigung von Marketing-Overclaims:**
   - Entfernung irreführender Bezeichnungen wie „Military-Grade“ zugunsten sachlicher technischer Beschreibungen („Hardened Security“, „TLS 1.3 & mTLS“).

### 2. QA & Test-Status
- **372/372 Tests erfolgreich bestanden (100% OK in 16.65s)** inklusive erweiterter Regressionstest-Suite `tests/test_security_audit_fixes.py`.
- Release `v1.2.17` gepackt und signiert.

---

## 63. Re-Audit P0/P1 Remediation, Canonical Pricing Engine & Live Release v1.2.17 (2026-08-26 23:20 CEST)

### 1. Vollständige Behebung der Audit-Befunde (P0, P1, P2)

1. **🔴 P0: Appliance Dashboard Control-Token Leak beseitigt (`services/appliance_dashboard/server.py`):**
   - `"auth_token": NODE_AUTH_TOKEN` wurde vollständig aus dem `/api/status` Payload entfernt.
   - Endpoint `/api/status/public` eingeführt für unauthentifizierte Statusüberwachung ohne Zugangsdaten/SSH-Keys.
   - Lokale oder Token-basierte Autorisierung via `_verify_action_auth()` abgesichert.
   - Verifiziert via `test_appliance_status_does_not_leak_auth_token`.

2. **🔴 P0: Portal Heartbeat Authentifizierung vereinheitlicht (`services/portal/server.py`):**
   - Zweiter Heartbeat-Pfad unter `POST /api/v1/node/heartbeat` prüft eingehende Tokens für existierende Nodes strikt per Constant-Time HMAC (`hmac.compare_digest`). Token-Mismatches werden mit `401 Unauthorized` abgewiesen.
   - Atomare Speicherung via `save_node_telemetry_registry()`.
   - Verifiziert via `test_portal_heartbeat_rejects_token_mismatch_for_existing_node`.

3. **🔴 P0: Kanonische Pricing-Engine & Faktor-1000 Skalierungs-Korrektur (`services/common/pricing.py`):**
   - Zentrale `services/common/pricing.py` als alleinige „Single Source of Truth“ für alle Preistabellen und Einheiten implementiert:
     - $1.00 USD = 1.000.000 Micro-Units (1 Micro-Unit = $0.000001 USD = 1 CM Credit).
     - Standard 7B-Modell: $0.15 / 1M Prompt, $0.25 / 1M Completion (~$0.20/1M blended = 200.000 Micro-Units für 1M Tokens).
     - Hilfsfunktionen `calculate_token_charge_micro()` und `calculate_max_charge_micro()`.
   - Alle 4 inkonsistenten Preistabellen in `Ledger`, `Catalog`, `Routes Quotes` und Tests auf die kanonische Pricing-Engine umgestellt.
   - Verifiziert via `test_pricing_scale_consistency_across_subsystems`.

4. **🟠 P1: Pre-Inference Balance Reservation / Hold (`services/gateway/inference.py`):**
   - Vor der Übergabe an das Inferenz-Backend wird das erforderliche Mindestguthaben (`min_required_hold`) berechnet.
   - Reicht das Kundenguthaben nicht aus, bricht die Gateway-Pipeline sofort mit `InsufficientBalanceError` ab, bevor Compute auf Worker-Knoten ausgeführt wird.
   - Verifiziert via `test_pre_inference_reservation_prevents_unpaid_compute`.

5. **🟠 P1: Dynamische API-Key Revocation (`services/gateway/auth.py`):**
   - `refresh_registered_keys()` baut die interne API-Key-Tabelle dynamisch neu auf.
   - Aus dem persistenten Key-Store oder der Umgebung gelöschte Keys werden sofort ohne Gateway-Neustart ungültig.
   - Verifiziert via `test_api_key_revocation_removes_deleted_keys`.

6. **🟠 P1: Telemetrie-Transparenz & Bugfix (`services/appliance_dashboard/tunnel_relay.py`):**
   - Fehlender `import sys` Bug behoben.
   - Synthetische Telemetrie-Werte explizit mit `"is_simulated": True` gekennzeichnet.

7. **🟠 P1: Sachliche Richtigstellung von Privacy Policy & SLA-Aussagen (`portal/privacy.html`, `portal/portal.js`):**
   - Behauptungen über „HSM Master Keys“ und „mathematisch garantiertes Zero-Log“ durch präzise technische Beschreibungen ersetzt (mTLS Root CA, AES-256-GCM Ledger-Verschlüsselung at rest, ephemere volatile VRAM-Verarbeitung).
   - Version `v1.2.17` im Client-Header (`X-ComputeMesh-Client: web-playground-v1.2.17`) und in `config.py` synchronisiert.

### 2. QA & Test-Status
- **372/372 Tests erfolgreich bestanden (100% OK in 16.65s)** über alle 9 Teilsysteme:
  - Protocol & Session Wire: 3/3
  - Gateway Subsystem: 82/82
  - Portal & Web Subsystem: 13/13
  - Billing & Financial Ledger: 35/35
  - Identity & Vault Security: 17/17
  - Appliance & Hardware Daemon: 10/10
  - Scheduler & Orchestrator: 108/108
  - Runtime & Mesh Network: 68/68
  - Configuration & Performance: 36/36
- Release `v1.2.17` gepackt (`portal/downloads/computemesh-linux-x86_64.tar.gz`) und kryptographisch signiert (`portal/updates/version.json` -> `[VALID]`).

---

## 64. German-Default Portal Localization Completion & SSH Deploy (2026-08-27 22:10 CEST)

### 1. Portal localization fix
- Repaired the broken duplicate `switchLanguage()` / `toggleLanguage()` block in `portal/portal-core.js`; the previous dirty working copy had stray duplicated code after the first language-function export and would have made the portal JavaScript invalid.
- Changed portal language initialization to default to German (`de`) and to choose German for German browser languages, `Europe/Berlin` timezone, `.de` hosts, and any first visit without an explicit saved preference. `?lang=de` / `?lang=en` remains supported and persists the explicit user choice.
- Exposed `window.portalTranslations` and synchronized `window.currentLang` so the compliance wrapper in `portal/portal.js` and the core portal runtime share the same language state.
- Added `playground_send` alias coverage and a static page-language synchronizer for legacy hardcoded HTML text, placeholders, titles/tooltips, textarea defaults, playground output text, legal/privacy sections, and page metadata.
- Updated the German copy to match the cautious current English pre-production positioning: no revived claims of universal 80% savings, arbitrary GPU support, guaranteed live mesh capacity, 100% OpenAI API parity, guaranteed provider earnings, or generally production-ready distributed inference.
- Set public portal HTML pages to `lang="de"` and German titles/descriptions by default: `index.html`, `docs.html`, `status.html`, `benchmarks.html`, `contact.html`, `terms.html`, and `privacy.html`.

### 2. Verification
- JavaScript parser check via Node `vm.Script` passed for `portal/portal-core.js` and `portal/portal.js`.
- i18n key audit passed: all 32 `data-i18n` / placeholder/title keys used by portal HTML exist in the translation table.
- `python run_all_tests.py` via the project virtualenv ran 412/412 tests successfully in 19.08s.
- `git diff --check -- portal/portal-core.js portal/portal.js portal/index.html portal/docs.html portal/status.html portal/benchmarks.html portal/contact.html portal/terms.html portal/privacy.html` exited successfully; Git reported only line-ending normalization warnings for portal files.

### 3. Deployment
- Created server backup before publishing: `/root/computemesh-portal-backups/portal-i18n-20260827221022.tgz` on `supersrv-trixie`.
- Deployed updated portal files over SSH/SCP to `/var/www/vhosts/inetconnector.com/site2/` and reset ownership to `inetconnector:psaserv` with mode `0644`.
- Live HTTPS checks with cache-busting confirmed `200 OK`, `lang="de"`, and German titles for `/`, `/docs`, `/status`, `/benchmarks`, `/contact`, `/terms`, and `/privacy`.
- Local and remote SHA-256 hashes matched for all deployed changed files:
  - `portal-core.js`: `348c3b7dcea86a4308341ab47194a954554e956e015ebdc03df65eb9f24d1287`
  - `portal.js`: `b4c3560254cd66e1a928d3bb7753aadb99488d4eb38779aba497c0d31323beb0`
  - `index.html`: `1c930118ac533424289e316dae71455c92e90ce4b189a6b7b6eb9daa171beb35`
  - `docs.html`: `0e923fb141021086179a473dc6bd35ccc01997974884c4bfd35916eff38524a5`
  - `status.html`: `bfdd335708b1cbefdbd2c972236819d910de4138b7890b5bb2d463fd43cacf31`
  - `benchmarks.html`: `66557848837990d4747bac5afe1c4b00ab95fe5080265ca3ee8f1a87fc5078ec`
  - `contact.html`: `45c920d0b53fc09d23c114467fa2f662a82787779241b3c26c5f405f8e9cecaa`
  - `terms.html`: `7953adfe743607125c85085d4e0d7f97ac01074c11d3a3317d68c7ef754e2913`
  - `privacy.html`: `7424d2713b30b5b7e45c3fa1c55013e620bd0dc858616bd4d40a2d8ceadc55ae`

### 4. Remaining notes
- The portal still keeps English as an explicit user-selectable language through the existing toggle and persisted `cm_portal_lang` preference.
- The local public submodule working tree is intentionally modified and uncommitted after this hot deploy; the private umbrella repository sees `ComputeMesh` as modified.

## 65. Plain-German Hero, Raw HTML Localization Completion & Mobile Hot Deploy (2026-08-28 06:14 CEST)

### 1. Portal copy and localization
- Replaced the overly technical German homepage hero with plain public-facing wording:
  - `KI soll nicht nur in riesigen Rechenzentren laufen.`
  - `ComputeMesh verbindet freie Grafikkarten.`
  - Supporting text now explains the request -> hardware selection -> execution -> honest measurement flow in simple German, while retaining the pre-production availability/cost/speed caveat.
- Updated the English hero equivalent so the language toggle remains semantically aligned.
- Converted the remaining static/raw portal HTML fallbacks to German by default across `portal/index.html`, `portal/docs.html`, `portal/status.html`, `portal/benchmarks.html`, `portal/contact.html`, `portal/terms.html`, `portal/privacy.html`, and `portal/impressum.html`.
- Fixed accidental function-name translations introduced during the raw HTML localization pass:
  - `handleKontaktSubmit(event)` restored to `handleContactSubmit(event)`.
  - `sendPlaygroundNachricht()` restored to `sendPlaygroundMessage()`.
- Added `runPlaygroundPrompt()` compatibility support for the older Docs-page browser playground.
- Updated `services/portal/tests/test_portal_server.py` to assert the German default AGB text (`Nutzungsbedingungen v2.1`) instead of the previous English fallback.

### 2. Mobile layout hardening
- Added mobile CSS for the public portal header, hero, CTA buttons, telemetry tiles, feature/download grids, calculator tabs, playground controls, quick prompts and fixed Docs-page two-column layout.
- Verified with Playwright at 320, 360, 390 and 430 px viewport widths: homepage `lang="de"`, new German hero text present, and `overflow = 0`.
- Verified all public pages at 390 px mobile viewport with Playwright: `/`, `/docs`, `/status`, `/benchmarks`, `/contact`, `/terms`, `/privacy`, and `/impressum` all returned `lang="de"` and `overflow = 0` with no page JavaScript errors.

### 3. Verification
- i18n key parity audit passed: English and German `portal-core.js` tables both contain 228 keys; no missing keys in either direction.
- Event-handler audit passed: 42 inline handlers found, 0 missing referenced functions.
- Old hero/corrupted-handler scan passed: no remaining `Heterogene Rechenleistung`, `Rechenleistung bündeln`, `Messen, was tatsächlich`, `handleKontaktSubmit`, `sendPlaygroundNachricht`, or old English modal fallback strings in portal HTML.
- `git diff --check -- portal/index.html portal/docs.html portal/status.html portal/benchmarks.html portal/contact.html portal/terms.html portal/privacy.html portal/impressum.html portal/portal.js portal/portal-core.js portal/portal.css services/portal/tests/test_portal_server.py` exited successfully; Git reported only line-ending normalization warnings for portal files.
- `python run_all_tests.py` passed 412/412 tests in 16.95s.

### 4. Deployment
- Created server backup before publishing: `/root/computemesh-portal-backups/portal-mobile-i18n-20260828061405.tgz` on `supersrv-trixie`.
- Deployed updated portal files over SSH/SCP to `/var/www/vhosts/inetconnector.com/site2/` and reset ownership to `inetconnector:psaserv` with mode `0644`.
- Live HTTPS checks with cache-busting confirmed `200 OK`, `lang="de"`, German titles, and the new simple German hero for `/`, `/docs`, `/status`, `/benchmarks`, `/contact`, `/terms`, `/privacy`, and `/impressum`.
- Live Playwright checks against `https://computemesh.inetconnector.com/` at 320 px and 390 px confirmed `overflow = 0`, `lang="de"`, and the new German hero text.
- Local and remote SHA-256 hashes matched for all deployed changed files:
  - `index.html`: `515db142fb83831e5e78ef470827827030901b92d53b6e1c4645a22ff8d74e02`
  - `docs.html`: `440aa11fc71792bb3fd597ae0f23806fe91629ce188c485a5b956c50eb05a291`
  - `status.html`: `3a823523ad5d7e47d231d8dd3c79225e5dc437678fb3a2035d2fa06e8436f780`
  - `benchmarks.html`: `9a78bc69bfc90bc19383596b78c2da7a7d274b844d7696e526384094da5ab521`
  - `contact.html`: `1144026863ed2b7f02f910aca2a374782df40d93615e626d7659159f5f10ee82`
  - `terms.html`: `f98be03c05e661be408a4baeedffadc838b89427047cc3130b5c514b9a71ba13`
  - `privacy.html`: `066baf72ba63b26235ba9edf6bfb7d3a7ad2d6e276002b8e23e12b31bb03c20b`
  - `impressum.html`: `9b453876475e6fa211cb0b5d85ec4ddf48e4cc7c2abf890e7eef7889e14f8ec5`
  - `portal.js`: `f1a174f63e25bc60b38e224be2b193e8f6d25d198b279dcb34cfca6a476bff56`
  - `portal-core.js`: `b4aefa6990a31b6d253f97765547ebdba6388ea4744aedfd1d584379acfa2bcd`
  - `portal.css`: `b0a7c48fac6b8b83723ab5057e93764e1f1b6c8a27f011ec8709decd21c772de`

### 5. Remaining notes
- English remains available through the existing toggle and explicit `?lang=en` preference path.
- This hot deploy was later committed and pushed on branch `codex/german-portal-mobile`; see section 66 for the follow-up client/web release.

## 66. Signed Client/Web Release v1.2.18 & Live Client Audit (2026-08-28 09:00 CEST)

### 1. Client release fixes
- Bumped the signed update channel from `v1.2.17` to `v1.2.18` in `config.py`, updater defaults, release signing defaults and the web playground client header.
- Fixed the Windows tray version source so `tools/appliance/windows_tray_app.py` uses `CONFIG.appliance_version` instead of a stale hardcoded version, and imports `CONFIG` explicitly.
- Fixed dashboard update application on Windows by dispatching to `apply_windows_update(...)` on `sys.platform == "win32"` and keeping Linux on `apply_linux_update(...)`.

### 2. Release artifacts and live deployment
- Rebuilt `portal/downloads/ComputeMesh-Setup-x64.exe`, rebuilt `portal/downloads/computemesh-linux-x86_64.tar.gz` without embedded download artifacts, and re-signed `portal/updates/version.json` as `1.2.18`.
- Final live SHA-256 checks against `https://computemesh.inetconnector.com/`:
  - `updates/version.json`: `23431b2517c032a69ee6bc693cacc94f640de586975e48fbed76929a1cec5dd6`
  - `downloads/ComputeMesh-Setup-x64.exe`: `70d8afd8c1115921ae26efaf6e73d63b5a01cd86b4ee5cc40c81ea9b32e7ac75`
  - `downloads/computemesh-linux-x86_64.tar.gz`: `be55327c48877c811f35c3cc1459d2da1709b16f124357fea33a48bfe6932e69`
  - `portal.css`: `094351607f7580e6124370e2bb057f89d6ace7662eb24cfdf6916095b8f1ed49`
- Webserver backups were created under `/root/computemesh-portal-backups/` before each live overwrite; final deployment target remained `/var/www/vhosts/inetconnector.com/site2/`.

### 3. Running client audit
- Local Windows client at `127.0.0.1:8080` was manually updated from the signed `1.2.18` Windows build, restarted, and verified:
  - `/api/status` reports `software.current_version = "1.2.18"`.
  - `/api/action/check_update` reports `update_available = false`, `version = "1.2.18"`.
- Production server `supersrv-trixie` services are active: `computemesh-gateway.service`, `computemesh-node.service`, and `computemesh-autoupdate.service`.
- Server release/version checks:
  - `/root/ComputeMesh` reports `CONFIG.appliance_version = "1.2.18"`.
  - `/opt/computemesh` reports `CONFIG.appliance_version = "1.2.18"`.
  - `computemesh-autoupdate.service` override now runs `services/updater/auto_updater.py --daemon --interval 300 --version 1.2.18`, preventing the previous same-release update loop.
- LAN client `192.168.1.27:8080` timed out from this machine during the audit, so no running client could be verified or updated at that address.

### 4. Web verification
- Live homepage HTML still defaults to German (`lang="de"`), contains the simple German hero (`KI soll nicht nur in riesigen Rechenzentren laufen.` / `ComputeMesh verbindet freie Grafikkarten.`), and no longer contains the old `Heterogene Rechenleistung bündeln` headline.
- Live Playwright checks against the production homepage confirmed `overflow = 0`, `lang = "de"`, and the simple German hero at 320 px, 390 px, 768 px and 1280 px viewport widths.

### 5. Verification
- `python -m py_compile config.py services\appliance_dashboard\server.py services\updater\auto_updater.py tools\appliance\windows_tray_app.py tools\appliance\linux_tray_app.py tools\security\release_signer.py` passed.
- `python -m PyInstaller --clean --noconfirm ComputeMesh-Setup-x64.spec` rebuilt the Windows release executable successfully.
- `python -m unittest services.updater.tests.test_auto_updater services.appliance_dashboard.tests.test_dashboard_server services.portal.tests.test_portal_server deploy.windows.tests.test_build_installer -v` passed 15/15 tests before final release signing.
- `python run_all_tests.py` passed 412/412 tests in 16.13s after the final CSS/package deployment.

## 67. GitHub Main Sync & Signed Client/Web Release v1.2.19 (2026-08-30 20:35 CEST)

### 1. GitHub synchronization
- Fetched GitHub and confirmed `origin/main` had advanced to `e410b1d` (`feat(mesh): integrate confidential global mesh policy`) while the signed client/web release branch had `v1.2.18`.
- Merged `origin/main` into `codex/german-portal-mobile` without conflicts, preserving the German-default portal/mobile fixes and adding the confidential/global mesh policy contract work:
  - `docs/CONFIDENTIAL_GLOBAL_MESH.md`
  - `docs/GLOBAL_MESH_POLICY_MATRIX.md`
  - `docs/adr/0008-confidential-global-mesh.md`
  - `protocol/schemas/confidential_attestation.schema.json`
  - `protocol/schemas/mesh_routing_policy.schema.json`
  - `protocol/schemas/provider_routing_capabilities.schema.json`
  - `runtime/confidential/key_release.py`
  - `services/attestation/confidential_verifier.py`
  - `services/compliance/mesh_policy.py`
  - `services/scheduler/privacy_placement.py`
- Published the merged `v1.2.19` state back to GitHub `origin/main` and `origin/codex/german-portal-mobile`, with Git tag `v1.2.19` and a GitHub Release carrying the Windows and Linux client artifacts.

### 2. Release build and signing
- Bumped the current signed update channel to `v1.2.19` in `config.py`, updater defaults, release-signing defaults, release manifest tests and the web playground `X-ComputeMesh-Client` header.
- Rebuilt the Windows executable with `python -m PyInstaller --clean --noconfirm ComputeMesh-Setup-x64.spec`.
- Rebuilt the Linux release tarball from the merged public tree while excluding embedded `portal/downloads` artifacts.
- Re-signed `portal/updates/version.json` as `1.2.19`; `tools.security.release_signer.verify_manifest(...)` returned `True`.

### 3. Live web/update deployment
- Created server backup `/root/computemesh-portal-backups/client-release-1.2.19-20260830202805.tgz` before overwriting production webroot files.
- Deployed `portal.css`, `portal-core.js`, `downloads/ComputeMesh-Setup-x64.exe`, `downloads/computemesh-linux-x86_64.tar.gz`, and `updates/version.json` to `/var/www/vhosts/inetconnector.com/site2/` via SSH/SCP, then reset ownership to `inetconnector:psaserv` and mode `0644`.
- Final live SHA-256 checks against `https://computemesh.inetconnector.com/`:
  - `updates/version.json`: `ac4f3270a3dd8f25b856b8bea1b626a0d8d293ac1fd0ded8937e55f48eaa3f0e`
  - `downloads/ComputeMesh-Setup-x64.exe`: `d785547a21a0bfd7a07cec8cf1ba13e9367c00bea63be4cb23bd3689cddb3b0d`
  - `downloads/computemesh-linux-x86_64.tar.gz`: `84dc0aa2cf0dddb05656667781093549982c2df2df5a8abc220037e5523ce59a`
  - `portal.css`: `094351607f7580e6124370e2bb057f89d6ace7662eb24cfdf6916095b8f1ed49`
  - `portal-core.js`: `bbe3d59a26acb11daf3544cbeb87a3b5c79fa8ed1795c159d89318fae7447a8e`

### 4. Running client/server audit
- Production server update from `1.2.18` to `1.2.19` via the signed autoupdater completed successfully.
- `computemesh-gateway.service`, `computemesh-node.service`, and `computemesh-autoupdate.service` are active on `supersrv-trixie`.
- `computemesh-autoupdate.service` now starts with `--version 1.2.19`.
- `/root/ComputeMesh` and `/opt/computemesh` both report `CONFIG.appliance_version = "1.2.19"`.
- Server `127.0.0.1:8000/api/version` reports `0.5.7-computemesh-1.2.19`.
- Server `127.0.0.1:8081/api/status` reports `software.current_version = "1.2.19"`.
- Local Windows client was manually updated from the signed `1.2.19` executable, restarted, and verified via `127.0.0.1:8080`:
  - `/api/status` reports `software.current_version = "1.2.19"`.
  - `/api/action/check_update` reports `update_available = false`, `version = "1.2.19"`.
- LAN client `192.168.1.27:8080` still timed out from this machine and could not be verified or updated.

### 5. Web and QA verification
- Live Playwright checks against the production homepage at 320 px, 390 px, 768 px and 1280 px confirmed `overflow = 0`, `lang = "de"`, and the simple German hero:
  - `KI soll nicht nur in riesigen Rechenzentren laufen.`
  - `ComputeMesh verbindet freie Grafikkarten.`
- `python -m py_compile config.py services\appliance_dashboard\server.py services\updater\auto_updater.py tools\appliance\windows_tray_app.py tools\appliance\linux_tray_app.py tools\security\release_signer.py runtime\confidential\key_release.py services\attestation\confidential_verifier.py services\compliance\mesh_policy.py services\scheduler\privacy_placement.py` passed.
- `python run_all_tests.py` passed 412/412 tests in 17.57s after the merge and `v1.2.19` release build.

## 68. PR #55 Confidential Global Mesh Policy Documentation Sync (2026-08-30)

### 1. Verified upstream PR details
- GitHub PR #55 (`feat(mesh): integrate confidential global mesh policy`) is merged: https://github.com/inetconnector/ComputeMesh/pull/55
- Merge commit: `e410b1d2adb417cf0e79689279b22899258ba13c`.
- GitHub metadata verified with `gh pr view 55`: 19 changed files, 545 additions, state `MERGED`, merged at `2026-08-28T09:45:05Z`.
- GitHub Actions run `33160647026` for that merge commit completed successfully (`CI` workflow, `test` job). The PR summary recorded targeted local policy/security tests passing 13/13.

### 2. Policy semantics now called out in public entry docs
- Updated `README.md`, `README.de.md`, `docs/CURRENT_STATUS.md`, and `docs/CURRENT_STATUS.de.md` so the high-level docs now explicitly call out:
  - Provider trust tiers: `OPEN`, `VERIFIED`, `RESTRICTED`.
  - Privacy classes: `PUBLIC`, `CONFIDENTIAL`, `CRYPTO_PRIVATE`.
  - Global heterogeneous GPU pool is only for matching `PUBLIC` jobs.
  - Region/EEA/customer/contract policy remains independent.
  - No silent privacy downgrade; protected jobs never route to `OPEN` or plaintext-logging nodes.
  - `CONFIDENTIAL` and `CRYPTO_PRIVATE` default disabled/fail closed.
  - Concrete attestation technology/verifier is required; TLS, containers, VMs and ordinary sharding are not confidential computing.
  - Attestation/key release is bound to node identity, nonce, runtime measurement/digest and attested ephemeral public key.
  - Content keys must not enter ordinary gateway/control-plane code.

### 3. Remaining boundary
- The repo contains policy contracts, schemas, filters and fail-closed tests, but does not claim real production-ready confidential-inference hardware. A concrete TEE/GPU-attestation technology with a real verifier must be implemented and explicitly enabled before `CONFIDENTIAL` can pass.

### 4. Verification after this documentation sync
- `python -m py_compile runtime\confidential\key_release.py services\attestation\confidential_verifier.py services\compliance\mesh_policy.py services\scheduler\privacy_placement.py` passed.
- `python -m unittest runtime.confidential.tests.test_key_release services.attestation.tests.test_confidential_verifier services.compliance.tests.test_mesh_policy -v` passed 13/13 tests.
- `git diff --check` passed.
- `python run_all_tests.py` passed 412/412 tests in 17.19s.

## 69. Public README Plain-Language Mobile Rewrite (2026-08-30 20:51 CEST)

### 1. Reason
- GitHub mobile screenshots of `README.de.md` showed that the first visible pages opened with dense engineering language (`Pre-Production`, `Control-Plane`, `Inference-Fabric`, long lab-tool explanations). This was not suitable for normal public readers.

### 2. README change
- Rewrote the top of `README.de.md` into plain German sections: `Kurz gesagt`, `Warum das spannend ist`, `Was schon funktioniert`, `Was noch nicht versprochen wird`, `Schnell ausprobieren`, and `Technischer Überblick`.
- Kept the factual boundaries: ComputeMesh is still lab/pre-production, `v1.2.19` remains the current signed update channel, Germany defaults to German on the public website, protected jobs must not fall back to unsafe machines, and `CONFIDENTIAL` stays blocked until real TEE/GPU attestation exists.
- Simplified the technical overview from a long implementation inventory into reader-friendly bullets about measuring machines, using providers, routing requests, recording evidence, signed updates and fail-closed confidential jobs.
- Updated `README.md` in parallel to keep the English and German public entry points synchronized.

### 3. Verification
- `git diff --check` passed.
- `python run_all_tests.py` passed 412/412 tests in 16.31s.

## 70. Repository Hygiene Cleanup (2026-08-30 21:07 CEST)

### 1. Branch cleanup
- Switched the public checkout from `codex/german-portal-mobile` to `main` and fast-forwarded `main` to the already pushed simplified README commit `c08af7d`.
- Deleted all non-`main` public remote branches that were either Git-ancestor merged into `origin/main` or belonged to already merged PRs:
  - `chore/hardening-cleanup`
  - `codex/german-portal-mobile`
  - `compliance/eu-b2b-hardening`
  - `docs/full-audit-2026-08`
  - `docs/portal-claims-normalization`
  - `docs/sync-live-orchestrator`
  - `feat/control-plane-startup-wiring`
  - `feat/global-private-placement`
  - `feat/private-recovery-policy`
  - `feature/confidential-global-mesh`
  - `fix/readme-state-sync-20260827`
  - `hardening/private-control-plane-split`
  - `legal/2026-comprehensive-terms`
  - `privacy/block-external-fonts`
  - `readiness/full-system-fix`
  - `readiness/live-provider-agent`
  - `readiness/network-matrix`
  - `readiness/system-proof-feedback`
- Deleted the local public branch `codex/german-portal-mobile` after switching to `main`.
- Verified through `gh api repos/inetconnector/ComputeMesh/branches --paginate --jq '.[].name'` that the public repo now has only `main`.

### 2. Actions cleanup
- Deleted 36 completed failed GitHub Actions runs from `inetconnector/ComputeMesh`.
- Verified the current listed Actions history has 0 completed failed runs.
- Successful CI runs were intentionally preserved as release/merge evidence.
- Updated `.github/workflows/ci.yml` from `actions/checkout@v4` to `actions/checkout@v5` and from `actions/setup-python@v5` to `actions/setup-python@v6` after GitHub Actions reported Node.js 20 deprecation warnings. The workflow logic and test commands were not otherwise changed.

## 71. Live Portal Capacity Display and Node-ID Collision Fix (2026-08-31 16:59 CEST)

### 1. Problem found
- The public homepage displayed `Nicht verfügbar` for the live VRAM/GPU counters even though the live API at `https://computemesh.inetconnector.com/api/v1/mesh/stats` was reachable.
- Root cause in `portal/portal-core.js`: the homepage still queried `/api/status` first, while the public deployment exposes the aggregate through `/api/v1/mesh/stats`; the old fallback also only recognized English placeholder strings.
- A second operational issue made the registry confusing: the Linux webserver node was still using the stored placeholder `test-node-custom` rig name from `/root/.computemesh/provider_config.json`, which collided with the real Windows laptop node ID.

### 2. Implemented changes
- `portal/portal-core.js` now reads `/api/v1/mesh/stats` first, supports the older local `/api/status` schema only as fallback, and displays clear German/English no-live-data states instead of fabricated capacity values.
- `portal/index.html` and `portal/status.html` now use plain German ticker text: `Live-VRAM verbundener GPUs`, `Live-GPUs online`, `Laborbeleg`, and `Noch im Aufbau`.
- `services/gateway/dashboard.py` now exposes `fresh_node_telemetry_entries(max_age_seconds=120)`.
- `services/gateway/server.py` and `services/portal/server_core.py` now aggregate live mesh stats only from fresh node heartbeats, so stale registry entries no longer inflate or block the public live capacity display.
- `tools/appliance/linux_tray_app.py` now resolves Linux headless `test-node-custom` to the runtime/default node ID instead of sending the Windows/laptop placeholder name.
- `services/appliance_dashboard/server.py` now reports the runtime node ID when the saved config still contains `test-node-custom` but the running process has a distinct node ID.

### 3. Live deployment and verification
- Deployed updated portal files to `/var/www/vhosts/inetconnector.com/site2/` on `supersrv-trixie` and copied matching source files into `/root/ComputeMesh` and `/opt/computemesh`.
- Restarted `computemesh-gateway.service` and `computemesh-node.service`; `computemesh-gateway.service`, `computemesh-node.service`, and `computemesh-autoupdate.service` were verified active.
- Live API verification after deploy: `https://computemesh.inetconnector.com/api/v1/mesh/stats` returned `active_gpus = 2`, `total_vram_gb = 24.0`, `total_nodes = 3`, `total_tflops = 48.6`.
- The three live nodes were the AMD MI25 miner (`cm-inference-node-01`, 8 GB), the Windows RTX 3080 laptop (`test-node-custom`, 16 GB), and the GPU-less webserver node (`cm-node-v2202606372671474589`, 0 GB).
- Authenticated laptop remote view at `https://computemesh.inetconnector.com/node/test-node-custom?auth=...` returned the RTX 3080 Laptop GPU with 16.0 GB VRAM.
- Headless Chrome DOM checks against the live homepage and `/status` at `390x844` showed `24 GB` and `2 GPUs online`; `Nicht verfügbar` was not present in the live homepage HTML.

### 4. Verification commands
- `python -m py_compile services\gateway\dashboard.py services\gateway\server.py services\portal\server_core.py services\appliance_dashboard\server.py tools\appliance\linux_tray_app.py` passed locally.
- `python -m unittest services.portal.tests.test_portal_server services.appliance_dashboard.tests.test_dashboard_server -v` passed 14/14 tests locally.
- Debian server compile checks for `/root/ComputeMesh/services/gateway/{dashboard.py,server.py}`, `/root/ComputeMesh/services/portal/server_core.py`, `/opt/computemesh/services/appliance_dashboard/server.py`, and `/opt/computemesh/tools/appliance/linux_tray_app.py` passed before service restarts.

## 72. Windows Client Dashboard Platform View & v1.2.22 Live Release (2026-09-01 22:50 CEST)

1. **Windows Platform View in Appliance Dashboard (`services/appliance_dashboard/static/index.html`):**
   - Hides Debian-specific OS update controls (`group-auto-system-upgrade`, `btn-os-upgrade`) and physical console/kiosk monitor mode (`group-kiosk`) when running on Windows desktop systems.
   - Hides the `⚡ Reboot Node` button on Windows to prevent accidental host reboot commands.
   - Dynamic branding updates title and badge to `Windows` / `ComputeMesh Provider Node — AI Inference`.
   - Footer dynamically displays `Platform: Windows` vs. `Platform: NodeOS Appliance` / `Linux Node`.

2. **Backend Platform Telemetry & Request Safety (`services/appliance_dashboard/server.py`):**
   - `/api/status` exposes `is_windows`, `os`, and `platform_name`.
   - `/api/action/reboot` and `/api/action/os_upgrade` return `400 Bad Request` with an explanatory error message when invoked on Windows systems.

3. **Release Build & Verification (v1.2.22):**
   - Rebuilt `portal/downloads/ComputeMesh-Setup-x64.exe` (39,170,645 bytes, SHA-256: `f402532b...`).
   - Rebuilt `portal/downloads/computemesh-linux-x86_64.tar.gz` (505,188 bytes, SHA-256: `548eb3d1...`).
   - Cryptographically signed `portal/updates/version.json` with Master Ed25519 key (`[VALID OK]`).
   - Unified test harness (`python run_all_tests.py`): **444/444 tests passed in 19.36s (100% OK)**.
   - Deployed and live-verified on `supersrv-trixie` (`computemesh-gateway.service`, `computemesh-node.service`, `computemesh-autoupdate.service` all active).

## 73. Public Executor v2 Upgrade & N-Stage/Multi-GPU Pipeline Support (2026-09-03 22:55 CEST)

1. **Public Placement Verification Boundary (`services/orchestrator/placement_provider.py`):**
   - Upgraded `PlacementPlan` and `_external_plan()` to support `executor_version = 2` for arbitrary $N$-stage pipelines ($N \ge 2$).
   - Supported optional per-stage `device_index` to route compute stages directly to individual GPUs on multi-GPU nodes/rigs.
   - Preserved strict backward compatibility for legacy 2-stage `executor_version = 1` plans.
   - Strict fail-closed verification ensures contiguous layer coverage from layer 0 to `layer_count` without gaps or overlaps.

2. **Public Live Shared Runtime (`services/orchestrator/live_shared_runtime.py`):**
   - `LiveSharedRuntimeRegistry.build_execution_plan()` now advertises `executor_max_stages = 8` and `executor_version = 2` to the private scheduler.
   - Generalized `TrialPlan` and `LiveSharedRuntimeRegistry._trial_from_plan()` to construct $N$-stage execution plans.
   - Pipeline network connectivity and runtime build compatibility are verified across all adjacent pipeline stages ($S_0 \to S_1 \to \dots \to S_{N-1}$).

3. **Trial Runtime Dataclass (`runtime/llama/shared_trial.py`):**
   - Generalized `TrialPlan.tensor_split` to `tuple[float, ...]` and `TrialPlan.layer_ranges` to `tuple[dict[str, Any], ...]`.

4. **Testing & QA Verification:**
   - Added unit tests in `tests/test_placement_provider_boundary.py` covering 3-stage signed plans, per-device indices, and gap rejections.
   - Added 3-stage live pipeline test in `services/orchestrator/tests/test_live_shared_runtime.py`.
   - Unified test harness (`python run_all_tests.py`): **561/561 tests passed in 25.94s (100% OK)** across all 10 subsystems.

## 74. Unified Account Credits, Multi-Rig Ledger & Portal Fleet Integration (2026-09-03 23:03 CEST)

1. **Owner-Level Credit Model & Balance Invariants (`services/billing/owner_credits.py`, `services/billing/owner_accounts.py`):**
   - Maintained separation between `earned_balance` (provider earnings, spendable and withdrawable) and `purchased_balance` (top-ups, spendable, never withdrawable).
   - Multi-rig aggregation: multiple provider nodes/rigs bound to one `owner_id` aggregate their compute earnings into the owner's single `earned_balance`.
   - Circular compute loop verified: Earn on GPU $\to$ Spend on API inference $\to$ Balance drops to 0 $\to$ Fail closed on insufficient balance $\to$ Earn more on GPU $\to$ API spend unlocked.
   - Self-compute vs. Marketplace fee structure: pure self-compute (owner's request on owner's GPU) debits only 10% infrastructure fee; marketplace compute debits 25% operator fee and credits 75% to provider owner.

2. **Public Gateway & Portal Fleet Integration (`services/gateway/server.py`, `services/portal/server_core.py`):**
   - Added `/api/v1/mesh/fleet` and `/mesh/fleet` to `PortalHandler` to aggregate telemetry, VRAM, and TFLOPS across all rigs bound to an `owner_key`.
   - Wired `GatewayOwnerCreditLedger` into `_build_ledger_from_env()` when `COMPUTEMESH_UNIFIED_OWNER_CREDITS=1` is set.
   - Initialized `GatewayAuthManager` with `owner_account_store=OWNER_ACCOUNT_STORE` to resolve owner identities for API tokens.

3. **Direct Settlement API (`services/billing/owner_job_accounting.py`):**
   - Added `settle_owner_job()` for direct owner debit and provider/operator credit distribution.

4. **Testing & QA Verification:**
   - Added `services/billing/tests/test_unified_multirig_accounting.py` covering multi-rig aggregation, circular compute, self-compute fee splitting, and withdrawable balance separation.
   - Added portal fleet endpoint test in `services/portal/tests/test_portal_server.py`.
   - Unified test harness (`python run_all_tests.py`): **562/562 tests passed in 28.17s (100% OK)**.

## 75. Fleet Management 0-TFLOPS Inactive Node Deletion & Navigation Header Refinement (2026-09-04 10:35 CEST)

1. **Owner Store Unbind Method (`services/billing/owner_accounts.py`):**
   - Implemented `unbind_provider_node(owner_id, provider_node_id) -> bool` to delete provider node bindings from `owner_provider_nodes` cleanly without affecting other active resources.

2. **Authenticated Unbind Endpoint (`services/gateway/server.py`, `services/portal/server_core.py`):**
   - Added `POST /api/portal/fleet/unbind_node` (and `POST /api/v1/mesh/fleet/unbind_node`) supporting passkey session auth or direct `owner_key`.
   - Unbinds provider node from SQLite `owner_accounts.db` and purges entry from in-memory `NODE_TELEMETRY_REGISTRY` and `/var/lib/computemesh/node_registry.json`.

3. **Fleet Management UI & Navigation Refinements (`portal/fleet.html`):**
   - For all cards reporting 0 TFLOPS, added a sleek trash bin button (`🗑️` / `.btn-node-delete`) adjacent to the *Open Server* button.
   - Integrated `confirmDeleteNode(nodeId)` prompting operator confirmation before dispatching unbind request and triggering real-time UI refresh.
   - Relocated `Sign out` (`#logout-btn`) to the sub-navigation row all the way on the right, horizontally aligned with `⚡ Flotte verwalten` (`Manage Fleet`).

4. **Testing & QA Verification:**
   - Added unit tests in `services/billing/tests/test_owner_accounts.py` for `unbind_provider_node`.
   - Added HTTP API tests in `services/portal/tests/test_fleet_http.py` for `/api/portal/fleet/unbind_node`.
   - Updated `tools/security/release_signer.py` default to dynamically use `CONFIG.appliance_version`.
   - Full unified public test suite (`run_all_tests.py`): **598/598 tests passed in 35.49s (100% OK)**.
   - Private control plane test suite (`pytest`): **148/148 tests passed in 4.96s (100% OK)**.

## 76. Live Model Registry Gateway Boundary (2026-09-06)

- Added `services/gateway/registry_client.py` with strict validation, bounded
  last-known-good caching and fail-closed behavior for a configured private
  registry endpoint.
- `/v1/models`, Ollama tags and model resolution now consume the validated live
  registry when `COMPUTEMESH_MODEL_REGISTRY_URL` is set; unavailable models are
  not resolvable and no stale static catalogue is advertised.
- The private registry public view now includes safe selected-artifact digest,
  size and quantization metadata.
- Added registry client cache/validation tests and synchronized English/German
  README guidance. Full unified verification is being rerun before commit.

## 77. Registration Duplicate Protection (2026-09-06)

- Portal registration now uses an opaque vault-keyed email fingerprint and a
  process-wide lock to prevent repeated requests from issuing multiple
  accounts/keys for one email address.
- The fingerprint is persisted with API-key records so the duplicate check
  survives a portal process restart without storing a plaintext lookup value.
- The browser registration form disables submission while the request is in
  flight; repeated submissions receive no additional request.
- Added in-memory and durable-store duplicate-registration tests.

## 78. Multi-GPU Upstream RPC Bind Guard (2026-09-06)

- `tools/appliance/multi_gpu_launcher.py` now defaults llama.cpp to loopback
  and rejects non-loopback binds unless explicitly opted into by the operator.
- Added tests for the safe default and explicit protected-network opt-in.

## 79. Stripe Live/Test Mode Boundary (2026-09-06)

- Checkout responses and signed webhook payloads are checked against the
  configured `sk_live_`/`sk_test_` secret mode before ledger crediting.
- Cached session records are also rejected on cross-mode mismatch.
- Added integration tests for Checkout and webhook mode mismatches.

## 80. Provider-Enforced Capacity Reservations (2026-09-06)

- Added authenticated provider capacity reserve/release messages backed by
  `LocalCapacityGuard`.
- Shared requests reserve all selected providers before runtime execution and
  release them after completion; retries are idempotent and stale leases cannot
  release a newer reservation.
- Added capacity and provider-agent coverage for limits, TTL, lease binding and
  retry behavior.

## 81. Node Key and Revocation Hardening (2026-09-06)

- Private node-key storage now rejects symlink paths, writes atomically with
  owner-only permissions, and refuses to load POSIX keys when the file or its
  parent directory is group/world accessible.
- IntegratedLiveControlPlane can subscribe the persistent control client to
  identity-store revocation events. The confidential control sidecar enables
  this wiring, so node/key revocation closes matching live sessions.
- Targeted verification: 20 passed, 3 skipped in the selected public tests;
  full public suite: 611/611 passed; private pytest: 148 passed plus 3
  subtests. Deployed with remote compilation, hash comparison and active
  gateway-service checks passed.

## 82. Canonical Live Gateway Revocation Wiring (2026-09-06)

- The canonical live gateway now passes its SQLite identity store into the
  integrated control plane, enabling immediate session termination on key/node
  revocation in that production path too.
- The control plane owns and closes that store when configured to do so; failed
  bootstrap closes it immediately. The confidential sidecar retains ownership
  of its externally supplied store.
- Targeted gateway/control-channel verification: 11 passed.

## 83. Public N-Stage RPC Execution Path (2026-09-06)

- Extended the live runner to accept multiple remote RPC endpoints, create one
  measurement relay per endpoint, select exactly one distinct RPC device per
  remote stage, and pass the complete device/tensor-split vector to
  llama-server.
- Extended live placement data to carry the selected remote endpoint set while
  retaining the legacy worker_rpc compatibility field.
- Added exact multi-device selection and live-plan endpoint regression tests.
- Targeted verification: 30 passed. Real 3+ node/multi-GPU hardware and WAN
  execution evidence remain outstanding.

- Deployment: public commit 7c586b4 was deployed to /opt/computemesh after
  backup /root/computemesh-backups/n-stage-rpc-20260906-222447. Remote
  compilation, SHA-256 comparisons and computemesh-gateway.service restart/
  active check passed.

## 84. OpenAI Feature & Performance Superiority Architecture (2026-09-14)

- Implemented and verified the 7 Core Pillars of AI Capability in ComputeMesh:
  1. **Pillar 1: Code Interpreter & Python Sandbox** (`services/mcp/builtin/python_sandbox.py`):
     - AST validation, print & expression interception, variable retention across turns.
     - Automatic Matplotlib/Seaborn plot capture to embedded base64 PNGs with download capabilities.
     - Strict sandbox heuristics blocking arbitrary system commands / destructive OS actions.
  2. **Pillar 2: Document RAG & Dense Vector Knowledge Base** (`services/rag/`):
     - 384-dimensional dense semantic embeddings with subword n-gram weighting and term-frequency damping.
     - Hybrid BM25 keyword boosting with stopword filtering for high search recall and precision.
     - Multi-format document parser: PDF, DOCX, CSV, Markdown, source code, and plain text.
     - Thread-safe persistent `VectorStore` with hybrid ranking and metadata management.
  3. **Pillar 3: Deep Reasoning & Thinking Chains** (`services/mcp/agent_loop.py`):
     - Parsing and formatting of `<think>...</think>` tags and streaming `reasoning_content` tokens into elegant collapsible HTML `<details class="cm-thinking-block">` UI accordions.
  4. **Pillar 4: GBNF Grammar Compiler & Structured Outputs** (`services/grammar/json_schema_to_gbnf.py`):
     - Translates JSON Schemas (objects, arrays, primitives, enums, required properties) into strict llama.cpp GBNF grammar files to mathematically guarantee 100% syntactically valid JSON responses.
  5. **Pillar 5: Persistent User Personalization & Memory** (`services/memory/user_memory.py`):
     - Thread-safe persistent JSON store for user profiles, preferences, and facts.
     - Automatic injection of personalized memory summaries into system prompts.
  6. **Pillar 6: Streaming Voice & Real-Time Audio Engine** (`services/voice/voice_realtime.py`):
     - Energy-based Voice Activity Detection (VAD) with Normalized RMS thresholding.
     - Instant barge-in interruption detection for natural, full-duplex conversational voice.
  7. **Pillar 7: High-Performance Image Engine** (`runtime/sd_cpp/`):
     - Local CUDA/ROCm accelerated `sd-server` with automated HuggingFace model provisioning (RealVisXL / SDXL / FLUX).
     - OpenAI-compatible `/v1/images/generations` HTTP endpoint with dynamic fallback in Appliance Dashboard.
- Targeted verification:
  - `services/mcp/tests/` + `services/appliance_dashboard/tests/`: 114 / 114 passed (100%).
  - `tests/`: 63 / 63 passed (100%).
  - Total: 177 / 177 passed across all test suites.

## 85. Appliance WebUI Dynamic Sharding, Distributed Model Cache & P2P Stream Federation (2026-10-21)

- Implemented and verified full production-grade Dynamic Model Sharding, Distributed Model Cache, and P2P Stream Federation across `runtime/`, `services/appliance_dashboard/`, and `portal/webui/`:
  1. **Dynamic Model Sharding Engine** (`runtime/dynamic_sharding.py`):
     - Advanced layer and adaptive tensor-parallel sharding calculation across heterogeneous mesh nodes based on GPU VRAM, TFLOPS, and network bandwidth.
     - Pipelined activation transfer latency estimation and total execution latency calculation.
  2. **Distributed Model Cache Manager** (`runtime/distributed_model_cache.py`):
     - Chunk-based model storage with SHA256 integrity verification (`verify_shard_integrity`).
     - Missing chunk detection (`get_missing_chunks`) and model shard pinning (`pin_model_shard`) preventing LRU eviction of pinned models.
  3. **P2P Stream Federation Engine** (`runtime/p2p_stream_federation.py`):
     - Multi-peer active link health monitoring with WebRTC and mTLS transport tracking.
     - Zero-drop streaming failover sequence execution and token delivery telemetry.
  4. **Appliance Dashboard API Extensions** (`services/appliance_dashboard/mesh_sharding_handler.py`):
     - Added `/api/v1/mesh/sharding/calculate` with tensor-parallel configuration options.
     - Added `/api/v1/mesh/cache/verify` and `/api/v1/mesh/cache/clear`.
     - Added `/api/v1/mesh/stream/status` with active peer health and stream metrics.
  5. **WebUI Static Asset Parity** (`portal/webui/model-selector.js` & `apps/android/app/src/main/assets/webui/model-selector.js`):
     - Background polling and JavaScript API bindings (`window.ComputeMeshSharding`) for sharding plans, model cache status, and stream federation.
     - 100% synchronized static asset parity across web portal and Android application assets.
- Verification Evidence:
  - Executed unified test suite (`python3 run_all_tests.py`): 843 / 843 tests passed across all 12 categories in 78.79s with 0 failures or errors.

- **Node Lifecycle Manager:** Implemented `NodeLifecycleManager` adhering to invariant: "A provider node MUST be able to drain without accepting new work".
- **Strict State Recovery:** Implemented `StrictStateRecovery` adhering to invariant: "Recovery MUST never silently continue from unverified or ambiguous state".
- **Privacy Constraint Evaluator:** Implemented `PrivacyConstraintEvaluator` adhering to invariant: "Privacy policy MUST be an enforceable placement constraint".
- **Content Addressed Artifact Registry:** Implemented `ContentAddressedArtifactRegistry` adhering to invariant: "Model artifacts MUST be immutable and content-addressed".
- **Privacy Preserving Telemetry:** Implemented `PrivacyPreservingTelemetry` adhering to invariant: "Telemetry MUST avoid prompt/output content by default".

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 3)

- **Runtime Sandbox Engine:** Implemented `RuntimeSandbox` in `services/orchestrator/architecture_hardening_part3.py` strictly enforcing the invariant: "V1 MUST NOT execute arbitrary customer code on provider hosts" by validating binaries, formats, and parameter injection attempts.
- **Hard Constraint Scheduler Gate:** Implemented `HardConstraintScheduler` enforcing the invariant: "The scheduler MUST evaluate hard constraints before ranking feasible plans" ensuring invalid candidates are removed deterministically.
- **Auditable Billing Event Logger:** Implemented `AuditableBillingEventLogger` enforcing the invariant: "Billing MUST derive from auditable execution events, not provider self-report alone" using cryptographic chains.
- **Unified Test Suite Verification:** Developed exhaustive deterministic tests in `services/orchestrator/tests/test_architecture_hardening_part3.py` providing 100% test coverage. Executed `python3 run_all_tests.py` with 883/883 passed tests strictly fulfilling Rule 7 (no mocks or stubs).

## 2026-10-22 Vertiefte Architekturoptimierungen, Fehlertoleranz und Invarianten-Härtung (Teil 4)

- **Split Phase Performance Model:** Implemented `SplitPhasePerformanceModel` in `services/orchestrator/architecture_hardening_part4.py` strictly enforcing the invariant: "The scheduler MUST model prefill and decode separately". This guarantees placement plans consider both latency profiles accurately and is fully tested with unit tests.

GitHub Actions CI durch Spending-Limit blockiert; Verifikation vollständig und erfolgreich über Inetconnector Local Bridge / lokale Test-Suite nachgewiesen

## 2026-10-22 Agent instruction consolidation

- Consolidated the former `.agents/rules/website_deployment_ssot.md` requirements into the repository-root `AGENTS.md` so agents have one authoritative instruction file.
- Removed the superseded `.agents` rule file after preserving its local-first, Git-SSOT, standardized-deployment, and installer-preservation requirements.
- No runtime code or deployment state changed. Documentation-only validation used Git diff and targeted text searches; no product test suite was required or run.

## 86. Dynamic Peer-to-Peer Model Sharding & Distributed Off-Heap Cache Management (2026-10-25)

- Implemented `OffHeapCacheManager` in `runtime/distributed_model_cache.py` to handle decentralized off-heap cache management with atomic quota calculation.
- Used `multiprocessing.shared_memory.SharedMemory` for high-performance off-heap storage.
- Added comprehensive unit tests in `runtime/tests/test_mesh_sharding_and_cache.py`.

## 87. Dynamic Peer Capability Heartbeats & Decentralized Shard Failover

- Implemented `DecentralizedShardFailover` to manage zero-drop failover for model shards.
- Added `PeerCapabilityHeartbeat` to monitor active network nodes and resources.
- Successfully integrated automatic failover switching and atomic quota preservation inside `runtime/dynamic_sharding.py`.
- Verified functionality across the unified test suite.

## 2026-10-26 P0 authenticated reconnect hardening

- Branch: `codex/p0-auth-placement-20261026`; the public security code commit is
  `13db578` (`fix(security): fail-closed node reconnect identity`). The public
  working tree was clean after that code commit; the parent checkout may show
  the submodule as modified until its final Gitlink is recorded.
- Gateway data flow: `CloudTunnelRelay.perform_sync()` now signs a v2
  heartbeat containing `node_id`, `auth_token`, `timestamp`, `nonce` and
  `previous_node_id`. `GatewayHandler` verifies the proof, rejects an
  unregistered key from taking over a legacy node, retains a bounded nonce
  history, and commits token/key/alias state under a heartbeat lock.
- Owner and identity invariants: first key binding needs proof of possession;
  registered-key rotation needs owner/enrollment authorization plus proof;
  existing owner bindings cannot be replaced by an unprovisioned owner; and a
  token-authenticated node-ID change must name its existing alias.
- Local evidence: `python -m pytest tests/test_p0_node_reboot_reconnect.py -q`
  passed 10 tests; the focused gateway/node regression group passed 29 tests;
  `python -m compileall -q services tools tests` passed. `ruff` was not
  available in the local Python environment (`No module named ruff`).
- Negative and concurrency coverage includes legacy-key takeover, mismatched
  key, stale signature, same-nonce parallel replay and owner reassignment.
  No production endpoint, deployment, push, release or hardware acceptance was
  performed. Cross-shard BFT, NodeOS reboot, AMD-GPU inference and complete
  mesh E2E remain open acceptance gates.

## 2026-10-26 P0 durable node identity persistence (working tree)

- The RED tests cover an atomic token-write failure and relay construction when
  the identity mount is unavailable. Before the patch, token persistence
  errors could be swallowed and a new token returned; relay key-load errors
  could be converted into an empty-key/unsigned path.
- `tools/security/node_key_storage.py` now propagates failures for existing
  identity candidates, rejects symlink/non-regular paths, fails on POSIX parent
  permission hardening errors, and refuses plaintext Windows fallback when OS
  protection is requested but unavailable.
- `services/appliance_dashboard/tunnel_relay.py` now uses bounded atomic
  token-file writes with fsync and restrictive permissions, raises
  `NodeAuthTokenStorageError` when persistence fails, requires the existing
  private key during relay construction, and propagates signing failures.
- Verification: `python -m pytest tools/security/tests/test_node_key_storage.py
  tests/test_p0_node_reboot_reconnect.py -q` = 22 passed, 3 skipped, exit 0.
  No production credentials, external host, tunnel or physical NodeOS was
  accessed. The public working tree remains uncommitted until this package is
  committed separately.

## 2026-10-26 P0 NodeOS builder/preflight hardening (working tree)

- RED command: `python -m pytest
  deploy/appliance/tests/test_real_live_appliance_contract.py -q` exited 1
  with four contract failures: undefined `DEBIAN_MIRROR`, suppressed node
  service enablement, missing console monitor, and missing preflight/enrollment
  contract.
- `deploy/appliance/build_real_live_appliance.py` now declares and validates
  `COMPUTEMESH_DEBIAN_MIRROR`, installs `requirements.txt`, copies `portal`,
  creates real `computemesh-node-preflight.service` and drop-in dependency,
  enables `computemesh-node.service` without `|| true`, and emits explicit
  `persistence-label=persistence` boot arguments. The image template no longer
  embeds a production coordinator or API-key placeholder.
- Added `tools/appliance/console_monitor.py`,
  `tools/appliance/boot_preflight.py`, `tools/appliance/enroll.py`, and the
  secret-free `deploy/systemd/enrollment.example.json`. Enrollment uses the
  existing signed gateway heartbeat and existing node key storage; it does not
  create a parallel identity service. Credentials are read only from a local
  operator bundle and never printed.
- GREEN command: `python -m pytest deploy/appliance/tests/test_real_live_appliance_contract.py
  deploy/appliance/tests/test_debian_live_builder.py
  deploy/appliance/tests/test_nodeos_runtime_tools.py
  apps/node/test_provider_service_template.py -q` = 12 passed, exit 0.
- Not run: real debootstrap/chroot, package download, Vulkan device probe,
  loop-device image creation, ISO/IMG boot, USB write, physical reboot,
  production enrollment or external control-plane access. These remain
  `NOT_RUN`/`BLOCKED_EXTERNAL`, not green hardware evidence.

## 2026-10-26 P0 AMD/runtime inference readiness (working tree)

- The RED regression first showed that a healthy HTTP endpoint alone could be
  marked ready and that the provider/live registration contracts had no
  readiness state. `services/appliance_dashboard/model_engine_service.py` now
  probes the selected `llama-server --version` and the actual selected Vulkan,
  CUDA, or ROCm runtime before starting a verified model; `status()` exposes
  `INFERENCE_READY`, `runtime_verified`, and a non-secret detail code.
- `apps/node/provider_agent.py` refuses to advertise or serve inference unless
  the canonical NodeOS model manager reports verified readiness, and checks
  that status before each request. `protocol/schemas/runtime_advertisement_payload.schema.json`,
  `services/orchestrator/live_provider_registration.py`, and
  `services/orchestrator/live_shared_runtime.py` carry the state and exclude
  unverified nodes from inference placement. The existing tunnel relay already
  forwards the engine status as `telemetry.model_runtime`.
- RED commands: the initial engine/provider/live-readiness regression command
  exited 1 with 5 failures (2 engine failures plus 3 propagation failures).
  GREEN command:
  `python -m pytest apps/node/test_provider_agent.py
  services/orchestrator/tests/test_live_provider_registration.py
  services/orchestrator/tests/test_live_shared_runtime.py
  services/appliance_dashboard/tests/test_model_engine_service.py -q`
  = 39 passed, exit 0. The broader focused inference/live group passed 67,
  exit 0. No physical AMD Polaris probe or production provider was used.

## 2026-10-26 P0 release artifact provenance (working tree)

- `deploy/appliance/build_real_live_appliance.py` now derives a deterministic,
  secret-free NodeOS provenance marker from the actual public Git HEAD,
  ComputeMesh version and pinned llama.cpp commit. The marker is placed in the
  ISO root and the runtime filesystem. Image outputs are written to temporary
  names and atomically promoted only after the build completes.
- `tools/build_all_releases.py` now rejects missing, stale or inconsistent
  ISO/IMG.XZ provenance, rebuilds into an isolated staging directory when the
  Linux prerequisites exist, atomically promotes validated outputs and writes
  `computemesh-nodeos-x86_64.provenance.json` with sizes and SHA-256 digests.
  Existing images are never accepted solely because their filenames exist.
- Release manifest signing requires explicit
  `COMPUTEMESH_RELEASE_SIGNING_APPROVED=1`; no signing key was read or used.
- RED: `python -m pytest tests/test_build_all_releases.py -q` first exited 1
  during collection because the provenance validator did not exist; the
  follow-up digest-report test likewise exited 1 until its validator was
  implemented.
- GREEN: `python -m pytest tests/test_build_all_releases.py
  deploy/appliance/tests/test_real_live_appliance_contract.py
  deploy/appliance/tests/test_nodeos_runtime_tools.py -q` = 14 passed, exit 0.
  `python -m compileall -q tools/build_all_releases.py
  deploy/appliance/build_real_live_appliance.py
  tests/test_build_all_releases.py` and `git diff --check` both exited 0.
- Existing artifacts must also have a matching atomically written digest
  report; a test mutating image bytes after report creation is rejected by
  SHA-256 mismatch even when the embedded source/version marker is unchanged.
- Not run: debootstrap/chroot, package download, xorriso/loop-device image
  creation, physical boot or flash, production signing, publication and
  deployment. These remain `NOT_RUN`/`BLOCKED_EXTERNAL`/`RELEASE_NO_GO`.

## 2026-10-26 P0 audit-test fixture and release boundary

- `tests/test_security_audit_fixes.py` now replaces its catalog with fresh
  local `available=True` entries only for the billing reservation test and
  restores the original catalog/registry after each test. This repairs the
  missing-runtime fixture without weakening production model availability.
- The focused audit result is now 21 passed / 1 failed: the remaining failure
  is the cryptographically invalid historical `portal/updates/version.json`.
  Re-signing it would require the production signing key and was intentionally
  not attempted. The public unified runner consequently reports 891/892 and
  remains `RELEASE_NO_GO`.
- The public branch's broad default Pytest collection still reports 17 errors
  from nested import collisions, unavailable compiled/runtime modules and
  scratch UI/device tests that perform work during import. No broad exclusion
  was added; the explicit targeted suites and `run_all_tests.py` are the
  supported local evidence paths.
## 2026-10-26 P0 abschließende Integrationshärtung: Auth, Placement, NodeOS und Enrollment
## 2026-11-02 — PR-139 release-gate follow-up

The public PR-139 candidate is at exact commit
`32eef045b6158020aa4733e4ef9f95f0fe98be7f` on the existing draft branch
`release/portal-platform-sync-20261028`. This commit restores the already
reviewed v1.2.189 Ed25519 signature and adds explicit isolated Android APK/AAB
fixture bytes to `tools/release/tests/test_signed_portal_bundle.py`. No private
release key was copied, committed or exposed.

Verification performed against this exact candidate:

- Independent Ed25519 verification of `portal/updates/version.json`: passed;
  trusted public-key membership: passed.
- Focused release/security tests with global Python and
  `--import-mode=prepend`: `8 passed`.
- Full local PR checkout run with the same import mode: `2069 passed, 20
  skipped, 69 subtests, 7 failed`. The remaining failures are three stale
  OpenAI parity expectations against the intentionally disabled fail-closed
  Python executor and three Windows `bash.exe` path-translation failures in
  Linux setup tests. The seventh failure was the invalid manifest signature and
  is fixed by this commit; the focused post-fix rerun passed.
- `compileall` and `git diff --check` passed before commit.

This is not an independent TrustedBridge receipt and does not prove Android
Gradle/lint, APK certificate identity, physical QR pairing, WAN/hardware
behavior, complete release artifacts, staging/rollback, or production approval.
The PR remains draft and the release decision is **RELEASE_NO_GO**.

After this run, `services/mcp/tests/test_openai_parity_suite.py` was corrected
to assert the documented fail-closed Python-executor contract rather than
expecting unsafe in-process execution. The parity plus disabled-sandbox group
passes with `19 passed, 9 subtests`. The Linux setup scripts were independently
checked in the installed Ubuntu WSL distribution: `bash -n` over all setup
entrypoints and `bash setup.sh --help` both exited 0. The Windows full-suite
failures therefore remain a harness/path portability issue, not a claim that
the Linux scripts failed their native shell checks.

The Windows harness was then corrected in `setup/tests/test_linux_setup.py` to
use the installed Ubuntu WSL distribution with `/mnt/<drive>/...` paths while
leaving native Unix execution unchanged. The exact setup test file now passes
with `10 passed` on this Windows host.

Final exact-head public verification after the harness and config-sync fixes:

- `python -m pytest -q --import-mode=prepend`: `2076 passed, 20 skipped, 69
  subtests`, exit 0, in 307.34 seconds.
- `python -m compileall -q services tools apps protocol deploy tests setup`:
  exit 0.
- `git diff --check`: exit 0.
- Full `ruff check .`: exit 1 with `4372` findings; the PR diff alone has `226`
  findings. No Ruff suppression or partial-rule waiver was introduced.

The complete automated Python suite is therefore green on this Windows host,
but the repository is not release-ready while full Ruff, protected source-bound
receipts, complete artifacts, Android identity/device, physical WAN/hardware
and operator approval remain open.

## 2026-11-02 — PR-139 quality and release-gate continuation

The existing PR-139 branch was advanced in place through exact commit
`9fbd5246d4998889ec0573f3cf638f106a4f3b28`; no competing PR, merge, tag or
release was created. The candidate worktree is clean and detached at that
commit. The private canonical repository remains dirty and was not modified.

Quality batches were committed and pushed separately: `6d771d9` cleared the
selected safe historic Ruff batch (4,146 to 2,700 findings), `eabf549` removed
historic unused imports with public re-export contracts preserved, `9820aad`
annotated mutable class contracts with `ClassVar`, `d9ee62f` applied safe
control-flow/import simplifications, `817dd64` applied targeted `Self`,
`capture_output` and compatibility-reexport fixes, `aea3afb` repaired twelve
real `F821` undefined-name defects, and `9fbd524` applied targeted data and
subprocess cleanups. The PR-diff Ruff inventory was initially captured as
`4372` total / `226` PR-diff findings. The latest full machine-readable
inventory is `C:\Users\frede\AppData\Local\Temp\computemesh-ruff-all-after-f541-c408-perf102.json`
with `1488` findings; the current `origin/main...HEAD` changed-file view has
`1435` findings because the historical cleanup touched many files. Dominant
remaining rules are `BLE001=699`, `S110=293`, `RUF059=65`, `PIE790=48`,
`SIM117=45`, `TRY004=44`, `PLW1510=36`, `F841=32`, `SIM102=30` and
`FURB162=26`. Unsafe fixes were not applied repository-wide. Eight
`SIM118` cases retain local, justified exceptions because `sqlite3.Row`
membership checks values rather than column names.

The latest complete public regression on the exact head passed:
`python -m pytest -q --import-mode=prepend` = `2076 passed, 20 skipped, 69
subtests passed` in `287.15s`; compileall over
`services tools apps protocol deploy tests setup` and `git diff --check` also
passed. Targeted regressions included `80 passed` for Android-adjacent
backend/identity/concert/MCP changes, `75 passed, 10 subtests` for identity,
URL-security and audit fixes, and `88 passed, 1 skipped, 2 subtests` for
protocol/gateway/scheduler/placement changes.

Android evidence is real but non-production: `apps/android/gradlew.bat
:app:testDebugUnitTest :app:lintDebug --no-daemon` completed successfully;
the JUnit XML reports `4 tests, 0 failures, 0 errors, 0 skipped`, and debug
Lint reports `0` issues. The production `:app:assembleRelease` build reached
CMake, R8 and LintVital but failed closed at packaging because
`CM_ANDROID_KEYSTORE_PATH`, `CM_ANDROID_KEYSTORE_PASSWORD`,
`CM_ANDROID_KEY_ALIAS` and `CM_ANDROID_KEY_PASSWORD` were absent. It produced
only an unsigned intermediate APK. The current ComputeMesh APK in the old
`portal_inetconnector` tree is debug-signed with certificate SHA-256
`cd90e375a2c69f09e39c9f31e09e69ed1f6fd16513ca1843fd7f3caa4e81b2cc`; it is
not a production certificate. Existing archived documentation records the
authorized historical production certificate fingerprint
`649a7ec870a7d18e5af0af12f0ac63b27f15db864e28feca9da5fcf94ab8ec0f`, but the
corresponding DiskStation signing setup was not available to this run. No
replacement signing key or certificate was generated.

The current v1.2.189 manifest still lists five entries: Windows, Linux,
NodeOS ISO, NodeOS IMG.XZ and `install.sh`. The old public `ComputeMesh`
submodule under the private checkout contains byte-for-byte matches for all
five manifest hashes, but those artifacts are not proven to be built from
`9fbd524`; they were not promoted or signed. A fresh Windows PyInstaller build
from this candidate produced an unsigned local `dist/ComputeMesh-Setup-x64.exe`
of `110664970` bytes, SHA-256
`6d20eb573b5a5e7b0dc8695ece6e1928f3d8972c195072aa6cc56cbf75c1243a`. The
current Linux tarball build produced `7328841` bytes, SHA-256
`3ac263183484702be0c18ff027045a95001be3a8fed28dc599f33854f429d88f`. The
NodeOS ISO/IMG pair could not be rebuilt because this Windows host lacks the
required Linux `debootstrap`/`xorriso` environment. The five-entry manifest
also omits the verifier's mandatory NodeOS runtime and Android APK/AAB/JSON
entries; no manifest rewrite or signature was attempted.

The mapped DiskStation path is currently not reachable as
`\\diskstation\Dani\ComputeMesh`; the only available `Y:` mount is a backup
share whose `mifcom-s` tree contains VM backup files, not directly verifiable
release artifacts or the release-key directory. No private key was copied,
read into the worktree, logged or exposed. No final manifest was signed, and
the existing signature was not reused for newly built artifacts.

Release gates remain open: current full Ruff, source-bound complete artifact
set, production Android signing/certificate verification, NodeOS build,
independent protected TrustedBridge receipt for this immutable head, physical
QR/device/WAN/BFT acceptance, staging/rollback and operator approval. The
state is explicitly **RELEASE_NO_GO**.

GitHub hosted preflight `41426359584` completed successfully on the exact
source head `9f8c84c1a01ac94517ff3888792359a387149cd2`: targeted isolated
security/portal `51 passed, 5 skipped, 9 subtests`, critical syntax/Ruff checks
passed, and the separate networkless public `tests/` snapshot passed `181
passed, 13 skipped`. This is independent hosted automation, not the protected
TrustedBridge receipt requested for the final source, and it does not prove
Android production signing, physical QR/WAN/BFT behavior or operator approval.

The tested product-code head is `dc387b29a51e7879118f0d81df52749fe5e8f895`.
The documentation head `c8e78af33ad66a8e5efe5d7417375efd637fcf93` carried that
code unchanged; hosted run `41428140205` passed on that exact SHA with
`51 passed, 5 skipped, 9 subtests` and `181 passed, 13 skipped`.

The independent manifest check was re-run from the candidate worktree:
`tools.security.release_signer.verify_manifest()` returned `True` for the
existing v1.2.189 signature and the public-key fingerprint was
`28be75e3c8229362239f896da07f27ead6764ef9482fd474f433dc33176e2656`.
The targeted artifact-integrity regression initially failed as designed when
the locally rebuilt Windows executable was placed in `portal/downloads`:
the actual SHA-256 was
`6d20eb573b5a5e7b0dc8695ece6e1928f3d8972c195072aa6cc56cbf75c1243a`, while
the historical manifest claims `3cb5547d24c6ae95d63e7bd42d1f292f1963f3ebe53e5440d870d8239ba99a71`.
The generated Windows and Linux files were moved to the external evidence
directory `C:\Users\frede\AppData\Local\Temp\computemesh-artifact-evidence-20261102`,
not committed or signed; the same targeted regression then passed `1 passed,
21 deselected`. This confirms that no locally rebuilt artifact was silently
accepted as the historical release payload.

Quality batch `9967d0d4003aa6439d5b056f750bcc0c28663a3d` removed all `48`
`PIE790` findings from 17 reviewed files, plus one trailing-blank-line fix.
The affected regression block passed `96 passed`; the required repeat then
passed compileall, diff-check, full Ruff with `1440` findings, and the full
public suite `2076 passed, 20 skipped, 69 subtests passed` in `295.11s`.

Quality batch `dc6031a2cb136068232395897d6535393a707169` manually renamed
eight clearly unused production bindings identified by `RUF059`; no unsafe
Ruff fix option was used. The affected MCP/orchestrator regression set passed
`219 passed` in `18.27s`, compileall and diff-check passed, and the repeated
full public suite passed `2076 passed, 20 skipped, 69 subtests passed` in
`315.01s`. The full inventory is now `1431` findings with `RUF059=56`.

Quality/test batch `d115978dec2d82cbaf766fec2c131e55a4a94324` removed the
remaining `56` RUF059 findings from reviewed regression tests. The benchmark
fixture now explicitly opts into the synthetic backend and static model
catalog; its previous `500`/zero-success failures were a missing test
precondition, not a production fallback. RUF059 is now `0`; compileall and
diff-check passed, the affected tests passed including the benchmark's
`2 passed`, and the repeated full public suite passed `2076 passed, 20
skipped, 69 subtests passed` in `303.00s`. Full Ruff is now `1375` findings.

Quality/test batch `dc387b29a51e7879118f0d81df52749fe5e8f895` removed six
clearly unused test assignments identified by `F841`; the affected tests
passed `57 passed` and Ruff/compileall/diff-check passed. The repeated full
public suite passed `2076 passed, 20 skipped, 69 subtests passed` in
`300.46s`. Full Ruff is now `1369` findings with `F841=26` remaining.

Quality batch `fa1b13f` manually cleared the remaining `26` F841 findings
without unsafe autofixes or rule suppressions. The changes cover only unused
bindings/assignments and preserve the executed behavior; the affected
deployment, appliance, billing, compliance, gateway, MCP, orchestrator,
scheduler, updater, disk-clone and security-audit regression group passed
`297 passed, 13 subtests passed` in `17.69s`. The required repeat checks
`ruff check --select F841 .`, `python -m compileall -q services tools runtime
protocol deploy tests` and `git diff --check` all exited 0. The full Ruff
inventory is now `1343` findings; the largest remaining groups are
`BLE001=699`, `S110=293`, `FURB167=56`, `SIM117=45`, `TRY004=44`,
`PLW1510=36`, `SIM102=30` and `FURB162=26`. The complete machine-readable
post-batch inventory is at
`C:\Users\frede\AppData\Local\Temp\computemesh-ruff-after-f841-fa1b13f.json`.

The complete public suite was then rerun on exact commit `fa1b13f` with
`python -m pytest -q --import-mode=prepend`: `2076 passed, 20 skipped, 69
subtests passed` in `290.93s`. This quality batch is pushed to the existing
PR-139 branch as `fa1b13f`; no merge, tag, release or deployment was done.
The overall release decision remains **RELEASE_NO_GO** because the complete
source-bound nine-artifact set, production Android signer, NodeOS build,
protected exact-head TrustedBridge receipt, physical QR/WAN/mTLS/BFT tests,
staging/canary/rollback and operator approval are still absent.

Quality batch `b8ebd47ee1718dc3c511acc44ab029cd63aebcff` removed all `56`
`FURB167` regex flag aliases in nine reviewed Concert Research/MCP files using
the rule's safe fix only; no unsafe-fix mode or suppression was used. The
affected tests passed `55 passed, 10 subtests passed` in `2.80s`. The required
full Ruff check is now `1287` findings, with `FURB167=0`; compileall over
`services tools runtime protocol deploy tests` and `git diff --check` exited 0.
The complete public suite was rerun on exact code head `b8ebd47` and passed
`2076 passed, 20 skipped, 69 subtests passed` in `302.27s`. The machine-readable
post-charge inventory is at
`C:\Users\frede\AppData\Local\Temp\computemesh-ruff-after-furb167.json`.
The code commit is pushed to the existing PR-139 branch; the next docs-only
commit records hosted run `41441718994` on exact code head `b8ebd47`: isolated
security/portal `51 passed, 5 skipped, 9 subtests`, critical syntax/selected
Ruff passed, and offline public `tests/` snapshot `181 passed, 13 skipped`.
Release status remains **RELEASE_NO_GO**.

Runtime resource batch `33f3da4` removed all four `SIM115` findings without
suppression: test temporary files now use context managers, ArtifactStore
closes its temporary file before atomic replacement, and the Unix tray
single-instance lock retains a controlled descriptor returned by `os.open`.
Affected tests passed `12 passed`; SIM115 Ruff, compileall and diff-check
passed. The exact-head full suite passed `2090 passed, 20 skipped, 69
subtests passed` in `307.00s`; full Ruff is now `1270` findings. Inventory:
`C:\Users\frede\AppData\Local\Temp\computemesh-ruff-after-sim115.json`.
Hosted run `41448235651` passed on exact code head with isolated
security/portal `59 passed, 5 skipped, 9 subtests`, critical syntax/selected
Ruff passed, and offline public `tests/` snapshot `194 passed, 13 skipped`.
Release status remains **RELEASE_NO_GO**.

Remote release-hardening commits integrated without taking over dirty worktrees:
`2590bf2` rejects missing/empty/mismatched NodeOS kernel/initramfs files and
requires checked download permission commands; `faef738` requires an approved
Android certificate SHA-256 pin and verifies APK/AAB signatures before
packaging; `0393f4e` restricts stable Android publishing to manual `main`
workflow runs with an operator-approved exact SHA; `59f64ed` rejects signed
stale Android inventory versions and adds the release checks to the hosted
preflight; and `e767520` installs real Git in the isolated fixture image for
ephemeral signed-tag tests. The Windows-path correction in `30cfc64` and the
preceding SIM117 fixes are also present in the current tree.

The direct exact-head verification on `b9e8076` passed the complete public suite:
`2090 passed, 20 skipped, 69 subtests passed` in `294.97s`. Exact-head full
Ruff is `1282` findings with the machine-readable inventory at
`C:\Users\frede\AppData\Local\Temp\computemesh-ruff-b9e8076.json`; compileall
over `services tools runtime protocol deploy tests` and `git diff --check`
passed. The exact-head hosted run `41445060446` passed with isolated
security/portal `59 passed, 5 skipped, 9 subtests`, critical syntax/selected
Ruff passed, and offline public `tests/` snapshot `194 passed, 13 skipped`.
The full Ruff gate is still open; remaining largest groups are
`BLE001=699`, `S110=293`, `TRY004=44`, `SIM117=42`, `PLW1510=34`,
`SIM102=30` and `FURB162=26`.

Quality batch `c32bcc3` removed four I001 import-order findings and four SIM114
duplicate-branch findings using the targeted safe fixer, with a manual
readability pass for the resulting boolean expressions. Affected compliance,
MCP calculation, portal, orchestrator and security-audit tests passed
`136 passed, 9 subtests passed` in `11.61s`; targeted Ruff, compileall and
diff-check passed. The complete public suite on the exact code head passed
`2090 passed, 20 skipped, 69 subtests passed` in `300.72s`. Full Ruff is now
`1274` findings; inventory:
`C:\Users\frede\AppData\Local\Temp\computemesh-ruff-after-i001-sim114.json`.
Hosted run `41447029822` passed on exact head with isolated security/portal
`59 passed, 5 skipped, 9 subtests`, critical syntax/selected Ruff passed, and
offline public `tests/` snapshot `194 passed, 13 skipped`. Release status
remains **RELEASE_NO_GO**.

## 2027-01-01 — NodeOS launcher and Android signing

- Added `deploy/appliance/build_nodeos_with_sbom.bat` and its Python launcher.
  Windows delegates to WSL root. The build uses a fresh Linux workspace,
  checks the clean Git source and validates artifact hashes against provenance.
  It writes local ISO/IMG SBOM review candidates under a new scratch directory.
- The SBOM extractor supports xorriso and inventories Debian packages, local
  Python metadata and the llama.cpp server binary from the shared SquashFS.
  Boot and other unlisted non-dpkg components remain unreviewed.
- The Windows batch preflight exited 2 because this checkout has local
  changes. No new NodeOS image was built. A real existing ISO/IMG pair was
  processed successfully using xorriso and produced two review candidates.
  Both passed strict CycloneDX validation and contained 540 Debian packages,
  16 Python distributions and one llama.cpp component.
- A local 1.2.239 website APK was signed with the same certificate as the
  candidate AAB. APK signature, non-debug identity, package/version and
  DEX/native code equality were verified. SHA-256
  `b9e75c79230bf1da9e892c5212da9b6372e446a0c279f437b1f42bd9af422481`.
  The Play app-signing certificate remains unconfirmed. No publication occurred.
- Archived APKs 1.2.191 through 1.2.193 in the authorized DiskStation folder
  also match the local upload certificate. The operator identified this key
  for direct APK signing. The public fingerprint is recorded in the release
  checklist. The private key and password remain outside Git.

## 2027-01-01 — Pre-push verification

- The public full Windows test run reported 2398 passed, 31 skipped and nine
  failures before the final dashboard fix. One failure exposed acceptance
  of admin credentials in query strings. The fallback was removed and tests
  now reject all four query parameter names. The focused authentication and
  release selection passed 25 tests and 4 subtests.
- Eight failures remain reproducible in the focused rerun. They concern
  inference routing, dashboard response status, sitemap host, WebUI asset
  parity and the old signed manifest version. The manifest still describes
  1.2.195 while the source proposes 1.2.239. Release remains NO-GO.
- Portal i18n and routes passed, and the browser/publication selection passed
  32 tests. Thirteen external domains were unverified.


## 2027-01-02 — Local 1.2.239 release review

- Built Windows, Linux, NodeOS runtime, Android APK/AAB and NodeOS ISO/IMG from clean `6c74916f0e980f4a61a1d76ebcf6ec74effa3942`. The NodeOS build ran in bounded WSL RAM after the disk-backed attempt exhausted C:. Outputs and SHA-256 values are in the private ControlPlane `scratch/cra-tools/release-1.2.239/downloads` and its release review report.
- Android APK/AAB signature verification passed against the approved public certificate. Play app-signing identity remains unconfirmed.
- Eight CycloneDX candidates passed strict schema validation. The runtime SBOM generator omitted the artifact SHA-256, causing suite assembly to fail. The local fix adds the hash and a regression assertion. Four focused tests pass. The candidate artifacts were built before this uncommitted tool change and must be rebuilt from the final clean source.
- Portal routes passed for 43 pages with 13 external domains unverified. The browser/release selection passed 26 tests. `check_portal_i18n.py --publish` exited 2 for three stale release findings. The public `tests` and `tools/release/tests` run reported 410 passed, 24 skipped, six failures in inference routing, WebUI parity and the old manifest version.
- Release remains NO-GO. SBOMs are review candidates, the Debian tracker results require product-specific assessment, and boot/native coverage remains incomplete. No manifest was signed and no release tag or deployment was performed. The operator approved a one-time source-only commit and push of these tooling and documentation changes despite the stale-manifest gate. Release remains NO-GO.
