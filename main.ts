import { copyFileSync as shipBytes, existsSync as presentCheck, mkdirSync as ensureDir, statSync as measureFile } from "node:fs";
import { dirname as dirOf, join as joinPath } from "node:path";
import { fileURLToPath as pathOfUrl } from "node:url";

// Publishes the front-page artwork drawn by frontpage_draw.py into the
// harness output directory, byte for byte.
const hereDir = dirOf(pathOfUrl(import.meta.url));
const artFile = joinPath(hereDir, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const destFile = joinPath(outDir, "entry.png");

if (!presentCheck(artFile)) {
  throw new Error(`entry.png missing beside main.ts: ${artFile}`);
}

ensureDir(outDir, { recursive: true });
shipBytes(artFile, destFile);

const { size: byteCount } = measureFile(destFile);
console.log(`entry.png published to ${destFile} (${byteCount} bytes)`);
