"""Build and package the signed ComputeMesh Android release.

The Gradle project owns signing. Production builds require these environment
variables (enforced in app/build.gradle.kts):

- CM_ANDROID_KEYSTORE_PATH
- CM_ANDROID_KEYSTORE_PASSWORD
- CM_ANDROID_KEY_ALIAS
- CM_ANDROID_KEY_PASSWORD
- CM_ANDROID_EXPECTED_CERT_SHA256 (approved public signer certificate fingerprint)
- CM_ANDROID_EXPECTED_APK_CERT_SHA256 (approved APK signer certificate fingerprint)
- CM_ANDROID_PLAY_SIGNED_APK (required when Play signs APKs with a different key)

For local non-distribution testing only, CM_ANDROID_ALLOW_DEBUG_RELEASE=1 may
be used. Generated APK/AAB/metadata are copied to portal/downloads and are
ignored by git; the production release workflow publishes them as release
assets and deployment synchronizes those verified assets to the web server.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
from pathlib import Path

from config import CONFIG

REPO_ROOT = Path(__file__).resolve().parents[2]
ANDROID_ROOT = REPO_ROOT / "apps" / "android"
APP_GRADLE = ANDROID_ROOT / "app" / "build.gradle.kts"
PORTAL_DOWNLOADS = REPO_ROOT / "portal" / "downloads"
PUBLIC_BASE = "https://mesh.inetconnector.com/downloads"

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("computemesh.android.release")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _gradle_wrapper() -> Path:
    wrapper = ANDROID_ROOT / ("gradlew.bat" if os.name == "nt" else "gradlew")
    if not wrapper.exists():
        raise FileNotFoundError(f"Gradle wrapper not found: {wrapper}")
    if os.name != "nt":
        wrapper.chmod(wrapper.stat().st_mode | 0o111)
    return wrapper


def _read_version() -> tuple[str, int]:
    text = APP_GRADLE.read_text(encoding="utf-8")
    name_match = re.search(r'versionName\s*=\s*"([^"]+)"', text)
    code_match = re.search(r"versionCode\s*=\s*(\d+)", text)
    if not name_match or not code_match:
        raise RuntimeError("Could not read Android versionName/versionCode")
    version_name, version_code = name_match.group(1), int(code_match.group(1))
    if version_name != CONFIG.appliance_version:
        raise RuntimeError(
            f"Android version {version_name} does not match ComputeMesh "
            f"release version {CONFIG.appliance_version}"
        )
    if version_code < 1:
        raise RuntimeError("Android versionCode must be positive")
    return version_name, version_code


def _verify_signing_environment() -> None:
    if os.environ.get("CM_ANDROID_ALLOW_DEBUG_RELEASE") == "1":
        log.warning("Building a DEBUG-SIGNED release for local testing only; do not publish it.")
        return
    required = (
        "CM_ANDROID_KEYSTORE_PATH",
        "CM_ANDROID_KEYSTORE_PASSWORD",
        "CM_ANDROID_KEY_ALIAS",
        "CM_ANDROID_KEY_PASSWORD",
    )
    missing = [name for name in required if not os.environ.get(name, "").strip()]
    if missing:
        raise RuntimeError("Production Android signing is not configured: " + ", ".join(missing))
    keystore = Path(os.environ["CM_ANDROID_KEYSTORE_PATH"])
    if not keystore.is_file() or keystore.stat().st_size == 0:
        raise RuntimeError("Android keystore is missing or empty")
    # Never package a production APK/AAB without an operator-approved cert.
    upload_pin = _normalize_certificate_sha256(os.environ.get("CM_ANDROID_EXPECTED_CERT_SHA256", ""))
    apk_pin = _normalize_certificate_sha256(os.environ.get("CM_ANDROID_EXPECTED_APK_CERT_SHA256", ""),
                                            "CM_ANDROID_EXPECTED_APK_CERT_SHA256")
    if apk_pin != upload_pin:
        exported = Path(os.environ.get("CM_ANDROID_PLAY_SIGNED_APK", ""))
        if not exported.is_file():
            raise RuntimeError("A Play-signed APK export is required when the APK and upload certificates differ")


def _find_apksigner() -> Path | None:
    executable = "apksigner.bat" if os.name == "nt" else "apksigner"
    direct = shutil.which(executable)
    if direct:
        return Path(direct)
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk:
        return None
    build_tools = Path(sdk) / "build-tools"
    if not build_tools.exists():
        return None
    for version_dir in sorted(build_tools.iterdir(), reverse=True):
        candidate = version_dir / executable
        if candidate.exists():
            return candidate
    return None


def _normalize_certificate_sha256(value: str, label: str = "CM_ANDROID_EXPECTED_CERT_SHA256") -> str:
    """Accept only a complete Android signing certificate SHA-256 pin."""
    normalized = value.strip().replace(":", "").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", normalized):
        raise RuntimeError(f"{label} must be a 64-digit SHA-256 fingerprint")
    return normalized


def apk_signer_digests(output: str) -> set[str]:
    """Accept the certificate lines emitted by supported apksigner versions."""
    matches = re.findall(
        r"^\s*(?:Signer\s+#\d+|V[123](?:\.\d+)?\s+Signer):?\s+certificate\s+SHA-256\s+digest:\s*([0-9a-fA-F:]+)",
        output, flags=re.IGNORECASE | re.MULTILINE,
    )
    return {_normalize_certificate_sha256(value) for value in matches}


def is_debug_certificate(output: str) -> bool:
    return bool(re.search(r"\bCN\s*=\s*Android Debug\b", output, flags=re.IGNORECASE))


def verify_production_signatures(apk: Path, aab: Path) -> str:
    """Check both signed packages against an independently approved cert pin.

    A successful Gradle build or a production_signed JSON flag is not proof of
    signing identity. All verification tools and the operator-held public
    certificate digest are mandatory before packaging release artifacts.
    """
    expected = _normalize_certificate_sha256(
        os.environ.get("CM_ANDROID_EXPECTED_CERT_SHA256", "")
    )
    expected_apk = _normalize_certificate_sha256(os.environ.get("CM_ANDROID_EXPECTED_APK_CERT_SHA256", ""),
                                               "CM_ANDROID_EXPECTED_APK_CERT_SHA256")
    apksigner = _find_apksigner()
    jarsigner = shutil.which("jarsigner")
    keytool = shutil.which("keytool")
    if not apksigner or not jarsigner or not keytool:
        raise RuntimeError("Android release requires apksigner, jarsigner, and keytool")

    apk_result = subprocess.run(
        [str(apksigner), "verify", "--verbose", "--print-certs", str(apk)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True, timeout=60,
    )
    if is_debug_certificate(apk_result.stdout):
        raise RuntimeError("Android debug certificates cannot sign a production APK")
    if apk_signer_digests(apk_result.stdout) != {expected_apk}:
        raise RuntimeError("APK signing certificate does not match the approved SHA-256 pin")

    aab_result = subprocess.run(
        [jarsigner, "-verify", "-verbose", "-certs", str(aab)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True, timeout=60,
    )
    aab_out = aab_result.stdout.lower()
    if ("jar verified." not in aab_out and "jar-datei verifiziert." not in aab_out) or "jar is unsigned" in aab_out or "nicht signiert" in aab_out:
        raise RuntimeError("Android App Bundle signature was not verified")

    certificate = subprocess.run(
        [keytool, "-printcert", "-jarfile", str(aab)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True, timeout=60,
    )
    if is_debug_certificate(certificate.stdout):
        raise RuntimeError("Android debug certificates cannot sign a production AAB")
    aab_digests = re.findall(
        r"^\s*SHA256:\s*([0-9a-fA-F:]+)\s*$",
        certificate.stdout,
        flags=re.MULTILINE,
    )
    if len(aab_digests) != 1 or _normalize_certificate_sha256(aab_digests[0]) != expected:
        raise RuntimeError("AAB signing certificate does not match the approved SHA-256 pin")
    return expected


def verify_play_export(apk: Path, aab: Path, version: str, version_code: int) -> None:
    """Check that an exported universal APK contains this bundle's code."""
    import zipfile

    signer = _find_apksigner()
    if signer is None:
        raise RuntimeError("Android build tools are unavailable")
    aapt = signer.with_name("aapt2.exe" if os.name == "nt" else "aapt2")
    if not aapt.is_file():
        raise RuntimeError("aapt2 is required to verify the Play APK export")
    badging = subprocess.run([str(aapt), "dump", "badging", str(apk)], capture_output=True,
                            text=True, encoding="utf-8", errors="replace", check=True, timeout=60).stdout
    package = re.search(r"^package: name='([^']+)' versionCode='([^']+)' versionName='([^']*)'",
                        badging, flags=re.MULTILINE)
    if not package or package.groups() != ("com.inetconnector.compumesh", str(version_code), version):
        raise RuntimeError("Play APK package or version differs from the release")

    def code_hashes(path: Path, bundle: bool) -> dict[str, str]:
        hashes = {}
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                name = entry.filename
                if bundle:
                    if not name.startswith("base/"):
                        continue
                    name = name.removeprefix("base/")
                if not (re.fullmatch(r"dex/classes[0-9]*\.dex" if bundle else r"classes[0-9]*\.dex", name)
                        or (name.startswith("lib/") and name.endswith(".so"))):
                    continue
                name = name.removeprefix("dex/") if bundle else name
                if name in hashes:
                    raise RuntimeError("Duplicate code entry in Android package")
                hashes[name] = hashlib.sha256(archive.read(entry)).hexdigest()
        if "classes.dex" not in hashes:
            raise RuntimeError("Android package contains no base DEX")
        return hashes

    if code_hashes(apk, False) != code_hashes(aab, True):
        raise RuntimeError("Play APK code differs from the release bundle")


