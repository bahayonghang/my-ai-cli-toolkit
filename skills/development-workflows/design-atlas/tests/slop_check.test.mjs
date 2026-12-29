// Tests for scripts/slop_check.mjs. Run with `node --test` (Node >= 20).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync, mkdirSync, symlinkSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

import { run, TIERS, CLASSES, IMPLEMENTED, parseYaml, DECLARED, readDesign, parseColor } from '../scripts/slop_check.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));
const SKILL = dirname(HERE);
const FIX = join(HERE, 'fixtures', 'slop');
const SCRIPT = join(SKILL, 'scripts', 'slop_check.mjs');

const PLAIN_DESIGN = `---
name: Case
description: Inline test case.
colors:
  paper: "#f6f4ef"
  ink: "#1d1b18"
typography:
  display:
    fontFamily: Fraunces
  body:
    fontFamily: Public Sans
---

## Overview

Inline case page.
`;

const BASE_TOKENS = `--color-paper: oklch(97% 0.01 80); --color-ink: oklch(22% 0.02 80); --font-display: "Fraunces", serif; --font-body: "Public Sans", sans-serif;`;

function page({ css = '', body = '', tokens = '', clip = true } = {}) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Case</title>
<style>
:root { ${BASE_TOKENS} ${tokens} }
${clip ? 'html, body { overflow-x: clip; }' : ''}
body { background: var(--color-paper); color: var(--color-ink); font-family: var(--font-body); }
${css}
</style>
</head>
<body>
${body}
</body>
</html>
`;
}

function withProject(files, fn) {
  const dir = mkdtempSync(join(tmpdir(), 'slop-check-'));
  try {
    if (!('DESIGN.md' in files)) writeFileSync(join(dir, 'DESIGN.md'), PLAIN_DESIGN);
    for (const [name, content] of Object.entries(files)) {
      mkdirSync(dirname(join(dir, name)), { recursive: true });
      writeFileSync(join(dir, name), content);
    }
    return fn(dir);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const check = (dir, extra = []) => run([dir, ...extra], { cwd: dir });
const hits = (r, gate, grades = ['FAIL', 'REFLEX', 'WARN']) => r.findings.filter((f) => f.gate === gate && grades.includes(f.grade));

test('30b CLI catches Kubai React and Lucide in one toolbar, like Heroicons and Lucide', () => {
  for (const [pkg, name] of [['kubai-icons-react', 'kubai'], ['@heroicons/react/24/outline', 'heroicons']]) {
    withProject({ 'Toolbar.tsx': `
      import { ${name === 'kubai' ? 'Folder' : 'FolderIcon'} as FolderIcon } from '${pkg}';
      import { Search } from 'lucide-react';
      export const Toolbar = () => <nav><FolderIcon/><Search/></nav>;
    ` }, (dir) => {
      const result = spawnSync(process.execPath, [SCRIPT, 'Toolbar.tsx', '--json'], { cwd: dir, encoding: 'utf8' });
      const mixed = hits(JSON.parse(result.stdout), '30b');
      assert.equal(mixed.length, 1, pkg);
      assert.match(mixed[0].message, new RegExp(name));
      assert.match(mixed[0].message, /lucide/);
      assert.equal(result.status, 1);
    });
  }
});

test('30b follows literal Web imports through comments between tokens', () => {
  for (const source of [
    'import { Search } from /* icons */ "lucide-react"',
    'import { Search } /* icons */ from // toolbar\n "lucide-react"',
    'import /* bundler */ (/* icons */ "lucide-react")',
  ]) {
    const result = withProject({ 'Toolbar.tsx': `import { Folder } from "kubai-icons-react"; ${source}` }, check);
    assert.equal(hits(result, '30b', ['REFLEX']).length, 1, source);
    assert.equal(result.code, 1);
  }
});

test('30b distinguishes type-only bindings from values even with commented specifiers', () => {
  for (const [bindings, expected] of [
    ['/* example */ type LucideIcon', 0],
    ['type /* shape, size */ Icon, // ref\n type LucideIcon', 0],
    ['type LucideIcon, /* } */ Search as Magnifier', 1],
    ['"Search" as 搜索', 1],
  ]) {
    const result = withProject({ 'App.tsx': `
      import { Folder } from "kubai-icons-react";
      import { ${bindings} } from "lucide-react";
    ` }, check);
    assert.equal(hits(result, '30b').length, expected, bindings);
  }
});

test('30b groups Web entry points, ignoring comments, examples, prose and near names', () => {
  const source = `
    import { Folder } from "kubai-icons-react";
    import { CalendarCheck } from "kubai-icons-react/line";
    import { render } from "kubai-icons";
    import type { LucideIcon } from 'lucide-react';
    // import { Search } from "lucide-react";
    const example = "import { FolderIcon } from '@heroicons/react/24/solid'";
    export default () => <main><Folder/><CalendarCheck/>Lucide or Heroicons?</main>;`;
  for (const files of [
    { 'App.tsx': source },
    { 'App.tsx': `import { Search } from 'lucide-react';
        import { Local } from './kubai-icons-react';
        import { Other } from 'kubai-icons-style';
        export default () => <p title="Heroicons">Kubai Icons or kubai-icons-react?</p>;` },
    { 'index.html': page({ body: '<code>import "kubai-icons-react"</code> Lucide Heroicons <i data-lucide="search"></i>' }) },
    { 'index.html': page({ body: '<!-- <script>import "kubai-icons"</script> --><i data-lucide="search"></i>' }) },
    { 'App.tsx': 'import { type LucideIcon } from "lucide-react"; import { Folder } from "kubai-icons-react"' },
  ]) {
    const result = withProject(files, check);
    assert.equal(hits(result, '30b').length, 0, result.output);
  }
});

test('30b reads code scripts and ignores script data blocks and unused inline text', () => {
  for (const [attrs, expected] of [
    ['type="text/plain"', 0],
    ['type="application/json"', 0],
    ['type="text/plain" src="https://cdn.jsdelivr.net/npm/kubai-icons-react"', 0],
    ['src="bundle.js"', 0],
    ['type="module"', 1],
    ['type="text/javascript"', 1],
    ['type=text/javascript', 1],
    ['type="module" src="https://cdn.jsdelivr.net/npm/kubai-icons-react"', 1],
    ['type=module src=https://cdn.jsdelivr.net/npm/kubai-icons-react', 1],
    ['type=module title="example src=bundle.js"', 1],
  ]) {
    const code = attrs.includes('javascript') ? 'import("kubai-icons-react")' : 'import { Folder } from "kubai-icons-react"';
    const body = `<script ${attrs}>${code}</script><i data-lucide="eye"></i>`;
    const result = withProject({ 'index.html': page({ body }) }, check);
    assert.equal(hits(result, '30b').length, expected, attrs);
  }
});

test('30b distinguishes TS import types from runtime imports before excluding native files', () => {
  const kubai = 'import { Folder } from "kubai-icons-react";';
  const mixed = 'import { Search } from "lucide-react"; export const Toolbar = () => <nav><Folder/><Search/></nav>;';
  const cases = [
    ['type X = import("nsh").Button;', mixed, 1, 1],
    ['type Icon = typeof import("lucide-react").Search;', '', 0, 0],
    ['type Y = import("lucide-react").LucideIcon;', '', 0, 0],
    ['export type Shape<T> = T | typeof /* icons */ import("lucide-react");', '', 0, 0],
    ['const icon: import("lucide-react").LucideIcon = Folder;', '', 0, 0],
    ['type X = import("nsh").Button\n', 'const load = () => import("lucide-react");', 1, 1],
    ['const load = { icons: import("lucide-react").then(loadIcons) };', '', 1, 1],
    ['const map = { id: 1, icons: import("lucide-react") };', '', 1, 1],
    ['const load = ready ? cached() : import("lucide-react");', '', 1, 1],
    ['const load = () => (ready ? cached() : import("lucide-react"));', '', 1, 1],
    ['function icon(): import("lucide-react").LucideIcon { return Folder; }', '', 0, 0],
    ['type X = import("nsh").Button', 'import("lucide-react");', 1, 1],
    ['type Y = import("nsh").Button', 'await import("lucide-react");', 1, 1],
    ['interface Props { title: string; icon?: import("lucide-react").LucideIcon }', '', 0, 0],
    ['interface Props { icon: import("nsh").Button }', mixed, 1, 1],
    ['type Props = { icon: import("nsh").Button }', mixed, 1, 1],
    ['const View: React.FC<import("nsh").Props> = () => <Folder/>;', mixed, 1, 1],
    ['const platform = await import("nsh");', '', 2, 0],
  ];
  for (const [source, rest, code, count] of cases) {
    const result = withProject({ 'Toolbar.tsx': [kubai, source, rest].join('\n') }, check);
    assert.equal(result.code, code, source);
    assert.equal(hits(result, '30b', ['REFLEX']).length, count, source);
    if (code === 2) assert.equal(result.output, '');
  }
});

test('30b counts only runtime imports across nested TypeScript declarations and expressions', () => {
  const types = [
    'type Factory = () => TYPE;',
    'export type Icon<T> = (name: T) => Promise<TYPE>;',
    'interface Props<T> { icon?: TYPE }',
    'interface Props extends Base { icon: TYPE }',
    'interface Props<T> extends Base<T> { render(): TYPE }',
    'const icons: Record<string, TYPE> = {};',
    'const icons = useMemo<Record<string, TYPE>>(() => ({}), []);',
    'let icons: [string, TYPE];',
    'type Keys = { [K in keyof TYPE]: K };',
    'type Choice<T> = T extends string ? string : TYPE;',
    'function render(x?: TYPE) { return x }',
    'const get = (a = 1, x?: TYPE) => x;',
    'const get = (x: string): TYPE => Folder;',
    'class Toolbar { public readonly icon?: TYPE; }',
    'class Toolbar { render(): TYPE { return Folder; } }',
  ];
  const values = [
    'const icons: Record<string, string> = { view: VALUE };',
    'const get = (x = VALUE) => x;',
    'const get = (x: string): Promise<unknown> => VALUE;',
    'const load = f(ok ? cached() : VALUE);',
    'const load = ok ? (cached) : VALUE;',
    'class Toolbar { icon = ok ? cached() : VALUE; }',
    'const check = x0 < VALUE;',
    'class Toolbar { icon = VALUE; }',
  ];
  for (const pkg of ['nsh', 'lucide-react']) {
    const native = pkg === 'nsh';
    for (const snippet of [...types, ...values]) {
      const erased = types.includes(snippet);
      const source = snippet.replace('TYPE', `import("${pkg}").Icon`).replace('VALUE', `import("${pkg}")`);
      const result = withProject({ 'Toolbar.tsx': `
        import { Folder } from "kubai-icons-react";
        ${source}
        ${native ? 'import { Search } from "lucide-react";' : ''}
        export const App = () => <nav><Folder/></nav>;
      ` }, check);
      const mixed = native ? erased : !erased;
      assert.equal(result.code, native && !erased ? 2 : Number(mixed), source);
      assert.equal(hits(result, '30b', ['REFLEX']).length, Number(mixed), source);
    }
  }
});

test('30b reads literal dynamic import specifiers without guessing computed names', () => {
  for (const [source, expected] of [
    ['const icons = import(`lucide-react`);', 1],
    ['const icons = require(/* icons */ `lucide-react`);', 1],
    ['const icons = import(`lucide-${adapter}`);', 0],
    ['const icons = import(`lucide-react/${name}`);', 0],
    ['const icons = import("lucide-react" + suffix);', 0],
    ['const icons = import("lucide-react" /* done */, { with: { type: "json" } });', 1],
  ]) {
    const result = withProject({ 'Toolbar.tsx': `import { Folder } from "kubai-icons-react"; ${source}` }, check);
    assert.equal(hits(result, '30b', ['REFLEX']).length, expected, source);
  }
});

test('30b reads CSS URLs and imports outside quoted prose and comments', () => {
  const body = '<kubai-icon name="folder"></kubai-icon>';
  for (const [css, expected] of [
    ['h1::before { content:"url(lucide-react)"; }', 0],
    ['h1::after { content:"say \\"@import \'lucide-react\'\\""; }', 0],
    ['/* @import "lucide-react"; .icon { mask: url(lucide-react); } */', 0],
    ['.icon { mask: url( /* asset */ lucide-react/search.svg ); }', 1],
    ['.icon { mask: URL("https://cdn.jsdelivr.net/npm/lucide-static/icons/search.svg"); }', 1],
    ['@import /* icons */ "bootstrap-icons/font/bootstrap-icons.css";', 1],
  ]) {
    const result = withProject({ 'index.html': page({ body, css }) }, check);
    assert.equal(hits(result, '30b').length, expected, css);
  }
});

test('30b reads icon class selectors without treating IDs, comments or attribute text as classes', () => {
  const body = '<p title="lucide">Example</p><kubai-icon name="folder"></kubai-icon>';
  for (const [selector, expected] of [
    ['[title="lucide"]', 0],
    ['[title=".lucide"]', 0],
    ['[title=lucide]', 0],
    ['#lucide', 0],
    ['.label /* .lucide */', 0],
    ['#text\\.lucide', 0],
    ['.lucide', 1],
    ['nav:is(.panel, .lucide-search) svg', 1],
    ['[title=".lucide"] .fa-solid', 1],
  ]) {
    const css = `${selector} { color: inherit }`;
    const result = withProject({ 'index.html': page({ body, css }) }, check);
    const mixed = hits(result, '30b');
    assert.equal(mixed.length, expected, selector);
    if (selector.includes('.fa-solid')) assert.doesNotMatch(mixed[0].message, /lucide/);
  }
});

test('30b reads each icon attribute once and keeps unquoted asset paths intact', () => {
  const kubai = '<kubai-icon name="folder"></kubai-icon>';
  const asset = 'https://cdn.jsdelivr.net/npm/kubai-icons-static@0.36.0/svg-line/folder.svg';
  const cases = [
    [`<img src=${asset}><i data-lucide="search"></i>`, 1],
    [`<p title="hello data-lucide=abc">test</p>${kubai}`, 0],
    [`<i title='example data-feather=eye class=lucide'></i>${kubai}`, 0],
    [`<img alt="example src=lucide-react" src=folder.svg>${kubai}`, 0],
    [`<svg><use href=${asset}></use></svg><i data-feather="eye"></i>`, 1],
    [`<link rel=stylesheet HREF=https://cdn.jsdelivr.net/npm/bootstrap-icons@1/font/bootstrap-icons.css>${kubai}`, 1],
    [`<i title="hello" DATA-LUCIDE="eye"></i>${kubai}`, 1],
  ];
  for (const [body, expected] of cases) {
    const result = withProject({ 'index.html': page({ body }) }, check);
    assert.equal(hits(result, '30b').length, expected, body);
  }
});

