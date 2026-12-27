'use strict';

// Classic script: local modules require a server in browsers with opaque file origins.
function luminance(hex) {
  const [r, g, b] = hex.slice(1).match(/../g).map(part => {
    const c = parseInt(part, 16) / 255;
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(fg, bg) {
  const a = luminance(fg), b = luminance(bg);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

// Seed v1 uses the identities in scripts/color_roles.py, including decorative pairs.
const families = ['accent', 'success', 'warning', 'danger', 'info'];
const surfaces = ['canvas', 'surface', 'surface-raised'];
const texts = ['ink', 'muted', ...families.map(name => `${name}-text`)];
const pair = (fg_role, bg_role, min = 4.5, state = 'default') => ({ fg_role, bg_role, min, state });
const pairs = [
  ...texts.flatMap(text => surfaces.map(bg => pair(text, bg))),
  ...families.map(name => pair(`${name}-text`, `${name}-wash`, 4.5, name === 'accent' ? 'selected' : 'default')),
  ...families.map(name => pair(`on-${name}`, `${name}-fill`)),
  pair('on-accent', 'accent-hover', 4.5, 'hover'),
  pair('on-accent', 'accent-pressed', 4.5, 'pressed'),
  ...surfaces.map(bg => pair('control-edge', bg, 3)),
  ...surfaces.map(bg => pair('focus', bg, 3, 'focus-visible')),
  ...surfaces.map(bg => pair('border-subtle', bg, null)),
];
const roles = new Set(pairs.flatMap(row => [row.fg_role, row.bg_role]));
const isText = value => typeof value === 'string';
const isHex = value => isText(value) && /^#[0-9A-F]{6}$/.test(value);
const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value);

class InvalidFile extends Error {}

function parseExport(text) {
  // In valid JSON each colon outside a string introduces one object member.
  // Duplicate names (including escaped equivalents) reduce the retained count.
  let members = 0;
  const data = JSON.parse(text, (_, value) => {
    if (isRecord(value)) members += Object.keys(value).length;
    return value;
  });
  for (const [token] of text.matchAll(/"(?:[^"\\]|\\.)*"|:/g)) {
    if (token === ':' && --members < 0) throw new InvalidFile('JSON含重复字段。');
  }
  return data;
}

function validate(data) {
  if (data?.kind !== 'seed' || data.schema_version !== 1 || !isHex(data.seed)) {
    throw new InvalidFile('需要用palette --seed导出的JSON（版本1）。');
  }
  if (!Array.isArray(data.notes) || !data.notes.every(isText) || !Array.isArray(data.adjustments)) {
    throw new InvalidFile('检查notes和adjustments数组。');
  }
  const groups = new Map([['light', data], ['dark', data.dark]]);
  for (const [mode, group] of groups) {
    if (!isRecord(group?.colors) || !Array.isArray(group.contrast)) {
      throw new InvalidFile(`${mode}需要colors和contrast。`);
    }
    for (const role of roles) {
      if (!isHex(group.colors[role])) throw new InvalidFile(`${mode}的${role}需要#RRGGBB色值。`);
    }
    if (Object.keys(group.colors).length !== roles.size) throw new InvalidFile(`${mode}有未知角色。`);
    group.contrast.forEach((row, index) => {
      if (!isRecord(row) || ![row.mode, row.state, row.fg_role, row.bg_role].every(isText)
          || ![row.fg, row.bg].every(v => v === null || isHex(v))
          || ![row.min, row.ratio].every(v => v === null || Number.isFinite(v))
          || !['pass', 'fail', 'unverified', 'report_only'].includes(row.status)) {
        throw new InvalidFile(`${mode}的第${index + 1}条色对格式错误。`);
      }
    });
  }
  const seen = new Set();
  for (const item of data.adjustments) {
    if (!isRecord(item) || !groups.has(item.mode) || !roles.has(item.role)
        || item.original !== data.seed || item.original === item.final
        || item.final !== groups.get(item.mode).colors[item.role] || !isText(item.reason)
        || !item.reason.trim() || seen.has(`${item.mode}:${item.role}`)) {
      throw new InvalidFile('调整记录与原色、模式或角色不一致。');
    }
    seen.add(`${item.mode}:${item.role}`);
  }
  for (const [mode, group] of groups) {
    // These roles start from the seed, unlike derived washes and interaction states.
    for (const role of ['accent-fill', 'accent-text', 'focus']) {
      if (group.colors[role] !== data.seed && !seen.has(`${mode}:${role}`)) {
        throw new InvalidFile(`${mode}的${role}与原色不一致，缺少调整记录。`);
      }
    }
  }
}

function verdict(rows) {
  if (rows.some(row => row.status === 'fail')) return 'fail';
  return rows.some(row => row.status === 'unverified') ? 'unverified' : 'pass';
}

function mismatch(report, expected, mode, fg, bg, ratio, result) {
  if (report === undefined) return '缺少报告行';
  if (report === null) return '报告行重复';
  if (report.mode !== mode || report.state !== expected.state) return '模式或状态不一致';
  if (report.min !== expected.min) return '用途阈值不一致';
  if (report.status === 'unverified' || report.ratio === null) return '报告未验证';
  if (report.fg !== fg || report.bg !== bg) return '报告与最终色不一致';
  // Allow only floating-point noise between Python and JS, never display rounding.
  if (Math.abs(report.ratio - ratio) > 1e-12) return '报告比值不一致';
  if (report.status !== result) return '报告判定不一致';
}

function inspectMode(mode, group, adjustments) {
  const { colors } = group;
  // Each role pair has exactly one legal state per mode in v1. Check both
  // fields explicitly so a displaced row can be explained at its intended use.
  const key = row => JSON.stringify([row.fg_role, row.bg_role]);
  const reports = new Map();
  for (const row of group.contrast) {
    const id = key(row);
    reports.set(id, reports.has(id) ? null : row);
  }
  const checks = pairs.map(expected => {
    const id = key(expected);
    const report = reports.get(id);
    reports.delete(id);
    const fg = colors[expected.fg_role], bg = colors[expected.bg_role];
    const ratio = contrast(fg, bg);
    const result = expected.min === null ? 'report_only' : ratio >= expected.min ? 'pass' : 'fail';
    const issue = mismatch(report, expected, mode, fg, bg, ratio, result);
    const status = issue && result !== 'fail' ? 'unverified' : result;
    return { ...expected, fg, bg, ratio, status, issue, report };
  });
  const issue = reports.size ? '报告含未定义的色对' : '';
  const result = verdict(checks);
  const status = issue && result !== 'fail' ? 'unverified' : result;
  return { mode, colors, checks, status, issue, adjustments: adjustments.filter(a => a.mode === mode) };
}

function createImporter(show) {
  let selection = 0;
  return async file => {
    const current = ++selection;
    show({ status: 'loading' });
    let data;
    try {
      const text = await file.text();
      if (current !== selection) return;
      data = parseExport(text);
      validate(data);
    } catch (error) {
      if (current !== selection) return;
      if (!(error instanceof InvalidFile || error instanceof SyntaxError || error instanceof DOMException
            || error instanceof RangeError)) throw error;
      const message = error instanceof InvalidFile ? error.message : '无法读取JSON，请检查文件和编码。';
      show({ status: 'error', message });
      return;
    }
    const modes = [inspectMode('light', data, data.adjustments), inspectMode('dark', data.dark, data.adjustments)];
    show({ status: verdict(modes), modes, seed: data.seed, notes: data.notes });
  };
}

const modeName = { light: '浅色', dark: '暗色' };
const labels = { pass: '通过', fail: '失败', unverified: '未验证', report_only: '只报告' };
const format = ratio => ratio === null ? '未验证' : `${ratio.toFixed(4)}:1`;
const element = (tag, text) => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};

function chip(hex) {
  const code = element('code', hex);
  const swatch = document.createElement('span');
  swatch.className = 'chip';
  swatch.style.backgroundColor = hex;
  code.prepend(swatch);
  return code;
}

function describe(row) {
  const use = {
    'accent-fill': '主按钮', 'accent-hover': '主按钮', 'accent-pressed': '主按钮',
    'accent-wash': '选中行', 'success-wash': '成功提示', 'warning-wash': '警告提示',
    'danger-wash': '危险提示', 'info-wash': '信息提示',
  }[row.bg_role] || { focus: '焦点环', 'control-edge': '控件边缘', muted: '辅助文字', ink: '正文' }[row.fg_role] || '色对';
  return `${use} · ${row.state} · ${row.fg_role} / ${row.bg_role}`;
}

function comparison(row) {
  const minimum = row.min === null ? '不设阈值' : `要求 ≥ ${row.min}:1`;
  return `复算 ${format(row.ratio)}，${minimum}${row.issue ? `，${row.issue}` : ''}`;
}

function renderEvidence(panel, group) {
  const changes = panel.querySelector('.changes div');
  if (!group.adjustments.length) changes.append(element('p', '没有调整记录。'));
  for (const a of group.adjustments) {
    const entry = element('div', `${a.role}　`);
    entry.className = 'entry';
    const reason = element('p', a.reason);
    reason.dir = 'auto';
    entry.append(chip(a.original), ' → ', chip(a.final), reason);
    changes.append(entry);
  }
  for (const [role, hex] of Object.entries(group.colors)) {
    const line = element('p', `${role}　`);
    line.className = 'row';
    line.append(chip(hex));
    changes.append(line);
  }
  for (const row of group.checks) {
    const entry = element('div', describe(row));
    entry.className = 'entry';
    const colors = document.createElement('p');
    colors.append(chip(row.fg), ' / ', chip(row.bg));
    const finding = element('p', `${labels[row.status]} · ${comparison(row)}`);
    if (row.issue || row.status === 'fail') finding.className = 'problem';
    entry.append(colors, finding);
    const r = row.report;
    if (r) {
      const min = r.min === null ? '无阈值' : `最低 ${r.min}:1`;
      entry.append(element('p', `文件：${r.fg ?? '?'} / ${r.bg ?? '?'}，${format(r.ratio)}，${min}，${r.status}`));
    }
    panel.querySelector(row.min === null ? '.decorative div' : '.required div').append(entry);
  }
}

function cssHex(value) {
  const parts = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(value);
  if (!parts) return null;
  return '#' + parts.slice(1).map(c => Number(c).toString(16).padStart(2, '0')).join('').toUpperCase();
}

function enableMeasurements(panel) {
  const details = panel.querySelector('.measure');
  const output = details.querySelector('div');
  const button = panel.querySelector('.primary');
  const card = panel.querySelector('.card');
  const stateLabel = card.querySelector('small');
  function measure() {
    const state = button.matches(':active') ? '按下' : button.matches(':hover') ? '悬停' : '默认';
    stateLabel.textContent = `主按钮 · ${state}`;
    if (!details.open || panel.hidden) return;
    const lines = [element('p', '只测下列不透明样本。用Tab聚焦主按钮，或用鼠标悬停、按住。')];
    function sample(name, source, surface, prop = 'color', min = 4.5) {
      const fg = cssHex(getComputedStyle(source)[prop]);
      const bg = cssHex(getComputedStyle(surface).backgroundColor);
      if (!fg || !bg) {
        lines.push(element('p', `${name} · 未验证`));
        return;
      }
      const ratio = contrast(fg, bg);
      const verdict = ratio >= min ? '通过' : '失败';
      lines.push(element('p', `${name} · ${fg} / ${bg} · ${format(ratio)}（≥ ${min}:1）${verdict}`));
    }
    sample(`主按钮文字 · ${state}`, button, button);
    sample('按钮边缘', button, card, 'borderTopColor', 3);
    const fill = cssHex(getComputedStyle(button).backgroundColor);
    const surround = cssHex(getComputedStyle(card).backgroundColor);
    if (fill && surround) {
      lines.push(element('p', `填充与卡片 · ${format(contrast(fill, surround))}（仅供参考，以文字和边缘辨认按钮）`));
    }
    if (button.matches(':focus-visible')) sample('焦点环', button, card, 'outlineColor', 3);
    else lines.push(element('p', '焦点环 · 未验证（主按钮未显示焦点）'));
    const stripe = panel.querySelector('tbody tr:nth-child(even):not(:has([aria-pressed=true]))');
    if (stripe) sample('条纹辅助文字', stripe.lastElementChild, stripe);
    else lines.push(element('p', '条纹辅助文字 · 未验证（无未选中条纹）'));
    for (const notice of panel.querySelectorAll('.alerts p')) sample(notice.firstElementChild.textContent, notice, notice);
    output.replaceChildren(...lines);
  }
  details.addEventListener('toggle', measure);
  for (const event of ['pointerenter', 'pointerleave', 'pointerdown', 'pointerup', 'keydown', 'keyup', 'focus', 'blur']) {
    button.addEventListener(event, () => requestAnimationFrame(measure));
  }
  return measure;
}

function setupExample(panels) {
  const forms = panels.map(p => p.querySelector('form'));
  const fields = forms.map(form => form.querySelector('input'));
  const measure = panels.map(enableMeasurements);
  function addTask(name, step, selected = false) {
    const picks = [];
    for (const panel of panels) {
      const row = document.querySelector('#task').content.firstElementChild.cloneNode(true);
      const pick = row.querySelector('button');
      picks.push(pick);
      const body = panel.querySelector('tbody');
      const nameCell = row.cells[1];
      nameCell.id = `${panel.dataset.mode}-name-${body.rows.length}`;
      nameCell.append(element('bdi', name));
      pick.setAttribute('aria-labelledby', `${panel.dataset.mode}-select ${nameCell.id}`);
      pick.setAttribute('aria-pressed', selected);
      pick.addEventListener('click', () => {
        selected = !selected;
        for (const item of picks) item.setAttribute('aria-pressed', selected);
        for (const refresh of measure) refresh();
      });
      row.cells[2].textContent = step;
      body.append(row);
    }
  }
  addTask('检查字体', '排版', true);
  addTask('核对页码', '校对');
  addTask('确认出血', '制版');

  function update(value, { error = '', added = '' } = {}) {
    fields.forEach((field, index) => {
      if (field.value !== value) field.value = value;
      field.setAttribute('aria-invalid', Boolean(error));
      const feedback = forms[index].querySelector('.feedback');
      feedback.textContent = error;
      if (added) feedback.append('已添加：', element('bdi', added));
    });
  }
  for (const form of forms) {
    form.addEventListener('input', event => update(event.target.value));
    form.addEventListener('submit', event => {
      event.preventDefault();
      const field = form.querySelector('input');
      const name = field.value.trim();
      if (!name) {
        update('', { error: '错误：请填写任务名称。' });
        field.focus();
        return;
      }
      addTask(name, '待定');
      update('', { added: name });
      for (const refresh of measure) refresh();
    });
  }
  return measure;
}

function makePanel(group) {
  const panel = document.querySelector('#panel').content.firstElementChild.cloneNode(true);
  panel.dataset.mode = group.mode;
  const sample = panel.querySelector('.sample');
  for (const [role, hex] of Object.entries(group.colors)) sample.style.setProperty(`--${role}`, hex);
  sample.querySelector('h2').textContent = modeName[group.mode];
  const required = group.checks.filter(row => row.min !== null).length;
  sample.querySelector('small').textContent = `必检${required}对，装饰${group.checks.length - required}对 · ${labels[group.status]}`;
  sample.querySelector('th').id = `${group.mode}-select`;
  const field = sample.querySelector('input');
  field.id = `${group.mode}-task`;
  sample.querySelector('label').htmlFor = field.id;
  const feedback = sample.querySelector('.feedback');
  feedback.id = `${group.mode}-feedback`;
  field.setAttribute('aria-describedby', feedback.id);
  const help = sample.querySelector('.help');
  help.addEventListener('keydown', event => { if (event.key === 'Escape') help.open = false; });
  help.addEventListener('focusout', () => { help.open = false; });
  renderEvidence(panel, group);
  return panel;
}

function setupPreview() {
  const input = document.querySelector('input[type=file]');
  const result = document.querySelector('#result');
  const workspace = document.querySelector('#workspace');
  const panels = document.querySelector('#panels');
  const notes = document.querySelector('#notes');
  const radios = document.querySelector('.choice');
  const load = createImporter(view => {
    result.replaceChildren();
    result.dataset.status = view.status;
    workspace.hidden = true;
    document.querySelector('#start').hidden = view.status !== 'error';
    panels.replaceChildren();
    radios.onchange = null;
    notes.open = false;
    notes.querySelector('ul').replaceChildren();
    document.querySelector('#seed').replaceChildren();
    if (view.status === 'loading') {
      result.textContent = '正在读取文件…';
      return;
    }
    if (view.status === 'error') {
      result.textContent = `未验证：${view.message} 请重新选择文件。`;
      return;
    }
    const summary = view.status === 'pass' ? '浅色和暗色色对复算通过，仅代表文件中的不透明色对。'
      : `${labels[view.status]} · 仅供诊断，不可交付。`;
    result.append(element('strong', summary));
    for (const group of view.modes) {
      const mode = modeName[group.mode];
      if (group.issue) result.append(element('p', `${mode} · ${group.issue}`));
      for (const row of group.checks) {
        if (row.issue || row.status === 'fail') {
          result.append(element('p', `${mode} · ${labels[row.status]} · ${describe(row)} · ${comparison(row)}`));
        }
      }
    }
    document.querySelector('#seed').append(chip(view.seed));
    for (const note of view.notes) {
      const item = element('li', note);
      item.dir = 'auto';
      notes.querySelector('ul').append(item);
    }
    notes.hidden = !view.notes.length;
    const columns = view.modes.map(makePanel);
    panels.append(...columns);
    const measure = setupExample(columns);
    radios.querySelector('[value=both]').checked = true;
    radios.onchange = event => {
      const mode = event.target.value;
      columns.forEach((column, index) => {
        column.hidden = mode !== 'both' && mode !== column.dataset.mode;
        measure[index]();
      });
    };
    workspace.hidden = false;
  });
  input.addEventListener('change', () => {
    const [file] = input.files;
    input.value = '';
    if (file) load(file);
  });
}

if (typeof module !== 'undefined') module.exports = { createImporter };
else setupPreview();
