# Presentation plan format

Write UTF-8 JSON. Paths are relative to the selected working folder and use `/` separators. JSON backslashes in Windows paths must be escaped; relative paths avoid that issue. All authored slide text is plain text, not Markdown.

The following example illustrates slide layouts. For a new real project, also add the complete `sourceMap` described below, using the project's actual manifest.

```json
{
  "title": "Research update",
  "author": "Research team",
  "language": "en-US",
  "theme": {
    "fontFace": "Aptos",
    "accent": "008000",
    "background": "FFFFFF",
    "text": "17212B"
  },
  "slides": [
    {
      "layout": "cover",
      "title": "Research update",
      "subtitle": "Lab meeting",
      "notes": "Introduce the research question."
    },
    {
      "layout": "section",
      "chapter": "1",
      "title": "Background"
    },
    {
      "layout": "bullets",
      "chapter": "1",
      "title": "The research question",
      "bullets": ["First supported point.", "Second supported point."],
      "notes": "Explain why the question matters.",
      "sources": ["1/background.md, Research question"]
    },
    {
      "layout": "image",
      "chapter": "Slide_2",
      "title": "Experimental result",
      "image": "Slide_2/result.png",
      "caption": "Measured response under the two conditions",
      "sources": ["Slide_2/result.png"]
    },
    {
      "layout": "split",
      "chapter": "Slide_2",
      "title": "Interpreting the experiment",
      "bullets": ["State the comparison.", "Explain the supported finding."],
      "image": "Slide_2/diagram.svg",
      "notes": "Discuss the limitations.",
      "sources": ["Slide_2/paper.pdf, p. 3"]
    }
  ]
}
```

## Fields

- Top-level `title` and nonempty `slides` are required. Other top-level fields are optional. `theme` accepts the four fields shown above. Colors are six hexadecimal digits without `#`. Pick a locally installed font with the necessary language glyphs; CJK presentations may require a font such as Microsoft YaHei.
- Each slide requires `layout` and a nonempty `title`. Layouts: `cover`, `section`, `bullets`, `image`, `split`.
- `chapter` is the exact top-level folder name from the manifest, not just its number. Every slide except an unassigned cover must have it. Every discovered chapter must appear, chapter runs must follow the manifest order, and a chapter cannot be revisited after advancing to another.
- `subtitle` applies to cover/section slides. `bullets` is a nonempty array for bullets/split layouts. `image` is required for image/split layouts. `caption` is optional for image/split slides. Irrelevant layout fields are rejected to prevent dropped content.
- `notes` is an optional string. `sources` is an optional array of source locator strings. Both are stored in native speaker notes. The renderer does not verify claims; the agent must verify the locators against the source material.
- `imagePage` optionally selects a TIFF frame (zero-based). Other images only accept page 0. SVGs are converted at higher density; external links and embedded active content are rejected. Images use contain-fit, preserving all edges. The renderer never stretches them.

## Source accounting for multi-file chapters

New agent-authored plans must include top-level `sourceMap`. Legacy plans without it remain renderable, but the renderer reports `not_audited` and warns. Each manifest file with `role: "material"` needs exactly one entry, including root shared materials and files that could not be extracted. Instruction files are not included in this accounting map.

```json
{
  "sourceMap": [
    {"path": "1/question.md", "disposition": "used", "slides": [2]},
    {"path": "1/methods.txt", "disposition": "used", "slides": [2, 3]},
    {"path": "1/result.png", "disposition": "used", "slides": [4]},
    {"path": "1/duplicate.md", "disposition": "reference_only", "reason": "Duplicates the result summary; no additional evidence."},
    {"path": "1/unrelated.jpg", "disposition": "excluded", "reason": "Unrelated to the question in this presentation."}
  ]
}
```

`slides` uses one-based positions in the final deck, including the cover. Used chapter materials must refer to slides within their chapter; shared root materials can support any slide. Each `used` entry needs at least one valid slide number. `reference_only` and `excluded` entries need a nonempty `reason` and cannot list slides. Unknown paths, duplicate entries, missing materials, and invalid chapter assignments are rejected. Image assets used on slides must be marked used on those slides. Used file paths are added to native speaker notes automatically; `sources` can additionally provide page or section locators.

The map records decisions; it does not validate the truth of claims or the quality of those decisions. Review required evidence, exclusions, logical order, and density. Synthesize related files on one slide when useful, and distribute a complex source across multiple slides when needed. File count does not determine slide count.

## Density limits

Titles: 90 characters, no explicit newlines. Subtitles: 220. Captions: 180. Bullet slides: 6 bullets of up to 180 characters each; split slides: 4 bullets of up to 120 characters each. Text uses fixed sizes and never auto-shrinks. Additional conservative line estimates reject dense bodies. These are guardrails, not a visual-fit guarantee; visually inspect non-Latin text and long unbroken words. Split or rewrite rejected content rather than truncating it silently.

## Output and reports

The renderer reads `<root>/.folder2slides/manifest.json`, verifies that it belongs to that root, and checks chapter coverage. It prints the final output path and conversion notices as JSON. PPTX output is created exclusively, so an existing file is never overwritten. Build artifacts remain in `.folder2slides/` and are excluded from future scans. Source files remain unchanged.