test('30b identifies local Kubai SVG assets without resolving relative JS modules as packages', () => {
  const eye = 'kubai-icons-static/svg-line/eye.svg';
  const lucide = '<i data-lucide="folder"></i>';
  const cases = [
    [eye, 1],
    [`./${eye}`, 1],
    [`local/${eye}?v=1#eye`, 1],
    [`node_modules/${eye}`, 1],
    [`//cdn.jsdelivr.net/npm/${eye}`, 1],
    ['/vendor/kubai-icons-static@0.36.0/svg-duotone-mono/eye.svg', 1],
    [`local/my-${eye}`, 0],
    ['local/kubai-icons-static-copy/svg-line/eye.svg', 0],
    ['local/kubai-icons-static/docs/eye.svg', 0],
    [`//${eye}`, 0],
    [`eye.svg?next=/node_modules/${eye}`, 0],
    [`eye.svg#/node_modules/${eye}`, 0],
  ];
  for (const [src, expected] of cases) {
    const body = `<img src="${src}">${lucide}`;
    const result = withProject({ 'index.html': page({ body }) }, check);
    assert.equal(hits(result, '30b', ['REFLEX']).length, expected, src);
    assert.equal(result.code, expected, src);
  }
  for (const [css, expected] of [
    [`.eye { mask: url(../assets/${eye}) }`, 1],
    [`p::after { content: "url(./${eye})" }`, 0],
  ]) {
    const result = withProject({ 'index.html': page({ body: lucide, css }) }, check);
    assert.equal(hits(result, '30b', ['REFLEX']).length, expected, css);
  }
});

