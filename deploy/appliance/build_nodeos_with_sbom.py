#!/usr/bin/env python3
"""Build NodeOS and local review SBOMs in Linux or Windows Subsystem for Linux."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = (
    "git", "debootstrap", "chroot", "mount", "umount", "mksquashfs",
    "grub-mkstandalone", "mkfs.vfat", "mmd", "mcopy", "xorriso",
    "sfdisk", "losetup", "mkfs.ext4", "xz",
)


def windows_launch(args: argparse.Namespace) -> int:
    wsl = ["wsl.exe"]
    if args.distro:
        wsl += ["--distribution", args.distro]
    wsl += ["--user", "root", "--exec"]
    converted = subprocess.run(
        [*wsl, "wslpath", "-a", str(Path(__file__).resolve())],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout.strip()
    if not converted.startswith("/"):
        raise RuntimeError("WSL could not resolve the launcher path")
    return subprocess.call([*wsl, "python3", converted, *(["--preflight"] if args.preflight else [])])


def preflight() -> str:
    if sys.platform != "linux" or os.geteuid() != 0:
        raise RuntimeError("The NodeOS build requires Linux/WSL root")
    missing = [name for name in TOOLS if not shutil.which(name)]
    for module in ("venv", "ensurepip"):
        if importlib.util.find_spec(module) is None:
            missing.append(f"Python {module}")
    for path in ("/usr/share/keyrings/debian-archive-keyring.gpg",
                 "/usr/lib/ISOLINUX/isohdpfx.bin"):
        if not Path(path).is_file():
            missing.append(path)
    if missing:
        raise RuntimeError("Missing build prerequisites: " + ", ".join(missing))
    sys.path.insert(0, str(ROOT))
    from deploy.appliance.build_real_live_appliance import _resolve_source_repo

    _, commit = _resolve_source_repo(ROOT)
    return commit


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_artifacts(directory: Path, commit: str, version: str) -> list[Path]:
    report_path = directory / "computemesh-nodeos-x86_64.provenance.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if (report.get("source_commit") != commit or report.get("source_clean") is not True
            or report.get("version") != version or report.get("artifact_kind") != "nodeos"):
        raise RuntimeError("NodeOS provenance does not match the source checkout")
    files = []
    for kind, name in (("iso", "computemesh-nodeos-x86_64.iso"),
                       ("img_xz", "computemesh-nodeos-x86_64.img.xz")):
        entry = report["artifacts"][kind]
        path = directory / name
        if (entry.get("filename") != name or path.is_symlink() or not path.is_file()
                or path.stat().st_size != entry.get("size_bytes")
                or file_hash(path) != entry.get("sha256")):
            raise RuntimeError(f"NodeOS artifact does not match provenance: {name}")
        files.append(path)
    return [*files, report_path]


def build(commit: str) -> None:
    from deploy.appliance.build_real_live_appliance import _mount_points_below

    from config import CONFIG

    # A native Linux filesystem is required for debootstrap and chroot.
    work = Path(tempfile.mkdtemp(prefix="computemesh-nodeos-", dir="/var/tmp"))
    print(f"Linux build workspace: {work}", flush=True)
    env = os.environ.copy()
    env["COMPUTEMESH_NODEOS_BUILD_DIR"] = str(work / "build")
    env["PYTHONPATH"] = str(ROOT)
    try:
        venv = work / "venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        python = str(venv / "bin/python")
        subprocess.run([python, "-m", "pip", "install", "-r",
                        str(ROOT / "tools/release/requirements-sbom.txt")], check=True)
        artifacts = work / "artifacts"
        subprocess.run(
            [sys.executable, "-m", "deploy.appliance.build_real_live_appliance",
             "--source-repo", str(ROOT), "--expected-source-commit", commit,
             "--output-dir", str(artifacts)],
            cwd=ROOT, env=env, check=True,
        )
        files = verify_artifacts(artifacts, commit, CONFIG.appliance_version)
        scratch = ROOT / "scratch"
        scratch.mkdir(exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix="nodeos-sbom-review-", dir=scratch))
        for source in files:
            target = output / source.name
            shutil.copyfile(source, target)
            if file_hash(target) != file_hash(source):
                raise RuntimeError(f"Copied artifact hash mismatch: {source.name}")
        subprocess.run(
            [python, "-m", "tools.release.build_cra_sboms", "--version", CONFIG.appliance_version,
             "--artifacts", str(output), "--platform", "nodeos-iso", "--platform", "nodeos-img",
             "--iso-tool", "xorriso", "--output", str(output / "sbom")],
            cwd=ROOT, env=env, check=True,
        )
        print(f"Review-only NodeOS artifacts and SBOMs: {output}", flush=True)
    except BaseException:
        print(f"Build incomplete. Workspace retained for inspection: {work}", file=sys.stderr)
        raise
    # Only remove the directory created above, after checking the kernel mount table.
    if (work.parent != Path("/var/tmp") or not work.name.startswith("computemesh-nodeos-")
            or work.is_symlink() or _mount_points_below(work)):
        raise RuntimeError(f"Refusing cleanup of workspace: {work}")
    shutil.rmtree(work)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="Check prerequisites without building")
    parser.add_argument("--distro", help="Windows only, select the WSL distribution")
    args = parser.parse_args()
    try:
        if os.name == "nt":
            return windows_launch(args)
        if args.distro:
            parser.error("--distro is available only on Windows")
        commit = preflight()
        print(f"NodeOS preflight passed for {commit}", flush=True)
        if not args.preflight:
            build(commit)
        return 0
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"NodeOS build stopped: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
