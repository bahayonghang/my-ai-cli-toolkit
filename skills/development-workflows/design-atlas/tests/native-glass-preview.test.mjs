/** The standalone preview ships its own offline implementation of the #193 contract. */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const read = path => readFileSync(new URL(path, import.meta.url), 'utf8');
const html = read('../assets/reference/native-glass/index.html');
const rows = JSON.parse(read('fixtures/material-decisions.json'));

const script = html.match(/<script id="material-decision">([\s\S]+?)<\/script>/);
assert.ok(script, 'standalone material simulation');
const simulate = runInNewContext(script[1] + '\nresolvePreview');

test('the offline preview resolves preference, constraints and recovery for each material case', () => {
  for (const {id, request, contract, host, settings, expected, restore} of rows) {
    const actual = simulate({request, contract, host, settings});
    assert.deepEqual({...actual}, expected, id);
    const {host: restoredHost, ...recovery} = restore;
    const after = simulate({
      request: {selection: actual.preference},
      host: {...host, ...restoredHost},
      settings: {reduce_motion: settings.reduce_motion},
    });
    assert.deepEqual({...after}, {preference: expected.preference, ...recovery}, id + ' restored');
  }
});

test('mentioning advanced glass cannot activate it / 提到 HyperGlass 不等于选择', () => {
  const {host, settings} = rows.find(row => row.id === 'explicit-hyperglass');
  for (const prompt of ['Compare HyperGlass and Mica', '对比 HyperGlass 和 Mica']) {
    const request = {selection: 'auto', prompt};
    assert.equal(simulate({request, host, settings}).effective, 'mica');
    assert.equal(simulate({request, host, settings, contract: 'custom'}).effective, 'preserve');
  }
});

test('malformed material lists cannot grant capture or a system backdrop', () => {
  const row = rows.find(row => row.id === 'explicit-hyperglass');
  for (const materials of ['no-hyperglass', 'mica', null, {}, undefined, ['hyperglass', 1], ['mica', ' ']]) {
    const actual = simulate({...row, host: {...row.host, materials}});
    assert.deepEqual({...actual}, {
      preference: 'hyperglass', effective: 'solid', reason: 'unsupported', capture: false, ground: 'theme',
    }, JSON.stringify(materials));
  }
});

test('only boolean true grants capture permission', () => {
  const row = rows.find(row => row.id === 'explicit-hyperglass');
  for (const capture_permission of ['true', 'false', 1, null, undefined]) {
    const actual = simulate({...row, host: {...row.host, capture_permission}});
    assert.deepEqual({...actual}, {
      preference: 'hyperglass', effective: 'mica', reason: 'permission', capture: false, ground: 'theme',
    }, JSON.stringify(capture_permission));
  }
});
