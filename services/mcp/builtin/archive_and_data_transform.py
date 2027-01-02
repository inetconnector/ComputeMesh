# SPDX-License-Identifier: Apache-2.0
"""Hardened Archive & Structured Data Transformation Tool Suite for ComputeMesh MCP.

Enforces strict workspace confinement, blocks Zip-Slip / Tar-Slip path traversal,
rejects symlinks/hardlinks/special device nodes inside archives, and caps
extracted file counts and actual streamed uncompressed bytes to prevent Zip-Bombs.
"""

from __future__ import annotations

import csv
import io
import json
import os
import stat
import tarfile
import zipfile
from typing import Any

MAX_ARCHIVE_FILES = 1000
DEFAULT_MAX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024  # 100 MiB
MAX_STRUCTURED_SOURCE_BYTES = 50 * 1024 * 1024  # 50 MiB
_STREAM_CHUNK_SIZE = 65536


class ArchiveSecurityError(ValueError):
    """Raised when an archive member or target path violates confinement or size limits."""


def _resolve_confined_path(root: str, user_path: str, *, label: str) -> str:
    """Resolve ``user_path`` strictly inside ``root``, rejecting traversal and symlink escapes."""
    raw = str(user_path or "").strip()
    if not raw or "\x00" in raw:
        raise ArchiveSecurityError(f"Ungültiger {label}-Pfad.")
    real_root = os.path.realpath(os.path.abspath(root))
    candidate = os.path.abspath(raw) if os.path.isabs(raw) else os.path.abspath(os.path.join(real_root, raw))
    real_candidate = os.path.realpath(candidate)
    try:
        common = os.path.commonpath([real_root, real_candidate])
    except ValueError as exc:
        raise ArchiveSecurityError(f"Pfad '{user_path}' verlässt den zulässigen Workspace.") from exc
    if common != real_root:
        raise ArchiveSecurityError(f"Pfad '{user_path}' verlässt den zulässigen Workspace.")
    return real_candidate


def _validate_archive_member_destination(target_dir: str, member_name: str) -> str:
    """Validate an archive entry name and return its strictly confined destination path."""
    if not member_name or "\x00" in member_name:
        raise ArchiveSecurityError("Archiv-Eintrag mit ungültigem oder leerem Namen abgelehnt.")

    normalized = member_name.replace("\\", "/")
    drive, _ = os.path.splitdrive(member_name)
    if drive or normalized.startswith(("/", "//")):
        raise ArchiveSecurityError(f"Absoluter Archiv-Pfad '{member_name}' ist nicht zulässig.")

    parts = [part for part in normalized.split("/") if part and part != "."]
    if not parts or any(part == ".." for part in parts):
        raise ArchiveSecurityError(f"Pfad-Traversal in Archiv-Eintrag '{member_name}' blockiert.")

    real_target = os.path.realpath(os.path.abspath(target_dir))
    dest = os.path.realpath(os.path.join(real_target, *parts))
    try:
        common = os.path.commonpath([real_target, dest])
    except ValueError as exc:
        raise ArchiveSecurityError(f"Archiv-Eintrag '{member_name}' verlässt Zielverzeichnis.") from exc
    if common != real_target or dest == real_target:
        raise ArchiveSecurityError(f"Archiv-Eintrag '{member_name}' verlässt Zielverzeichnis.")
    return dest


