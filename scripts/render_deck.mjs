/** Render an agent-authored JSON plan into native editable PowerPoint objects. */
import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import pptxgen from 'pptxgenjs';
import sharp from 'sharp';

const W = 13.333333, H = 7.5;
function requireThat(ok, message) { if (!ok) throw new Error(message); }
function text(value, label, max) {
  requireThat(typeof value === 'string' && value.trim().length > 0 && value.length <= max,
    `${label} must contain 1-${max} characters.`);
}
function contained(root, target) {
  const rel = path.relative(root, target);
  return rel === '' || (!path.isAbsolute(rel) && rel !== '..' && !rel.startsWith(`..${path.sep}`));
}
function estimatedLines(value, capacity) {
  let units = 0;
  for (const char of value) units += char.codePointAt(0) > 0x2FFF ? 1.8 : 1;
  return Math.ceil(units / capacity);
}

export function validateSourceMap(plan, manifest) {
  if (plan.sourceMap === undefined) return { status: 'not_audited' };
  requireThat(Array.isArray(plan.sourceMap), 'sourceMap must be an array.');
  const materials = new Map();
  for (const file of manifest.shared_files || []) if (file.role === 'material') materials.set(file.path, null);
  for (const chapter of manifest.chapters) {
    for (const file of chapter.files || []) if (file.role === 'material') materials.set(file.path, chapter.folder);
  }
  const mapped = new Map();
  const counts = { used: 0, reference_only: 0, excluded: 0 };
  for (const entry of plan.sourceMap) {
    requireThat(entry && typeof entry === 'object' && !Array.isArray(entry), 'sourceMap entries must be objects.');
    requireThat(materials.has(entry.path), `Unknown material in sourceMap: ${entry.path}`);
    requireThat(!mapped.has(entry.path), `Duplicate material in sourceMap: ${entry.path}`);
    requireThat(['used', 'reference_only', 'excluded'].includes(entry.disposition), `Invalid source disposition: ${entry.path}`);
    const allowed = new Set(['path', 'disposition', 'slides', 'reason']);
    for (const key of Object.keys(entry)) requireThat(allowed.has(key), `Unknown sourceMap field: ${key}`);
    if (entry.disposition === 'used') {
      requireThat(Array.isArray(entry.slides) && entry.slides.length > 0, `Used material needs slide assignments: ${entry.path}`);
      requireThat(new Set(entry.slides).size === entry.slides.length, `Duplicate slide assignment: ${entry.path}`);
      for (const number of entry.slides) {
        requireThat(Number.isInteger(number) && number >= 1 && number <= plan.slides.length, `Invalid source slide: ${entry.path}`);
        const chapter = materials.get(entry.path);
        requireThat(chapter === null || plan.slides[number - 1].chapter === chapter, `Source assigned outside its chapter: ${entry.path}`);
      }
    } else {
      text(entry.reason, `Reason for ${entry.path}`, 2000);
      requireThat(entry.slides === undefined, `Unused material cannot list slides: ${entry.path}`);
    }
    counts[entry.disposition]++;
    mapped.set(entry.path, entry);
  }
  const missing = [...materials.keys()].filter(file => !mapped.has(file));
  requireThat(missing.length === 0, `Unaccounted source materials: ${missing.join(', ')}`);
  for (const [index, slide] of plan.slides.entries()) {
    if (!slide.image) continue;
    const entry = mapped.get(slide.image.replaceAll('\\', '/'));
    requireThat(entry?.disposition === 'used' && entry.slides.includes(index + 1), `Image missing from sourceMap slide ${index + 1}: ${slide.image}`);
  }
  return { status: 'complete', total: materials.size, ...counts };
}