test('30b checks vendored SVG imports as assets while keeping local JS modules local', () => {
  const eye = './local/kubai-icons-static/svg-line/eye.svg';
  const toolbar = 'import { Search } from "lucide-react"; export default () => <nav><img src={eye}/><Search/></nav>';
  for (const [statement, expected] of [
    [`import eye from "${eye}";`, 1],
    [`import eye from "${eye}?url";`, 1],
    [`const eye = require("${eye}?raw");`, 1],
    [`const eye = import("${eye}#view");`, 1],
    [`import type Eye from "${eye}";`, 0],
    [`const eye = "${eye}";`, 0],
    [`import eye from "./eye.svg?asset=${eye}";`, 0],
    [`import eye from "${eye}.js";`, 0],
    ['import eye from "./kubai-icons-react";', 0],
  ]) {
    const result = withProject({ 'App.tsx': statement + toolbar }, check);
    assert.equal(hits(result, '30b', ['REFLEX']).length, expected, statement);
    assert.equal(result.code, expected, statement);
  }
});

test('30b recognizes other Kubai Web adapters, the custom element and CDN assets', () => {
  for (const [name, src] of [
    ['App.vue', '<script setup>import { Folder } from "kubai-icons-vue/line"; import { Search } from "lucide-vue-next"</script>'],
    ['App.svelte', '<script>import { Folder } from "kubai-icons-svelte"; import { Search } from "@lucide/svelte"</script>'],
    ['App.tsx', 'const a = require("kubai-icons-solid"); const b = import("lucide-solid")'],
    ['index.html', '<kubai-icon name="folder"></kubai-icon><i class="fa-solid fa-ship"></i>'],
    ['index.html', '<img src="https://cdn.jsdelivr.net/npm/kubai-icons-static@0.36.0/svg-line/folder.svg"><i data-lucide="search"></i>'],
    ['App.tsx', 'import { Folder } from "kubai-icons-react"; import { FontAwesomeIcon } from "@fortawesome/react-fontawesome"'],
    ['index.html', page({ css: '@import url("https://cdn.jsdelivr.net/npm/bootstrap-icons@1/font/bootstrap-icons.css");',
                         body: '<kubai-icon name="folder"></kubai-icon>' })],
  ]) {
    const result = withProject({ [name]: src }, check);
    assert.equal(hits(result, '30b').length, 1, name);
  }
});

test('30b skips native Rust and Native Shell TSX, including in a mixed checkout', () => {
  const native = {
    'src/main.rs': 'use kubai_icons::Icon;',
    'src/Panel.tsx': 'import { View } from /* platform */ "nsh";',
    'src/View.tsx': 'import { View } from "nsh"; import { TrashIcon } from "kubai-icons-nsh/line";',
    'src/Menu.tsx': 'import { Button } from "nsh/base"; export const Menu = () => <Button>🚢</Button>;',
  };
  const only = withProject(native, check);
  assert.equal(only.code, 2);
  assert.equal(only.output, '');
  const mixed = withProject({ ...native, 'index.html': page({ body: '<i data-lucide="ship"></i>' }) }, check);
  assert.equal(mixed.summary.files, 1);
  assert.equal(hits(mixed, '30b').length, 0);
});

// Every implemented gate: one page that trips it, one that does not.
const CASES = {
  '1': [{ tokens: '--font-display: "Inter", sans-serif;' }, {}],
  '2a': [
    { tokens: '--a: #8b5cf6; --b: #3b82f6;', css: '.hero { background: linear-gradient(90deg, var(--a), var(--b)); }', body: '<div class="hero">Harbour</div>' },
    { tokens: '--a: oklch(70% 0.1 60); --b: oklch(60% 0.1 40);', css: '.hero { background: linear-gradient(90deg, var(--a), var(--b)); }', body: '<div class="hero">Harbour</div>' },
  ],
  '2b': [
    { tokens: '--a: oklch(70% 0.1 60); --b: oklch(60% 0.1 40);', css: '.t { background: linear-gradient(90deg, var(--a), var(--b)); -webkit-background-clip: text; background-clip: text; color: transparent; }', body: '<h1 class="t">Harbour</h1>' },
    { css: '.t { color: var(--color-ink); }', body: '<h1 class="t">Harbour</h1>' },
  ],
  '4': [{ body: '<div class="card"><div class="card">Tide</div></div>' }, { body: '<div class="card-grid"><div class="card">Tide</div></div>' }],
  '7a': [{ css: '.x { color: #fff; }', body: '<p class="x">Tide</p>' }, { css: '.x { color: var(--color-ink); }', body: '<p class="x">Tide</p>' }],
  '10a': [{ css: '.x { transition: all .2s; }' }, { css: '.x { transition: opacity .2s; }' }],
  '10b': [{ css: '.x { transition: padding .2s; }' }, { css: '.x { transition: transform .2s; }' }],
  '12': [{ css: '.btn:hover { transition: transform .2s cubic-bezier(.3, 1.6, .6, 1); }' }, { css: '.btn:hover { transition: transform .2s cubic-bezier(.2, .8, .2, 1); }' }],
  '15': [
    { css: '.btn:focus-visible { outline: 2px solid var(--color-ink); transition: outline .2s; }' },
    { css: '.btn:focus-visible { outline: 2px solid var(--color-ink); }' },
  ],
  '19': [{ body: '<p>Seamless sync for every crew.</p>' }, { body: '<p>Sync runs every five minutes.</p><p>同步——每五分钟一次。</p>' }],
  '26a': [
    { body: '<button>Save the log</button>', css: 'button:active { color: var(--color-ink); }' },
    { body: '<button>Save the log</button>', css: 'button:focus-visible { outline: 2px solid var(--color-ink); } button:active { color: var(--color-ink); }' },
  ],
  '26b': [
    { body: '<a href="/log">Open the log</a>', css: 'a:focus-visible { outline: 2px solid var(--color-ink); }' },
    { body: '<a href="/log">Open the log</a>', css: 'a:focus-visible { outline: 2px solid var(--color-ink); } a:active { color: var(--color-ink); }' },
  ],
  '27': [
    { css: '@keyframes k { from { opacity: 0; } to { opacity: 1; } } .x { animation: k 1s; }' },
    { css: '@keyframes k { from { opacity: 0; } to { opacity: 1; } } .x { animation: k 1s; } @media (prefers-reduced-motion: reduce) { .x { animation: none; } }' },
  ],
  '28a': [{ body: '<video autoplay src="tide.mp4"></video>' }, { body: '<video autoplay muted loop playsinline poster="tide.jpg" src="tide.mp4"></video>' }],
  '30a': [{ body: '<div class="feature__icon">✨</div>' }, { body: '<div class="feature__icon"><svg aria-hidden="true"></svg></div>' }],
  '30b': [{ body: '<i class="fa-solid fa-anchor"></i><i data-lucide="ship" class="lucide"></i>' }, { body: '<i class="fa-solid fa-anchor"></i><i class="fa-solid fa-ship"></i>' }],
  '33': [{ body: '<svg viewBox="0 0 4 4"></svg>' }, { body: '<svg aria-hidden="true" viewBox="0 0 4 4"></svg>' }],
  '34': [{ clip: false, css: 'body { overflow-x: hidden; }' }, {}],
  '37': [
    { tokens: '--font-mono: "JetBrains Mono", monospace; --font-accent: "Playfair Display", serif;' },
    { tokens: '--font-mono: "JetBrains Mono", monospace;' },
  ],
  '38i': [{ body: '<h2>Fast <em>sync</em></h2>' }, { body: '<h2>Fast sync</h2>' }],
  '39a': [
    { body: '<input name="q">', css: 'input { border: 1px solid var(--color-ink); } input:focus { border: 2px solid var(--color-ink); }' },
    { body: '<input name="q">', css: 'input { border: 1px solid var(--color-ink); } input:focus { outline: 2px solid var(--color-ink); }' },
  ],
  '47a': [{ body: '<div class="browser-bar"></div>' }, { body: '<figure><img alt="The dashboard" src="shot.png"></figure>' }],
  '47b': [{ body: '<div class="phone-frame"><img alt="App" src="a.png"></div>' }, { body: '<div class="shot"><img alt="App" src="a.png"></div>' }],
  '48': [{ css: '.x { color: #336699; }' }, { css: '.x { color: var(--color-ink); }' }],
  '50': [
    { css: '.g { display: grid; grid-template-columns: 1fr 1fr; }', body: '<div class="g"><img alt="Tide" src="a.png"><img alt="Bay" src="b.png"></div>' },
    { css: '.g { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); }', body: '<div class="g"><img alt="Tide" src="a.png"><img alt="Bay" src="b.png"></div>' },
  ],
  '53': [
    { css: 'input[type="radio"] { position: absolute; top: 0; }', body: '<input type="radio" name="t">' },
    { css: 'input[type="radio"] { position: absolute; width: 0; height: 0; }', body: '<input type="radio" name="t">' },
  ],
  '54': [
    { body: '<section><p class="eyebrow">Features</p><h2>Tide tables</h2></section>' },
    { body: '<section><h2>Tide tables</h2><p>Updated each morning.</p></section>' },
  ],
  '55a': [{ css: 'h2 { text-transform: uppercase; line-height: .9; }' }, { css: 'h2 { text-transform: uppercase; line-height: 1.1; }' }],
  '62': [{ css: '.reveal { opacity: 0; }', body: '<p class="reveal">Tide</p>' }, { css: '.js .reveal { opacity: 0; }', body: '<p class="reveal">Tide</p>' }],
  '63': [{ body: '<p>Docs · Blog · News</p>' }, { body: '<p>Docs and news</p>' }],
  '64': [
    { tokens: '--font-mono: "JetBrains Mono", monospace;', css: '.label { font-family: var(--font-mono); }', body: '<p class="label">Crew notes</p>' },
    { tokens: '--font-mono: "JetBrains Mono", monospace;', css: '.label { font-family: var(--font-body); }', body: '<p class="label">Crew notes</p>' },
  ],
  '67': [
    { css: '.label { text-transform: uppercase; letter-spacing: .1em; font-size: 12px; }', body: '<p class="label">Crew notes</p>' },
    { css: '.label { font-size: 14px; }', body: '<p class="label">Crew notes</p>' },
  ],
  '74': [{ css: '.x { border-color: #6366f1; }' }, { css: '.x { border-color: var(--color-ink); }' }],
};

