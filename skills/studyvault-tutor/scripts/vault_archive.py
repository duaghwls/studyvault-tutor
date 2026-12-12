"""Stage a supplied ZIP or export the text files of a StudyVault."""

import argparse
import os
from pathlib import Path
import re
import shutil
import stat
import sys
from tempfile import TemporaryDirectory
from unicodedata import normalize
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

from progress import read_json, validate_state, vault_lock


STATE = "_studyvault/progress.json"
DASHBOARD = "00-Dashboard/Learning-Progress.md"
ENTRY_LIMIT = 10_000
SIZE_LIMIT = 100 * 1024 * 1024
WINDOWS_RESERVED = re.compile(
    r"(?:con|conin\$|conout\$|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³]) *(?:\.|$)", re.I
)


def portable_parts(name):
    parts = name.removesuffix("/").split("/")
    for part in parts:
        if (
            not part
            or part in {".", ".."}
            or part.endswith((" ", "."))
            or any(char in '\\:<>"|?*' or ord(char) < 32 for char in part)
            or WINDOWS_RESERVED.match(part)
        ):
            raise ValueError(f"Unsafe or nonportable archive path: {name!r}")
    return parts


def extraction_plan(entries):
    if len(entries) > ENTRY_LIMIT or sum(entry.file_size for entry in entries) > SIZE_LIMIT:
        raise ValueError("ZIP exceeds 10,000 entries or 100 MiB expanded. Split the input.")

    plan = []
    paths = {}
    explicit = set()
    for entry in entries:
        parts = portable_parts(entry.orig_filename)
        kind = stat.S_IFMT(entry.external_attr >> 16)
        expected_kind = stat.S_IFDIR if entry.is_dir() else stat.S_IFREG
        if kind not in (0, expected_kind) or entry.flag_bits & 1:
            raise ValueError(f"ZIP entry must be a regular file or directory: {entry.filename!r}")

        for length in range(1, len(parts) + 1):
            path = tuple(parts[:length])
            key = tuple(normalize("NFC", part).casefold() for part in path)
            is_dir = length < len(parts) or entry.is_dir()
            if paths.setdefault(key, (path, is_dir)) != (path, is_dir):
                raise ValueError(f"Colliding archive paths: {entry.filename!r}")
        if key in explicit:
            raise ValueError(f"Duplicate archive entry: {entry.filename!r}")
        explicit.add(key)
        plan.append((entry, parts))
    return plan


def extract(source, target):
    target = target.resolve()
    with ZipFile(source) as archive:
        plan = extraction_plan(archive.infolist())
        target.mkdir()
        try:
            for entry, parts in plan:
                path = target.joinpath(*parts)
                if entry.is_dir():
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(entry) as original, path.open("xb") as staged:
                        shutil.copyfileobj(original, staged)
        except Exception:
            shutil.rmtree(target)
            raise


def is_link(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def vault_files(root):
    if is_link(root) or not root.is_dir():
        raise ValueError("Provide a physical vault directory.")

    files = {}
    for directory, subdirs, filenames in os.walk(root):
        current = Path(directory)
        subdirs[:] = sorted(
            name for name in subdirs if not name.startswith(".") and not is_link(current / name)
        )
        for name in sorted(filenames):
            path = current / name
            relative = path.relative_to(root).as_posix()
            if name.startswith(".") or is_link(path) or not stat.S_ISREG(path.stat().st_mode):
                continue
            if path.suffix.lower() == ".md" or relative == STATE:
                portable_parts(relative)
                files[relative] = path

    missing = {STATE, DASHBOARD} - files.keys()
    if missing:
        raise ValueError(f"Missing vault files: {', '.join(sorted(missing))}")
    return files


def pack(root, output):
    if output.resolve().is_relative_to(root.resolve()):
        raise ValueError("Save the ZIP outside the vault directory.")
    with vault_lock(root.resolve()), TemporaryDirectory(dir=output.parent) as temporary:
        files = vault_files(root)
        state = validate_state(read_json(files[STATE]))
        missing_notes = sorted({concept["note"] for concept in state["concepts"].values()} - files.keys())
        if missing_notes:
            raise ValueError(f"Missing indexed notes: {', '.join(missing_notes)}")
        staged = Path(temporary) / "vault.zip"
        with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
            for relative, path in sorted(files.items()):
                archive.write(path, f"StudyVault/{relative}")
        with ZipFile(staged) as archive:
            extraction_plan(archive.infolist())
        # Reserve this filename without overwriting another export.
        output.open("xb").close()
        try:
            os.replace(staged, output)
        except OSError:
            output.unlink()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    unpacker = commands.add_parser("extract", help="extract a ZIP to a new directory")
    unpacker.add_argument("source", type=Path)
    unpacker.add_argument("target", type=Path)
    packer = commands.add_parser("pack", help="create a new portable StudyVault ZIP")
    packer.add_argument("vault", type=Path)
    packer.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "extract":
            extract(args.source, args.target)
        else:
            pack(args.vault, args.output)
    except (BadZipFile, OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
