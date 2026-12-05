// Entrypoint for the news-image-20261205 entry (Node stdlib only).
//
// Copies the rendered broadsheet (entry.png, produced by compose.py in
// this same directory) into $MAKEFUN_OUTPUT_DIR (default "out/"), after
// checking the competition's gate limits: the file must be a PNG, no
// larger than 1024x1024 pixels, and no larger than 1 MiB.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "entry.png");
const OUT_DIR = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "out");
const DEST = join(OUT_DIR, "entry.png");

const MAX_W = 1024;
const MAX_H = 1024;
const MAX_BYTES = 1024 * 1024;

function fail(msg) {
  console.error(`gate failed: ${msg}`);
  process.exit(1);
}

if (!existsSync(SRC)) fail(`entry.png not found next to main.ts (${SRC})`);

const buf = readFileSync(SRC);
if (buf.length > MAX_BYTES) {
  fail(`entry.png is ${buf.length} bytes, over the 1 MiB limit`);
}
// Minimal PNG header check: signature + IHDR width/height (big-endian).
const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (buf.length < 33 || !buf.subarray(0, 8).equals(PNG_SIG)) {
  fail("entry.png is not a PNG file");
}
if (buf.toString("ascii", 12, 16) !== "IHDR") fail("entry.png has no IHDR chunk");
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width > MAX_W || height > MAX_H) {
  fail(`entry.png is ${width}x${height}, over the ${MAX_W}x${MAX_H} limit`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

const copied = statSync(DEST);
if (copied.size !== buf.length) {
  fail(`copied size ${copied.size} does not match source ${buf.length}`);
}
console.log(`ok: entry.png ${width}x${height}, ${buf.length} bytes -> ${DEST}`);