test('every implemented gate has an inline case', () => {
  assert.deepEqual([...IMPLEMENTED].sort(), Object.keys(CASES).sort());
});

for (const [gate, [bad, good]] of Object.entries(CASES)) {
  test(`gate ${gate} trips on the bad case and stays quiet on the good one`, () => {
    withProject({ 'index.html': page(bad) }, (dir) => {
      const r = check(dir);
      assert.ok(hits(r, gate).length > 0, `expected gate ${gate}:\n${r.output}`);
      const expected = TIERS[gate] === 'reflex' ? 'REFLEX' : null;
      if (expected && gate !== '28a') assert.ok(hits(r, gate).every((f) => f.grade === expected), `reflex gate ${gate} must report REFLEX`);
    });
    withProject({ 'index.html': page(good) }, (dir) => {
      const r = check(dir);
      assert.equal(hits(r, gate).length, 0, `gate ${gate} fired on the good case:\n${r.output}`);
    });
  });
}

test('tier table in references/anti-slop.md matches TIERS and CLASSES', () => {
  const md = readFileSync(join(SKILL, 'references', 'anti-slop.md'), 'utf8');
  const start = md.indexOf('## 3. Gate table');
  const end = md.indexOf('\n## ', start + 5);
  const rows = md.slice(start, end).split('\n').filter((l) => /^\|\s*[\w]+\s*\|\s*(Floor|House|Reflex|Finish)\s*\|/.test(l));
  const table = {};
  for (const row of rows) {
    const [gate, tier, cls] = row.split('|').slice(1, 4).map((c) => c.trim());
    assert.ok(!(gate in table), `gate ${gate} listed twice`);
    table[gate] = { tier: tier.toLowerCase(), cls };
  }
  assert.deepEqual(Object.keys(table).sort(), Object.keys(TIERS).sort(), 'gate sets differ');
  for (const [gate, { tier, cls }] of Object.entries(table)) {
    assert.equal(TIERS[gate], tier, `tier of ${gate}`);
    assert.equal(CLASSES[gate], cls, `class of ${gate}`);
  }
});

// Fixture pages adapted from hallmark.
test('slopped fixture fails at least ten distinct gates', () => {
  const r = check(join(FIX, 'slopped'));
  assert.equal(r.code, 1);
  const gates = new Set(r.findings.filter((f) => f.grade === 'FAIL' || f.grade === 'REFLEX').map((f) => f.gate));
  assert.ok(gates.size >= 10, `only ${[...gates].join(', ')}`);
  for (const g of ['2a', '4', '10a', '15', '19', '30a', '33', '34', '38i', '48', '50', '55a', '1', '64', '74']) assert.ok(gates.has(g), `slopped misses ${g}`);
});

test('eyebrow-fail flags six eyebrows; eyebrow-pass flags none', () => {
  assert.equal(hits(check(join(FIX, 'eyebrow-fail')), '54', ['FAIL']).length, 6);
  const pass = check(join(FIX, 'eyebrow-pass'));
  assert.equal(hits(pass, '54').length, 0, pass.output);
  assert.equal(pass.code, 0, pass.output);
});

test('tailwind-fail trips the utility tells; tailwind-pass is clean', () => {
  const r = check(join(FIX, 'tailwind-fail'));
  assert.equal(r.code, 1);
  for (const g of ['2a', '2b', '10a', '12', '27', '34', '48', '54', '64', '67', '74']) assert.ok(hits(r, g).length > 0, `tailwind-fail misses ${g}`);
  const files = new Set(r.findings.map((f) => f.file.split('/').pop()));
  for (const f of ['index.html', 'Hero.tsx', 'Feature.vue']) assert.ok(files.has(f), `no finding from ${f}`);
  const pass = check(join(FIX, 'tailwind-pass'));
  assert.equal(pass.code, 0, pass.output);
});

test('declared material: mono x-theme waives 64, Inter display waives 1', () => {
  const mono = check(join(FIX, 'mono-theme'));
  const m64 = mono.findings.filter((f) => f.gate === '64');
  assert.ok(m64.length > 0 && m64.every((f) => f.grade === 'WAIVED' && f.waiver === 'declared'), mono.output);
  assert.equal(mono.code, 0, mono.output);
  const inter = check(join(FIX, 'inter-declared'));
  const i1 = inter.findings.filter((f) => f.gate === '1');
  assert.ok(i1.length > 0 && i1.every((f) => f.grade === 'WAIVED' && f.waiver === 'declared'), inter.output);
  assert.equal(inter.code, 0, inter.output);
});

