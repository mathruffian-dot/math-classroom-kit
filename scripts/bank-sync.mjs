#!/usr/bin/env node
// 數感練功坊：把 809 題庫（題目正本 JSON＋題目圖）匯入 D1 與 R2。說明見 docs/PRACTICE.md。
//
//   node scripts/bank-sync.mjs --check                      只檢查正本（逐題比對官方答案），不寫入
//   node scripts/bank-sync.mjs --local                      匯入本機 D1／R2（npm run dev 用的 .wrangler/state）
//   node scripts/bank-sync.mjs --local --persist-to <dir>   匯入指定的本機資料夾（e2e 測試）
//   node scripts/bank-sync.mjs --remote --yes               匯入雲端（上線前步驟，要老師同意）
//
// 其他選項：--src <題庫資料夾>（預設 ../2026數學809/會考題庫）、--instance <APP_INSTANCE>（預設 default）、
//          --jobs <同時上傳幾張圖>（預設 6）、--verify-r2（雲端也逐張確認 R2 有圖，缺的補傳；本機一律確認）。
//
// 規則：
// - 題目正本是 JSON；網站不改題目。匯入時逐題比對 data/official_answers.json，選擇題答案不一致就報錯、不寫入。
// - 圖片先傳 R2、再寫 D1（D1 不會指到還沒上傳的圖）；只重傳雜湊改過的圖、只更新內容改過的題目。
// - 正本裡刪掉的題目不刪列，改成 active = 0（舊考卷、作答紀錄還指得到）。
// - 題目與圖片有著作權（心測中心、翰林等），不進 git；只存在本機資料夾、D1 與私人 R2，登入後經 Worker 讀取。
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const opt = (name, fallback) => {
  const i = args.indexOf(name);
  return i >= 0 && args[i + 1] ? args[i + 1] : fallback;
};
const src = path.resolve(root, opt('--src', '../2026數學809/會考題庫'));
const instance = opt('--instance', 'default');
const persist = opt('--persist-to', '');
const jobs = Math.max(1, Math.min(12, Number(opt('--jobs', '6')) || 6));
const DB_NAME = 'math-classroom-db';
const BUCKET = 'math-classroom-photos';
const mode = flag('--remote') ? 'remote' : flag('--local') ? 'local' : 'check';
if (mode === 'remote' && !flag('--yes')) {
  console.error('匯入雲端要加 --yes（上線前步驟，先確認老師同意）。');
  process.exit(2);
}
const fail = (msg) => {
  console.error(`✗ ${msg}`);
  process.exit(1);
};

/* ───────────── 讀正本 ───────────── */
const dataDir = path.join(src, 'data');
if (!existsSync(dataDir)) fail(`找不到題庫資料夾：${dataDir}（用 --src 指定）`);
const readJson = (file) => JSON.parse(readFileSync(file, 'utf8'));
const files = readdirSync(dataDir).filter((f) => /^questions_.+\.json$/.test(f)).sort();
if (!files.length) fail(`${dataDir} 裡沒有 questions_*.json`);
// 官方答案檔一定要有：少了它，會考題就沒有比對、缺的年度也看不出來
if (!existsSync(path.join(dataDir, 'official_answers.json'))) fail(`找不到 ${path.join(dataDir, 'official_answers.json')}（會考題要逐題比對官方答案）`);
const official = readJson(path.join(dataDir, 'official_answers.json'));
if (!official || typeof official !== 'object' || Array.isArray(official) || !Object.keys(official).length) fail('official_answers.json 是空的或格式不對');
// 每個年度都要有題號、答案都要是 A–D（壞掉的官方檔不能讓比對「0 題也算通過」）
for (const [year, list] of Object.entries(official)) {
  if (!/^\d{3}$/.test(year) || !list || typeof list !== 'object' || Array.isArray(list) || !Object.keys(list).length) fail(`official_answers.json 的 ${year} 年是空的或格式不對`);
  for (const [num, ans] of Object.entries(list)) if (!/^[1-9]\d?$/.test(num) || typeof ans !== 'string' || !/^[A-D]$/.test(ans.trim())) fail(`official_answers.json 的 ${year} 年第 ${num} 題答案「${ans}」格式不對`);
}
const curriculum = existsSync(path.join(dataDir, 'curriculum_108.json')) ? readJson(path.join(dataDir, 'curriculum_108.json')) : {};
const texts = new Map();
const textOf = (set) => {
  if (!texts.has(set)) {
    const f = path.join(dataDir, `text_${set}.json`);
    texts.set(set, existsSync(f) ? readJson(f) : {});
  }
  return texts.get(set);
};

