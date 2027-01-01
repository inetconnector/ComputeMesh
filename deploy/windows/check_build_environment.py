"""Verify the Windows release build uses the declared Python dependencies."""
from __future__ import annotations

import importlib.metadata
import subprocess
import sys
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


def requirements(paths: list[Path]) -> list[Requirement]:
    result = []
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            declaration = line.split("#", 1)[0].strip()
            if declaration:
                result.append(Requirement(declaration))
    return result


def validate(declarations: list[Requirement], installed: dict[str, str],
             environment: dict[str, str]) -> None:
    versions = {canonicalize_name(name): version for name, version in installed.items()}
    for requirement in declarations:
        if requirement.marker and not requirement.marker.evaluate(environment):
            continue
        version = versions.get(canonicalize_name(requirement.name))
        if version is None or version not in requirement.specifier:
            raise RuntimeError(f"Build dependency does not satisfy {requirement}: {version or 'missing'}")


def metadata_packages(root: Path, environment: dict[str, str]) -> list[str]:
    declarations = requirements([root / "requirements.txt", root / "requirements-dev.txt"])
    return sorted({canonicalize_name(req.name) for req in declarations
                   if canonicalize_name(req.name) != "pyinstaller"
                   and (not req.marker or req.marker.evaluate(environment))})


def imagemath_locations(modules, files) -> list[str]:
    return sorted(
        [f"pyz:{name}" for name in modules if name.lower() == "pil.imagemath"]
        + [f"archive:{name}" for name in files
           if "_imagingmath" in name.lower() or "pil/imagemath" in name.lower().replace("\\", "/")]
    )


def verify_no_imagemath(executable: Path) -> None:
    from PyInstaller.archive.readers import CArchiveReader

    archive = CArchiveReader(str(executable))
    pyz = [name for name in archive.toc if name.lower().endswith(".pyz")]
    if len(pyz) != 1:
        raise RuntimeError("Cannot verify ImageMath exclusion without one Python archive")
    locations = imagemath_locations(archive.open_embedded_archive(pyz[0]).toc, archive.toc)
    if locations:
        raise RuntimeError(f"ImageMath is present in the Windows release: {locations}")


def verify_timezone_data(executable: Path) -> None:
    from PyInstaller.archive.readers import CArchiveReader

    archive = CArchiveReader(str(executable))
    files = {name.replace("\\", "/") for name in archive.toc}
    required = {"tzdata/zoneinfo/UTC", "tzdata/zoneinfo/Europe/Berlin"}
    if not required <= files:
        raise RuntimeError(f"Windows release is missing timezone data: {sorted(required - files)}")


def check(root: Path) -> None:
    from packaging.markers import default_environment

    if sys.platform != "win32":
        raise RuntimeError("The Windows release must be built on Windows")
    declarations = requirements([root / "requirements.txt", root / "requirements-dev.txt"])
    installed = {}
    for requirement in declarations:
        try:
            installed[requirement.name] = importlib.metadata.version(requirement.name)
        except importlib.metadata.PackageNotFoundError:
            continue
    validate(declarations, installed, default_environment())
    subprocess.run([sys.executable, "-m", "pip", "check"], check=True)
