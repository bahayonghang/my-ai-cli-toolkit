#!/usr/bin/env node
/**
 * Real-browser 6x2 runtime verification for style:ink-paper offline reference page (#97).
 * Zero external dependencies: plain Node 20+ driving Chromium/Edge via CDP pipe.
 */
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, '..', '..', '..', '..');
const SKILL_ROOT = path.join(REPO_ROOT, 'skills', 'development-workflows', 'design-atlas');
const REF_HTML = path.join(SKILL_ROOT, 'assets', 'reference', 'ink-paper', 'index.html');
const PALETTES_JSON = path.join(SKILL_ROOT, 'assets', 'catalog', 'overlays', 'palettes.json');

const PRESETS = ['flexoki', 'stone-brass', 'rose-pine', 'everforest', 'kanagawa', 'nord-slate'];
const MODES = ['light', 'dark'];

function findBrowser() {
  const candidates = [];
  if (process.env.CHROME_PATH) candidates.push(process.env.CHROME_PATH);
  if (process.platform === 'win32') {
    for (const root of [process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LocalAppData].filter(Boolean)) {
      candidates.push(path.join(root, 'Microsoft', 'Edge', 'Application', 'msedge.exe'));
      candidates.push(path.join(root, 'Google', 'Chrome', 'Application', 'chrome.exe'));
    }
  } else if (process.platform === 'darwin') {
    candidates.push(
      '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    );
  } else {
    candidates.push('/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/microsoft-edge');
  }
  const found = candidates.find((p) => existsSync(p));
  if (!found) throw new Error('No Chromium/Edge executable found');
  return found;
}

function rgbToHex(rgb) {
  const m = /rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/.exec(String(rgb).trim());
  if (!m) return String(rgb);
  return (
    '#' +
    [m[1], m[2], m[3]]
      .map((n) => Number(n).toString(16).padStart(2, '0').toUpperCase())
      .join('')
  );
}

class CdpPipe {
  constructor(input, output, proc) {
    this.input = input;
    this.output = output;
    this.nextId = 1;
    this.pending = new Map();
    this.events = [];
    this.listeners = [];
    let pendingBuf = Buffer.alloc(0);
    output.on('data', (chunk) => {
      pendingBuf = Buffer.concat([pendingBuf, chunk]);
      let idx;
      while ((idx = pendingBuf.indexOf(0)) !== -1) {
        const frame = pendingBuf.subarray(0, idx);
        pendingBuf = pendingBuf.subarray(idx + 1);
        if (!frame.length) continue;
        const msg = JSON.parse(frame.toString('utf8'));
        if (msg.id) {
          const entry = this.pending.get(msg.id);
          if (!entry) continue;
          this.pending.delete(msg.id);
          clearTimeout(entry.timer);
          if (msg.error) entry.reject(new Error(`CDP ${msg.error.code}: ${msg.error.message}`));
          else entry.resolve(msg.result ?? {});
        } else if (msg.method) {
          this.events.push(msg);
          for (const fn of this.listeners) fn(msg);
        }
      }
    });
    const rejectAll = (err) => {
      for (const { reject, timer } of this.pending.values()) {
        clearTimeout(timer);
        reject(err);
      }
      this.pending.clear();
    };
    output.on('error', rejectAll);
    proc.on('error', rejectAll);
    proc.on('exit', (code) => rejectAll(new Error(`Browser exited with code ${code}`)));
  }

  onEvent(fn) {
    this.listeners.push(fn);
  }

  send(method, params = {}, sessionId) {
    const id = this.nextId++;
    const msg = { id, method, params };
    if (sessionId) msg.sessionId = sessionId;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`CDP timeout: ${method}`));
      }, 30_000);
      this.pending.set(id, { resolve, reject, timer });
      this.input.write(`${JSON.stringify(msg)}\0`);
    });
  }
}

function assertEq(actual, expected, label) {
  if (actual !== expected) {
    throw new Error(`Assertion failed [${label}]: got ${JSON.stringify(actual)}, expected ${JSON.stringify(expected)}`);
  }
}

