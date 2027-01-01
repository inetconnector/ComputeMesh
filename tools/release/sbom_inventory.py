"""Extract review inventories from actual ComputeMesh release artifacts.

These functions do not establish completeness or product exploitability.
"""
from __future__ import annotations

import hashlib
import lzma
import re
import struct
import subprocess
import tempfile
import zipfile
from email.parser import BytesParser
from pathlib import Path
from urllib.parse import quote

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def component(name: str, version: str, ecosystem: str, group: str = "") -> dict:
    path = "/".join(quote(part, safe="") for part in (group, name) if part)
    purl = f"pkg:{ecosystem}/{path}@{quote(version, safe='')}"
    result = {"type": "library", "name": name, "version": version,
              "purl": purl, "bom-ref": purl}
    if group:
        result["group"] = group
    return result


def bom(name: str, scope: str, components: list[dict], artifact: Path | None = None) -> dict:
    root = {"type": "application", "name": name}
    properties = [{"name": "audit:status", "value": "preliminary"},
                  {"name": "audit:scope", "value": scope}]
    if artifact:
        root["hashes"] = [{"alg": "SHA-256", "content": digest(artifact)}]
        properties.append({"name": "audit:artifact", "value": artifact.name})
    root["properties"] = properties
    unique = {item["bom-ref"]: item for item in components}
    return {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
            "metadata": {"component": root},
            "components": [unique[key] for key in sorted(unique)]}


def python_metadata(data: bytes) -> dict | None:
    message = BytesParser().parsebytes(data)
    name, version = message.get("Name"), message.get("Version")
    return component(name, version, "pypi") if name and version else None


def windows_inventory(path: Path) -> dict:
    from PyInstaller.archive.readers import CArchiveReader

    archive = CArchiveReader(str(path))
    components = []
    for name in archive.toc:
        if re.search(r"\.dist-info[/\\]METADATA$", name, re.IGNORECASE):
            item = python_metadata(archive.extract(name))
            if item:
                components.append(item)
        elif name.lower().endswith((".dll", ".pyd", ".exe")):
            components.append({"type": "file", "name": name, "bom-ref": f"file:{name}",
                               "hashes": [{"alg": "SHA-256", "content":
                                           hashlib.sha256(archive.extract(name)).hexdigest()}]})
    if not components:
        raise ValueError("No Python distribution metadata found in Windows archive")
    return bom("ComputeMesh Windows", "PyInstaller embedded Python distribution metadata and binary file hashes; other modules require review",
               components, path)


def android_native_inventory(path: Path, include_code: bool = False) -> dict:
    components = []
    with zipfile.ZipFile(path) as archive:
        for entry in archive.infolist():
            native = entry.filename.startswith(("lib/", "base/lib/")) and entry.filename.endswith(".so")
            code = include_code and (entry.filename == "AndroidManifest.xml" or
                                     re.fullmatch(r"classes[0-9]*\.dex", entry.filename))
            if native or code:
                name = entry.filename
                components.append({"type": "file", "name": name, "bom-ref": name,
                                   "hashes": [{"alg": "SHA-256", "content":
                                               hashlib.sha256(archive.read(entry)).hexdigest()}]})
    return bom(path.name, "Selected native and executable archive files; Java dependency versions are not identified by this pass.",
               components, path)


def android_gradle_inventory(report: Path) -> dict:
    text = report.read_text(encoding="utf-8-sig")
    if "FAILED" in text or "releaseRuntimeClasspath -" not in text or "BUILD SUCCESSFUL" not in text:
        raise ValueError("Gradle report is incomplete or failed")
    components = []
    pattern = re.compile(r"^(?:\|    |     )*(?:\+--- |\\--- )([^ ]+)(?: -> ([^ ]+))?")
    for line in text.splitlines():
        # An enforced platform is a version constraint, not a shipped library.
        if "-bom:{strictly " in line:
            continue
        match = pattern.match(line)
        if not match or "(c)" in line:
            continue
        parts = match.group(1).split(":")
        if len(parts) == 2 and match.group(2):
            parts.append(match.group(2))
        if len(parts) != 3:
            raise ValueError(f"Unrecognized Gradle dependency: {line}")
        group, name, version = parts
        version = match.group(2) or version
        if not re.fullmatch(r"[A-Za-z0-9_.+-]+", version):
            raise ValueError(f"Unresolved Gradle version: {line}")
        components.append(component(name, version, "maven", group))
    if not components:
        raise ValueError("No resolved dependencies in Gradle report")
    result = bom("ComputeMesh Android source resolution",
               "Gradle releaseRuntimeClasspath at source checkout; not independently matched to APK/AAB. Constraints excluded.",
               components)
    result["metadata"]["component"]["properties"].append(
        {"name": "audit:gradle-report-normalized-sha256",
         "value": hashlib.sha256(text.encode("utf-8")).hexdigest()})
    return result