export function validatePlan(plan, manifest) {
  text(plan.title, 'Presentation title', 250);
  requireThat(Array.isArray(plan.slides) && plan.slides.length > 0, 'slides must be a nonempty array.');
  const chapters = manifest.chapters.map(c => c.folder);
  let last = -1;
  const covered = new Set();
  for (const [index, s] of plan.slides.entries()) {
    const label = `Slide ${index + 1}`;
    requireThat(['cover', 'section', 'bullets', 'image', 'split'].includes(s.layout), `${label}: unknown layout.`);
    text(s.title, `${label} title`, 90);
    requireThat(!/[\r\n]/.test(s.title), `${label}: title cannot contain newlines.`);
    if (s.chapter !== undefined) {
      const position = chapters.indexOf(s.chapter);
      requireThat(position >= 0 && position >= last, `${label}: invalid or out-of-order chapter.`);
      last = position;
      covered.add(s.chapter);
    } else requireThat(s.layout === 'cover' && index === 0, `${label}: chapter is required.`);
    if (s.subtitle !== undefined) {
      requireThat(['cover', 'section'].includes(s.layout), `${label}: subtitle only applies to cover/section.`);
      text(s.subtitle, `${label} subtitle`, 220);
    }
    if (s.caption !== undefined) {
      requireThat(['image', 'split'].includes(s.layout), `${label}: caption requires an image layout.`);
      text(s.caption, `${label} caption`, 180);
    }
    if (s.notes !== undefined) requireThat(typeof s.notes === 'string', `${label}: notes must be a string.`);
    if (s.sources !== undefined) requireThat(Array.isArray(s.sources) && s.sources.every(x => typeof x === 'string' && x.trim()), `${label}: sources must be nonempty strings.`);
    if (['bullets', 'split'].includes(s.layout)) {
      const split = s.layout === 'split';
      requireThat(Array.isArray(s.bullets) && s.bullets.length >= 1 && s.bullets.length <= (split ? 4 : 6), `${label}: invalid bullet count.`);
      let lines = 0;
      let bodyHeight = 0;
      for (const bullet of s.bullets) {
        text(bullet, `${label} bullet`, split ? 120 : 180);
        requireThat(!/[\r\n]/.test(bullet), `${label}: use separate bullets instead of newlines.`);
        const n = estimatedLines(bullet, split ? 35 : 78);
        lines += n;
        bodyHeight += Math.max(0.47, n * 0.37) + 0.18;
      }
      requireThat(lines <= (split ? 10 : 11), `${label}: body is too dense; split or rewrite it.`);
      requireThat(bodyHeight - 0.18 <= 4.7, `${label}: body exceeds the content area; split or rewrite it.`);
    } else requireThat(s.bullets === undefined, `${label}: bullets would be ignored by this layout.`);
    if (['image', 'split'].includes(s.layout)) text(s.image, `${label} image`, 1024);
    else requireThat(s.image === undefined && s.imagePage === undefined, `${label}: image would be ignored by this layout.`);
    if (s.imagePage !== undefined) requireThat(Number.isInteger(s.imagePage) && s.imagePage >= 0, `${label}: imagePage must be a nonnegative integer.`);
    const allowed = new Set(['layout', 'chapter', 'title', 'subtitle', 'bullets', 'image', 'imagePage', 'caption', 'notes', 'sources']);
    for (const key of Object.keys(s)) requireThat(allowed.has(key), `${label}: unknown field ${key}.`);
  }
  requireThat(covered.size === chapters.length, `Missing chapters: ${chapters.filter(c => !covered.has(c)).join(', ')}`);
  return validateSourceMap(plan, manifest);
}

