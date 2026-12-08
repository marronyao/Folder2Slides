"""Check saved PPTX structure, editable text, and internal image relationships."""
import argparse
import json
from pathlib import Path
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main", "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}


def validate(file: Path, expected_slides: int | None = None) -> dict:
    with zipfile.ZipFile(file) as package:
        corrupt = package.testzip()
        if corrupt:
            raise ValueError(f"Corrupt ZIP member: {corrupt}")
        names = set(package.namelist())
        for required in ("[Content_Types].xml", "ppt/presentation.xml", "_rels/.rels"):
            if required not in names:
                raise ValueError(f"Missing required member: {required}")
        for name in names:
            if name.endswith((".xml", ".rels")):
                ET.fromstring(package.read(name))
        slides = sorted(n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        if not slides or (expected_slides is not None and len(slides) != expected_slides):
            raise ValueError("Unexpected slide count.")
        counts = []
        for name in slides:
            tree = ET.fromstring(package.read(name))
            count = len(tree.findall(".//p:sp//a:t", NS))
            if not count:
                raise ValueError(f"Slide has no native editable text: {name}")
            counts.append(count)
        for name in names:
            if not name.endswith(".rels"):
                continue
            base = posixpath.dirname(posixpath.dirname(name))
            for rel in ET.fromstring(package.read(name)):
                if rel.attrib.get("TargetMode") == "External":
                    continue
                target = rel.attrib.get("Target", "")
                resolved = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(base, target))
                if resolved not in names:
                    raise ValueError(f"Broken internal relationship: {name} -> {target}")
        return {"file": str(file.resolve()), "slides": len(slides), "editable_text_runs": sum(counts), "visual_validation": "not_performed_by_this_script"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--expected-slides", type=int)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(args.file, args.expected_slides)))
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