const errors = [];
const questions = [];
const seen = new Set();
for (const f of files) {
  const list = readJson(path.join(dataDir, f));
  if (!Array.isArray(list)) {
    errors.push(`${f}：不是陣列`);
    continue;
  }
  for (const q of list) questions.push({ ...q, _file: f });
}
const str = (v) => (v === undefined || v === null ? '' : String(v));
const strList = (v) => (Array.isArray(v) ? v.map(String) : []);
const sha256 = (buf) => createHash('sha256').update(buf).digest('hex');
const keyPart = encodeURIComponent(instance);
const contentType = (p) => (/\.jpe?g$/i.test(p) ? 'image/jpeg' : /\.webp$/i.test(p) ? 'image/webp' : 'image/png');

function sourceOf(q, note) {
  if (typeof q.year === 'number') return '會考';
  if (/^HL/.test(str(q.year)) || /^翰林/.test(note)) return '翰林';
  if (/^科資/.test(note)) return '科資';
  return '自編';
}
function yearOf(q, note) {
  if (typeof q.year === 'number') return q.year;
  const m = /(\d{3})\s*(?:學年度|上|下)/.exec(note);
  return m ? Number(m[1]) : null;
}
let compared = 0;
const rows = [];
for (const q of questions) {
  const where = `${q._file} ${q.id ?? '（沒有 id）'}`;
  if (typeof q.id !== 'string' || !/^[\w-]{1,40}$/.test(q.id)) {
    errors.push(`${where}：id 格式不正確`);
    continue;
  }
  if (seen.has(q.id)) errors.push(`${where}：id 重複`);
  seen.add(q.id);
  if (q.type !== 'choice' && q.type !== 'essay') errors.push(`${where}：type 要是 choice 或 essay`);
  if (!Number.isInteger(q.num)) errors.push(`${where}：num 要是整數`);
  const answer = str(q.answer).trim();
  if (q.type === 'choice' && !/^[A-D]$/.test(answer)) errors.push(`${where}：選擇題答案「${answer}」不是 A–D`);
  if (q.type === 'essay' && !answer) errors.push(`${where}：非選題沒有參考答案`);
  // 會考題（year 是數字）逐題比對官方答案
  if (typeof q.year === 'number' && q.type === 'choice') {
    const o = official?.[String(q.year)]?.[String(q.num)];
    if (o === undefined) errors.push(`${where}：official_answers.json 沒有 ${q.year} 年第 ${q.num} 題`);
    else if (String(o).trim() !== answer) errors.push(`${where}：答案 ${answer} 與官方答案 ${o} 不一致`);
    else compared++;
  }
  const img = path.join(src, str(q.img));
  if (!q.img || !existsSync(img)) {
    errors.push(`${where}：找不到題目圖 ${q.img}`);
    continue;
  }
  const solImg = q.solution_img ? path.join(src, str(q.solution_img)) : '';
  if (solImg && !existsSync(solImg)) errors.push(`${where}：找不到詳解圖 ${q.solution_img}`);
  const note = str(q.source);
  const set = str(q.year);
  const textKey = q.type === 'choice' ? `${set}_Q${String(q.num).padStart(2, '0')}` : `${set}_NQ${/-N(\d+)$/.exec(q.id)?.[1] ?? ''}`;
  const imageHash = sha256(readFileSync(img));
  const solHash = solImg && existsSync(solImg) ? sha256(readFileSync(solImg)) : null;
  const row = {
    id: q.id,
    source: sourceOf(q, note),
    source_set: set,
    source_note: note,
    year: yearOf(q, note),
    num: q.num,
    book: str(q.book),
    chapter: str(q.chapter),
    section: str(q.section),
    topic: str(q.topic),
    perf: JSON.stringify(strList(q.perf)),
    codes: JSON.stringify(strList(q.codes)),
    difficulty: str(q.difficulty),
    pass_rate: typeof q.pass_rate === 'number' && Number.isFinite(q.pass_rate) ? q.pass_rate : null,
    empirical_difficulty: str(q.empirical_difficulty),
    qtype: q.type,
    stem: str(textOf(set)[textKey]).trim(),
    options: JSON.stringify(q.type === 'choice' ? ['A', 'B', 'C', 'D'] : []),
    answer,
    answer_rich: str(q.answer_rich),
    solution: str(q.solution),
    steps: JSON.stringify(strList(q.steps)),
    trap: str(q.trap),
    // 物件名稱帶內容雜湊：圖改了就是新的物件，不會覆寫舊圖（D1 寫失敗時舊題目仍指到舊圖）
    image_key: `${keyPart}/bank/${q.id}-${imageHash.slice(0, 16)}${path.extname(img).toLowerCase() || '.png'}`,
    image_hash: imageHash,
    solution_image_key: solImg && solHash ? `${keyPart}/bank/${q.id}_sol-${solHash.slice(0, 16)}${path.extname(solImg).toLowerCase() || '.png'}` : null,
    solution_image_hash: solHash,
    _img: img,
    _sol: solImg,
  };
  const { _img, _sol, ...content } = row;
  row.content_hash = sha256(Buffer.from(JSON.stringify(content)));
  rows.push(row);
}
const codes = [
  ...Object.entries(curriculum['學習表現'] || {}).map(([code, text]) => ({ code, kind: 'perf', text: str(text) })),
  ...Object.entries(curriculum['學習內容'] || {}).map(([code, text]) => ({ code, kind: 'content', text: str(text) })),
];
// 官方答案反向核對：官方答案檔裡的每一題（年度＋題號）都要在題庫裡恰好對到一題年度是數字的選擇題
const bankKeys = new Map();
for (const q of questions) {
  if (typeof q.year !== 'number' || q.type !== 'choice') continue;
  const k = `${q.year}-${q.num}`;
  if (bankKeys.has(k)) errors.push(`${q._file} ${q.id}：${q.year} 年第 ${q.num} 題重複（另一題是 ${bankKeys.get(k)}）`);
  bankKeys.set(k, q.id);
}
for (const [year, list] of Object.entries(official || {}))
  for (const num of Object.keys(list || {}))
    if (!bankKeys.has(`${year}-${num}`)) errors.push(`official_answers.json 有 ${year} 年第 ${num} 題，題庫沒有對應的選擇題（漏檔、year 寫成字串、或題型標錯）`);