// airy-glass-field/DESIGN.md is `apply style:airy-glass --palette hue:202`: the field runs from
// hue 202 to hue 328, the pair gate 2a reads as purple-to-blue. tests/test_palette.py keeps
// the fixture equal to the current apply output.
test('airy-glass colourway: the field gradient stays clear of gate 2a', () => {
  const dir = join(FIX, 'airy-glass-field');
  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  assert.equal(r.findings.filter((f) => f.gate === '2a').length, 0, r.output);

  const design = readDesign(join(dir, 'DESIGN.md'));
  const { 'field-start': start, 'field-end': end, input, output } = design.fm.colors;
  assert.match(start, /^#[0-9A-F]{6}$/);
  const stops = [parseColor(start), parseColor(end)];
  assert.match(DECLARED['2a'](design, { data: { stops } }), /declares a gradient material/);
  assert.equal(DECLARED['2a'](design, { data: { stops: [...stops, parseColor('#8b5cf6')] } }), null);

  const designText = readFileSync(join(dir, 'DESIGN.md'), 'utf8');
  const gradient = (a, b) => page({ css: `.field { background: linear-gradient(160deg, ${a}, ${b}); }`, tokens: `--field-a: ${a}; --field-b: ${b};`, body: '<div class="field">Queue</div>' }).replace(`linear-gradient(160deg, ${a}, ${b})`, 'linear-gradient(160deg, var(--field-a), var(--field-b))');
  // The same two hues at a chroma above 0.04 are a banned pair when nothing declares them.
  withProject({ 'index.html': gradient('oklch(80% 0.12 202)', 'oklch(80% 0.12 328)') }, (tmp) => {
    const loud = check(tmp);
    assert.ok(hits(loud, '2a', ['FAIL']).some((f) => /purple-to-blue/.test(f.message)), loud.output);
  });
  // A chromatic gradient built from the colours this DESIGN.md declares is waived, not failed.
  withProject({ 'DESIGN.md': designText, 'index.html': gradient(input, output) }, (tmp) => {
    const declared = check(tmp);
    const found = declared.findings.filter((f) => f.gate === '2a');
    assert.ok(found.length > 0 && found.every((f) => f.grade === 'WAIVED' && f.waiver === 'declared'), declared.output);
  });
  // The written field gradient itself raises no 2a finding under the same DESIGN.md.
  withProject({ 'DESIGN.md': designText, 'index.html': gradient(start, end) }, (tmp) => {
    assert.equal(check(tmp).findings.filter((f) => f.gate === '2a').length, 0);
  });
});

test('manual waivers: valid one honoured, Floor / short / malformed rejected', () => {
  const r = check(join(FIX, 'waiver'));
  const g1 = r.findings.filter((f) => f.gate === '1');
  assert.ok(g1.length > 0 && g1.every((f) => f.grade === 'WAIVED' && f.waiver === 'manual'), r.output);
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.ok(notes.some((n) => n.gate === '27' && n.rule === 'waiver-rejected' && /Floor/.test(n.message)));
  assert.ok(notes.some((n) => n.gate === '64' && /24 characters/.test(n.message)));
  assert.ok(notes.some((n) => /malformed/.test(n.message)));
  assert.equal(r.code, 0, r.output);
});

test('a Floor waiver is refused and gate 27 stays FAIL', () => {
  const r = check(join(FIX, 'waive-floor'));
  assert.ok(hits(r, '27', ['FAIL']).length > 0, r.output);
  assert.ok(r.findings.some((f) => f.grade === 'NOTE' && f.gate === '27'));
  assert.equal(r.code, 1);
});

test('gate 19 reports Chinese buzzwords and 了解更多, and stays quiet on ordinary Chinese', () => {
  const bad = check(join(FIX, 'cjk-copy-fail'));
  const msgs = hits(bad, '19', ['FAIL']).map((f) => f.message);
  assert.ok(hits(bad, '19').every((f) => f.grade === 'FAIL' && f.tier === 'house'), bad.output);
  for (const word of ['赋能', '无缝', '一站式', '全方位', '释放团队潜能', '开启协作之旅', '颠覆性', '极致体验', '重新定义', '了解更多']) {
    assert.ok(msgs.some((m) => m.includes(word)), `missing ${word}:\n${bad.output}`);
  }
  assert.ok(msgs.some((m) => /stock action label/.test(m) && m.includes('了解更多')), bad.output);
  const failHtml = readFileSync(join(FIX, 'cjk-copy-fail', 'index.html'), 'utf8');
  assert.ok(failHtml.includes('聊天赋能'), 'fail fixture must keep the 聊天赋能 case');
  const passHtml = readFileSync(join(FIX, 'cjk-copy-pass', 'index.html'), 'utf8');
  for (const phrase of ['天赋能力', '禀赋能力', '天衣无缝', '无缝钢管', '无缝内衣', '无缝焊接', '重新定义快捷键', '重新定义一个函数', '重新定义为', '全方位检查', '释放按钮', '释放。潜能', '开启。之旅', '打造', '助力', '智能', '高效', '了解更多细节']) {
    assert.ok(passHtml.includes(phrase), `pass fixture dropped ${phrase}`);
  }
  const good = check(join(FIX, 'cjk-copy-pass'));
  assert.equal(hits(good, '19').length, 0, good.output);
});

test('DA9 is registered as a Reflex judgement gate with no mechanical detector', () => {
  assert.equal(TIERS['DA9'], 'reflex');
  assert.equal(CLASSES['DA9'], 'J');
  assert.equal(IMPLEMENTED.includes('DA9'), false);
});

test('waive DA3 and DA9 are accepted and Floor waive DA2 is rejected', () => {
  const design = readDesign(join(FIX, 'da-waiver', 'DESIGN.md'));
  assert.ok(
    design.waiverSec && design.waiverSec.lines.some((l) => /^-\s+waive\s+DA9\b/.test(l.text.trim())),
    'da-waiver DESIGN.md must include a DA9 waiver line'
  );
  const r = check(join(FIX, 'da-waiver'));
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(notes.length, 1, r.output);
  assert.equal(notes[0].gate, 'DA2');
  assert.equal(notes[0].rule, 'waiver-rejected');
  assert.match(notes[0].message, /waiver rejected/);
  assert.match(notes[0].message, /Floor/);
  assert.equal(r.code, 0, r.output);
});

function assertReflexWaiverValidation(gate, { checkUngrounded = false } = {}) {
  const shortDesign = `${PLAIN_DESIGN}\n## Anti-slop Waivers\n\n- waive ${gate} · compact panel · too short\n`;
  withProject({ 'DESIGN.md': shortDesign, 'index.html': page({ body: '<p>Inline case page.</p>' }) }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 0, r.output);
    const notes = r.findings.filter((f) => f.grade === 'NOTE');
    assert.ok(
      notes.some((n) => n.gate === gate && n.rule === 'waiver-rejected' && /24 characters/.test(n.message)),
      r.output
    );
  });

  const malformedDesign = `${PLAIN_DESIGN}\n## Anti-slop Waivers\n\n- waive ${gate} missing the third field\n`;
  withProject({ 'DESIGN.md': malformedDesign, 'index.html': page({ body: '<p>Inline case page.</p>' }) }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 0, r.output);
    const notes = r.findings.filter((f) => f.grade === 'NOTE');
    assert.ok(
      notes.some((n) => n.grade === 'NOTE' && /malformed/.test(n.message)),
      r.output
    );
  });

  if (checkUngrounded) {
    const ungroundedDesign = `${PLAIN_DESIGN}\n## Anti-slop Waivers\n\n- waive ${gate} · sidebar panel · quarterly warehouse throughput requires custom emphasis rules\n`;
    withProject({ 'DESIGN.md': ungroundedDesign, 'index.html': page({ body: '<p>Inline case page.</p>' }) }, (dir) => {
      const r = check(dir);
      assert.equal(r.code, 0, r.output);
      const notes = r.findings.filter((f) => f.grade === 'NOTE');
      assert.ok(
        notes.some((n) => n.gate === gate && n.rule === 'waiver-rejected' && /shares no word/.test(n.message)),
        r.output
      );
    });
  }

  const validDesign = `${PLAIN_DESIGN}\n## Anti-slop Waivers\n\n- waive ${gate} · inline case header · this inline case page justifies its compact metric layout because detail baselines sit directly below\n`;
  withProject({ 'DESIGN.md': validDesign, 'index.html': page({ body: '<p>Inline case page.</p>' }) }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 0, r.output);
    assert.equal(r.findings.filter((f) => f.grade === 'NOTE').length, 0, r.output);
  });
}

test('DA9 manual Reflex waiver rejects short or malformed entries and accepts grounded reasons without changing exit code', () => {
  assertReflexWaiverValidation('DA9');
});

test('DA10 and DA11 are registered as Reflex judgement gates with no mechanical detectors', () => {
  for (const gate of ['DA10', 'DA11']) {
    assert.equal(TIERS[gate], 'reflex', `${gate} tier`);
    assert.equal(CLASSES[gate], 'J', `${gate} class`);
    assert.equal(IMPLEMENTED.includes(gate), false, `${gate} must not have a mechanical detector`);
  }
  assert.equal(IMPLEMENTED.length, 33, 'mechanical detector count must stay at 33');
});

test('da10-da11-waiver accepts Reflex waivers for DA10 and DA11 and rejects Floor waiver 46a', () => {
  const design = readDesign(join(FIX, 'da10-da11-waiver', 'DESIGN.md'));
  for (const gate of ['DA10', 'DA11']) {
    assert.ok(
      design.waiverSec && design.waiverSec.lines.some((l) => new RegExp(`^-\\s+waive\\s+${gate}\\b`).test(l.text.trim())),
      `da10-da11-waiver DESIGN.md must include a ${gate} waiver line`
    );
  }
  const r = check(join(FIX, 'da10-da11-waiver'));
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(notes.length, 1, r.output);
  assert.equal(notes[0].gate, '46a');
  assert.equal(notes[0].rule, 'waiver-rejected');
  assert.match(notes[0].message, /waiver rejected/);
  assert.match(notes[0].message, /Floor/);
  assert.equal(r.code, 0, r.output);
});