async function main() {
  const palettes = JSON.parse(readFileSync(PALETTES_JSON, 'utf8'));
  const spec = palettes['style:ink-paper'];
  const htmlBytes = readFileSync(REF_HTML);

  const server = createServer((req, res) => {
    if (req.url === '/' || req.url === '/index.html') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(htmlBytes);
    } else {
      res.writeHead(404).end('Not found');
    }
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address();
  const baseUrl = `http://127.0.0.1:${port}`;
  const pageUrl = `${baseUrl}/index.html`;

  const browserPath = findBrowser();
  const profileDir = mkdtempSync(path.join(tmpdir(), 'ink-paper-cdp-'));
  const proc = spawn(
    browserPath,
    [
      '--headless=new',
      '--disable-gpu',
      '--no-first-run',
      '--no-default-browser-check',
      '--disable-background-networking',
      '--disable-extensions',
      '--remote-debugging-pipe',
      `--user-data-dir=${profileDir}`,
      'about:blank',
    ],
    { stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] },
  );

  const cdp = new CdpPipe(proc.stdio[3], proc.stdio[4], proc);
  const requests = [];
  const consoleErrors = [];
  let loadResolve;
  const loadPromise = new Promise((r) => { loadResolve = r; });

  cdp.onEvent((msg) => {
    if (msg.method === 'Network.requestWillBeSent') {
      const url = msg.params.request?.url ?? '';
      requests.push({
        url,
        resource_type: msg.params.type ?? 'unknown',
        external: !url.startsWith(`${baseUrl}/`) && !url.startsWith('data:'),
      });
    } else if (msg.method === 'Page.loadEventFired') {
      loadResolve?.();
    } else if (msg.method === 'Runtime.exceptionThrown') {
      consoleErrors.push(msg.params.exceptionDetails?.text ?? 'Runtime exception');
    } else if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
      consoleErrors.push(JSON.stringify(msg.params.args));
    }
  });

  const states = [];
  let browserVersion = 'unknown';
  let focusCheck;
  let popoverVisible;
  let desktopLayout;
  let mobileLayout;

  try {
    const ver = await cdp.send('Browser.getVersion');
    browserVersion = ver.product || 'Chromium';
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const send = (method, params = {}) => cdp.send(method, params, sessionId);
    const evalJson = async (expr) => {
      const res = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
      if (res.exceptionDetails) throw new Error(res.exceptionDetails.text || 'JS eval error');
      return res.result?.value;
    };

    await send('Page.enable');
    await send('Network.enable');
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride', {
      width: 1280, height: 800, deviceScaleFactor: 1, mobile: false,
    });

    await send('Page.navigate', { url: pageUrl });
    await loadPromise;
    await new Promise((r) => setTimeout(r, 150));

    const captureFull = async (filename) => {
      const { data } = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true });
      writeFileSync(path.join(__dirname, filename), Buffer.from(data, 'base64'));
    };

    // Walk all 6 presets x 2 modes = 12 combinations via real page button clicks
    for (const preset of PRESETS) {
      await evalJson(`document.querySelector('[data-select-preset="${preset}"]').click()`);
      for (const mode of MODES) {
        await evalJson(`document.querySelector('[data-select-theme="${mode}"]').click()`);
        const expected = spec.presets[preset][mode];
        const measured = await evalJson(`(() => {
          const rs = getComputedStyle(document.documentElement);
          const body = getComputedStyle(document.body);
          const sidebar = getComputedStyle(document.querySelector('.sidebar'));
          const raised = getComputedStyle(document.getElementById('raised-popover'));
          const input = getComputedStyle(document.getElementById('doc-query'));
          const ph = getComputedStyle(document.getElementById('doc-query'), '::placeholder');
          const disabledEl = document.getElementById('doc-locked');
          const disabledStyle = getComputedStyle(disabledEl);
          const primaryBtn = getComputedStyle(document.querySelector('.btn-primary'));
          const replFirst = document.querySelector('#replacement-body tr td:nth-child(3)')?.textContent?.trim();
          const replSecond = document.querySelector('#replacement-body tr:nth-child(2) td:nth-child(4)')?.textContent?.trim();
          return {
            attr_preset: document.documentElement.getAttribute('data-color-preset'),
            attr_theme: document.documentElement.getAttribute('data-theme'),
            status_text: document.getElementById('active-status').textContent.trim(),
            tokens: {
              canvas: rs.getPropertyValue('--color-canvas').trim().toUpperCase(),
              surface: rs.getPropertyValue('--color-surface').trim().toUpperCase(),
              'surface-raised': rs.getPropertyValue('--color-surface-raised').trim().toUpperCase(),
              ink: rs.getPropertyValue('--color-ink').trim().toUpperCase(),
              muted: rs.getPropertyValue('--color-muted').trim().toUpperCase(),
              subtle: rs.getPropertyValue('--color-subtle').trim().toUpperCase(),
              'control-edge': rs.getPropertyValue('--color-control-edge').trim().toUpperCase(),
              'accent-fill': rs.getPropertyValue('--color-accent-fill').trim().toUpperCase(),
              'accent-text': rs.getPropertyValue('--color-accent-text').trim().toUpperCase(),
              'on-accent': rs.getPropertyValue('--color-on-accent').trim().toUpperCase(),
            },
            painted: {
              body_bg: body.backgroundColor,
              body_color: body.color,
              sidebar_bg: sidebar.backgroundColor,
              raised_bg: raised.backgroundColor,
              input_border: input.borderTopColor,
              placeholder_color: ph.color,
              disabled_color: disabledStyle.color,
              disabled_border_style: disabledStyle.borderTopStyle,
              disabled_attr: disabledEl.disabled,
              disabled_aria: disabledEl.getAttribute('aria-disabled'),
              btn_primary_bg: primaryBtn.backgroundColor,
              btn_primary_color: primaryBtn.color,
            },
            repl_light_canvas: replFirst,
            repl_dark_canvas: replSecond,
          };
        })()`);

        const paintedHex = {
          body_bg: rgbToHex(measured.painted.body_bg),
          body_color: rgbToHex(measured.painted.body_color),
          sidebar_bg: rgbToHex(measured.painted.sidebar_bg),
          raised_bg: rgbToHex(measured.painted.raised_bg),
          input_border: rgbToHex(measured.painted.input_border),
          placeholder_color: rgbToHex(measured.painted.placeholder_color),
          disabled_color: rgbToHex(measured.painted.disabled_color),
          btn_primary_bg: rgbToHex(measured.painted.btn_primary_bg),
          btn_primary_color: rgbToHex(measured.painted.btn_primary_color),
        };

        assertEq(measured.attr_preset, preset, `${preset}.${mode}.attr_preset`);
        assertEq(measured.attr_theme, mode, `${preset}.${mode}.attr_theme`);
        for (const [k, v] of Object.entries(measured.tokens)) {
          assertEq(v, expected[k], `${preset}.${mode}.token.${k}`);
        }
        assertEq(paintedHex.body_bg, expected.canvas, `${preset}.${mode}.body_bg`);
        assertEq(paintedHex.body_color, expected.ink, `${preset}.${mode}.body_color`);
        assertEq(paintedHex.sidebar_bg, expected.surface, `${preset}.${mode}.sidebar_bg`);
        assertEq(paintedHex.raised_bg, expected['surface-raised'], `${preset}.${mode}.raised_bg`);
        assertEq(paintedHex.input_border, expected['control-edge'], `${preset}.${mode}.input_border`);
        assertEq(paintedHex.placeholder_color, expected.muted, `${preset}.${mode}.placeholder`);
        assertEq(paintedHex.disabled_color, expected.subtle, `${preset}.${mode}.disabled_color`);
        assertEq(paintedHex.btn_primary_bg, expected['accent-fill'], `${preset}.${mode}.btn_bg`);
        assertEq(paintedHex.btn_primary_color, expected['on-accent'], `${preset}.${mode}.btn_fg`);
        assertEq(measured.painted.disabled_attr, true, `${preset}.${mode}.disabled_attr`);
        assertEq(measured.painted.disabled_aria, 'true', `${preset}.${mode}.disabled_aria`);
        assertEq(measured.painted.disabled_border_style, 'dashed', `${preset}.${mode}.disabled_border`);
        assertEq(measured.repl_light_canvas, spec.presets[preset].light.canvas, `${preset}.repl_light`);
        assertEq(measured.repl_dark_canvas, spec.presets[preset].dark.canvas, `${preset}.repl_dark`);

        states.push({
          preset,
          mode,
          status_text: measured.status_text,
          tokens: measured.tokens,
          painted_hex: paintedHex,
        });

        if (preset === 'flexoki' && mode === 'light') await captureFull('flexoki-light-1280.png');
        if (preset === 'flexoki' && mode === 'dark') await captureFull('flexoki-dark-1280.png');
        if (preset === 'stone-brass' && mode === 'light') await captureFull('stone-brass-light-1280.png');
        if (preset === 'nord-slate' && mode === 'dark') await captureFull('nord-slate-dark-1280.png');
      }
    }

    // Popover toggle + keyboard focus ring + desktop 1280px layout
    await evalJson(`document.querySelector('[data-select-preset="flexoki"]').click()`);
    await evalJson(`document.querySelector('[data-select-theme="light"]').click()`);
    await evalJson(`document.getElementById('toggle-popover-note').click()`);
    popoverVisible = await evalJson(`!document.getElementById('popover-note').hidden`);
    assertEq(popoverVisible, true, 'popover_visible');

    await evalJson(`document.getElementById('doc-query').focus()`);
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 });
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', modifiers: 8, windowsVirtualKeyCode: 9 });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', modifiers: 8, windowsVirtualKeyCode: 9 });
    focusCheck = await evalJson(`(() => {
      const el = document.activeElement;
      const st = getComputedStyle(el);
      return {
        id: el.id,
        matches_focus_visible: el.matches(':focus-visible'),
        outline_style: st.outlineStyle,
        outline_width: st.outlineWidth,
        outline_color: st.outlineColor,
      };
    })()`);
    focusCheck.outline_hex = rgbToHex(focusCheck.outline_color);
    assertEq(focusCheck.id, 'doc-query', 'focus.id');
    assertEq(focusCheck.matches_focus_visible, true, 'focus.focus_visible');
    assertEq(focusCheck.outline_style, 'solid', 'focus.outline_style');
    assertEq(focusCheck.outline_width, '2px', 'focus.outline_width');
    assertEq(focusCheck.outline_hex, spec.presets.flexoki.light['accent-fill'], 'focus.outline_hex');

    const measureBoundsExpr = `(() => {
      const vw = window.innerWidth;
      const selectors = [
        '.workbench', '.sidebar', '.main-pane', '.page-head', '.placeholder-tag',
        '.metric-card', '.badges-row .badge', '.head-row .badge', '.metric-card .badge',
        '.panel', '.raised-panel', '.swatch-card', '.table-wrap', '.code-block', '.chip-btn',
        '.btn-primary', '.btn-danger', '.btn-secondary', '.btn-disabled', '.text-input'
      ];
      const clipped = [];
      for (const sel of selectors) {
        for (const el of document.querySelectorAll(sel)) {
          const r = el.getBoundingClientRect();
          if (r.width === 0 && r.height === 0) continue;
          if (r.right > vw + 1 || r.left < -1) {
            clipped.push({ sel, left: Math.round(r.left), right: Math.round(r.right), vw });
          }
        }
      }
      return {
        viewport_w: vw,
        scroll_w: document.documentElement.scrollWidth,
        client_w: document.documentElement.clientWidth,
        sidebar_right: document.querySelector('.sidebar').getBoundingClientRect().right,
        sidebar_bottom: document.querySelector('.sidebar').getBoundingClientRect().bottom,
        main_left: document.querySelector('.main-pane').getBoundingClientRect().left,
        main_top: document.querySelector('.main-pane').getBoundingClientRect().top,
        clipped,
      };
    })()`;

    desktopLayout = await evalJson(measureBoundsExpr);
    assertEq(desktopLayout.scroll_w <= desktopLayout.client_w, true, 'desktop_no_overflow');
    assertEq(desktopLayout.clipped.length, 0, `desktop_no_clipped_elements:${JSON.stringify(desktopLayout.clipped.slice(0, 3))}`);
    assertEq(desktopLayout.main_left >= desktopLayout.sidebar_right - 1, true, 'desktop_side_by_side');

    // Mobile 375px layout & screenshot
    await send('Emulation.setDeviceMetricsOverride', {
      width: 375, height: 812, deviceScaleFactor: 1, mobile: true,
    });
    await new Promise((r) => setTimeout(r, 100));
    mobileLayout = await evalJson(measureBoundsExpr);
    assertEq(mobileLayout.scroll_w <= mobileLayout.client_w, true, 'mobile_no_overflow');
    assertEq(mobileLayout.clipped.length, 0, `mobile_no_clipped_elements:${JSON.stringify(mobileLayout.clipped.slice(0, 3))}`);
    assertEq(mobileLayout.main_top >= mobileLayout.sidebar_bottom - 1, true, 'mobile_stacked');
    await captureFull('flexoki-light-375.png');

    await cdp.send('Browser.close').catch(() => {});
  } finally {
    await new Promise((resolve) => {
      if (proc.exitCode !== null) return resolve();
      proc.once('exit', resolve);
      proc.kill();
      setTimeout(resolve, 2000);
    });
    server.close();
    for (let attempt = 0; attempt < 5; attempt++) {
      try {
        rmSync(profileDir, { recursive: true, force: true });
        break;
      } catch {
        await new Promise((r) => setTimeout(r, 200));
      }
    }
  }

  const distinct = new Set(
    states.map((s) => `${s.painted_hex.body_bg}|${s.painted_hex.sidebar_bg}|${s.painted_hex.btn_primary_bg}`),
  );
  assertEq(distinct.size, 12, 'distinct_12_states');
  const external = requests.filter((r) => r.external);
  assertEq(external.length, 0, 'zero_external_requests');
  assertEq(consoleErrors.length, 0, 'zero_console_errors');

  const summary = {
    environment: {
      os: `${process.platform} ${process.arch}`,
      node: process.version,
      browser: browserVersion,
      headless: true,
      gpu_disabled: true,
      driver: 'Node 20 native CDP (--remote-debugging-pipe)',
    },
    external_requests: external.length,
    total_requests: requests.length,
    console_errors: consoleErrors,
    states_verified: states.length,
    distinct_painted_triples: distinct.size,
    popover_visible_on_click: popoverVisible,
    keyboard_focus_ring: focusCheck,
    desktop_1280: {
      scroll_width: desktopLayout.scroll_w,
      client_width: desktopLayout.client_w,
      overflow: desktopLayout.scroll_w > desktopLayout.client_w,
      clipped_elements: desktopLayout.clipped.length,
    },
    mobile_375: {
      scroll_width: mobileLayout.scroll_w,
      client_width: mobileLayout.client_w,
      overflow: mobileLayout.scroll_w > mobileLayout.client_w,
      clipped_elements: mobileLayout.clipped.length,
    },
    screenshots: [
      'flexoki-light-1280.png',
      'flexoki-dark-1280.png',
      'stone-brass-light-1280.png',
      'nord-slate-dark-1280.png',
      'flexoki-light-375.png',
    ],
    states,
  };
  writeFileSync(
    path.join(__dirname, 'measurements-12.json'),
    JSON.stringify(summary, null, 2) + '\n',
    'utf8',
  );
  writeFileSync(
    path.join(__dirname, 'requests.json'),
    JSON.stringify(
      requests.map((r) => ({ ...r, url: r.url.replace(`:${port}/`, ':<port>/') })),
      null,
      2,
    ) + '\n',
    'utf8',
  );
  console.log(
    `VERIFIED 12/12 states (${distinct.size} distinct), external_requests=${external.length}, ` +
      `total_requests=${requests.length}, browser=${browserVersion}, ` +
      `desktop_overflow=${summary.desktop_1280.overflow}, mobile_overflow=${summary.mobile_375.overflow}`,
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