// 長得像會考題號（例如 115-01）但 year 不是數字：比對會漏掉，直接報錯
for (const q of questions) if (typeof q.year !== 'number' && /^\d{3}-/.test(String(q.id)) && official?.[String(q.year)]) errors.push(`${q._file} ${q.id}：year 是字串 "${q.year}"，要寫成數字才會比對官方答案`);
if (!compared) errors.push('一題會考選擇題都沒有和官方答案比對到（題庫或官方答案檔不完整），不寫入');
if (errors.length) {
  console.error(`✗ 題庫正本有 ${errors.length} 個問題，沒有寫入：`);
  for (const e of errors.slice(0, 50)) console.error(`  - ${e}`);
  if (errors.length > 50) console.error(`  …還有 ${errors.length - 50} 個`);
  process.exit(1);
}
const count = (pred) => rows.filter(pred).length;
console.log(`題庫正本：${files.length} 個檔、${rows.length} 題（選擇 ${count((r) => r.qtype === 'choice')}、非選 ${count((r) => r.qtype === 'essay')}）`);
console.log(`來源：會考 ${count((r) => r.source === '會考')}、翰林 ${count((r) => r.source === '翰林')}、科資 ${count((r) => r.source === '科資')}、自編 ${count((r) => r.source === '自編')}`);
console.log(`✓ 會考選擇題 ${compared} 題與 official_answers.json 全部一致（官方答案 ${bankKeys.size} 題雙向對上）`);
if (mode === 'check') process.exit(0);

