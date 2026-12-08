# Folder2Slides

An agent skill that turns a Windows folder of chapter materials into an editable PowerPoint presentation. Designed for **Codex** and **ChatGPT Work sessions with local filesystem and command execution access**.

Provide a working-folder path, organize materials into numbered chapter folders, and optionally add text instructions. The agent reads the sources, plans the slides, and saves a `.pptx` directly in the working folder.

## Features

- Recognizes names such as `1`, `01`, `Slide_2`, `Chapter-3 Background`, `Section_4`, and `Module_10`.
- Sorts chapters numerically: `1, 2, 10`.
- Treats each folder as a chapter that can contain multiple slides.
- Groups related files by topic and narrative purpose; a slide may combine sources, and a source may span slides.
- Accounts for every material with slide assignments or a documented reason for retaining it only as reference or excluding it.
- Reads optional overall and chapter-specific instructions.
- Supports TXT, Markdown, PDF, PNG, JPG/JPEG, SVG, and TIF/TIFF materials.
- Produces native editable PowerPoint text and layout objects, with sources in speaker notes.
- Handles multi-frame TIFF files through explicit frame selection.
- Preserves source files and refuses to overwrite an existing output presentation.

**This is an agent workflow, not a standalone document summarizer.** The host model reads the materials and authors a structured slide plan. The scripts provide deterministic discovery, extraction, rendering, and structural validation. They do not call a model API or require a separate API key.

## Requirements

- Local filesystem access to the selected Windows folder and permission to execute commands.
- Python 3.10+ and Node.js 20+.
- Dependencies from `package-lock.json` and `requirements.txt`.

PowerPoint is not required to generate a PPTX. PowerPoint or another compatible preview tool is needed for visual inspection. Choose an installed font with the glyphs required by the presentation language.

The helper scripts are portable, but the intended workflow is a user-selected Windows working folder. A remote-only Work session cannot access a `D:\...` path merely because it appears in a prompt.

## Copy-paste installation prompt

Copy the entire prompt below into **ChatGPT Work with local execution tools** or **Codex**. It asks the agent to fetch, install, and verify the skill in one request. No source-folder path is needed until you generate a presentation.

```text
Install the Folder2Slides skill from https://github.com/marronyao/folder2slides using the latest main branch.

The skill is at the repository root: SKILL.md, agents/, scripts/, references/, package.json, package-lock.json, and requirements.txt belong together. Do not look for a nested skills/folder2slides directory.

First check whether this session supports persistent skill installation, local filesystem access, and command execution. If it does, inspect the repository instructions and use the host's supported skill installer or installation mechanism. For Codex, prefer its skill installer when available; otherwise clone or download the repository into a supported user skill directory under the name folder2slides. For ChatGPT Work, use its supported registration/import mechanism; do not assume that copying files alone registers a skill.

Preserve any existing installation or local edits. Reuse an up-to-date installation; update an older clean installation only through a supported non-destructive method. Do not create duplicate installations or overwrite unrelated files.

Check for Python 3.10+ and Node.js 20+. In the installed skill directory, run npm ci and install requirements.txt with the host's selected Python environment or an isolated virtual environment. Do not install dependencies in a presentation source folder. If a runtime is missing, report exactly what is needed rather than claiming success.

Verify SKILL.md and the required resources, test the Python PDF import and Node dependency imports, and confirm the installation location and version. If persistent registration is supported, complete it and report any required next-turn or restart step. Do not generate a presentation yet.

If this chat cannot install persistent skills or access my local computer, explain that limitation and give the shortest supported route to a local-capable ChatGPT Work or Codex session. Do not claim that a temporary download is a completed installation.
```

An ordinary ChatGPT web conversation may lack persistent skill installation and local command execution. A prompt cannot enable those capabilities or bypass host permissions. The one-request installation works only when the host provides the required tools and access; dependency downloads also require network access.

## Install in Codex manually

Clone this repository into your user skill directory and install its dependencies:

```powershell
$skillDir = Join-Path $env:USERPROFILE '.agents\skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
Set-Location -LiteralPath $skillDir
npm ci
python -m pip install -r requirements.txt
```

Use the Python environment selected by your host, or a virtual environment. For project-only installation, use `<project>/.agents/skills/folder2slides/`. Restart the host if the skill does not appear.

## Use in ChatGPT Work

Register/import the skill using the mechanism supported by your Work version. Keep `SKILL.md`, `scripts/`, `references/`, `agents/`, the Node package files, and `requirements.txt` together. Install the same dependencies in the local execution environment.

Verify that Work can read and write the selected Windows folder and execute the helpers. This repository does not install a local filesystem connector. A source ZIP is a transport archive, not a guaranteed directly installable package in every Work version. See [host setup notes](references/setup.md).

## Prepare a working folder

```text
D:\Presentations\Research Update\
|-- requirements.txt
|-- 1\
|   |-- requirements.txt
|   `-- background.md
|-- Slide_2\
|   |-- instructions.txt
|   |-- report.pdf
|   `-- results.png
|-- Chapter-10 Discussion\
|   |-- notes.markdown
|   |-- workflow.svg
|   `-- imaging.tiff
`-- presentation.pptx             Generated output
```

Only immediate numbered subfolders define chapters. Supported files within a chapter are discovered recursively. Named prefixes are case-insensitive: `slide`, `slides`, `chapter`, `section`, and `module`. A descriptive suffix can follow a space, underscore, or hyphen.