test('DA10 and DA11 manual Reflex waivers reject short, malformed, or ungrounded entries and accept grounded reasons without changing exit code', () => {
  for (const gate of ['DA10', 'DA11']) {
    assertReflexWaiverValidation(gate, { checkUngrounded: true });
  }
});

test('DA12 is registered as a Reflex judgement gate with no mechanical detector', () => {
  assert.equal(TIERS['DA12'], 'reflex', 'DA12 tier');
  assert.equal(CLASSES['DA12'], 'J', 'DA12 class');
  assert.equal(IMPLEMENTED.includes('DA12'), false, 'DA12 must not have a mechanical detector');
  assert.equal(IMPLEMENTED.length, 33, 'mechanical detector count must stay at 33');
});

test('da12-waiver accepts Reflex waiver for DA12 and rejects Floor waivers 40 and 46a', () => {
  const dir = join(FIX, 'da12-waiver');
  const design = readDesign(join(dir, 'DESIGN.md'));
  assert.ok(design.waiverSec, 'da12-waiver DESIGN.md must include Anti-slop Waivers section');
  const waiverLines = design.waiverSec.lines.filter((l) => /^-\s+waive\b/.test(l.text.trim()));
  assert.ok(waiverLines.length <= 3, `da12-waiver must keep total waivers <= 3, got ${waiverLines.length}`);
  assert.ok(
    waiverLines.some((l) => /^-\s+waive\s+DA12\b/.test(l.text.trim())),
    'da12-waiver DESIGN.md must include a DA12 waiver line'
  );

  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(
    notes.filter((n) => n.gate === 'DA12').length,
    0,
    `valid DA12 waiver must emit zero rejection NOTEs:\n${r.output}`
  );
  assert.equal(notes.length, 2, `expected exactly 2 Floor rejection NOTEs:\n${r.output}`);
  assert.deepEqual(
    notes.map((n) => n.gate).sort(),
    ['40', '46a'],
    `expected Floor rejection NOTEs for 40 and 46a:\n${r.output}`
  );
  for (const note of notes) {
    assert.equal(note.rule, 'waiver-rejected');
    assert.match(note.message, /waiver rejected/);
    assert.match(note.message, /Floor/);
  }
});

test('DA12 manual Reflex waiver rejects short, malformed, or ungrounded entries and accepts grounded reasons without changing exit code', () => {
  assertReflexWaiverValidation('DA12', { checkUngrounded: true });
});

test('DA13 is registered as a Reflex judgement gate with no mechanical detector', () => {
  assert.equal(TIERS['DA13'], 'reflex', 'DA13 tier');
  assert.equal(CLASSES['DA13'], 'J', 'DA13 class');
  assert.equal(IMPLEMENTED.includes('DA13'), false, 'DA13 must not have a mechanical detector');
  assert.equal(IMPLEMENTED.length, 33, 'mechanical detector count must stay at 33');
});

test('da13-waiver accepts Reflex waiver for DA13 and rejects Floor waivers 27 and 48', () => {
  const dir = join(FIX, 'da13-waiver');
  const design = readDesign(join(dir, 'DESIGN.md'));
  assert.ok(design.waiverSec, 'da13-waiver DESIGN.md must include Anti-slop Waivers section');
  const waiverLines = design.waiverSec.lines.filter((l) => /^-\s+waive\b/.test(l.text.trim()));
  assert.ok(waiverLines.length <= 3, `da13-waiver must keep total waivers <= 3, got ${waiverLines.length}`);
  assert.ok(
    waiverLines.some((l) => /^-\s+waive\s+DA13\b/.test(l.text.trim())),
    'da13-waiver DESIGN.md must include a DA13 waiver line'
  );

  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(
    notes.filter((n) => n.gate === 'DA13').length,
    0,
    `valid DA13 waiver must emit zero rejection NOTEs:\n${r.output}`
  );
  assert.equal(notes.length, 2, `expected exactly 2 Floor rejection NOTEs:\n${r.output}`);
  assert.deepEqual(
    notes.map((n) => n.gate).sort(),
    ['27', '48'],
    `expected Floor rejection NOTEs for 27 and 48:\n${r.output}`
  );
  for (const note of notes) {
    assert.equal(note.rule, 'waiver-rejected');
    assert.match(note.message, /waiver rejected/);
    assert.match(note.message, /Floor/);
  }
});

test('DA13 manual Reflex waiver rejects short, malformed, or ungrounded entries and accepts grounded reasons without changing exit code', () => {
  assertReflexWaiverValidation('DA13', { checkUngrounded: true });
});

test('DA14 is registered as a Reflex judgement gate with no mechanical detector', () => {
  assert.equal(TIERS['DA14'], 'reflex', 'DA14 tier');
  assert.equal(CLASSES['DA14'], 'J', 'DA14 class');
  assert.equal(IMPLEMENTED.includes('DA14'), false, 'DA14 must not have a mechanical detector');
  assert.equal(IMPLEMENTED.length, 33, 'mechanical detector count must stay at 33');
});

test('da14-waiver accepts Reflex waiver for DA14 and rejects Floor waivers 48 and 55a', () => {
  const dir = join(FIX, 'da14-waiver');
  const design = readDesign(join(dir, 'DESIGN.md'));
  assert.ok(design.waiverSec, 'da14-waiver DESIGN.md must include Anti-slop Waivers section');
  const waiverLines = design.waiverSec.lines.filter((l) => /^-\s+waive\b/.test(l.text.trim()));
  assert.ok(waiverLines.length <= 3, `da14-waiver must keep total waivers <= 3, got ${waiverLines.length}`);
  assert.ok(
    waiverLines.some((l) => /^-\s+waive\s+DA14\b/.test(l.text.trim())),
    'da14-waiver DESIGN.md must include a DA14 waiver line'
  );

  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(
    notes.filter((n) => n.gate === 'DA14').length,
    0,
    `valid DA14 waiver must emit zero rejection NOTEs:\n${r.output}`
  );
  assert.equal(notes.length, 2, `expected exactly 2 Floor rejection NOTEs:\n${r.output}`);
  assert.deepEqual(
    notes.map((n) => n.gate).sort(),
    ['48', '55a'],
    `expected Floor rejection NOTEs for 48 and 55a:\n${r.output}`
  );
  for (const note of notes) {
    assert.equal(note.rule, 'waiver-rejected');
    assert.match(note.message, /waiver rejected/);
    assert.match(note.message, /Floor/);
  }
});

test('DA14 manual Reflex waiver rejects short, malformed, or ungrounded entries and accepts grounded reasons without changing exit code', () => {
  assertReflexWaiverValidation('DA14', { checkUngrounded: true });
});

test('DA15 is registered as a Reflex judgement gate with no mechanical detector', () => {
  assert.equal(TIERS['DA15'], 'reflex', 'DA15 tier');
  assert.equal(CLASSES['DA15'], 'J', 'DA15 class');
  assert.equal(IMPLEMENTED.includes('DA15'), false, 'DA15 must not have a mechanical detector');
  assert.equal(IMPLEMENTED.length, 33, 'mechanical detector count must stay at 33');
});

test('da15-waiver accepts Reflex waiver for DA15 and rejects Floor waivers 26a and 40', () => {
  const dir = join(FIX, 'da15-waiver');
  const design = readDesign(join(dir, 'DESIGN.md'));
  assert.ok(design.waiverSec, 'da15-waiver DESIGN.md must include Anti-slop Waivers section');
  const waiverLines = design.waiverSec.lines.filter((l) => /^-\s+waive\b/.test(l.text.trim()));
  assert.ok(waiverLines.length <= 3, `da15-waiver must keep total waivers <= 3, got ${waiverLines.length}`);
  assert.ok(
    waiverLines.some((l) => /^-\s+waive\s+DA15\b/.test(l.text.trim())),
    'da15-waiver DESIGN.md must include a DA15 waiver line'
  );

  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  const notes = r.findings.filter((f) => f.grade === 'NOTE');
  assert.equal(
    notes.filter((n) => n.gate === 'DA15').length,
    0,
    `valid DA15 waiver must emit zero rejection NOTEs:\n${r.output}`
  );
  assert.equal(notes.length, 2, `expected exactly 2 Floor rejection NOTEs:\n${r.output}`);
  assert.deepEqual(
    notes.map((n) => n.gate).sort(),
    ['26a', '40'],
    `expected Floor rejection NOTEs for 26a and 40:\n${r.output}`
  );
  for (const note of notes) {
    assert.equal(note.rule, 'waiver-rejected');
    assert.match(note.message, /waiver rejected/);
    assert.match(note.message, /Floor/);
  }
  const proc = spawnSync(process.execPath, [SCRIPT, dir], { encoding: 'utf8' });
  assert.equal(proc.status, 0, proc.stderr + proc.stdout);
  assert.equal(proc.stderr, '');
  assert.match(proc.stdout, /NOTE 2/);
});