/* ───────────── 寫入的對象：本機用 wrangler 的 getPlatformProxy（同一個程序，快）；雲端用 wrangler 指令 ───────────── */
const wranglerBin = path.join(root, 'node_modules/wrangler/bin/wrangler.js');
function wrangler(argv) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, [wranglerBin, ...argv], { cwd: root, windowsHide: true, env: { ...process.env, CI: '1', WRANGLER_SEND_METRICS: 'false' } });
    let out = '',
      err = '';
    child.stdout.on('data', (d) => (out += d));
    child.stderr.on('data', (d) => (err += d));
    child.on('error', reject);
    child.on('exit', (code) => (code === 0 ? resolve(out) : reject(new Error(`wrangler ${argv.slice(0, 3).join(' ')} 失敗：\n${(err || out).slice(-1500)}`))));
  });
}
const lit = (v) => (v === null || v === undefined ? 'NULL' : typeof v === 'number' ? String(v) : `'${String(v).replace(/'/g, "''")}'`);
/** 把 ? 參數換成字面值（雲端用 --file 執行）。 */
const inline = (sqlText, params) => {
  let i = 0;
  return sqlText.replace(/\?/g, () => lit(params[i++]));
};
let target;
if (mode === 'local') {
  const { getPlatformProxy } = await import('wrangler');
  const proxy = await getPlatformProxy({ configPath: path.join(root, 'wrangler.jsonc'), persist: { path: path.join(persist ? path.resolve(persist) : path.join(root, '.wrangler/state'), 'v3') } });
  const { DB, PHOTOS } = proxy.env;
  target = {
    label: '本機',
    query: async (q) => (await DB.prepare(q).all()).results,
    exec: async (stmts) => {
      for (let i = 0; i < stmts.length; i += 100) await DB.batch(stmts.slice(i, i + 100).map(([q, p]) => DB.prepare(q).bind(...p)));
    },
    // 上傳時附 SHA-256，之後 head 就能核對內容
    put: (key, file) => PHOTOS.put(key, readFileSync(file), { httpMetadata: { contentType: contentType(file) }, sha256: sha256(readFileSync(file)) }),
    has: async (key, file) => {
      const head = await PHOTOS.head(key);
      if (!head) return false;
      const got = head.checksums?.sha256;
      // 舊的物件沒有存雜湊：讀回來算
      const hex = got ? Buffer.from(got).toString('hex') : sha256(Buffer.from(await (await PHOTOS.get(key)).arrayBuffer()));
      return hex === sha256(readFileSync(file));
    },
    close: () => proxy.dispose(),
  };
} else {
  target = {
    label: '雲端',
    query: async (q) => {
      const out = await wrangler(['d1', 'execute', DB_NAME, '--remote', '--json', '--command', q]);
      return JSON.parse(out.slice(out.indexOf('[')))[0]?.results || [];
    },
    exec: async (stmts) => {
      const dir = mkdtempSync(path.join(tmpdir(), 'bank-sync-'));
      try {
        // 一個檔約 300 句（遠端匯入的單檔大小有限制）
        for (let i = 0; i < stmts.length; i += 300) {
          const file = path.join(dir, `part-${i}.sql`);
          writeFileSync(file, stmts.slice(i, i + 300).map(([q, p]) => `${inline(q, p)};`).join('\n'), 'utf8');
          await wrangler(['d1', 'execute', DB_NAME, '--remote', '--file', file, '--yes']);
        }
      } finally {
        rmSync(dir, { recursive: true, force: true });
      }
    },
    put: (key, file) => wrangler(['r2', 'object', 'put', `${BUCKET}/${key}`, '--file', file, '--content-type', contentType(file), '--remote']),
    // 雲端逐張下載確認很慢，只在 --verify-r2 時做
    has: flag('--verify-r2')
      ? async (key, file) => {
          const dir = mkdtempSync(path.join(tmpdir(), 'bank-r2-'));
          try {
            await wrangler(['r2', 'object', 'get', `${BUCKET}/${key}`, '--file', path.join(dir, 'x'), '--remote']);
            // 下載得到：比對內容雜湊
            return sha256(readFileSync(path.join(dir, 'x'))) === sha256(readFileSync(file));
          } catch (e) {
            // 只有「物件不存在」算缺件；權限、網路等錯誤要讓人看到
            if (/NoSuchKey|specified key does not exist|object (?:was )?not found|The object .* does not exist/i.test(e.message)) return false;
            throw e;
          } finally {
            rmSync(dir, { recursive: true, force: true });
          }
        }
      : null,
    close: async () => {},
  };
}
async function pool(items, n, work) {
  let i = 0,
    done = 0;
  const run = async () => {
    while (i < items.length) {
      const item = items[i++];
      await work(item);
      done++;
      if (done % 25 === 0 || done === items.length) process.stdout.write(`\r  上傳圖片 ${done}/${items.length}`);
    }
  };
  await Promise.all(Array.from({ length: Math.min(n, items.length) }, run));
  if (items.length) process.stdout.write('\n');
}

