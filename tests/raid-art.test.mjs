// 魔王的圖與名字依魔王戰所屬單元切換：20 個單元各有 3 隻獨立命名的專屬魔王與對應 WebP 圖檔（Codex $imagegen 生成）。
import test from 'node:test';
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { existsSync } from 'node:fs';
import { mkdtemp, readdir, readFile, rm, stat } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const dir = await mkdtemp(join(tmpdir(), 'raid-art-'));
test.after(() => rm(dir, { recursive: true, force: true }));
await build({ entryPoints: [resolve('src/raid-ui.ts')], outdir: dir, bundle: true, platform: 'node', format: 'esm', outExtension: { '.js': '.mjs' }, loader: { '.css': 'empty' }, logLevel: 'silent' });
const ui = await import(pathToFileURL(join(dir, 'raid-ui.mjs')).href);
ui.initRaidUi({ esc: (s) => String(s), md: (s) => s, btn: () => '', icon: () => '', figure: () => '', serverTime: () => Date.now(), route: () => 0 });

const spec = JSON.parse(await readFile(resolve('scripts/raid-art/units.json'), 'utf8'));
const expectedByUnit = new Map(spec.units.map((u) => [u.unit, u]));
const G8_22 = { easy: '根號史萊姆王', normal: '無理數魔像', hard: '混沌根式龍' };
const G9_14 = { easy: '縮放史萊姆', normal: '影長巨像', hard: '相似三角龍' };
const board = (difficulty) => ({ run: { difficulty }, roles: {} });

test('original 2-2 and 1-4 units preserve their original art paths and fallbacks', () => {
  for (const d of ['easy', 'normal', 'hard']) {
    assert.deepEqual(ui.bossOf('g8-2-2d', d), { name: G8_22[d], src: `/raid/boss-${d}.webp` });
    assert.deepEqual(ui.bossOf('g9-1-4c', d), { name: G9_14[d], src: `/raid/g9/boss-${d}.webp` });
  }
  assert.equal(ui.bossOf(undefined, 'hard').name, G8_22.hard);
  assert.equal(ui.bossOf('g9-unknown', 'hard').name, G9_14.hard);
});

test('every raid bank maps to its exact unit boss set, non-duplicated header, and valid WebP art files', async () => {
  const files = (await readdir('content/raids')).filter((f) => f.endsWith('.json')).sort();
  assert.equal(files.length, expectedByUnit.size, `raid banks (${files.length}) should match units.json (${expectedByUnit.size})`);
  const seenNames = new Set();
  const seenSrcs = new Set();
  for (const f of files) {
    const bank = JSON.parse(await readFile(join('content/raids', f), 'utf8'));
    const unitKey = ui.bossUnitKey(bank.hostLesson);
    const expected = expectedByUnit.get(unitKey);
    assert.ok(expected, `missing units.json entry for ${bank.hostLesson} (${unitKey})`);

    // 驗證題庫標題對齊 units.json 且冒險地圖標題不重複 section 前綴（如 3-2 3-2 或 5 5）
    assert.equal(bank.title, `${expected.title}：魔王戰`, `${f}: raid bank title should match units.json`);
    const mapHtml = ui.raidMapHtml({ section: bank.section, title: bank.title, wins: {} }, bank.hostLesson);
    assert.ok(mapHtml.includes(`冒險地圖・${expected.title}：魔王戰`), `${f}: expected clean header`);
    assert.ok(!mapHtml.includes(`${bank.section} ${bank.section}`), `${f}: duplicated section prefix`);

    for (const d of ['easy', 'normal', 'hard']) {
      const b = ui.bossOf(bank.hostLesson, d);
      assert.equal(b.name, expected.bosses[d].name, `${f}/${d} boss name mismatch`);
      assert.equal(b.src, `${expected.dir}/boss-${d}.webp`, `${f}/${d} boss src mismatch`);
      assert.ok(mapHtml.includes(`src="${b.src}"`), `${f}/${d} map missing src`);
      assert.ok(mapHtml.includes(b.name), `${f}/${d} map missing name`);
      const boardHtml = ui.raidBoardHtml(board(d), bank.hostLesson);
      assert.ok(boardHtml.includes(`src="${b.src}"`), `${f}/${d} board missing src`);
      assert.ok(boardHtml.includes(`<strong class="raid-boss-name">${b.name}<small>`), `${f}/${d} board missing boss name`);

      assert.ok(!seenNames.has(b.name), `duplicate boss name ${b.name} in ${f}`);
      assert.ok(!seenSrcs.has(b.src), `duplicate boss image ${b.src} in ${f}`);
      seenNames.add(b.name);
      seenSrcs.add(b.src);

      const diskPath = resolve('public', b.src.replace(/^\//, ''));
      assert.ok(existsSync(diskPath), `missing boss art ${diskPath} for ${bank.hostLesson}`);
      const st = await stat(diskPath);
      assert.ok(st.size > 10_000, `boss art too small (${st.size}B): ${diskPath}`);
    }
  }
});
