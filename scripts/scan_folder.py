"""Inventory chapter folders and extract reading copies without modifying sources."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

SUPPORTED = {".txt", ".md", ".markdown", ".pdf", ".png", ".jpg", ".jpeg", ".svg", ".tif", ".tiff"}
TEXT = {".txt", ".md", ".markdown"}
ORDER = re.compile(r"^(?:(?:slides?|chapter|section|module)[ _-]*)?(\d+)(?:[ _-]+.*)?$", re.I)
BRIEFS = {stem + suffix for stem in ("requirements", "instructions", "brief", "readme") for suffix in TEXT}


def chapter_number(name: str) -> int | None:
    match = ORDER.fullmatch(name)
    return int(match.group(1)) if match else None


def linked(path: Path) -> bool:
    # The reparse flag also covers junctions on Python versions before 3.12.
    try:
        attributes = getattr(path.lstat(), "st_file_attributes", 0)
    except FileNotFoundError:
        return False
    return path.is_symlink() or bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def read_text(path: Path) -> tuple[str, str]:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16"), "utf-16"
    for encoding in ("utf-8-sig", "gb18030", "cp1252"):
        try:
            return data.decode(encoding), encoding
        except UnicodeDecodeError:
            pass
    raise ValueError("Cannot decode text; save it as UTF-8.")


def select_instructions(files: list[Path], scope: Path) -> list[Path]:
    immediate = [p for p in files if p.parent == scope]
    named = [p for p in immediate if p.name.lower() in BRIEFS]
    if named:
        return named
    txt = [p for p in immediate if p.suffix.lower() == ".txt"]
    return txt if len(txt) == 1 else []


def collect(scope: Path, recursive: bool, root: Path, warnings: list[str], ignored: list[str]) -> list[Path]:
    found = []
    def report_error(error: OSError) -> None:
        warnings.append(f"Could not enumerate directory {error.filename}: {error.strerror}")

    for current, dirs, names in os.walk(scope, followlinks=False, onerror=report_error):
        keep = []
        for name in sorted(dirs):
            item = Path(current) / name
            if linked(item):
                warnings.append(f"Skipped linked directory: {item.relative_to(root).as_posix()}")
            elif name.startswith(".") or name in {"node_modules", "__pycache__"}:
                ignored.append(item.relative_to(root).as_posix() + "/")
            elif recursive:
                keep.append(name)
        dirs[:] = keep
        for name in sorted(names):
            item = Path(current) / name
            relative = item.relative_to(root).as_posix()
            if linked(item):
                warnings.append(f"Skipped linked file: {relative}")
            elif item.suffix.lower() in SUPPORTED:
                found.append(item)
            else:
                ignored.append(relative)
    return found


def scan(root: Path, designated: str | None = None) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("The working path must be a directory.")
    warnings: list[str] = []
    ignored: list[str] = []
    chapters = []
    seen = {}
    for child in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
        if linked(child):
            if child.is_dir():
                warnings.append(f"Skipped linked directory: {child.name}")
            continue
        if not child.is_dir() or child.name.startswith("."):
            continue
        number = chapter_number(child.name)
        if number is None:
            ignored.append(child.name + "/")
            continue
        if number in seen:
            raise ValueError(f"Duplicate chapter number {number}: {seen[number]!r} and {child.name!r}.")
        seen[number] = child.name
        chapters.append({"order": number, "folder": child.name, "path": child})
    chapters.sort(key=lambda c: c["order"])
    if not chapters:
        raise ValueError("No numbered chapter folders found. Use names such as 1, Slide_2, or Chapter-3.")
    build = root / ".folder2slides"
    if linked(build):
        raise ValueError("The build directory must not be a symlink or junction.")
    build.mkdir(exist_ok=True)
    extracted = build / "extracted"
    if linked(extracted):
        raise ValueError("The extraction directory must not be a symlink or junction.")
    extracted.mkdir(exist_ok=True)

    def inventory(files: list[Path], instructions: list[Path]) -> list[dict]:
        records = []
        for item in files:
            relative = item.relative_to(root).as_posix()
            record = {"path": relative, "type": item.suffix.lower()[1:], "role": "instructions" if item in instructions else "material", "bytes": item.stat().st_size}
            try:
                content = None
                if item.suffix.lower() in TEXT:
                    content, encoding = read_text(item)
                    record["encoding"] = encoding
                    if encoding not in {"utf-8-sig", "utf-16"}:
                        warnings.append(f"Legacy encoding {encoding}; verify extracted text: {relative}")
                elif item.suffix.lower() == ".pdf":
                    try:
                        from pypdf import PdfReader
                    except ImportError as exc:
                        raise RuntimeError("Install pypdf to extract PDF text.") from exc
                    reader = PdfReader(item)
                    pages = []
                    for index, page in enumerate(reader.pages, 1):
                        text = page.extract_text() or ""
                        if not text.strip():
                            warnings.append(f"PDF page has no extracted text; inspect/OCR: {relative}, page {index}")
                        pages.append(f"\n--- Page {index} ---\n{text}")
                    content = "\n".join(pages)
                    record["pages"] = len(pages)
                if content is not None:
                    digest = hashlib.sha256(relative.encode("utf-8")).hexdigest()[:20]
                    target = extracted / f"{digest}.txt"
                    if linked(target):
                        raise ValueError("Refusing a linked extraction target.")
                    target.write_text(f"Source: {relative}\n\n{content}", encoding="utf-8")
                    record["reading_copy"] = target.relative_to(root).as_posix()
                record["status"] = "extracted" if content is not None else "visual_inspection_required"
            except Exception as exc:
                record["status"] = "error"
                record["error"] = str(exc)
                warnings.append(f"Could not extract {relative}: {exc}")
            records.append(record)
        return records

    root_files = collect(root, False, root, warnings, ignored)
    global_instructions = select_instructions(root_files, root)
    if designated:
        explicit = (root / designated).resolve(strict=True)
        if explicit.parent != root or explicit not in root_files or explicit.suffix.lower() not in TEXT:
            raise ValueError("Global instructions must be a supported text file directly inside the working folder.")
        global_instructions = [explicit]
    result = {"schema_version": 1, "root": str(root), "global_instructions": [p.relative_to(root).as_posix() for p in global_instructions], "shared_files": inventory(root_files, global_instructions), "chapters": [], "warnings": warnings, "ignored": ignored}
    for chapter in chapters:
        folder = chapter.pop("path")
        files = collect(folder, True, root, warnings, ignored)
        instructions = select_instructions(files, folder)
        chapter["instructions"] = [p.relative_to(root).as_posix() for p in instructions]
        chapter["files"] = inventory(files, instructions)
        if not files:
            warnings.append(f"Chapter has no supported material: {chapter['folder']}")
        result["chapters"].append(chapter)
    manifest = build / "manifest.json"
    if linked(manifest):
        raise ValueError("Refusing a linked manifest target.")
    manifest.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--global-instructions")
    args = parser.parse_args()
    try:
        result = scan(args.root, args.global_instructions)
        print(json.dumps({"manifest": str(Path(result["root"]) / ".folder2slides" / "manifest.json"), "chapters": len(result["chapters"]), "warnings": result["warnings"]}, ensure_ascii=True))
        return 0
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
