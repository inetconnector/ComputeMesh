"""Verify release dependency checks without invoking a Windows build."""
from pathlib import Path

import pytest
from packaging.markers import default_environment
from packaging.requirements import Requirement

from deploy.windows.check_build_environment import imagemath_locations, metadata_packages, validate


def test_dependency_versions_are_enforced():
    declarations = [Requirement("cryptography>=50,<51"), Requirement("qrcode==8.2")]
    installed = {"cryptography": "50.0.2", "qrcode": "8.2"}
    validate(declarations, installed, default_environment())
    with pytest.raises(RuntimeError, match="cryptography"):
        validate(declarations, {**installed, "cryptography": "45.0.7"}, default_environment())
    with pytest.raises(RuntimeError, match="qrcode"):
        validate(declarations, {"cryptography": "50.0.2"}, default_environment())


def test_windows_metadata_includes_runtime_and_excludes_build_tool():
    root = Path(__file__).resolve().parents[3]
    environment = {**default_environment(), "sys_platform": "win32", "os_name": "nt",
                   "platform_system": "Windows"}
    packages = metadata_packages(root, environment)
    assert {"cryptography", "webauthn", "stripe", "qrcode", "pywin32", "pystray", "tzdata"} <= set(packages)
    assert "pyinstaller" not in packages
    linux = {**environment, "sys_platform": "linux", "os_name": "posix", "platform_system": "Linux"}
    assert "tzdata" not in metadata_packages(root, linux)


def test_imagemath_locations_detect_python_and_native_code():
    assert imagemath_locations(["PIL.Image", "PIL.ImageMath"], [r"PIL\_imagingmath.pyd"]) == [
        r"archive:PIL\_imagingmath.pyd", "pyz:PIL.ImageMath",
    ]
    assert imagemath_locations(["PIL.Image"], ["PIL/_imaging.pyd"]) == []