def squash_offset(stream) -> int:
    position, overlap = 0, b""
    while position < 256 * 1024 * 1024:
        chunk = stream.read(4 * 1024 * 1024)
        if not chunk:
            break
        data = overlap + chunk
        start = 0
        while (index := data.find(b"hsqs", start)) >= 0:
            header = data[index:index + 96]
            if len(header) == 96 and struct.unpack_from("<HH", header, 28) == (4, 0):
                return position - len(overlap) + index
            start = index + 4
        overlap = data[-95:]
        position += len(chunk)
    raise ValueError("Cannot locate SquashFS superblock")


def nodeos_local_components(fs) -> list[dict]:
    """Inventory locally installed Python metadata and the compiled llama.cpp binary."""
    components = []
    try:
        local_library = fs.get("/usr/local/lib")
    except FileNotFoundError:
        local_library = None
    if local_library is not None:
        for version in local_library.iterdir():
            if not version.is_dir() or not re.fullmatch(r"python3\.\d+", version.name):
                continue
            for package_dir in ("dist-packages", "site-packages"):
                try:
                    directory = fs.get(f"/usr/local/lib/{version.name}/{package_dir}")
                except FileNotFoundError:
                    continue
                for entry in directory.iterdir():
                    if not entry.is_dir() or not entry.name.endswith(".dist-info"):
                        continue
                    metadata = fs.get(
                        f"/usr/local/lib/{version.name}/{package_dir}/{entry.name}/METADATA"
                    )
                    with metadata.open() as stream:
                        item = python_metadata(stream.read())
                    if item is None:
                        raise ValueError(f"Invalid Python metadata: {entry.name}")
                    components.append(item)
    try:
        marker = fs.get("/usr/share/computemesh/llama-cpp-build.txt")
    except FileNotFoundError:
        try:
            fs.get("/usr/local/bin/llama-server")
        except FileNotFoundError:
            return components
        raise ValueError("NodeOS llama-server has no build marker") from None
    with marker.open() as stream:
        fields = dict(line.split("=", 1) for line in stream.read().decode("ascii").splitlines()
                      if "=" in line)
    if not (re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", fields.get("version", ""))
            and re.fullmatch(r"[0-9a-f]{40}", fields.get("commit", ""))):
        raise ValueError("Invalid NodeOS llama.cpp build marker")
    binary = fs.get("/usr/local/bin/llama-server")
    h = hashlib.sha256()
    with binary.open() as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    item = component("llama.cpp", fields["version"], "github", "ggml-org")
    item["type"] = "application"
    item["hashes"] = [{"alg": "SHA-256", "content": h.hexdigest()}]
    item["properties"] = [{"name": "vcs:commit", "value": fields["commit"]},
                          {"name": "computemesh:binary-path", "value": "/usr/local/bin/llama-server"}]
    components.append(item)
    return components


def iso_inventory(path: Path, image: Path, bsdtar: str, work_dir: Path) -> dict[str, dict]:
    from dissect.squashfs import SquashFS

    work_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work_dir) as temporary:
        squash = Path(temporary) / "filesystem.squashfs"
        if Path(bsdtar).stem.lower() == "xorriso":
            subprocess.run(
                [bsdtar, "-osirrox", "on", "-indev", str(path),
                 "-extract", "/live/filesystem.squashfs", str(squash)],
                stdout=subprocess.DEVNULL, check=True,
            )
        else:
            with squash.open("wb") as target:
                subprocess.run([bsdtar, "-xOf", str(path), "live/filesystem.squashfs"],
                               stdout=target, check=True)
        with squash.open("rb") as stream:
            fs = SquashFS(stream)
            status = fs.get("/var/lib/dpkg/status").open().read().decode("utf-8")
            local_components = nodeos_local_components(fs)
        # The compressed disk image must contain the same complete SquashFS.
        h = hashlib.sha256()
        remaining = squash.stat().st_size
        with lzma.open(image, "rb") as stream:
            offset = squash_offset(stream)
            stream.seek(offset)
            while remaining:
                chunk = stream.read(min(1024 * 1024, remaining))
                if not chunk:
                    raise ValueError("Truncated NodeOS image")
                h.update(chunk)
                remaining -= len(chunk)
        if h.hexdigest() != digest(squash):
            raise ValueError("ISO and IMG SquashFS differ")
    components = []
    for paragraph in status.split("\n\n"):
        fields = {}
        for line in paragraph.splitlines():
            if line and not line.startswith((" ", "\t")) and ": " in line:
                key, value = line.split(": ", 1)
                fields[key] = value
        if fields.get("Status") == "install ok installed":
            item = component(fields["Package"], fields["Version"], "deb", "debian")
            source = fields.get("Source", fields["Package"])
            match = re.fullmatch(r"([a-z0-9][a-z0-9+.-]*)(?: \(([^()]+)\))?", source)
            if not match:
                raise ValueError(f"Invalid Debian source package: {source}")
            item["properties"] = [
                {"name": "deb:architecture", "value": fields.get("Architecture", "unknown")},
                {"name": "deb:source-name", "value": match.group(1)},
                {"name": "deb:source-version", "value": match.group(2) or fields["Version"]},
            ]
            components.append(item)
    if not components:
        raise ValueError("No installed Debian packages found in ISO")
    components.extend(local_components)
    scope = ("Installed Debian packages, local Python distribution metadata and the "
             "llama.cpp server build marker and binary in shared SquashFS. "
             "Other non-dpkg software, boot components and other partitions require review.")
    return {"nodeos-iso-debian": bom("ComputeMesh NodeOS ISO", scope, components, path),
            "nodeos-img-debian": bom("ComputeMesh NodeOS IMG", scope, components, image)}


