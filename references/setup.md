# Setup and host compatibility

## Requirements

- A local-capable ChatGPT Work or Codex session with filesystem access to the selected Windows folder and permission to execute commands.
- Python 3.10+ and Node.js 20+. The helpers do not automate the PowerPoint GUI.
- The Node dependencies listed in `package.json`; `pypdf` for PDF text extraction.

Run these commands in the skill directory, not the input folder:

```powershell
npm ci
python -m pip install -r requirements.txt
```

If the host manages Python environments, use its selected interpreter or a virtual environment. `npm ci` uses the shipped lockfile. No source material is transmitted by the helpers. Material read by the host agent is subject to that host's normal processing; local filesystem use does not mean the model itself runs offline. SVGs containing external references are rejected by the renderer.

## Install in Codex

Copy the complete `folder2slides` directory, excluding `node_modules`, test output, and Python caches, to a local skill discovery location such as:

```text
C:\Users\<username>\.agents\skills\folder2slides\SKILL.md
```

For a project-only installation, use `<project>/.agents/skills/folder2slides/`. Install dependencies in that installed skill directory. Do not modify the bundled system presentation skill. Restart the host if the new skill does not appear.

## Use in ChatGPT Work

Import/register this skill through the skill installation mechanism available in that Work version. Retain `SKILL.md`, `scripts`, `references`, `agents`, `package.json`, `package-lock.json`, and `requirements.txt` together. A `.zip` is a transport archive, not a guarantee that every Work host accepts direct ZIP installation. If that host requires a plugin package, package this directory as its skill resource using that host's documented mechanism.

Verify local execution before starting. A remote-only Work environment cannot access `D:\...` or save directly there simply because the user provides that path. Do not claim installation or local access that has not been verified. This is a shared skill workflow, not an installer for a local filesystem connector.

## Invocation

```text
Use $folder2slides with D:\Research\Lab Talk.
Follow the optional root TXT brief and the chapter instructions.
Save an editable PPTX directly in that folder.
```

The host model reads the discovered sources and authors `plan.json`; the renderer consumes that plan. Running the scanner and renderer alone does not summarize source documents automatically.

## Suggested source structure

```text
Lab Talk/
  requirements.txt
  1/
    requirements.txt
    background.md
  Slide_2/
    instructions.txt
    result.png
    paper.pdf
  Chapter-10 Discussion/
    notes.md
    diagram.svg
```

The names `1`, `Slide_2`, and `Chapter-10 Discussion` map to orders 1, 2, and 10. Names such as `2026-results` also match a numeric prefix, so use unnumbered names for folders that are not chapters. Accepted named prefixes are `slide`, `slides`, `chapter`, `section`, and `module`, case-insensitively. A numeric suffix in arbitrary names such as `experiment_2` is intentionally not enough. Empty chapters are warned about. Repeated numeric orders such as `1` and `Slide_01` are rejected.

Example root brief:

```text
Audience: neuroscience master's students.
Language: English.
Duration: 15 minutes.
Target: approximately 12 slides including the cover.
Style: restrained, white background, dark text, green accent.
Use only the supplied evidence. Include source references in speaker notes.
```

Example chapter brief:

```text
Chapter title: Experimental results
Allocate 3 slides.
Use result.png without cropping its labels.
Explain the experimental comparison before discussing the result.
Keep methodological details in speaker notes.
```

## Test the helpers

For development, install the additional test dependency and run the behavioral suite:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

The integration test creates a temporary project, extracts a generated PDF, embeds PNG/JPEG/SVG/TIFF assets, and checks native PowerPoint text and notes. It also checks chapter ordering, source preservation, invalid plans, external SVG references, and overwrite prevention. It does not open PowerPoint or certify visual layout.

## V1 limits

No automatic OCR, recursive chapter hierarchy, arbitrary PowerPoint template import, editable SVG path reconstruction, or automatic editable chart reconstruction is bundled. Nested files belong to their nearest top-level chapter. The renderer has a fixed 16:9 canvas and five layouts; the model may adapt the source code when the user requests more elaborate layouts. Plan validation is designed to catch common omissions and density issues, not guarantee typographic fit. SVG and TIFF inputs are supported through raster conversion; the original assets are preserved.
