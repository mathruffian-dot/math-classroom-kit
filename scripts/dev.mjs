import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
// 先驗證 content/lessons 並產生專案教材目錄，再建置前端。
const lessons = spawnSync(process.execPath, [path.join(root, 'scripts/build-lessons.mjs')], {
  cwd: root,
  stdio: 'inherit',
  windowsHide: true,
});
if (lessons.status !== 0) process.exit(lessons.status || 1);
const build = spawn(process.execPath, [path.join(root, 'node_modules/vite/bin/vite.js'), 'build'], {
  cwd: root,
  stdio: 'inherit',
  windowsHide: true,
});
build.on('exit', (code) => {
  if (code !== 0) {
    process.exitCode = code || 1;
    return;
  }
  // 數感練功坊：本機 D1 先套用 migrations（已套用的不會重做）。
  // MCK_BANK_SRC：e2e 測試用，啟動前把這個資料夾的題庫匯入本機 D1／R2（例如 tests/fixtures/practice-bank）。
  const persist = process.env.MCK_PERSIST_DIR ? ['--persist-to', process.env.MCK_PERSIST_DIR] : [];
  const migrate = spawnSync(process.execPath, [path.join(root, 'node_modules/wrangler/bin/wrangler.js'), 'd1', 'migrations', 'apply', 'math-classroom-db', '--local', ...persist], {
    cwd: root,
    stdio: 'inherit',
    windowsHide: true,
    env: { ...process.env, CI: '1' },
  });
  if (migrate.status !== 0) {
    process.exitCode = migrate.status || 1;
    return;
  }
  if (process.env.MCK_BANK_SRC) {
    const seed = spawnSync(process.execPath, [path.join(root, 'scripts/bank-sync.mjs'), '--local', '--src', process.env.MCK_BANK_SRC, ...persist], { cwd: root, stdio: 'inherit', windowsHide: true });
    if (seed.status !== 0) {
      process.exitCode = seed.status || 1;
      return;
    }
  }
  const worker = spawn(
    process.execPath,
    [
      path.join(root, 'node_modules/wrangler/bin/wrangler.js'),
      'dev',
      '--ip',
      '127.0.0.1',
      '--port',
      process.env.MCK_PORT || '8787',
      // 測試時可設 MCK_PERSIST_DIR，讓 Durable Object 資料存到獨立的暫存資料夾，不碰共用的 .wrangler/state
      ...(process.env.MCK_PERSIST_DIR ? ['--persist-to', process.env.MCK_PERSIST_DIR] : []),
    ],
    { cwd: root, stdio: 'inherit', windowsHide: true },
  );
  worker.on('exit', (code) => {
    process.exitCode = code || 0;
  });
  const stop = () => worker.kill('SIGTERM');
  process.on('SIGINT', stop);
  process.on('SIGTERM', stop);
});
