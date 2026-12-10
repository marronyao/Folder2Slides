# Folder2Slides

[![English](https://img.shields.io/badge/English-0969da?style=for-the-badge)](README.md) [![繁體中文](https://img.shields.io/badge/%E7%B9%81%E9%AB%94%E4%B8%AD%E6%96%87-555555?style=for-the-badge)](README.zh-Hant.md)

Turn numbered chapter folders and mixed local files into an editable PowerPoint presentation. Folder2Slides is an agent skill with installation guides for **ChatGPT / Codex**, **Claude Code**, and **DeepSeek Harness**, using local filesystem and command execution tools.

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

## Installation

Choose your agent below, then expand either a copy-paste installation prompt or manual instructions. The skill lives at the **repository root**; keep its resources and dependency files together.

Python 3.10+, Node.js 20+, network access for dependency downloads, and local read/write and command execution permissions are required. The manual examples use **Windows PowerShell** and require Git. If the destination already exists, inspect and reuse it rather than running a fresh clone over it; preserve local edits and avoid duplicate installations. Use the Python environment selected by your host or an isolated virtual environment.

The Windows helper workflow and generated PPTX files have been tested. Claude Code and DeepSeek Harness installation guidance follows their documented skill formats; full live-agent end-to-end runs on those two hosts have not yet been verified. `agents/openai.yaml` is OpenAI-specific metadata; the Python and Node.js helpers do not depend on it.

### Copy-paste installation prompts

Paste the selected prompt into the corresponding agent. Installation does not require a presentation source-folder path. A prompt cannot enable local access, persistent skill installation, or permissions that the host does not provide.

<details>
<summary><strong>ChatGPT / Codex - installation prompt</strong></summary>

```text
Install Folder2Slides from https://github.com/marronyao/folder2slides using the latest main branch.

The skill is at the repository root, not in a nested skills/folder2slides directory. Inspect SKILL.md and preserve scripts/, references/, agents/, package.json, package-lock.json, and requirements.txt together.

Check that this session supports persistent skill installation, local filesystem access, and command execution. In Codex, prefer the built-in skill installer when available; otherwise use a supported user skill directory under the name folder2slides. In ChatGPT Work, use the supported registration/import mechanism; copying files alone may not register the skill. Reuse an up-to-date installation and preserve existing local edits. Do not create duplicates or overwrite unrelated files.

Check for Python 3.10+ and Node.js 20+. In the installed skill directory, run npm ci and install requirements.txt using the host's Python environment or an isolated virtual environment. Verify the pypdf, pptxgenjs, and sharp imports and the required skill resources. If a runtime is missing, report what is needed instead of claiming success.

Confirm the installation location, version, discovery/registration result, and any next-turn or restart requirement. Do not generate a presentation yet. If this chat lacks persistent installation or local execution, explain the limitation and the shortest supported route to a local-capable session. Do not report a temporary download as a completed installation.
```

Ordinary ChatGPT web conversations may lack the tools needed for persistent installation and Windows file access.

</details>

<details>
<summary><strong>Claude Code - installation prompt</strong></summary>

```text
Install Folder2Slides in this local Claude Code environment from https://github.com/marronyao/folder2slides using the latest main branch.

Inspect the repository and install the complete repository-root skill as ~/.claude/skills/folder2slides/SKILL.md, with its scripts/, references/, agents/, and dependency files beside it. Do not search for a nested skills directory or require OpenAI-specific metadata to run the helpers. Preserve existing installations and local edits; reuse an up-to-date copy and avoid duplicates.

Check local filesystem and command execution access, Python 3.10+, and Node.js 20+. Run npm ci in the installed skill directory and install requirements.txt with the selected Python environment or an isolated virtual environment. Verify pypdf, pptxgenjs, and sharp imports. Keep dependencies out of presentation source folders.

Confirm that Claude Code discovers folder2slides and report its path, version, and how to invoke /folder2slides. Adapt commands to the actual shell; use Windows paths when running native Windows and mapped paths when using WSL. Do not generate a presentation yet. Report any missing runtime, blocked permission, or unavailable local access accurately, and do not claim a successful installation until the checks pass.
```

</details>

<details>
<summary><strong>DeepSeek Harness - installation prompt</strong></summary>

```text
Install Folder2Slides in this local DeepSeek Harness environment from https://github.com/marronyao/folder2slides using the latest main branch.

Inspect the repository-root SKILL.md and retain all scripts/, references/, agents/, and dependency files. Use the configured DSH_HOME/skills/folder2slides directory, defaulting to ~/.dsh/skills/folder2slides. First check whether a compatible installation already exists in any active skill root, including ~/.agents/skills; reuse it where appropriate and preserve local edits rather than creating duplicate copies.

Check that the skill registry and filesystem skill provider are enabled, that this session has local filesystem and command execution tools, and that Python 3.10+ and Node.js 20+ are available. If the providers are missing, explain the required configuration before changing host settings. Do not treat agents/openai.yaml as a Harness registration requirement.

Run npm ci in the installed skill directory, install requirements.txt with the selected Python environment or an isolated virtual environment, and verify pypdf, pptxgenjs, and sharp imports. Confirm folder2slides appears in the active skill catalog and can be loaded. Adapt commands and file paths to native Windows or WSL as applicable.

Report the installation path, version, discovery result, and how to ask this Harness session to use the skill. Do not assume Codex's dollar-sign invocation syntax applies. Do not generate a presentation yet, and report missing runtimes, permissions, or local access accurately.
```

</details>

### Manual installation

<details>
<summary><strong>ChatGPT / Codex - manual installation</strong></summary>

For **Codex**, clone into the user skill directory and install dependencies:

```powershell
$skillDir = Join-Path $env:USERPROFILE '.agents\skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

For project-only installation, use `<project>/.agents/skills/folder2slides/`. Refresh or restart the host if the skill does not appear. Invoke it as `$folder2slides` in Codex.

For **ChatGPT Work**, obtain this repository and use the registration/import mechanism supported by your Work version. Retain the skill resources and install the same dependencies in its local execution environment. A repository ZIP is not guaranteed to be a directly installable package in every Work version. Verify Windows folder access and persistent registration; ordinary ChatGPT web chats may not provide either.

See [OpenAI's skill documentation](https://learn.chatgpt.com/docs/build-skills) and the [host setup notes](references/setup.md).

</details>

<details>
<summary><strong>Claude Code - manual installation</strong></summary>

```powershell
$skillDir = Join-Path $env:USERPROFILE '.claude\skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

For project-only installation, use `<project>/.claude/skills/folder2slides/`. Confirm that the skill is discovered, then invoke `/folder2slides` with your source-folder request. For WSL or another shell, adapt the installation commands and Windows drive paths to that environment.

See the [Claude Code skill documentation](https://code.claude.com/docs/en/skills).

</details>

<details>
<summary><strong>DeepSeek Harness - manual installation</strong></summary>

```powershell
$dshRoot = if ($env:DSH_HOME) { $env:DSH_HOME } else { Join-Path $env:USERPROFILE '.dsh' }
$skillDir = Join-Path $dshRoot 'skills\folder2slides'
git clone https://github.com/marronyao/folder2slides.git $skillDir
if ($LASTEXITCODE -ne 0) { throw 'Clone failed; inspect any existing installation.' }
Set-Location -LiteralPath $skillDir
npm ci
if ($LASTEXITCODE -ne 0) { throw 'Node dependency installation failed.' }
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python dependency installation failed.' }
```

The Harness skill registry and filesystem provider must be enabled. Default roots also include `<project>/.dsh/skills`, `<project>/.agents/skills`, and the configured user agents directory; reuse an existing installation rather than adding a second copy. Confirm that `folder2slides` appears in the active catalog, then ask Harness to load and use it with your source-folder path. If local execution tools or skill providers are unavailable, resolve the host configuration first.

See the [DeepSeek Harness filesystem skill documentation](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md).

</details>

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

Ask the agent to use the skill with an absolute input path. The example uses Codex syntax; in Claude Code use `/folder2slides`, in ChatGPT select the installed skill when available, and in DeepSeek Harness ask it to load `folder2slides` through its skill mechanism:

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