try {
  let existing;
  try {
    existing = await target.query('SELECT id, image_key, solution_image_key, content_hash, active FROM bank_questions');
  } catch (e) {
    fail(`讀不到 D1 的 bank_questions（先套用 migrations：npx wrangler d1 migrations apply ${DB_NAME} --${mode}）\n${e.message}`);
  }
  const old = new Map(existing.map((r) => [r.id, r]));
  const ids = new Set(rows.map((r) => r.id));
  const gone = existing.filter((r) => !ids.has(r.id) && Number(r.active) === 1).map((r) => r.id);
  // 一次要停用超過 1 成的題目：多半是來源資料夾指錯（例如拿測試題庫匯入正式的資料庫），先停下來
  const activeNow = existing.filter((r) => Number(r.active) === 1).length;
  if (gone.length && gone.length > activeNow * 0.1 && !flag('--allow-deactivate'))
    fail(`這次會停用 ${gone.length} 題（D1 現有 ${activeNow} 題），看起來來源不完整；確定要停用請加 --allow-deactivate`);
  const uploads = [];
  for (const r of rows) {
    const o = old.get(r.id);
    // 物件名稱帶雜湊：名稱不同就要傳（換站名、換副檔名、圖改了）
    if (!o || o.image_key !== r.image_key) uploads.push({ key: r.image_key, file: r._img });
    if (r.solution_image_key && (!o || o.solution_image_key !== r.solution_image_key)) uploads.push({ key: r.solution_image_key, file: r._sol });
  }
  // D1 指到、但 R2 裡沒有的圖（上傳中斷、被刪）：補傳
  if (target.has) {
    const queued = new Set(uploads.map((u) => u.key));
    const want = rows.flatMap((r) => [{ key: r.image_key, file: r._img }, ...(r.solution_image_key ? [{ key: r.solution_image_key, file: r._sol }] : [])]).filter((u) => !queued.has(u.key));
    let missing = 0;
    await pool(want, mode === 'local' ? 8 : jobs, async (u) => {
      if (!(await target.has(u.key, u.file))) {
        uploads.push(u);
        missing++;
      }
    });
    if (missing) console.log(`R2 缺 ${missing} 張圖（或內容和正本不同），補傳`);
  }
  console.log(`D1（${target.label}）現有 ${existing.length} 題；要上傳 ${uploads.length} 張圖到 R2 的 ${keyPart}/bank/`);
  // 圖片先傳、再寫 D1：D1 不會指到還沒上傳的圖
  await pool(uploads, mode === 'local' ? 4 : jobs, (u) => target.put(u.key, u.file));

  const now = Date.now();
  const COLS = ['id', 'source', 'source_set', 'source_note', 'year', 'num', 'book', 'chapter', 'section', 'topic', 'perf', 'codes', 'difficulty', 'pass_rate', 'empirical_difficulty', 'qtype', 'stem', 'options', 'answer', 'answer_rich', 'solution', 'steps', 'trap', 'image_key', 'image_hash', 'solution_image_key', 'solution_image_hash', 'content_hash'];
  const changed = rows.filter((r) => {
    const o = old.get(r.id);
    return !o || o.content_hash !== r.content_hash || Number(o.active) !== 1;
  });
  const upsert = `INSERT INTO bank_questions (${COLS.join(', ')}, active, updated_at) VALUES (${COLS.map(() => '?').join(', ')}, 1, ?) ON CONFLICT (id) DO UPDATE SET ${COLS.filter((c) => c !== 'id')
    .map((c) => `${c} = excluded.${c}`)
    .join(', ')}, active = 1, updated_at = excluded.updated_at`;
  const stmts = [
    ...changed.map((r) => [upsert, [...COLS.map((c) => r[c] ?? null), now]]),
    ...gone.map((id) => ['UPDATE bank_questions SET active = 0, updated_at = ? WHERE id = ?', [now, id]]),
    ...codes.map((c) => ['INSERT INTO bank_codes (code, kind, text) VALUES (?, ?, ?) ON CONFLICT (code) DO UPDATE SET kind = excluded.kind, text = excluded.text', [c.code, c.kind, c.text]]),
  ];
  console.log(`寫入 D1：新增或更新 ${changed.length} 題、停用 ${gone.length} 題、課綱代碼 ${codes.length} 個`);
  if (stmts.length) await target.exec(stmts);

  // 匯入後再核對一次
  const back = await target.query('SELECT id, answer, qtype, image_hash FROM bank_questions WHERE active = 1');
  const byId = new Map(back.map((r) => [r.id, r]));
  const bad = rows.filter((r) => {
    const b = byId.get(r.id);
    return !b || b.answer !== r.answer || b.qtype !== r.qtype || b.image_hash !== r.image_hash;
  });
  if (bad.length || back.length !== rows.length) fail(`匯入後核對不一致：D1 有 ${back.length} 題、正本 ${rows.length} 題；不一致 ${bad.length} 題（${bad.slice(0, 5).map((r) => r.id).join('、')}）`);
  console.log(`✓ D1 裡 ${back.length} 題的答案、題型、圖檔雜湊與正本全部一致`);
} finally {
  await target.close();
}