def _safe_extract_zip(
    zf: zipfile.ZipFile,
    target_dir: str,
    *,
    list_only: bool,
    max_files: int,
    max_uncompressed_bytes: int,
) -> tuple[list[dict[str, Any]], int]:
    inventory: list[dict[str, Any]] = []
    declared_total = 0
    validated_entries: list[tuple[zipfile.ZipInfo, str]] = []

    for info in zf.infolist():
        unix_mode = info.external_attr >> 16
        if stat.S_ISLNK(unix_mode):
            raise ArchiveSecurityError(f"Symlink-Eintrag '{info.filename}' im ZIP-Archiv ist nicht zulässig.")
        if info.is_dir():
            continue
        if len(validated_entries) >= max_files:
            raise ArchiveSecurityError(f"Archiv überschreitet das maximale Dateilimit ({max_files}).")
        dest_path = _validate_archive_member_destination(target_dir, info.filename)
        if info.file_size < 0:
            raise ArchiveSecurityError(f"Ungültige Dateigröße für '{info.filename}'.")
        declared_total += info.file_size
        if declared_total > max_uncompressed_bytes:
            raise ArchiveSecurityError(
                f"Archiv überschreitet das maximale Dekompressionslimit ({max_uncompressed_bytes} Bytes)."
            )
        ext = os.path.splitext(info.filename)[1].lower()
        inventory.append(
            {
                "filename": info.filename,
                "size_bytes": info.file_size,
                "extension": ext,
                "compressed_size": info.compress_size,
            }
        )
        validated_entries.append((info, dest_path))

    if list_only:
        return inventory, declared_total

    os.makedirs(target_dir, exist_ok=True)
    actual_total = 0
    for info, dest_path in validated_entries:
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with zf.open(info, "r") as src, open(dest_path, "wb") as dst:
            while True:
                chunk = src.read(_STREAM_CHUNK_SIZE)
                if not chunk:
                    break
                actual_total += len(chunk)
                if actual_total > max_uncompressed_bytes:
                    dst.close()
                    try:
                        os.remove(dest_path)
                    except OSError:
                        pass
                    raise ArchiveSecurityError(
                        f"Dekompression überschreitet das maximale Byte-Limit ({max_uncompressed_bytes} Bytes)."
                    )
                dst.write(chunk)

    return inventory, actual_total


def _safe_extract_tar(
    tf: tarfile.TarFile,
    target_dir: str,
    *,
    list_only: bool,
    max_files: int,
    max_uncompressed_bytes: int,
) -> tuple[list[dict[str, Any]], int]:
    inventory: list[dict[str, Any]] = []
    declared_total = 0
    validated_members: list[tuple[tarfile.TarInfo, str]] = []

    for member in tf.getmembers():
        if member.issym() or member.islnk():
            raise ArchiveSecurityError(f"Link-Eintrag '{member.name}' im TAR-Archiv ist nicht zulässig.")
        if member.isdev() or member.ischr() or member.isblk() or member.isfifo():
            raise ArchiveSecurityError(f"Spezialdatei '{member.name}' im TAR-Archiv ist nicht zulässig.")
        if member.isdir():
            continue
        if not member.isreg():
            raise ArchiveSecurityError(f"Nicht unterstützter TAR-Eintragstyp für '{member.name}'.")
        if len(validated_members) >= max_files:
            raise ArchiveSecurityError(f"Archiv überschreitet das maximale Dateilimit ({max_files}).")
        dest_path = _validate_archive_member_destination(target_dir, member.name)
        if member.size < 0:
            raise ArchiveSecurityError(f"Ungültige Dateigröße für '{member.name}'.")
        declared_total += member.size
        if declared_total > max_uncompressed_bytes:
            raise ArchiveSecurityError(
                f"Archiv überschreitet das maximale Dekompressionslimit ({max_uncompressed_bytes} Bytes)."
            )
        ext = os.path.splitext(member.name)[1].lower()
        inventory.append(
            {
                "filename": member.name,
                "size_bytes": member.size,
                "extension": ext,
            }
        )
        validated_members.append((member, dest_path))

    if list_only:
        return inventory, declared_total

    os.makedirs(target_dir, exist_ok=True)
    actual_total = 0
    for member, dest_path in validated_members:
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        extracted = tf.extractfile(member)
        if extracted is None:
            continue
        with extracted as src, open(dest_path, "wb") as dst:
            while True:
                chunk = src.read(_STREAM_CHUNK_SIZE)
                if not chunk:
                    break
                actual_total += len(chunk)
                if actual_total > max_uncompressed_bytes:
                    dst.close()
                    try:
                        os.remove(dest_path)
                    except OSError:
                        pass
                    raise ArchiveSecurityError(
                        f"Dekompression überschreitet das maximale Byte-Limit ({max_uncompressed_bytes} Bytes)."
                    )
                dst.write(chunk)

    return inventory, actual_total


