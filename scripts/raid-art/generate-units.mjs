// 用 Codex CLI 內建 $imagegen 批次生成各單元魔王戰圖檔（3 隻／單元），並轉成裁切去背 RGBA WebP（640px）放進 public/raid/<unit>/。
// 用法：node scripts/raid-art/generate-units.mjs [--concurrency 3] [--only g8-1-1,g8-1-2] [--force]
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';

const root = resolve('.');
const spec = JSON.parse(readFileSync(join(root, 'scripts/raid-art/units.json'), 'utf8'));
const args = process.argv.slice(2);
const concurrencyArg = args.includes('--concurrency') ? args[args.indexOf('--concurrency') + 1] : '3';
const concurrency = Number(concurrencyArg);
if (!Number.isInteger(concurrency) || concurrency < 1 || concurrency > 8) {
  console.error(`Invalid --concurrency "${concurrencyArg}": must be an integer between 1 and 8.`);
  process.exit(2);
}
const force = args.includes('--force');
const onlyArg = args.includes('--only') ? args[args.indexOf('--only') + 1] : '';
const only = onlyArg ? new Set(onlyArg.split(',').map((s) => s.trim()).filter(Boolean)) : null;

const refs = [
  join(root, 'public/raid/boss-easy.webp'),
  join(root, 'public/raid/boss-normal.webp'),
  join(root, 'public/raid/boss-hard.webp'),
];
const tmpBase = join(tmpdir(), 'raid-art-gen');
mkdirSync(tmpBase, { recursive: true });

function buildPrompt(u) {
  const b = u.bosses;
  return `Use the \`$imagegen\` skill (built-in \`image_gen\` tool, do NOT use CLI fallback) to create 3 images for a classroom math boss-battle game (Taiwan junior high, grade ${u.grade}, students age ${u.grade === 8 ? '13–14' : '14–15'}). These are the bosses for unit ${u.title}.

The 3 attached reference images are ONLY a **style reference** for matching outline thickness, cel shading, saturation, proportions, and cartoon game art finish. Create 3 brand-new, completely different characters tailored to unit ${u.title}.

Save each generated image as a PNG file with a genuinely transparent background in the current working directory (\`boss-easy.png\`, \`boss-normal.png\`, \`boss-hard.png\`) by copying the generated files from \`$CODEX_HOME/generated_images/...\`. Do not leave any opaque background or cloudy edge aura that fills the corners.

Shared style for all 3 images: ${spec.sharedStyle}

1. \`boss-easy.png\` — ${b.easy.name}: ${b.easy.prompt}, fully transparent background, clean silhouette with generous empty margin around the edges.
2. \`boss-normal.png\` — ${b.normal.name}: ${b.normal.prompt}, fully transparent background, clean silhouette with generous empty margin around the edges.
3. \`boss-hard.png\` — ${b.hard.name}: ${b.hard.prompt}, fully transparent background, clean silhouette with generous empty margin around the edges.

Generate all 3 images directly, copy them to \`boss-easy.png\`, \`boss-normal.png\`, \`boss-hard.png\` in the current working directory, verify each PNG has alpha min 0 and transparent corners, and print their file names and sizes. Do not create any other files.
`;
}

function runCmd(cmd, cmdArgs, opts = {}) {
  return new Promise((res, rej) => {
    const child = spawn(cmd, cmdArgs, { stdio: ['pipe', 'pipe', 'pipe'], ...opts });
    let out = '', err = '';
    child.stdout.on('data', (d) => (out += d.toString()));
    child.stderr.on('data', (d) => (err += d.toString()));
    if (opts.input) {
      child.stdin.write(opts.input);
      child.stdin.end();
    }
    child.on('error', rej);
    child.on('close', (code) => {
      if (code === 0) res({ out, err });
      else rej(new Error(`${cmd} exited ${code}\n${err.slice(-800)}\n${out.slice(-800)}`));
    });
  });
}

function unitDone(u) {
  const dst = join(root, 'public', u.dir.replace(/^\//, ''));
  return ['easy', 'normal', 'hard'].every((d) => existsSync(join(dst, `boss-${d}.webp`)));
}

async function processUnit(u) {
  const dst = join(root, 'public', u.dir.replace(/^\//, ''));
  if (!force && unitDone(u)) {
    console.log(`[SKIP] ${u.unit} (${u.title}) — already exists in ${u.dir}`);
    return;
  }
  const workDir = join(tmpBase, u.unit);
  mkdirSync(workDir, { recursive: true });
  const promptText = buildPrompt(u);
  const promptFile = join(root, 'scripts/raid-art', `PROMPT-${u.unit}.md`);
  writeFileSync(promptFile, promptText, 'utf8');

  // If PNGs already exist in workDir and not --force, skip Codex generation and just convert
  const havePngs = !force && ['easy', 'normal', 'hard'].every((d) => existsSync(join(workDir, `boss-${d}.png`)));
  if (!havePngs) {
    console.log(`[GEN ] ${u.unit} (${u.title}) -> ${u.bosses.easy.name} / ${u.bosses.normal.name} / ${u.bosses.hard.name}`);
    const t0 = Date.now();
    await runCmd(
      process.platform === 'win32' ? 'codex.cmd' : 'codex',
      [
        'exec',
        '--skip-git-repo-check',
        '-c', 'model_reasoning_effort=medium',
        '-C', workDir,
        '-i', refs[0],
        '-i', refs[1],
        '-i', refs[2],
        '-',
      ],
      { input: promptText, shell: process.platform === 'win32' },
    );
    console.log(`[DONE] ${u.unit} Codex imagegen finished in ${Math.round((Date.now() - t0) / 1000)}s`);
  } else {
    console.log(`[CONV] ${u.unit} reusing existing PNGs in ${workDir}`);
  }
  const conv = await runCmd('python', [join(root, 'scripts/raid-art/to-webp.py'), workDir, dst]);
  console.log(conv.out.trim());
}

const queue = spec.units.filter((u) => u.generate && (!only || only.has(u.unit)));
console.log(`Planned units: ${queue.length}, concurrency: ${concurrency}`);

let failed = [];
let idx = 0;
async function worker() {
  while (idx < queue.length) {
    const u = queue[idx++];
    try {
      await processUnit(u);
    } catch (e) {
      console.error(`[FAIL] ${u.unit}:`, e.message);
      failed.push(u.unit);
    }
  }
}
await Promise.all(Array.from({ length: Math.min(concurrency, queue.length) }, () => worker()));
if (failed.length) {
  console.error(`Failed units (${failed.length}): ${failed.join(', ')}`);
  process.exit(1);
}
console.log(`ALL ${queue.length} UNITS COMPLETED SUCCESSFULLY.`);
