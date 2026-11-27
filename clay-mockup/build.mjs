// Builds the apex-ui card JSON, a frame-faithful test harness and a standalone page.
import { readFileSync, writeFileSync } from 'node:fs';
const DECK = '/Users/tylercaldwell/Downloads/apex-deck-worktrees/landing-texture';
const { CHILD_CSP } = await import(`${DECK}/desktop/generated-ui/frame-content.mjs`);
const DS = readFileSync(`${DECK}/third_party/open-intelligent-ui/design-system.css`, 'utf8');
const here = new URL('.', import.meta.url).pathname;
const read = (f) => readFileSync(here + f, 'utf8');

function minHtml(src) {
  return src.split(/(<pre[\s\S]*?<\/pre>)/).map((part) => part.startsWith('<pre') ? part
    : part.replace(/\n\s*/g, '\n').replace(/>\n</g, '><').replace(/\n/g, ' ')).join('').trim();
}
const html = minHtml(read('card.html'));
const css = read('card.css').split('\n').map((l) => l.trim()).filter(Boolean).join('');
const js = read('card.js').split('\n').map((l) => l.trim()).filter(Boolean).join('\n');

const fallback = [
  'Clay is a clean-room, Claude-inspired theme proposal for Apex Deck. It uses system fonts and no Anthropic code, fonts or assets.',
  'Ember (dark, default): canvas #262421, rail #1e1c1a, raised #302d29, code #1b1917, text #efe9e0, secondary #c2b9ad, tertiary #a59c8f, terracotta accent fill #b1552f with #fffaf5 text, accent text #e8957a.',
  'Paper (light): canvas #f8f5ee, rail #f0ece3, raised #fffdf9, code #f0ebe1, text #29251f, secondary #58514a, tertiary #6a6258, accent fill #ac502a, accent text #9a4521.',
  'Other accents: sage, slate and ink. Every text pair in both modes, all four accents and high contrast passes WCAG AA (4.5:1); focus rings pass 3:1.',
  'Type: replies use a reading serif (Iowan Old Style, Charter, Georgia) at 16 px roomy or 15 px compact. The interface stays in the system sans at 13 px; code uses the system monospace.',
  'Layout: bot replies drop the bubble and sit in a 44rem reading column; your messages are a soft tinted card on the right. The composer is one raised box with tools in a bottom row. Model senders show as an identicon, a dot or an initial in a muted per-model color, always with the name.',
  'The interactive card mocks the Threads window (sidebar, group thread with steps, code, diff, table and an approval card, composer with bot chips, right panel, settings and the empty-thread field), a States sheet and a Tokens sheet with live contrast ratios and exportable CSS for data-deck-theme="clay".',
].join('\n\n');

const card = {
  schemaVersion: 1, kind: 'generated', cardId: 'clay-theme-mock',
  title: 'Clay for Apex Deck: interactive mock',
  summary: 'A clean-room, Claude-inspired Apex Deck theme on the real Threads layout, with a States sheet and a Tokens sheet. Switch mode, accent, reply font, density, corners and sender style; contrast is checked live.',
  html, css, js, fallback,
};

const bytes = (s) => Buffer.byteLength(s, 'utf8');
const problems = [];
const forbidden = [/fetch\s*\(/, /XMLHttpRequest/, /WebSocket/, /\beval\s*\(/, /new Function/, /localStorage|sessionStorage|indexedDB|document\.cookie/, /navigator\.clipboard/, /window\.open|location\.|parent\.|top\./, /import\s*\(/, /https?:\/\//, /<script|<style|<iframe|<form|javascript:/i, /type=.file/];
for (const [name, text] of Object.entries({ html, css, js })) for (const re of forbidden) if (re.test(text)) problems.push(`${name} matches ${re}`);
if (/\son[a-z]+\s*=/.test(html)) problems.push('html has an inline event attribute');
const sizes = { html: bytes(html), css: bytes(css), js: bytes(js) };
const json = JSON.stringify(card);
if (sizes.html > 49152 || sizes.css > 16384 || sizes.js > 32768) problems.push('part over limit');
if (sizes.html + sizes.css + sizes.js > 65536) problems.push('combined over 65536');
if (bytes(json) > 131072 || json.length > 131072) problems.push('json over 131072');
if (fallback.length > 4000 || card.summary.length > 280 || card.title.length > 80) problems.push('text field over limit');
writeFileSync(here + 'card.json', json);

const page = (extra, stub) => `<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${CHILD_CSP}"><meta name="viewport" content="width=device-width,initial-scale=1"><style>${DS}</style><style>html, body { height: auto !important; min-height: 0 !important; } html{background:#090d12}</style><style>${css}</style></head><body>${html}<script>window.__errs=[];addEventListener('error',e=>__errs.push(String(e.message)+' @'+e.lineno));${stub ? 'window.generatedUI=Object.freeze({discuss(t){window.__staged=t;}});' : ''}</script><script>${js}</script>${extra}</body></html>`;
writeFileSync(here + 'harness.html', page(`<script>${read('selftest.js')}</script>`, true));
writeFileSync(here + 'clay-mockup.html', page('', false));
console.log(JSON.stringify({ sizes, combined: sizes.html + sizes.css + sizes.js, jsonBytes: bytes(json), jsonUnits: json.length, escapes: (json.match(/\\"/g) || []).length, problems }));