def build_release() -> tuple[Path, Path, Path]:
    # Reject stale Android package versions before Gradle or publication.
    version_name, version_code = _read_version()
    _verify_signing_environment()
    wrapper = _gradle_wrapper()
    log.info("Building Android APK and AAB with Gradle wrapper")
    exported_apk = os.environ.get("CM_ANDROID_PLAY_SIGNED_APK", "").strip()
    tasks = [":app:bundleRelease"] if exported_apk else [":app:assembleRelease", ":app:bundleRelease"]
    result = subprocess.run(
        [str(wrapper), "--no-daemon", "--stacktrace", *tasks],
        cwd=ANDROID_ROOT,
        env=os.environ.copy(),
        capture_output=True,
        check=False,
    )
    if result.returncode:
        # Gradle diagnostics can contain the keystore path. Keep signing inputs
        # out of console and CI logs even when the build fails.
        raise RuntimeError(f"Android Gradle release build failed (exit {result.returncode})")

    built_apk = (Path(exported_apk) if exported_apk else
                 ANDROID_ROOT / "app" / "build" / "outputs" / "apk" / "release" / "app-release.apk")
    built_aab = ANDROID_ROOT / "app" / "build" / "outputs" / "bundle" / "release" / "app-release.aab"
    for path in (built_apk, built_aab):
        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f"Expected Android build artifact is missing: {path}")

    if os.environ.get("CM_ANDROID_ALLOW_DEBUG_RELEASE") != "1":
        verify_production_signatures(built_apk, built_aab)
        if exported_apk:
            verify_play_export(built_apk, built_aab, version_name, version_code)

    PORTAL_DOWNLOADS.mkdir(parents=True, exist_ok=True)
    target_apk = PORTAL_DOWNLOADS / "ComputeMesh-Android.apk"
    target_aab = PORTAL_DOWNLOADS / "ComputeMesh-Android.aab"
    shutil.copy2(built_apk, target_apk)
    shutil.copy2(built_aab, target_aab)

    metadata = {
        "app_name": "ComputeMesh",
        "package_name": "com.inetconnector.compumesh",
        "version": version_name,
        "version_name": version_name,
        "versionCode": version_code,
        "version_code": version_code,
        "min_sdk": 29,
        "target_sdk": 34,
        "sha256": _sha256(target_apk),
        "apk_sha256": _sha256(target_apk),
        "size": target_apk.stat().st_size,
        "apk_size": target_apk.stat().st_size,
        "aab_sha256": _sha256(target_aab),
        "aab_size": target_aab.stat().st_size,
        "url": f"{PUBLIC_BASE}/ComputeMesh-Android.apk",
        "aab_url": f"{PUBLIC_BASE}/ComputeMesh-Android.aab",
        "github_release_tag": "android-latest",
        "production_signed": os.environ.get("CM_ANDROID_ALLOW_DEBUG_RELEASE") != "1",
    }
    metadata_path = PORTAL_DOWNLOADS / "ComputeMesh-Android.json"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    log.info("APK: %s (%s)", target_apk, metadata["apk_sha256"])
    log.info("AAB: %s (%s)", target_aab, metadata["aab_sha256"])
    log.info("Metadata: %s", metadata_path)
    return target_apk, target_aab, metadata_path


def main() -> int:
    try:
        build_release()
    except (OSError, ValueError, TypeError, RuntimeError, subprocess.SubprocessError) as exc:
        log.error("Android release build failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
