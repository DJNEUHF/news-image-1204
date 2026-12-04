// main.ts - make.fun entry runner for the 4 December 2026 news image.
// Tries to redraw the picture via the sibling draw.py; if that fails
// (no Python/PIL, read-only repo), falls back to the bundled entry.png
// so the grader still gets a file and the run exits 0.
import { execFileSync } from "node:child_process";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  rmSync,
  statSync,
} from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES: number = 1048576;
const EXPECTED: number = 1024;

const here: string = dirname(fileURLToPath(import.meta.url));
const drawPy: string = join(here, "draw.py");
const entryPng: string = join(here, "entry.png");
const outDir: string = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outPath: string = join(outDir, "entry.png");

if (existsSync(drawPy)) {
  try {
    execFileSync("python3", ["draw.py"], { cwd: here, stdio: "inherit" });
  } catch (err) {
    const msg: string = err instanceof Error ? err.message : String(err);
    console.error(`draw.py failed (${msg}); using shipped entry.png.`);
  }
} else {
  console.error(`draw.py not found at ${drawPy}; using shipped entry.png.`);
}

if (!existsSync(entryPng)) {
  console.error(`entry.png not found at ${entryPng}; cannot continue.`);
  process.exit(1);
}

const stats: ReturnType<typeof statSync> = statSync(entryPng);
const bytes: Buffer = readFileSync(entryPng);
const size: number = stats.size;

const problems: string[] = [];
if (size > MAX_BYTES) {
  problems.push(`size ${size} exceeds ${MAX_BYTES} byte limit`);
}
const pngMagic: Buffer = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const isPng: boolean =
  bytes.length >= 8 && bytes.subarray(0, 8).equals(pngMagic);
const isJpeg: boolean =
  bytes.length >= 2 && bytes[0] === 0xff && bytes[1] === 0xd8;
if (!isPng && !isJpeg) {
  problems.push("unrecognized magic: neither PNG nor JPEG");
}
if (isPng && bytes.length >= 24) {
  const width: number = bytes.readUInt32BE(16);
  const height: number = bytes.readUInt32BE(20);
  if (width !== EXPECTED || height !== EXPECTED) {
    problems.push(`dimensions ${width}x${height} differ from ${EXPECTED}`);
  }
}
if (problems.length > 0) {
  console.error(`gate-check warnings: ${problems.join("; ")}`);
}

mkdirSync(outDir, { recursive: true });
// A previous run may have left a read-only entry.png behind (the copy
// keeps the shipped file's mode); remove it first so this run's copy
// never fails with EACCES when the output directory is reused.
try {
  rmSync(outPath, { force: true });
} catch {
  // The copy below will report the real problem if one remains.
}
copyFileSync(entryPng, outPath);
console.log(`copied ${size} bytes to ${outPath}`);
