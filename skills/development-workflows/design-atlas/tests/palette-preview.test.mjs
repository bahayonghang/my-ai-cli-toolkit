import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import preview from '../assets/palette-preview.js';

const cli = fileURLToPath(new URL('../scripts/design_catalog.py', import.meta.url));
function exportSeed(seed) {
  return execFileSync('python', ['-X', 'utf8', cli, 'palette', '--seed', seed, '--format', 'json'], { encoding: 'utf8' });
}
const exported = exportSeed('#0D9488');

function pair(rows, fg, bg, state = 'default') {
  const row = rows.find(r => r.fg_role === fg && r.bg_role === bg && r.state === state);
  assert.ok(row, `missing ${state} ${fg}/${bg}`);
  return row;
}

const ink = rows => pair(rows, 'ink', 'canvas');
const decoration = rows => pair(rows, 'border-subtle', 'canvas');
const lightAccent = data => data.adjustments.find(a => a.mode === 'light' && a.role === 'accent-text');

function file(edit) {
  const data = JSON.parse(exported);
  edit?.(data);
  return new File([JSON.stringify(data)], 'palette.json');
}

async function load(edit) {
  let view;
  await preview.createImporter(state => { view = state; })(file(edit));
  return view;
}

test('loads both modes from the public CLI, matching by identity, not order or shared colours', async () => {
  const view = await load(data => {
    data.contrast.reverse();
    data.dark.contrast.reverse();
    data.adjustments.reverse();
  });
  assert.equal(view.status, 'pass');
  assert.equal(view.seed, '#0D9488');
  const source = JSON.parse(exported);
  const identity = (r, mode = r.mode) => JSON.stringify([mode, r.state, r.fg_role, r.bg_role]);
  assert.deepEqual(view.modes.map(group => group.mode).sort(), ['dark', 'light']);
  for (const mode of view.modes) {
    const group = mode.mode === 'light' ? source : source.dark;
    const expected = new Map(group.contrast.map(row => [identity(row), row.min]));
    const actual = new Map(mode.checks.map(row => [identity(row, mode.mode), row.min]));
    assert.equal(expected.size, group.contrast.length);
    assert.equal(actual.size, mode.checks.length);
    assert.deepEqual(actual, expected);
    assert.equal(mode.checks.filter(row => row.status === 'pass').length, 39);
    assert.equal(mode.checks.filter(row => row.status === 'report_only').length, 3);
    assert.equal(mode.colors['on-accent'], '#000000');
    const primary = mode.checks.find(row => row.bg_role === 'accent-fill');
    assert.equal(primary.ratio.toFixed(4), '5.6086');
    assert.equal(mode.adjustments.find(a => a.role === 'accent-text').final, mode.colors['accent-text']);
  }
});

test('a rejected file clears the prior result immediately; only the latest selection may restore it', async () => {
  let view;
  const open = preview.createImporter(state => { view = state; });
  await open(file());
  assert.equal(view.status, 'pass');
  const earlier = open(file());
  assert.equal(view.status, 'loading');
  assert.equal(view.modes, undefined);
  await open(new File(['{'], 'broken.json'));
  await earlier;
  assert.equal(view.status, 'error');
  assert.equal(view.modes, undefined);

  for (const edit of [
    data => { data.kind = 'dial'; },
    data => { data.schema_version = '1'; },
    data => { delete data.dark; },
    data => { delete data.dark.colors['control-edge']; },
    data => { data.dark.colors.canvas = ['#FFFFFF']; },
    data => { data.colors.focus = 'url(https://example.invalid/pixel)'; },
    data => { ink(data.contrast).fg = '#AAABBB00'; },
    data => { ink(data.dark.contrast).ratio = '21'; },
    data => { lightAccent(data).final = data.seed; },
    data => { data.notes = [{}]; },
  ]) {
    await open(file(edit));
    assert.equal(view.status, 'error', String(edit));
    assert.equal(view.modes, undefined);
  }

  const hostile = '<img src="https://example.invalid/pixel" onerror="alert(1)">';
  await open(file(data => {
    data.notes = [hostile];
    lightAccent(data).reason = hostile;
  }));
  assert.equal(view.status, 'pass');
  assert.deepEqual(view.notes, [hostile]);
  assert.equal(lightAccent(view.modes[0]).reason, hostile);
});

test('rejects duplicate names before trusting any JSON object, including escaped keys', async () => {
  let view;
  const open = preview.createImporter(state => { view = state; });
  for (const [key, extra] of [
    ['"kind"', '"kind":"dial",'],
    ['"colors"', '"\\u0063olors":{},'],
    ['"status"', '"status":"fail",'],
    ['"status"', '"st\\u0061tus":"fail",'],
    ['"reason"', '"reason":"unreported",'],
    ['"notes"', '"extra":[{"nested":{"x":0,"\\u0078":1}}],'],
  ]) {
    const text = exported.replace(key, extra + key);
    await open(new File([text], 'duplicate.json'));
    assert.equal(view.status, 'error', extra);
    assert.match(view.message, /重复/);
    assert.equal(view.modes, undefined);
  }
  const literal = String.raw`"status": "fail", "status": "pass", \\ { } :`;
  await open(file(data => { data.notes = [literal]; }));
  assert.equal(view.status, 'pass');
  assert.deepEqual(view.notes, [literal]);
});

