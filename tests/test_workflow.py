"""Behavioral tests for chapter discovery and real PowerPoint output."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from scan_folder import chapter_number, scan
from validate_pptx import validate


class ScannerTests(unittest.TestCase):
    def test_numeric_order_and_supported_names(self):
        for name, expected in [("1", 1), ("01", 1), ("Slide_2", 2), ("SLIDE 10", 10), ("Chapter-3 Background", 3), ("module_4", 4), ("Section 5", 5), ("slides6", 6)]:
            self.assertEqual(chapter_number(name), expected)
        for name in ["experiment_2", "1.5", "Slide_2x", "output", "-1"]:
            self.assertIsNone(chapter_number(name))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["Slide_10", "2", "Chapter_1"]:
                (root / name).mkdir()
            self.assertEqual([x["order"] for x in scan(root)["chapters"]], [1, 2, 10])

    def test_duplicate_order_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "1").mkdir()
            (root / "Slide_01").mkdir()
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                scan(root)

    def test_instruction_selection_and_nested_material(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "1" / "nested").mkdir(parents=True)
            (root / "overall.txt").write_text("Global brief", encoding="utf-8")
            (root / "1" / "notes.txt").write_text("Chapter brief", encoding="utf-16")
            (root / "1" / "nested" / "source.MD").write_text("Evidence", encoding="utf-8")
            (root / "1" / "unsupported.docx").write_bytes(b"not supported")
            result = scan(root)
            self.assertEqual(result["global_instructions"], ["overall.txt"])
            self.assertEqual(result["chapters"][0]["instructions"], ["1/notes.txt"])
            self.assertEqual(len(result["chapters"][0]["files"]), 2)
            self.assertIn("1/unsupported.docx", result["ignored"])
            self.assertTrue(all(x["status"] == "extracted" for x in result["chapters"][0]["files"]))

    def test_multiple_unnamed_text_files_are_materials(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "1").mkdir()
            for name in ["a.txt", "b.txt"]:
                (root / name).write_text(name, encoding="utf-8")
            self.assertEqual(scan(root)["global_instructions"], [])
            self.assertEqual(scan(root, "b.txt")["global_instructions"], ["b.txt"])

    def test_no_chapters_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "No numbered"):
                scan(Path(tmp))


@unittest.skipUnless((REPO / "node_modules" / "pptxgenjs").exists(), "Install Node dependencies for integration tests.")
class RenderTests(unittest.TestCase):
    def invoke(self, root, filename="presentation.pptx"):
        return subprocess.run(["node", str(REPO / "scripts" / "render_deck.mjs"), "--root", str(root), "--plan", str(root / ".folder2slides" / "plan.json"), "--output-name", filename], capture_output=True, text=True, encoding="utf-8")

    def test_end_to_end_and_rejections(self):
        with tempfile.TemporaryDirectory(prefix="folder2slides ") as tmp:
            root = Path(tmp) / "Project \u6d4b\u8bd5 with spaces"
            for folder in ["1", "Slide_2", "Chapter-10 Discussion"]:
                (root / folder).mkdir(parents=True)
                (root / folder / "requirements.txt").write_text("Summarize the supplied evidence.", encoding="utf-8")
            svg = root / "Slide_2" / "figure.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect width="400" height="200" fill="green"/><text x="20" y="100" fill="white">Evidence</text></svg>', encoding="utf-8")
            from PIL import Image
            image = Image.new("RGB", (320, 200), "navy")
            for ext in ["png", "jpg", "jpeg"]:
                image.save(root / "Slide_2" / f"figure.{ext}")
            image.save(root / "Slide_2" / "frames.tiff", save_all=True, append_images=[Image.new("RGB", (320, 200), "green")])
            pdf_available = importlib.util.find_spec("pypdf") is not None
            if pdf_available:
                from pypdf import PdfWriter
                from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
                writer = PdfWriter()
                page = writer.add_blank_page(width=400, height=300)
                font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
                page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
                stream = DecodedStreamObject()
                stream.set_data(b"BT /F1 14 Tf 30 200 Td (Verified PDF evidence) Tj ET")
                page[NameObject("/Contents")] = writer._add_object(stream)
                writer.add_blank_page(width=400, height=300)
                writer.write(root / "1" / "paper.pdf")
            before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
            result = scan(root)
            if pdf_available:
                pdf_record = next(x for x in result["chapters"][0]["files"] if x["type"] == "pdf")
                self.assertEqual(pdf_record["pages"], 2)
                self.assertIn("Verified PDF evidence", (root / pdf_record["reading_copy"]).read_text(encoding="utf-8"))
                self.assertTrue(any("page 2" in x for x in result["warnings"]))
            plan = {"title": "Integration test", "slides": [
                {"layout": "cover", "title": "Integration test", "subtitle": "Local editable PowerPoint"},
                {"layout": "section", "chapter": "1", "title": "Background"},
                {"layout": "bullets", "chapter": "1", "title": "Research question", "bullets": ["First supported finding", "Second supported finding"], "notes": "Presenter cue", "sources": ["1/requirements.txt"]},
                {"layout": "split", "chapter": "Slide_2", "title": "Vector input", "bullets": ["SVG is retained as a picture."], "image": "Slide_2/figure.svg"},
                *[{"layout": "image", "chapter": "Slide_2", "title": f"Image format {ext}", "image": f"Slide_2/figure.{ext}"} for ext in ["png", "jpg", "jpeg"]],
                {"layout": "image", "chapter": "Slide_2", "title": "TIFF frame", "image": "Slide_2/frames.tiff", "imagePage": 1},
                {"layout": "bullets", "chapter": "Chapter-10 Discussion", "title": "Discussion", "bullets": ["State the supported conclusion."]}
            ]}
            plan_file = root / ".folder2slides" / "plan.json"
            def save():
                plan_file.write_text(json.dumps(plan), encoding="utf-8")
            save()
            completed = self.invoke(root)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = validate(root / "presentation.pptx", 9)
            self.assertGreater(report["editable_text_runs"], 15)
            self.assertIn("SVG converted", completed.stdout)
            self.assertIn("TIFF frame 2 of 2", completed.stdout)
            with zipfile.ZipFile(root / "presentation.pptx") as package:
                all_notes = b"".join(package.read(n) for n in package.namelist() if n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml"))
                self.assertIn(b"Presenter cue", all_notes)
                self.assertIn(b"1/requirements.txt", all_notes)
            self.assertEqual(self.invoke(root).returncode, 1, "Existing output must not be overwritten")
            self.assertEqual(self.invoke(root, "../escape.pptx").returncode, 1)
            for p, digest in before.items():
                self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), digest)
            plan["slides"][-1]["chapter"] = "1"
            save()
            self.assertIn("out-of-order", self.invoke(root, "bad-order.pptx").stderr)
            plan["slides"][-1]["chapter"] = "Chapter-10 Discussion"
            plan["slides"][-1]["bullets"] = ["x" * 180] * 6
            save()
            self.assertIn("dense", self.invoke(root, "too-dense.pptx").stderr)
            plan["slides"][-1]["bullets"] = ["State the supported conclusion."]
            (root.parent / "outside.png").write_bytes((root / "Slide_2" / "figure.png").read_bytes())
            plan["slides"][3]["image"] = "../outside.png"
            save()
            self.assertIn("escapes", self.invoke(root, "bad-path.pptx").stderr)
            plan["slides"][3]["image"] = "Slide_2/figure.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><image href="https://example.com/image.png"/></svg>', encoding="utf-8")
            save()
            self.assertIn("external references", self.invoke(root, "bad-svg.pptx").stderr)


if __name__ == "__main__":
    unittest.main()
