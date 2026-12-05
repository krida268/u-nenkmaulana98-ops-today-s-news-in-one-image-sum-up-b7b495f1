// Today's News in One Image: the Sunday 6 December 2026 front page, published byte for byte.
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const artwork = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const target = join(outDir, "entry.png");

if (!existsSync(artwork)) {
  throw new Error(`entry.png missing beside main.ts: ${artwork}`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(artwork, target);
console.log(`front page written to ${target} (${statSync(target).size} bytes)`);