def unpack_archive(
    archive_path: str,
    extract_to: str | None = None,
    list_only: bool = False,
    workspace_root: str | None = None,
    *,
    max_files: int = MAX_ARCHIVE_FILES,
    max_uncompressed_bytes: int = DEFAULT_MAX_UNCOMPRESSED_BYTES,
) -> dict[str, Any]:
    """Unpacks ZIP, TAR, TAR.GZ, TAR.BZ2, or GEDZIP archives safely within workspace_root."""
    root = os.path.realpath(os.path.abspath(workspace_root or "."))
    try:
        abs_archive = _resolve_confined_path(root, archive_path, label="Archiv")
        if not os.path.isfile(abs_archive):
            return {"error": f"Archivdatei '{archive_path}' existiert nicht.", "success": False}

        if extract_to:
            target_dir = _resolve_confined_path(root, extract_to, label="Zielverzeichnis")
        else:
            target_dir = _resolve_confined_path(root, os.path.splitext(abs_archive)[0], label="Zielverzeichnis")

        safe_max_files = max(1, min(MAX_ARCHIVE_FILES, int(max_files)))
        safe_max_bytes = max(1024, min(DEFAULT_MAX_UNCOMPRESSED_BYTES, int(max_uncompressed_bytes)))

        if zipfile.is_zipfile(abs_archive) or abs_archive.lower().endswith((".zip", ".gedzip")):
            with zipfile.ZipFile(abs_archive, "r") as zf:
                inventory, total_size = _safe_extract_zip(
                    zf,
                    target_dir,
                    list_only=list_only,
                    max_files=safe_max_files,
                    max_uncompressed_bytes=safe_max_bytes,
                )
        elif tarfile.is_tarfile(abs_archive) or abs_archive.lower().endswith((".tar", ".tar.gz", ".tgz", ".tar.bz2")):
            with tarfile.open(abs_archive, "r:*") as tf:
                inventory, total_size = _safe_extract_tar(
                    tf,
                    target_dir,
                    list_only=list_only,
                    max_files=safe_max_files,
                    max_uncompressed_bytes=safe_max_bytes,
                )
        else:
            return {"error": f"Nicht unterstütztes Archivformat für '{archive_path}'.", "success": False}
    except (
        ArchiveSecurityError,
        tarfile.TarError,
        zipfile.BadZipFile,
        ImportError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        RuntimeError,
    ) as exc:
        return {"error": f"Fehler beim Entpacken von '{archive_path}': {exc!s}", "success": False}

    return {
        "success": True,
        "archive_path": os.path.relpath(abs_archive, root),
        "extracted_to": os.path.relpath(target_dir, root) if not list_only else None,
        "total_files": len(inventory),
        "total_uncompressed_bytes": total_size,
        "inventory": inventory,
    }


def create_archive(
    output_path: str,
    input_paths: list[str],
    archive_type: str = "zip",
    workspace_root: str | None = None,
) -> dict[str, Any]:
    """Packs workspace-confined files or directories into a ZIP, GEDZIP, or TAR.GZ archive."""
    root = os.path.realpath(os.path.abspath(workspace_root or "."))
    arch_type = str(archive_type or "zip").lower()
    packed_count = 0

    try:
        abs_output = _resolve_confined_path(root, output_path, label="Ausgabearchiv")
        resolved_inputs = [_resolve_confined_path(root, inp, label="Eingabepfad") for inp in input_paths]
        os.makedirs(os.path.dirname(abs_output), exist_ok=True)

        if arch_type in ("zip", "gedzip"):
            with zipfile.ZipFile(abs_output, "w", zipfile.ZIP_DEFLATED) as zf:
                for abs_inp in resolved_inputs:
                    if os.path.isdir(abs_inp):
                        for dirpath, _, filenames in os.walk(abs_inp):
                            for fn in filenames:
                                fpath = _resolve_confined_path(root, os.path.join(dirpath, fn), label="Archivdatei")
                                arcname = os.path.relpath(fpath, os.path.dirname(abs_inp))
                                zf.write(fpath, arcname)
                                packed_count += 1
                    elif os.path.isfile(abs_inp):
                        zf.write(abs_inp, os.path.basename(abs_inp))
                        packed_count += 1
        elif arch_type in ("tar", "tar.gz", "tgz"):
            mode = "w:gz" if "gz" in arch_type or arch_type == "tgz" else "w"
            with tarfile.open(abs_output, mode) as tf:
                for abs_inp in resolved_inputs:
                    if os.path.exists(abs_inp):
                        tf.add(abs_inp, arcname=os.path.basename(abs_inp))
                        packed_count += 1
        else:
            return {"error": f"Nicht unterstützter Archivtyp '{archive_type}'.", "success": False}
    except (
        ArchiveSecurityError,
        tarfile.TarError,
        zipfile.BadZipFile,
        ImportError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        RuntimeError,
    ) as exc:
        return {"error": f"Fehler beim Erstellen des Archivs '{output_path}': {exc!s}", "success": False}

    return {
        "success": True,
        "output_path": os.path.relpath(abs_output, root),
        "archive_size_bytes": os.path.getsize(abs_output),
        "total_items_packed": packed_count,
    }