test('a changed primary fill needs an adjustment in the same mode even when contrast still passes', async () => {
  for (const mode of ['light', 'dark']) {
    function adjust(data, record) {
      const group = mode === 'light' ? data : data.dark;
      const fill = group.contrast.find(r => r.bg_role === 'accent-fill');
      const hover = group.contrast.find(r => r.bg_role === 'accent-hover');
      group.colors['accent-fill'] = hover.bg;
      Object.assign(fill, { bg: hover.bg, ratio: hover.ratio });
      if (record) data.adjustments.push({
        mode, role: 'accent-fill', original: data.seed, final: hover.bg, reason: 'Stronger outline contrast',
      });
    }
    const incomplete = await load(data => adjust(data, false));
    assert.equal(incomplete.status, 'error');
    assert.match(incomplete.message, new RegExp(`${mode}.*accent-fill`));
    const recorded = await load(data => adjust(data, true));
    assert.equal(recorded.status, 'pass');
  }
});

test('missing seed adjustments cannot be inferred from contrast or notes', async () => {
  let view;
  const open = preview.createImporter(state => { view = state; });
  const yellow = exportSeed('#FFDA00');
  for (const [raw, mode, role] of [
    [exported, 'dark', 'accent-text'],
    [exported, 'light', 'accent-text'],
    [yellow, 'light', 'focus'],
  ]) {
    const data = JSON.parse(raw);
    data.adjustments = data.adjustments.filter(a => a.mode !== mode || a.role !== role);
    await open(new File([JSON.stringify(data)], 'omitted.json'));
    assert.equal(view.status, 'error');
    assert.match(view.message, new RegExp(`${mode}.*${role}`));
    assert.equal(view.modes, undefined);
    await open(new File([raw], 'complete.json'));
    assert.equal(view.status, 'pass');
  }
});

test('a dark-only warning failure remains visible even when the report claims success', async () => {
  for (const status of ['fail', 'pass']) {
    const view = await load(({ dark }) => {
      dark.colors['warning-text'] = '#929292';
      const row = dark.contrast.find(r => r.bg_role === 'warning-wash');
      Object.assign(row, { fg: '#929292', ratio: 4.06699302441361, status });
    });
    assert.equal(view.status, 'fail');
    assert.equal(view.modes[0].status, 'pass');
    const failure = view.modes[1].checks.find(row => row.status === 'fail');
    assert.equal(failure.bg_role, 'warning-wash');
    assert.equal(failure.ratio.toFixed(4), '4.0670');
    assert.equal(Boolean(failure.issue), status === 'pass');
  }
});

test('4.4961 is not 4.50: neither rounding nor a forged minimum can rescue a failed pair', async () => {
  const view = await load(data => {
    data.colors['warning-fill'] = '#797677';
    const row = data.contrast.find(r => r.bg_role === 'warning-fill');
    Object.assign(row, { bg: '#797677', ratio: 4.50, min: 3, status: 'pass' });
  });
  const row = view.modes[0].checks.find(r => r.bg_role === 'warning-fill');
  assert.equal(row.min, 4.5);
  assert.equal(row.ratio.toFixed(4), '4.4961');
  assert.equal(row.status, 'fail');
  assert.ok(row.issue);
  assert.equal(view.status, 'fail');
});

test('incomplete or inconsistent evidence is unverified even if the colours alone would pass', async () => {
  for (const edit of [
    rows => rows.splice(rows.indexOf(decoration(rows)), 1),
    rows => rows.push(ink(rows)),
    rows => Object.assign(ink(rows), pair(rows, 'muted', 'canvas')),
    rows => { ink(rows).mode = 'light'; },
    rows => { pair(rows, 'on-accent', 'accent-hover', 'hover').state = 'pressed'; },
    rows => { ink(rows).bg_role = 'accent-fill'; },
    rows => { ink(rows).fg = ink(rows).bg; },
    rows => { ink(rows).ratio -= 0.00001; },
    rows => { ink(rows).min = 3; },
    rows => { ink(rows).status = 'fail'; },
    rows => Object.assign(ink(rows), { ratio: null, status: 'unverified' }),
    rows => { decoration(rows).status = 'pass'; },
  ]) {
    const view = await load(data => edit(data.dark.contrast.reverse()));
    assert.equal(view.status, 'unverified', String(edit));
    assert.equal(view.modes[0].status, 'pass');
    assert.equal(view.modes[1].status, 'unverified');
    assert.ok(view.modes[1].checks.some(row => row.status === 'unverified' && row.issue));
  }
});