def linux_dependencies(inspect: dict, lock: Path, direct: Path) -> dict:
    environment = {**inspect["environment"], "extra": ""}
    if environment.get("sys_platform") != "linux" or environment.get("platform_machine") != "x86_64":
        raise ValueError("Expected a Linux x86_64 pip inspection")
    locked = {}
    lines = lock.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]*==", line):
            if line.strip() and not line.lstrip().startswith(("#", "--hash=")):
                raise ValueError(f"Unrecognized lock entry: {line}")
            continue
        req = Requirement(line.removesuffix("\\").strip())
        specifiers = list(req.specifier)
        if len(specifiers) != 1 or specifiers[0].operator != "==" or "*" in specifiers[0].version:
            raise ValueError(f"Unpinned lock entry: {req}")
        hashes = []
        for continuation in lines[index + 1:]:
            if not continuation.strip().startswith("--hash="):
                break
            match = re.fullmatch(r"\s*--hash=sha256:([0-9a-f]{64})\s*\\?\s*", continuation)
            if not match:
                raise ValueError(f"Invalid lock hash for {req.name}")
            hashes.append(match.group(1))
        if not hashes:
            raise ValueError(f"Missing SHA-256 lock hashes for {req.name}")
        if req.marker and not req.marker.evaluate(environment):
            continue
        name = canonicalize_name(req.name)
        if name in locked:
            raise ValueError(f"Duplicate applicable lock entry: {name}")
        locked[name] = req
    installed = {}
    for entry in inspect["installed"]:
        metadata = entry["metadata"]
        name = canonicalize_name(metadata["name"])
        if name in installed:
            raise ValueError(f"Duplicate installed distribution: {name}")
        installed[name] = metadata
    if set(installed) - set(locked) != {"pip"} or set(locked) - set(installed):
        raise ValueError("Installed distributions do not match the applicable lock")
    for name, req in locked.items():
        if Version(installed[name]["version"]) not in req.specifier:
            raise ValueError(f"Installed version differs from lock: {name}")

    refs = {name: f"pkg:pypi/{name}@{installed[name]['version']}" for name in locked}
    components, dependencies = [], []
    for name in sorted(locked):
        metadata = installed[name]
        component = {"type": "library", "name": name, "version": metadata["version"],
                     "purl": refs[name], "bom-ref": refs[name]}
        if expression := metadata.get("license_expression"):
            component["licenses"] = [{"expression": expression}]
        components.append(component)
        edges = set()
        for declaration in metadata.get("requires_dist", []):
            req = Requirement(declaration)
            if req.marker and not req.marker.evaluate(environment):
                continue
            child = canonicalize_name(req.name)
            if child not in refs or Version(installed[child]["version"]) not in req.specifier:
                raise ValueError(f"Unresolved installed dependency of {name}: {declaration}")
            edges.add(refs[child])
        dependencies.append({"ref": refs[name], "dependsOn": sorted(edges)})
    roots = set()
    for line in direct.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            req = Requirement(line)
            if req.marker and not req.marker.evaluate(environment):
                continue
            name = canonicalize_name(req.name)
            if name not in refs or Version(installed[name]["version"]) not in req.specifier:
                raise ValueError(f"Direct requirement not satisfied: {line}")
            roots.add(refs[name])
    root_ref = "computemesh-linux-runtime"
    dependencies.insert(0, {"ref": root_ref, "dependsOn": sorted(roots)})
    root = {"type": "application", "name": "ComputeMesh Linux runtime environment",
            "bom-ref": root_ref, "properties": [
                {"name": "audit:status", "value": "preliminary-local-environment"},
                {"name": "audit:scope", "value": "Installed locked Python distributions on Linux x86_64. "
                 "Excludes OS, Python interpreter, pip and native library internals."},
                {"name": "audit:python", "value": environment["python_full_version"]},
                {"name": "audit:lock-sha256", "value": hashlib.sha256(
                    lock.read_text(encoding="utf-8").encode()).hexdigest()},
            ]}
    return {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
            "metadata": {"component": root}, "components": components, "dependencies": dependencies}