def convert_structured_data(
    source_path: str,
    target_format: str = "json",
    output_path: str | None = None,
    workspace_root: str | None = None,
) -> dict[str, Any]:
    """Converts structured data between CSV, TSV, JSON, Markdown tables, and text lines inside workspace_root."""
    root = os.path.realpath(os.path.abspath(workspace_root or "."))
    fmt = str(target_format or "json").lower()

    try:
        abs_source = _resolve_confined_path(root, source_path, label="Quelldatei")
        if not os.path.isfile(abs_source):
            return {"error": f"Quelldatei '{source_path}' nicht gefunden.", "success": False}
        if os.path.getsize(abs_source) > MAX_STRUCTURED_SOURCE_BYTES:
            return {
                "error": f"Quelldatei '{source_path}' überschreitet das Größenlimit ({MAX_STRUCTURED_SOURCE_BYTES} Bytes).",
                "success": False,
            }

        with open(abs_source, encoding="utf-8", errors="replace") as f:
            content = f.read()

        rows: list[dict[str, Any]] = []
        if abs_source.endswith(".json"):
            loaded = json.loads(content)
            rows = loaded if isinstance(loaded, list) else [loaded]
        elif abs_source.endswith((".csv", ".tsv")):
            delimiter = "\t" if abs_source.endswith(".tsv") else ","
            reader = csv.DictReader(io.StringIO(content), delimiter=delimiter)
            rows = list(reader)
        else:
            rows = [{"line_number": i + 1, "text": line} for i, line in enumerate(content.splitlines()) if line.strip()]

        target_content = ""
        if fmt == "json":
            target_content = json.dumps(rows, indent=2, ensure_ascii=False)
        elif fmt in ("csv", "tsv"):
            if rows and isinstance(rows[0], dict):
                fieldnames = list(rows[0].keys())
                out_io = io.StringIO()
                delim = "\t" if fmt == "tsv" else ","
                writer = csv.DictWriter(out_io, fieldnames=fieldnames, delimiter=delim)
                writer.writeheader()
                writer.writerows(rows)
                target_content = out_io.getvalue()
        elif fmt in ("markdown", "md"):
            if rows and isinstance(rows[0], dict):
                keys = list(rows[0].keys())
                header = "| " + " | ".join(keys) + " |"
                separator = "| " + " | ".join(["---"] * len(keys)) + " |"
                md_lines = [header, separator]
                for r in rows:
                    md_lines.append("| " + " | ".join(str(r.get(k, "")) for k in keys) + " |")
                target_content = "\n".join(md_lines)
        else:
            return {"error": f"Nicht unterstütztes Zielformat '{target_format}'.", "success": False}

        if output_path:
            abs_target = _resolve_confined_path(root, output_path, label="Zieldatei")
            os.makedirs(os.path.dirname(abs_target), exist_ok=True)
            with open(abs_target, "w", encoding="utf-8") as f:
                f.write(target_content)
            return {
                "success": True,
                "output_path": os.path.relpath(abs_target, root),
                "total_records": len(rows),
                "target_format": fmt,
            }

        return {
            "success": True,
            "total_records": len(rows),
            "target_format": fmt,
            "content_preview": target_content[:3000],
        }
    except (
        ArchiveSecurityError,
        tarfile.TarError,
        zipfile.BadZipFile,
        ImportError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        IndexError,
        RuntimeError,
    ) as exc:
        return {"error": f"Fehler bei der Datenkonvertierung: {exc!s}", "success": False}
