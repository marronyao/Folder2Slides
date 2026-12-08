"""Check many-to-many source assignments and omission detection."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'scripts'))
from scan_folder import scan
from validate_pptx import validate

CHECK = """
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const modulePath = process.argv[1];
process.argv[1] = 'source-accounting-test';
const {validatePlan} = await import(pathToFileURL(modulePath).href);
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
try { console.log(JSON.stringify(validatePlan(input.plan, input.manifest))); }
catch(error) { console.error(error.message); process.exitCode = 1; }
"""


@unittest.skipUnless((REPO / 'node_modules' / 'pptxgenjs').exists(), 'Install Node dependencies.')
class SourceAccountingTests(unittest.TestCase):
    def setUp(self):
        files = [{'path': f'1/topic-{i}.md', 'role': 'material'} for i in range(24)]
        self.manifest = {'shared_files': [], 'chapters': [{'folder': '1', 'files': files}, {'folder': '2', 'files': []}]}
        self.plan = {'title': 'Many files', 'slides': [
            {'layout': 'bullets', 'chapter': '1', 'title': f'Topic {i + 1}', 'bullets': ['A source-grounded point.']} for i in range(6)
        ] + [{'layout': 'section', 'chapter': '2', 'title': 'Next chapter'}], 'sourceMap': [
            {'path': f'1/topic-{i}.md', 'disposition': 'used', 'slides': [i // 4 + 1]} for i in range(24)
        ]}

    def check(self, plan=None, manifest=None):
        return subprocess.run(['node', '--input-type=module', '-e', CHECK, str(REPO / 'scripts/render_deck.mjs')], input=json.dumps({'plan': self.plan if plan is None else plan, 'manifest': self.manifest if manifest is None else manifest}), text=True, capture_output=True, encoding='utf-8')

    def test_many_sources_share_slides_and_one_source_spans_slides(self):
        self.plan['sourceMap'][0]['slides'] = [1, 2, 3]
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'status': 'complete', 'total': 24, 'used': 24, 'reference_only': 0, 'excluded': 0})

    def test_legacy_plan_exposes_unaudited_coverage(self):
        del self.plan['sourceMap']
        self.assertEqual(json.loads(self.check().stdout)['status'], 'not_audited')

    def test_omitted_file_is_rejected(self):
        self.plan['sourceMap'].pop()
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Unaccounted source materials: 1/topic-23.md', result.stderr)

    def test_unknown_and_duplicate_files_are_rejected(self):
        self.plan['sourceMap'].append(copy.deepcopy(self.plan['sourceMap'][0]))
        self.assertIn('Duplicate material', self.check().stderr)
        self.plan['sourceMap'][-1]['path'] = '1/does-not-exist.md'
        self.assertIn('Unknown material', self.check().stderr)

    def test_unused_material_needs_a_reason(self):
        self.plan['sourceMap'][0] = {'path': '1/topic-0.md', 'disposition': 'reference_only'}
        self.assertIn('Reason for', self.check().stderr)
        self.plan['sourceMap'][0]['reason'] = 'Duplicates another summary.'
        self.plan['sourceMap'][1] = {'path': '1/topic-1.md', 'disposition': 'excluded', 'reason': 'Outside the brief.'}
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['excluded'], 1)

    def test_invalid_and_cross_chapter_assignments_are_rejected(self):
        self.plan['sourceMap'][0]['slides'] = [99]
        self.assertIn('Invalid source slide', self.check().stderr)
        self.plan['sourceMap'][0]['slides'] = [7]
        self.assertIn('outside its chapter', self.check().stderr)

    def test_displayed_image_must_be_accounted_on_its_actual_slide(self):
        self.manifest['chapters'][0]['files'].append({'path': '1/figure.png', 'role': 'material'})
        self.plan['slides'][0] = {'layout': 'image', 'chapter': '1', 'title': 'Figure', 'image': '1/figure.png'}
        self.plan['sourceMap'].append({'path': '1/figure.png', 'disposition': 'used', 'slides': [2]})
        self.assertIn('Image missing from sourceMap slide 1', self.check().stderr)

    def test_many_file_chapter_renders_multiple_pages_with_source_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '1').mkdir()
            (root / '2').mkdir()
            for i in range(24):
                (root / '1' / f'topic-{i}.md').write_text(f'# Evidence {i}\nA distinct source observation.\n', encoding='utf-8')
            (root / '1' / 'requirements.txt').write_text('Group related evidence across multiple slides.', encoding='utf-8')
            scan(root)
            (root / '.folder2slides/plan.json').write_text(json.dumps(self.plan), encoding='utf-8')
            result = subprocess.run(['node', str(REPO / 'scripts/render_deck.mjs'), '--root', str(root), '--plan', str(root / '.folder2slides/plan.json')], capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['sourceCoverage']['used'], 24)
            self.assertEqual(validate(root / 'presentation.pptx')['slides'], 7)
            with zipfile.ZipFile(root / 'presentation.pptx') as package:
                for slide in range(1, 7):
                    notes = package.read(f'ppt/notesSlides/notesSlide{slide}.xml').decode('utf-8')
                    for i in range((slide - 1) * 4, slide * 4):
                        self.assertIn(f'1/topic-{i}.md', notes)


if __name__ == '__main__':
    unittest.main()