test('DA15 manual Reflex waiver rejects short, malformed, or ungrounded entries and accepts grounded reasons without changing exit code', () => {
  assertReflexWaiverValidation('DA15', { checkUngrounded: true });
});

test('waiver reason must relate to the page', () => {
  const design = PLAIN_DESIGN + '\n## Anti-slop Waivers\n\n- waive 1 · --font-display · quarterly velocity metrics demand neutrality everywhere\n';
  withProject({ 'DESIGN.md': design, 'index.html': page({ tokens: '--font-display: "Inter", sans-serif;' }) }, (dir) => {
    const r = check(dir);
    assert.ok(hits(r, '1', ['REFLEX']).length > 0, r.output);
    assert.ok(r.findings.some((f) => f.grade === 'NOTE' && /shares no word/.test(f.message)), r.output);
  });
});

test('scope component skips page-only and absence gates', () => {
  withProject({ 'Card.html': page({ body: '<section><p class="eyebrow">Features</p><h2>Tide tables</h2></section><button>Go</button>', clip: false }) }, (dir) => {
    const r = check(dir, ['--scope', 'component']);
    for (const g of ['54', '34', '26a', '26b']) assert.equal(hits(r, g).length, 0, `${g} under component scope:\n${r.output}`);
  });
});

test('--design overrides the walk-up and --json emits parseable output', () => {
  withProject({ 'index.html': page({ tokens: '--font-display: "Inter", sans-serif;' }) }, (dir) => {
    const r = run([dir, '--design', join(FIX, 'inter-declared', 'DESIGN.md'), '--json'], { cwd: dir });
    const j = JSON.parse(r.output);
    assert.ok(j.summary && Array.isArray(j.findings));
    assert.ok(j.findings.filter((f) => f.gate === '1').every((f) => f.grade === 'WAIVED'));
  });
});

test('directory walk skips node_modules, dist and dot directories', () => {
  const bad = page({ css: '.x { color: #336699; }' });
  withProject({ 'index.html': page(), 'node_modules/x/index.html': bad, 'dist/index.html': bad, '.cache/index.html': bad }, (dir) => {
    const r = check(dir);
    assert.equal(r.summary.files, 1);
    assert.equal(hits(r, '48').length, 0, r.output);
  });
});

test('text output: one line per finding plus a summary line', () => {
  const r = check(join(FIX, 'waive-floor'));
  const lines = r.output.split('\n');
  assert.match(lines[0], /^FAIL 27 \S+:\d+ .+ → .+$/);
  assert.match(lines[lines.length - 1], /^slop_check: Floor 1 FAIL/);
});

const cli = (...args) => spawnSync(process.execPath, [SCRIPT, ...args], { encoding: 'utf8' });

// A directory holding exactly these files, with no DESIGN.md added.
function withDir(files, fn) {
  const dir = mkdtempSync(join(tmpdir(), 'slop-check-bare-'));
  try {
    for (const [name, content] of Object.entries(files)) writeFileSync(join(dir, name), content);
    return fn(dir);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

// Nothing the script reads means the mechanical gates did not run. That is exit 2, never a pass.
const UNSCANNED = {
  'a directory holding only main.rs': { 'main.rs': 'fn main() {}\n' },
  'an empty directory': {},
  'a directory holding only DESIGN.md': { 'DESIGN.md': PLAIN_DESIGN },
};
for (const [label, files] of Object.entries(UNSCANNED)) {
  for (const flags of [[], ['--json']]) {
    test(`${label}${flags.length ? ' with --json' : ''}: exit 2, the gates did not run, stdout empty`, () => {
      withDir(files, (dir) => {
        const r = cli(dir, ...flags);
        assert.equal(r.status, 2, r.stdout);
        assert.equal(r.stdout, '');
        assert.match(r.stderr, /no scannable files/);
        assert.match(r.stderr, /mechanical gates did not run/);
        assert.ok(r.stderr.includes(dir), r.stderr);
        for (const kind of ['.css', '.html', '.jsx', '.tsx', '.vue', '.svelte', '.astro', 'tailwind.config.*']) {
          assert.ok(r.stderr.includes(kind), `stderr does not name ${kind}:\n${r.stderr}`);
        }
      });
    });
  }
}

test('a directory with one .html is checked as before: the summary line counts it', () => {
  withProject({ 'index.html': page() }, (dir) => {
    const r = cli(dir);
    assert.ok(r.status === 0 || r.status === 1, r.stderr);
    assert.equal(r.stderr, '');
    assert.match(r.stdout.trimEnd().split('\n').pop(), /^slop_check: Floor \d+ FAIL .* · files 1 · design /);
    const j = JSON.parse(cli(dir, '--json').stdout);
    assert.ok(j.summary.files >= 1);
  });
});

test('files the script cannot read next to one it can change nothing', () => {
  const alone = withProject({ 'index.html': page() }, (dir) => check(dir));
  const mixed = withProject({ 'index.html': page(), 'src/main.rs': 'fn main() {}\n' }, (dir) => check(dir));
  assert.equal(mixed.code, alone.code);
  assert.equal(mixed.summary.files, 1);
  assert.equal(mixed.output, alone.output);
});

test('exit codes over the CLI: 0 clean, 1 open findings, 2 bad arguments', () => {
  assert.equal(cli(join(FIX, 'eyebrow-pass')).status, 0);
  assert.equal(cli(join(FIX, 'slopped')).status, 1);
  assert.equal(cli().status, 2);
  assert.equal(cli(join(FIX, 'slopped'), '--scope', 'site').status, 2);
  assert.equal(cli(join(FIX, 'does-not-exist')).status, 2);
  assert.equal(cli(join(FIX, 'slopped'), '--bogus').status, 2);
  assert.equal(cli(join(FIX, 'slopped'), '--design', join(FIX, 'nope.md')).status, 2);
});

test('the project skill link runs the CLI and emits its JSON or diagnostic', () => {
  withProject({}, (dir) => {
    const link = join(dir, 'installed skill');
    symlinkSync(SKILL, link, process.platform === 'win32' ? 'junction' : 'dir');
    for (const [fixture, status] of [['eyebrow-pass', 0], ['slopped', 1], ['does-not-exist', 2]]) {
      const args = [join(FIX, fixture), '--json'];
      const direct = cli(...args);
      const linked = spawnSync(process.execPath, [join(link, 'scripts', 'slop_check.mjs'), ...args],
        { encoding: 'utf8', timeout: 15000 });
      assert.equal(linked.status, status);
      assert.equal(linked.stdout, direct.stdout);
      assert.equal(linked.stderr, direct.stderr);
      if (status === 2) assert.ok(linked.stderr);
      else assert.ok(JSON.parse(linked.stdout).summary.files > 0);
    }
  });
});

test('the script terminates on its own skill directory', () => {
  const r = spawnSync(process.execPath, [SCRIPT, SKILL], { encoding: 'utf8', timeout: 60000 });
  assert.ok(r.status === 0 || r.status === 1, r.stderr);
  assert.match(r.stdout, /slop_check: Floor/);
});

test('YAML reader handles block maps, flow maps and quoted scalars', () => {
  const y = parseYaml('name: "A: b"\nx-theme:\n  display: {class: mono, face: "JetBrains Mono"}\n  list:\n    - one\n    - two\ncolors:\n  ink: \'#111\'\n');
  assert.equal(y.name, 'A: b');
  assert.equal(y['x-theme'].display.class, 'mono');
  assert.equal(y['x-theme'].display.face, 'JetBrains Mono');
  assert.deepEqual(y['x-theme'].list, ['one', 'two']);
  assert.equal(y.colors.ink, '#111');
});

test('DESIGN.md omitted items emit contract NOTE (block, flow, >3 truncation) and exit 0 on clean HTML', () => {
  const blockDesign = PLAIN_DESIGN.replace(
    'description: Inline test case.\n',
    'description: Inline test case.\nomitted:\n  - dark mode palette\n  - print layout\n  - chart: colorblind ramp\n  - mobile nav drawer\n'
  );
  withProject({ 'DESIGN.md': blockDesign, 'index.html': page() }, (dir) => {
    const design = readDesign(join(dir, 'DESIGN.md'));
    assert.equal(design.fmLines.omitted, 4);

    const textRes = check(dir);
    assert.equal(textRes.code, 0, textRes.output);
    assert.equal(textRes.summary.fail, 0);
    assert.equal(textRes.summary.reflex, 0);
    assert.equal(textRes.summary.note, 1);
    const note = textRes.findings.find((f) => f.rule === 'design-omitted');
    assert.ok(note, textRes.output);
    assert.equal(note.gate, 'contract');
    assert.equal(note.tier, 'note');
    assert.equal(note.grade, 'NOTE');
    assert.equal(note.file, 'DESIGN.md');
    assert.equal(note.line, 4);
    assert.equal(note.message, 'DESIGN.md declares 4 omitted items: dark mode palette; print layout; chart: colorblind ramp; +1 more');
    assert.match(textRes.output, /^NOTE contract DESIGN\.md:4 DESIGN\.md declares 4 omitted items: dark mode palette; print layout; chart: colorblind ramp; \+1 more → /m);

    const jsonRes = check(dir, ['--json']);
    assert.equal(jsonRes.code, 0);
    const parsed = JSON.parse(jsonRes.output);
    assert.equal(parsed.summary.note, 1);
    assert.equal(parsed.findings.length, 1);
    assert.equal(parsed.findings[0].rule, 'design-omitted');
    assert.equal(parsed.findings[0].line, 4);
  });

  const flowDesign = PLAIN_DESIGN.replace(
    'description: Inline test case.\n',
    'description: Inline test case.\nomitted: [dark mode, print css]\n'
  );
  withProject({ 'DESIGN.md': flowDesign, 'index.html': page() }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 0, r.output);
    const note = r.findings.find((f) => f.rule === 'design-omitted');
    assert.ok(note, r.output);
    assert.equal(note.line, 4);
    assert.equal(note.message, 'DESIGN.md declares 2 omitted items: dark mode; print css');
  });

  const singleDesign = PLAIN_DESIGN.replace(
    'description: Inline test case.\n',
    'description: Inline test case.\nomitted:\n  - dark mode\n'
  );
  withProject({ 'DESIGN.md': singleDesign, 'index.html': page() }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 0, r.output);
    const note = r.findings.find((f) => f.rule === 'design-omitted');
    assert.ok(note, r.output);
    assert.equal(note.message, 'DESIGN.md declares 1 omitted item: dark mode');
  });
});