async function imageData(root, relative, page, notices) {
  requireThat(!path.isAbsolute(relative), 'Image paths must be relative to the working folder.');
  const source = await fs.realpath(path.resolve(root, relative));
  requireThat(contained(root, source), 'Image path escapes the working folder.');
  const ext = path.extname(source).toLowerCase();
  requireThat(['.png', '.jpg', '.jpeg', '.svg', '.tif', '.tiff'].includes(ext), `Unsupported image format: ${ext}`);
  if (ext === '.svg') {
    const svg = await fs.readFile(source, 'utf8');
    requireThat(!/<!DOCTYPE|<!ENTITY|<\s*script\b|<\s*foreignObject\b|\bon\w+\s*=|@import|\b(?:href|src)\s*=\s*["']\s*(?!#)|url\(\s*["']?\s*(?!#)/i.test(svg),
      'SVG contains active content or external references; supply a self-contained sanitized image.');
    notices.push(`SVG converted to PNG; vector paths are not editable: ${relative}`);
  }
  requireThat(page === 0 || ['.tif', '.tiff'].includes(ext), 'imagePage is only supported for TIFF.');
  const metadata = await sharp(source, { page, density: ext === '.svg' ? 192 : 72 }).metadata();
  requireThat(page < (metadata.pages || 1), `TIFF frame ${page} is out of range.`);
  if ((metadata.pages || 1) > 1) notices.push(`TIFF frame ${page + 1} of ${metadata.pages} used: ${relative}`);
  const { data, info } = await sharp(source, { page, density: ext === '.svg' ? 192 : 72 }).rotate()
    .resize({ width: 3000, height: 2400, fit: 'inside', withoutEnlargement: true }).png().toBuffer({ resolveWithObject: true });
  return { data: `image/png;base64,${data.toString('base64')}`, width: info.width, height: info.height };
}

export async function render(rootArg, planPath, outputName = 'presentation.pptx') {
  const root = await fs.realpath(rootArg);
  requireThat(path.basename(outputName) === outputName && !/[<>:"/\\|?*\x00-\x1F]/.test(outputName) && /\.pptx$/i.test(outputName), 'output-name must be a plain .pptx filename.');
  requireThat(!/^(?:con|prn|aux|nul|com[1-9]|lpt[1-9])\./i.test(outputName), 'Reserved Windows output filename.');
  const output = path.join(root, outputName);
  try { await fs.lstat(output); throw new Error(`Output already exists: ${output}`); }
  catch (error) { if (error.code !== 'ENOENT') throw error; }
  const manifest = JSON.parse((await fs.readFile(path.join(root, '.folder2slides', 'manifest.json'), 'utf8')).replace(/^\uFEFF/, ''));
  requireThat(await fs.realpath(manifest.root) === root, 'Manifest belongs to another working folder; scan this folder again.');
  const plan = JSON.parse((await fs.readFile(planPath, 'utf8')).replace(/^\uFEFF/, ''));
  const sourceCoverage = validatePlan(plan, manifest);
  const theme = { fontFace: 'Aptos', accent: '008000', background: 'FFFFFF', text: '17212B', ...plan.theme };
  text(theme.fontFace, 'Font face', 100);
  for (const field of ['accent', 'background', 'text']) requireThat(/^[0-9a-f]{6}$/i.test(theme[field]), `Invalid ${field} color.`);
  const pptx = new pptxgen();
  pptx.layout = 'LAYOUT_WIDE';
  pptx.title = plan.title;
  pptx.author = plan.author || 'Folder2Slides';
  pptx.subject = plan.title;
  pptx.lang = plan.language || 'en-US';
  pptx.theme = { headFontFace: theme.fontFace, bodyFontFace: theme.fontFace, lang: pptx.lang };
  const notices = [];
  if (sourceCoverage.status === 'not_audited') notices.push('Source coverage not audited: add sourceMap to account for every material.');
  const addText = (slide, value, options) => slide.addText(value, { fontFace: theme.fontFace, color: theme.text, margin: 0, breakLine: false, valign: 'top', ...options });
  for (const [i, s] of plan.slides.entries()) {
    const slide = pptx.addSlide();
    slide.background = { color: theme.background };
    slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 0.16, h: H, fill: { color: theme.accent }, line: { color: theme.accent } });
    const opening = ['cover', 'section'].includes(s.layout);
    const titleY = opening ? 2.0 : 0.62;
    addText(slide, s.title, { x: 0.65, y: titleY, w: 12.0, h: opening ? 1.7 : 1.12, fontSize: opening ? 38 : 28, bold: true });
    if (s.subtitle) addText(slide, s.subtitle, { x: 0.68, y: 4.0, w: 11.6, h: 1.2, fontSize: 22 });
    if (s.bullets) {
      const split = s.layout === 'split';
      let y = 2.0;
      for (const bullet of s.bullets) {
        const lines = estimatedLines(bullet, split ? 35 : 78);
        const h = Math.max(0.47, lines * 0.37);
        slide.addShape(pptx.ShapeType.ellipse, { x: 0.72, y: y + 0.12, w: 0.08, h: 0.08, fill: { color: theme.accent }, line: { color: theme.accent } });
        addText(slide, bullet, { x: 0.98, y, w: split ? 5.2 : 11.5, h, fontSize: 22, paraSpaceAfterPt: 0 });
        y += h + 0.18;
      }
    }
    if (s.image) {
      const img = await imageData(root, s.image, s.imagePage || 0, notices);
      const box = s.layout === 'split' ? { x: 6.65, y: 2.0, w: 6.0, h: 4.35 } : { x: 0.7, y: 1.95, w: 11.95, h: 4.4 };
      const scale = Math.min(box.w / img.width, box.h / img.height);
      const w = img.width * scale, h = img.height * scale;
      slide.addImage({ data: img.data, x: box.x + (box.w - w) / 2, y: box.y + (box.h - h) / 2, w, h, altText: s.caption || s.title });
      if (s.caption) addText(slide, s.caption, { x: box.x, y: 6.45, w: box.w, h: 0.48, fontSize: 12 });
    }
    if (s.chapter) addText(slide, s.chapter, { x: 0.7, y: 7.12, w: 10.8, h: 0.2, fontSize: 10, color: theme.accent });
    if (s.layout !== 'cover') addText(slide, String(i + 1), { x: 12.0, y: 7.08, w: 0.6, h: 0.25, fontSize: 11, align: 'right' });
    const mappedSources = (plan.sourceMap || []).filter(entry => entry.disposition === 'used' && entry.slides.includes(i + 1)).map(entry => entry.path);
    const sources = [...new Set([...(s.sources || []), ...mappedSources])];
    const notes = [s.notes || '', sources.length ? `Sources\n${sources.join('\n')}` : ''].filter(Boolean).join('\n\n');
    if (notes) slide.addNotes(notes);
  }
  // Build completely before reserving the destination. Exclusive creation prevents overwrites.
  const buffer = await pptx.write({ outputType: 'nodebuffer' });
  await fs.writeFile(output, buffer, { flag: 'wx' });
  return { output, slides: plan.slides.length, sourceCoverage, notices };
}

async function main() {
  const args = process.argv.slice(2);
  if (args.includes('--help')) { console.log('Usage: node render_deck.mjs --root <folder> --plan <plan.json> [--output-name presentation.pptx]'); return; }
  const options = {};
  for (let i = 0; i < args.length; i += 2) {
    requireThat(['--root', '--plan', '--output-name'].includes(args[i]) && args[i + 1], `Invalid argument: ${args[i]}`);
    options[args[i]] = args[i + 1];
  }
  requireThat(options['--root'] && options['--plan'], '--root and --plan are required.');
  console.log(JSON.stringify(await render(options['--root'], options['--plan'], options['--output-name']), null, 2));
}
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch(error => { console.error(`Error: ${error.message}`); process.exitCode = 1; });
}
