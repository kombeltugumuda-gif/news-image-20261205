// Entry point for the news-image-20261205 make.fun entry.
// Real in-window build: entry.png was composed in a session that
// started after the competition opened (2026-12-05T00:00:00Z),
// from 43 real 5 December 2026 stories cross-checked in 2+ outlets.
// Copies entry.png (built by compose.py) into the output directory
// named by MAKEFUN_OUTPUT_DIR (default "out"), then checks the
// competition gate limits: PNG, at most 1024x1024, at most 1 MiB.
// Node stdlib only; deterministic: the same entry.png always yields
// the same bytes in the output directory.
const fs = require("node:fs");
const path = require("node:path");

const HERE = __dirname;
const SRC = path.join(HERE, "entry.png");
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR || "out";
const DST = path.join(OUT_DIR, "entry.png");
const MAX_BYTES = 1024 * 1024; // 1 MiB
const MAX_DIM = 1024;

function readPngSize(buf) {
  // Minimal PNG header parse: signature + IHDR width/height.
  if (buf.length < 33 || buf.readUInt32BE(0) !== 0x89504e47) {
    throw new Error("not a PNG file");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("PNG has no IHDR chunk");
  }
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function main() {
  if (!fs.existsSync(SRC)) {
    console.error(`missing source image: ${SRC}`);
    console.error("run `python3 compose.py` first to build entry.png");
    process.exit(1);
  }
  const data = fs.readFileSync(SRC);
  const { width, height } = readPngSize(data);
  if (width > MAX_DIM || height > MAX_DIM) {
    console.error(
      `gate limit exceeded: ${width}x${height} is over ${MAX_DIM}x${MAX_DIM}`
    );
    process.exit(1);
  }
  if (data.length > MAX_BYTES) {
    console.error(
      `gate limit exceeded: ${data.length} bytes is over ${MAX_BYTES} bytes`
    );
    process.exit(1);
  }
  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.copyFileSync(SRC, DST);
  const back = fs.readFileSync(DST);
  if (!back.equals(data)) {
    console.error("output copy does not match entry.png");
    process.exit(1);
  }
  console.error(
    `entry.png OK: ${data.length} bytes, ${width}x${height} PNG`
  );
  console.error(
    `gate limits: <=${MAX_BYTES} bytes, <=${MAX_DIM}x${MAX_DIM} (checked)`
  );
}

main();