Names `1` and `Slide_01` are rejected as duplicate chapter numbers. Arbitrary names such as `experiment_2` are not chapters. Symlinks and Windows junctions are skipped.

### Optional instructions

Example root `requirements.txt`:

```text
Audience: research master's students.
Language: English.
Duration: 15 minutes.
Target: approximately 12 slides including the cover.
Style: white background, dark text, green accent.
Use only the supplied evidence.
Include sources in speaker notes.
```

Example chapter `requirements.txt`:

```text
Chapter title: Experimental results
Allocate 3 slides.
Use results.png without cropping its labels.
Explain the experimental comparison before discussing the result.
Keep methodological details in speaker notes.
```

Recognized instruction filenames use the stems `requirements`, `instructions`, `brief`, or `readme`, with `.txt`, `.md`, or `.markdown` extensions. If none are present and a scope contains exactly one immediate TXT file, that file becomes its optional instructions. Multiple other TXT files remain materials. A user-designated instruction file takes precedence over filename discovery.

All skill resources are in English. Presentation content follows the language requested by the user or project instructions.

## Generate a presentation

Ask the agent to use the skill with an absolute input path:

```text
Use $folder2slides with D:\Presentations\Research Update.
Follow the overall and chapter instructions.
Save an editable PPTX directly in that folder.
```

The agent scans the folders, reads the sources, authors a slide plan in chapter order, generates `presentation.pptx`, and checks the result. Intermediate files stay in `<working-folder>/.folder2slides/`. Use a fresh output filename for revisions.

Within each chapter, the agent organizes sources around the audience's questions rather than filename order. A question, method, main result, supporting check, and limitation can become separate slides even when they share one folder. Related text and images can be combined; redundant or irrelevant files need not appear on slides. New plans include a `sourceMap` that accounts for every material and identifies the slides that use it, or records why it is reference-only or excluded. The renderer verifies this accounting and chapter assignments, but the agent still reviews narrative coherence and factual accuracy. Older plans without a map still render with an explicit coverage warning.

### Run the helpers manually

Run these commands from the installed skill directory:

```powershell
$projectRoot = 'D:\Presentations\Research Update'
python .\scripts\scan_folder.py --root $projectRoot
```

The scanner creates `.folder2slides/manifest.json` and extracted reading copies. The agent must then create `.folder2slides/plan.json` using the [plan format](references/plan-format.md). Scanning alone does not create a meaningful slide plan.

```powershell
node .\scripts\render_deck.mjs `
  --root $projectRoot `
  --plan (Join-Path $projectRoot '.folder2slides\plan.json') `
  --output-name 'Research Update.pptx'

python .\scripts\validate_pptx.py `
  --file (Join-Path $projectRoot 'Research Update.pptx')
```

## Supported formats and editability

| Input | Processing | Result in PowerPoint |
| --- | --- | --- |
| TXT, MD, MARKDOWN | Reading copies for agent synthesis | Authored text is editable |
| PDF | Page-labelled text extraction with `pypdf` | Authored summaries are editable; source page layouts are not imported |
| PNG, JPG, JPEG | Orientation handling and compatibility conversion | Movable, resizable image objects |
| SVG | Raster conversion with `sharp` | Image object; vector paths are not separately editable |
| TIF, TIFF | Raster conversion; selectable frames | Image objects; frame 0 is the default |

SVG is a vector input format; TIFF is a raster input format. Active SVG content and external references are rejected. Original source assets are retained.

## Current limits

- No bundled OCR for scanned or image-only PDFs. Empty extracted pages are flagged for inspection or OCR.
- No automatic reconstruction of charts, image labels, or SVG paths as editable objects.
- No arbitrary PPTX template import or nested chapter hierarchy.
- The renderer provides a fixed 16:9 canvas and five layouts: cover, section, bullets, image, and split.
- Density checks cannot guarantee visual fit. Inspect the exported slides, particularly for CJK text and unavailable fonts.
- Structural validation checks package integrity, XML, slide count, native text, and internal relationships. It does not verify claims or certify visual quality.
- Local file processing does not imply an offline model: material read by the host agent follows that host's normal processing behavior.

## Development and tests

```powershell
npm ci
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests cover chapter naming and order, duplicate detection, instruction selection, nested discovery, PDF extraction, real PPTX output, editable text and notes, PNG/JPEG/SVG/TIFF handling, chapter-order and density errors, path containment, source preservation, and overwrite prevention. Multi-file tests cover 24 materials distributed over multiple slides, shared source assignments across slides, omission detection, source-to-chapter assignments, unused-material reasons, and automatic source notes. Install both Node and development Python dependencies to run the full integration tests.

## Repository contents

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Agent instructions and workflow |
| `agents/openai.yaml` | Skill display metadata |
| `scripts/scan_folder.py` | Chapter discovery and text extraction |
| `scripts/render_deck.mjs` | Editable PPTX rendering |
| `scripts/validate_pptx.py` | Saved PPTX structural checks |
| `references/` | Host setup and slide-plan specification |
| `tests/` | Behavioral and integration tests |

Runtime dependencies, generated presentations, test caches, and local demonstration output are excluded from version control.

## License

[MIT](LICENSE). Third-party dependencies retain their respective licenses.
