import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Node 22 type-stripping runs this file as an ES module, where __dirname
// does not exist; the script directory comes from import.meta.url instead.
const HERE = dirname(fileURLToPath(import.meta.url));
const DRAW_SCRIPT = join(HERE, "draw.py");
const SHIPPED_IMAGE = join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR || join(HERE, "out");
const DEST_IMAGE = join(OUT_DIR, "entry.png");
const MAX_BYTES = 1048576;

function runDraw() {
  const result = spawnSync("python3", [DRAW_SCRIPT], {
    cwd: HERE,
    encoding: "utf8",
    timeout: 55000,
  });
  if (result.error) {
    console.log(`draw.py could not start: ${result.error.message}`);
    return false;
  }
  if (result.status !== 0) {
    const tail = (result.stderr || "").trim().split("\n").pop() || "";
    console.log(`draw.py exited ${result.status}: ${tail}`);
    return false;
  }
  return true;
}

function readPngSize(path) {
  try {
    const head = readFileSync(path);
    if (head.length < 24 || head.toString("ascii", 1, 4) !== "PNG") return null;
    return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) };
  } catch {
    return null;
  }
}

function warnAboutImage(path) {
  try {
    const size = statSync(path).size;
    if (size > MAX_BYTES) {
      console.log(`warning: entry.png is ${size} bytes, over the 1 MiB limit`);
    }
  } catch {
    // missing file is handled by the caller; a warning is not an error.
  }
  const dims = readPngSize(path);
  if (dims && (dims.width !== 1024 || dims.height !== 1024)) {
    console.log(`warning: entry.png is ${dims.width}x${dims.height}, expected 1024x1024`);
  }
}


function deliverImage() {
  // A read-only destination file cannot be overwritten in place, so remove
  // it first; the directory itself is what needs write permission.
  mkdirSync(OUT_DIR, { recursive: true });
  if (existsSync(DEST_IMAGE)) {
    try {
      rmSync(DEST_IMAGE, { force: true });
    } catch {
      // Fall through and let the copy below report the real failure.
    }
  }
  copyFileSync(SHIPPED_IMAGE, DEST_IMAGE);
  return DEST_IMAGE;
}

function main() {
  const drawn = runDraw();
  if (!drawn) {
    console.log("draw.py did not produce a fresh image; falling back to the shipped entry.png");
  }
  if (!existsSync(SHIPPED_IMAGE)) {
    console.log("error: no entry.png available to deliver");
    process.exit(1);
  }
  try {
    const delivered = deliverImage();
    warnAboutImage(delivered);
    console.log(`entry.png delivered to ${delivered}`);
  } catch (err) {
    console.log(`error: could not deliver entry.png: ${err.message}`);
    process.exit(1);
  }
}

main();