test('DESIGN.md status seed and draft emit contract NOTE in text and --json, exiting 0 on clean HTML', () => {
  for (const st of ['seed', 'draft']) {
    const designText = PLAIN_DESIGN.replace(
      'description: Inline test case.\n',
      `description: Inline test case.\nstatus: ${st}\n`
    );
    withProject({ 'DESIGN.md': designText, 'index.html': page() }, (dir) => {
      const design = readDesign(join(dir, 'DESIGN.md'));
      assert.equal(design.fmLines.status, 4);

      const textRes = check(dir);
      assert.equal(textRes.code, 0, textRes.output);
      assert.equal(textRes.summary.note, 1);
      const note = textRes.findings.find((f) => f.rule === 'design-status');
      assert.ok(note, textRes.output);
      assert.equal(note.gate, 'contract');
      assert.equal(note.tier, 'note');
      assert.equal(note.grade, 'NOTE');
      assert.equal(note.file, 'DESIGN.md');
      assert.equal(note.line, 4);
      assert.equal(note.message, `DESIGN.md status is "${st}" (not yet "verified")`);
      assert.match(textRes.output, new RegExp(`^NOTE contract DESIGN\\.md:4 DESIGN\\.md status is "${st}" \\(not yet "verified"\\) → `, 'm'));

      const jsonRes = check(dir, ['--json']);
      assert.equal(jsonRes.code, 0);
      const parsed = JSON.parse(jsonRes.output);
      assert.equal(parsed.summary.note, 1);
      assert.equal(parsed.findings[0].rule, 'design-status');
      assert.equal(parsed.findings[0].line, 4);
    });
  }
});

test('verified status, empty omitted list, and legacy DESIGN.md emit zero contract NOTEs', () => {
  const verifiedDesign = PLAIN_DESIGN.replace(
    'description: Inline test case.\n',
    'description: Inline test case.\nstatus: verified\nomitted: []\n'
  );
  const legacy = withProject({ 'index.html': page() }, (dir) => check(dir));
  const verified = withProject({ 'DESIGN.md': verifiedDesign, 'index.html': page() }, (dir) => check(dir));

  assert.equal(legacy.code, 0, legacy.output);
  assert.equal(legacy.summary.note, 0);
  assert.equal(legacy.findings.length, 0);

  assert.equal(verified.code, 0, verified.output);
  assert.equal(verified.summary.note, 0);
  assert.deepEqual(verified.findings, legacy.findings);
  assert.deepEqual(verified.summary, legacy.summary);
  assert.equal(verified.output, legacy.output);
});

test('contract NOTEs combined with an open Floor/House finding still exit 1', () => {
  const draftDesign = PLAIN_DESIGN.replace(
    'description: Inline test case.\n',
    'description: Inline test case.\nstatus: draft\nomitted:\n  - motion tokens\n'
  );
  withProject({ 'DESIGN.md': draftDesign, 'index.html': page({ css: '.x { transition: all .2s; }' }) }, (dir) => {
    const r = check(dir);
    assert.equal(r.code, 1, r.output);
    assert.ok(r.summary.fail > 0, r.output);
    assert.equal(r.summary.note, 2, r.output);
    assert.ok(r.findings.some((f) => f.rule === 'design-status'));
    assert.ok(r.findings.some((f) => f.rule === 'design-omitted'));
    assert.ok(hits(r, '10a', ['FAIL']).length > 0);
  });
});

test('contract-notes fixture reports draft status and omitted items via run() and CLI (text and --json)', () => {
  const dir = join(FIX, 'contract-notes');
  const r = check(dir);
  assert.equal(r.code, 0, r.output);
  assert.equal(r.summary.fail, 0, r.output);
  assert.equal(r.summary.reflex, 0, r.output);
  assert.equal(r.summary.note, 2, r.output);

  const statusNote = r.findings.find((f) => f.rule === 'design-status');
  const omittedNote = r.findings.find((f) => f.rule === 'design-omitted');
  assert.ok(statusNote, r.output);
  assert.ok(omittedNote, r.output);
  assert.equal(statusNote.line, 4);
  assert.equal(statusNote.file, 'DESIGN.md');
  assert.equal(omittedNote.line, 5);
  assert.equal(omittedNote.file, 'DESIGN.md');
  assert.match(omittedNote.message, /4 omitted items: dark-mode palette tokens; print stylesheet rules; chart: colorblind-safe series ramp; \+1 more/);

  const cliText = cli(dir);
  assert.equal(cliText.status, 0, cliText.stderr + cliText.stdout);
  assert.equal(cliText.stderr, '');
  assert.match(cliText.stdout, /NOTE contract .*DESIGN\.md:4 DESIGN\.md status is "draft"/);
  assert.match(cliText.stdout, /NOTE contract .*DESIGN\.md:5 DESIGN\.md declares 4 omitted items:/);
  assert.match(cliText.stdout, /NOTE 2/);

  const cliJson = cli(dir, '--json');
  assert.equal(cliJson.status, 0, cliJson.stderr + cliJson.stdout);
  assert.equal(cliJson.stderr, '');
  const j = JSON.parse(cliJson.stdout);
  assert.equal(j.summary.fail, 0);
  assert.equal(j.summary.reflex, 0);
  assert.equal(j.summary.note, 2);
  assert.ok(j.findings.some((f) => f.rule === 'design-status' && f.line === 4));
  assert.ok(j.findings.some((f) => f.rule === 'design-omitted' && f.line === 5));
});
