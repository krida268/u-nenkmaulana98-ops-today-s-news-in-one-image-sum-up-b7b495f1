import { writeFileSync as wrPngFront, mkdirSync as mkDirFront } from "node:fs";
import { deflateSync as deflateFront } from "node:zlib";

// ---------- canvas ----------
const W = 1024, H = 1024;
const px = new Uint8ClampedArray(W * H * 3);
type RGB = [number, number, number];
const PAPER: RGB = [247, 242, 231], INK: RGB = [26, 23, 18], RED: RGB = [163, 22, 33];
const MUTED: RGB = [107, 98, 87], CARD: RGB = [255, 253, 246], LINE: RGB = [198, 188, 168];
function setPx(x: number, y: number, c: RGB) {
  x = Math.round(x); y = Math.round(y);
  if (x < 0 || y < 0 || x >= W || y >= H) return;
  const i = (y * W + x) * 3; px[i] = c[0]; px[i + 1] = c[1]; px[i + 2] = c[2];
}
function rect(x: number, y: number, w: number, h: number, c: RGB) {
  for (let j = Math.round(y); j < Math.round(y + h); j++) for (let i = Math.round(x); i < Math.round(x + w); i++) setPx(i, j, c);
}
function circle(cx: number, cy: number, r: number, c: RGB) {
  for (let j = Math.floor(cy - r); j <= cy + r; j++) for (let i = Math.floor(cx - r); i <= cx + r; i++)
    if ((i - cx) * (i - cx) + (j - cy) * (j - cy) <= r * r) setPx(i, j, c);
}
function stamp(x: number, y: number, w: number, c: RGB) {
  const r = w / 2;
  for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++)
    if ((i - x) * (i - x) + (j - y) * (j - y) <= r * r + 0.5) setPx(i, j, c);
}
function seg(x1: number, y1: number, x2: number, y2: number, w: number, c: RGB) {
  const d = Math.hypot(x2 - x1, y2 - y1), n = Math.max(1, Math.ceil(d / 0.6));
  for (let k = 0; k <= n; k++) stamp(x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n, w, c);
}
function poly(pts: [number, number][], c: RGB) {
  let mn = 1e9, mx = -1e9;
  for (const p of pts) { mn = Math.min(mn, p[1]); mx = Math.max(mx, p[1]); }
  for (let y = Math.floor(mn); y <= mx; y++) {
    const xs: number[] = [];
    for (let k = 0; k < pts.length; k++) {
      const [x1, y1] = pts[k], [x2, y2] = pts[(k + 1) % pts.length];
      if ((y1 <= y && y2 > y) || (y2 <= y && y1 > y)) xs.push(x1 + (y - y1) * (x2 - x1) / (y2 - y1));
    }
    xs.sort((a, b) => a - b);
    for (let k = 0; k + 1 < xs.length; k += 2) for (let x = Math.round(xs[k]); x <= xs[k + 1]; x++) setPx(x, y, c);
  }
}
function frame(x: number, y: number, w: number, h: number, c: RGB, t = 1.6) {
  rect(x, y, w, t, c); rect(x, y + h - t, w, t, c); rect(x, y, t, h, c); rect(x + w - t, y, t, h, c);
}

// ---------- stroke font (grid: cap 0..10, x-height 3..10, descender to 13) ----------
const GLYPH: Record<string, string> = {
  A: "0,10 3,0 6,10;1.2,7 4.8,7", B: "0,10 0,0 4,0 5.5,1.5 5.5,3.5 4,5 0,5;4,5 5.8,6.5 5.8,8.5 4.2,10 0,10",
  C: "6,2 4,0 2,0 0,2 0,8 2,10 4,10 6,8", D: "0,10 0,0 3.5,0 6,2.5 6,7.5 3.5,10 0,10",
  E: "6,0 0,0 0,10 6,10;0,5 4.5,5", F: "6,0 0,0 0,10;0,5 4.5,5",
  G: "6,2 4,0 2,0 0,2 0,8 2,10 4.5,10 6,8 6,6 3.5,6", H: "0,10 0,0;6,10 6,0;0,5 6,5",
  I: "1,0 5,0;3,0 3,10;1,10 5,10", J: "6,0 6,8 4.5,10 1.5,10 0,8",
  K: "0,10 0,0;6,0 0,5.5;1.5,4.5 6,10", L: "0,0 0,10 6,10",
  M: "0,10 0,0 3,4 6,0 6,10", N: "0,10 0,0 6,10 6,0",
  O: "2,0 4,0 6,2 6,8 4,10 2,10 0,8 0,2 2,0", P: "0,10 0,0 4.5,0 6,1.8 6,3.8 4.5,5.5 0,5.5",
  Q: "2,0 4,0 6,2 6,8 4,10 2,10 0,8 0,2 2,0;4,7 6.5,10.5",
  R: "0,10 0,0 4.5,0 6,1.8 6,3.8 4.5,5.5 0,5.5;3,5.5 6,10",
  S: "6,1.5 4,0 1.5,0 0,1.8 0,3.5 2,5 4.5,5.8 6,7.5 6,8.8 4.5,10 1.5,10 0,8.5",
  T: "0,0 6,0;3,0 3,10", U: "0,0 0,8 2,10 4,10 6,8 6,0", V: "0,0 3,10 6,0",
  W: "0,0 1.5,10 3,3 4.5,10 6,0", X: "0,0 6,10;6,0 0,10", Y: "0,0 3,5 6,0;3,5 3,10",
  Z: "0,0 6,0 0,10 6,10",
  a: "5,3 3.5,3 1,3 0,5 0,8 1.5,10 3.5,10 5,8;5,3 5,10", b: "0,0 0,10;0,5 2,3 4,3 5.5,5 5.5,8 4,10 2,10 0,8",
  c: "5,4.5 3.5,3 1.5,3 0,5 0,8 1.5,10 3.5,10 5,8.5", d: "5,0 5,10;5,5 3.5,3 1.5,3 0,5 0,8 1.5,10 3.5,10 5,8",
  e: "0,6.5 5,6.5 5,5 3.5,3 1.5,3 0,5 0,8 1.5,10 3.5,10 5,8.5", f: "5,1 3.5,0 2,0.5 2,10;0.5,4 4,4",
  g: "5,3 5,11 3.5,13 1,13 0,11.5;5,5 3.5,3 1.5,3 0,5 0,8 1.5,10 3.5,10 5,8",
  h: "0,0 0,10;0,5.5 2,3 4,3 5,4.5 5,10", i: "2.5,3 2.5,10;2.5,0.8 2.5,0.9",
  j: "3.5,3 3.5,11 2,13 0,12.5;3.5,0.8 3.5,0.9", k: "0,0 0,10;5,3 0,7;1.8,5.8 5,10",
  l: "2.5,0 2.5,10", m: "0,10 0,3;0,5 1.8,3 3.2,3 3.5,5 3.5,10;3.5,5 5,3 6.2,3 6.5,5 6.5,10",
  n: "0,10 0,3;0,5 2,3 4,3 5,4.5 5,10", o: "1.5,3 3.5,3 5,5 5,8 3.5,10 1.5,10 0,8 0,5 1.5,3",
  p: "0,13 0,3;0,5 2,3 4,3 5.5,5 5.5,8 4,10 2,10 0,8", q: "5,13 5,3;5,5 3.5,3 1.5,3 0,5 0,8 1.5,10 3.5,10 5,8",
  r: "0,10 0,3;0,5 2,3 4,3 5,4", s: "5,4 3.5,3 1.2,3 0,4.2 0,5.8 2,7 4,7.8 5,8.8 5,9.5 3.5,10 1.2,10 0,9",
  t: "2.5,1 2.5,9 3.5,10 5,10;0.5,4 4.5,4", u: "0,3 0,8 1.5,10 3.5,10 5,8 5,3;5,7 5,10",
  v: "0,3 2.5,10 5,3", w: "0,3 1.2,10 2.5,5 3.8,10 5,3", x: "0,3 5,10;5,3 0,10",
  y: "0,3 2.5,8 5,3;2.5,8 1.8,12 0.5,13", z: "0,3 5,3 0,10 5,10",
  "0": "2,0 4,0 5.5,2 5.5,8 4,10 2,10 0.5,8 0.5,2 2,0", "1": "1.5,2 3.5,0 3.5,10;1.5,10 5.5,10",
  "2": "0.5,2 2,0 4,0 5.5,2 5.5,4 0.5,10 6,10", "3": "0.5,1.5 2,0 4,0 5.5,2 4,4.5 2,5;4,4.5 5.5,6 5.5,8.5 4,10 1.5,10 0.5,8.5",
  "4": "4,10 4,0 0,7 6,7", "5": "5.5,0 0.5,0 0.5,4.5 3.5,4 5.5,5.5 5.5,8.5 4,10 1.5,10 0.5,8.5",
  "6": "5,1.5 3,0 1,2 0.5,6 0.5,8.5 2,10 4,10 5.5,8.5 5.5,6.5 4,5 1.5,5.5 0.5,7",
  "7": "0,0 6,0 2.5,10", "8": "2,5 0.8,3.5 0.8,1.8 2,0 4,0 5.2,1.8 5.2,3.5 4,5 2,5;2,5 0.5,6.5 0.5,8.5 2,10 4,10 5.5,8.5 5.5,6.5 4,5",
  "9": "1,8.5 3,10 5,8 5.5,4 5.5,1.5 4,0 2,0 0.5,1.5 0.5,3.5 2,5 4.5,4.5 5.5,3",
  ".": "3,9.5 3,9.6", ",": "3,9 2.5,11.5", ":": "3,3.5 3,3.6;3,8.5 3,8.6", ";": "3,3.5 3,3.6;3,8 2.5,11",
  "'": "3,0 2.5,3", '"': "1.5,0 1,3;4.5,0 4,3", "-": "1,5.5 5,5.5", "/": "5.5,0 0.5,10",
  "%": "1.8,0.5 3,1.8 1.8,3 0.5,1.8 1.8,0.5;5,0 1,10;4.2,7 5.5,8.3 4.2,9.5 3,8.3 4.2,7",
  "$": "5,2 3.5,0.5 1.5,0.5 0.5,2 0.5,3.5 2,5 4,5.8 5.5,7.5 5.5,8.8 4,10 1.5,10 0.5,8.5;3,-1 3,11",
  "(": "4.5,0 2,2 2,8 4.5,10", ")": "1.5,0 4,2 4,8 1.5,10", "!": "3,0 3,7;3,9.5 3,9.6",
  "?": "0.5,2 2,0 4,0 5.5,2 5.5,3.5 3,5.5 3,7;3,9.5 3,9.6", "&": "5.5,10 1,4 1,2 2.5,0.5 4,1.5 4,3.5 0.5,8 0.5,9.5 2,10 6,5.5",
  "+": "3,2 3,8;0.5,5 5.5,5", "=": "0.5,3.5 5.5,3.5;0.5,6.5 5.5,6.5", "·": "3,5.5 3,5.6",
  "—": "0,5.5 7.5,5.5", "–": "1,5.5 6,5.5",
  "ñ": "0,10 0,3;0,5 2,3 4,3 5,4.5 5,10;0.8,0.8 2.2,0 3.4,0.8 4.6,0",
  "á": "5,3 3.5,3 1,3 0,5 0,8 1.5,10 3.5,10 5,8;5,3 5,10;2.2,1.4 3.6,0",
};
function advOf(ch: string): number {
  if (ch === " ") return 4.0;
  if (ch === "i" || ch === "l" || ch === "j" || ch === "'" || ch === "." || ch === "," || ch === ":" || ch === ";") return 4.0;
  if (ch === "m" || ch === "w" || ch === "M" || ch === "W") return 8.8;
  if (ch === "—") return 9.6;
  if (ch === "f" || ch === "r" || ch === "t" || ch === "I" || ch === "(" || ch === ")") return 6.0;
  return 8.0;
}
function textW(s: string, sc: number): number { let w = 0; for (const ch of s) w += advOf(ch) * sc; return w; }
function drawText(s: string, x: number, y: number, sc: number, c: RGB, bold = false) {
  let cx = x;
  for (const ch of s) {
    const g = GLYPH[ch];
    if (g) {
      for (const stroke of g.split(";")) {
        const pts = stroke.trim().split(" ").map((p) => p.split(",").map(Number) as [number, number]);
        for (let k = 0; k + 1 < pts.length; k++) {
          seg(cx + pts[k][0] * sc, y + pts[k][1] * sc, cx + pts[k + 1][0] * sc, y + pts[k + 1][1] * sc, Math.max(1.0, sc * 0.82), c);
          if (bold) seg(cx + pts[k][0] * sc + sc * 0.3, y + pts[k][1] * sc, cx + pts[k + 1][0] * sc + sc * 0.3, y + pts[k + 1][1] * sc, Math.max(1.0, sc * 0.82), c);
        }
        if (pts.length === 1) stamp(cx + pts[0][0] * sc, y + pts[0][1] * sc, Math.max(1.4, sc * 1.1), c);
      }
    }
    cx += advOf(ch) * sc;
  }
  return cx;
}
function wrap(s: string, maxW: number, sc: number): string[] {
  const words = s.split(" "), lines: string[] = []; let cur = "";
  for (const w of words) {
    const t = cur ? cur + " " + w : w;
    if (textW(t, sc) <= maxW || !cur) cur = t; else { lines.push(cur); cur = w; }
  }
  if (cur) lines.push(cur);
  return lines;
}
function drawWrapped(s: string, x: number, y: number, maxW: number, sc: number, c: RGB, lh: number, maxLines: number, bold = false): number {
  const lines = wrap(s, maxW, sc).slice(0, maxLines);
  lines.forEach((ln, i) => drawText(ln, x, y + i * lh, sc, c, bold));
  return y + lines.length * lh;
}

// ---------- illustrations ----------
function illusLead(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [238, 222, 190]);
  rect(x, y, w, h * 0.42, [244, 231, 199]);
  circle(x + w * 0.78, y + h * 0.26, 26, [240, 178, 84]);
  poly([[x, y + h * 0.62], [x + w * 0.3, y + h * 0.2], [x + w * 0.55, y + h * 0.62]], [176, 128, 84]);
  poly([[x + w * 0.35, y + h * 0.62], [x + w * 0.62, y + h * 0.12], [x + w, y + h * 0.62]], [150, 104, 66]);
  rect(x, y + h * 0.62, w, h * 0.38, [196, 152, 104]);
  for (let i = 0; i < 4; i++) rect(x, y + h * (0.68 + i * 0.08), w, 2.5, [160, 116, 74]);
  const hx = x + w * 0.16, hy = y + h * 0.62;
  seg(hx, hy, hx + 26, hy - 58, 5, [74, 54, 36]); seg(hx + 52, hy, hx + 26, hy - 58, 5, [74, 54, 36]);
  seg(hx + 8, hy - 22, hx + 44, hy - 22, 4, [74, 54, 36]); circle(hx + 26, hy - 58, 8, [74, 54, 36]);
  rect(hx + 20, hy - 16, 14, 16, [96, 70, 44]);
  const tx = x + w * 0.66, ty = y + h * 0.8;
  rect(tx, ty - 14, 52, 14, [140, 40, 34]); rect(tx + 52, ty - 10, 18, 10, [110, 32, 28]);
  circle(tx + 14, ty + 2, 6, [40, 34, 28]); circle(tx + 56, ty + 2, 6, [40, 34, 28]);
  for (let i = 0; i < 7; i++) rect(x + 12 + i * 26, y + h * 0.86, 3, 14, [110, 82, 52]);
  frame(x, y, w, h, INK, 2);
}
function illusGambia(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [240, 234, 214]);
  const cols: RGB[] = [[28, 128, 84], [196, 48, 44], [44, 84, 160]];
  cols.forEach((c, i) => {
    const dx = x + 34 + i * 74;
    rect(dx, y + 12, 46, 24, c); rect(dx - 3, y + 7, 52, 7, [250, 248, 240]);
    circle(dx + 23, y + 7, 4.5, [250, 248, 240]); rect(dx, y + 33, 46, 4, [40, 34, 28]);
  });
  for (let i = 0; i < 12; i++) circle(x + 24 + i * 21, y + h - 8, 3.2, cols[i % 3]);
  frame(x, y, w, h, LINE, 1.4);
}
function illusF1(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [44, 48, 64]);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) rect(x + i * 36, y + j * 12, 18, 12, (i + j) % 2 ? [240, 240, 240] : [20, 20, 24]);
  rect(x, y + h - 18, w, 18, [30, 32, 42]);
  seg(x + 20, y + h - 24, x + w - 20, y + h - 24, 3, [220, 220, 220]);
  const cx = x + w * 0.5, cy = y + h - 26;
  poly([[cx - 88, cy], [cx - 60, cy - 12], [cx - 18, cy - 14], [cx + 8, cy - 24], [cx + 40, cy - 14], [cx + 88, cy - 10], [cx + 88, cy]], [196, 48, 44]);
  rect(cx - 96, cy - 16, 16, 5, [30, 30, 36]); rect(cx + 80, cy - 20, 20, 5, [30, 30, 36]);
  circle(cx - 58, cy + 2, 11, [18, 18, 22]); circle(cx + 58, cy + 2, 11, [18, 18, 22]);
  circle(cx - 58, cy + 2, 5, [150, 150, 160]); circle(cx + 58, cy + 2, 5, [150, 150, 160]);
  frame(x, y, w, h, LINE, 1.4);
}
function illusNino(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [214, 232, 240]);
  const sx = x + w * 0.72, sy = y + 22;
  circle(sx, sy, 14, [240, 150, 40]);
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; seg(sx + Math.cos(a) * 18, sy + Math.sin(a) * 18, sx + Math.cos(a) * 26, sy + Math.sin(a) * 26, 3, [240, 150, 40]); }
  rect(x + 26, y + 10, 8, 30, [250, 248, 240]); rect(x + 28.5, y + 20, 3, 16, [196, 48, 44]); circle(x + 30, y + 42, 6, [196, 48, 44]);
  for (let r = 0; r < 2; r++) for (let i = 0; i < 6; i++) {
    const wx = x + 14 + i * 46, wy = y + h - 16 - r * 12;
    seg(wx, wy, wx + 12, wy - 5, 3.4, [44, 110, 170]); seg(wx + 12, wy - 5, wx + 24, wy, 3.4, [44, 110, 170]);
    seg(wx + 24, wy, wx + 36, wy - 5, 3.4, [44, 110, 170]); seg(wx + 36, wy - 5, wx + 46, wy, 3.4, [44, 110, 170]);
  }
  frame(x, y, w, h, LINE, 1.4);
}
function illusWaltz(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [222, 234, 242]);
  circle(x + w - 34, y + 16, 10, [244, 196, 92]);
  const bx = x + 44, bw = w - 88, by = y + 20;
  rect(bx, by, bw, 8, [250, 250, 248]);
  poly([[bx + bw * 0.32, by], [bx + bw * 0.5, by - 10], [bx + bw * 0.68, by]], [250, 250, 248]);
  for (let i = 0; i < 6; i++) rect(bx + 12 + i * (bw - 24) / 5 - 3, by + 8, 6, 26, [250, 250, 248]);
  rect(bx, by + 34, bw, 5, [250, 250, 248]);
  seg(bx + bw * 0.5, by - 10, bx + bw * 0.5, by - 20, 2.4, [90, 90, 96]);
  rect(bx + bw * 0.5, by - 20, 14, 8, [44, 84, 160]); rect(bx + bw * 0.5, by - 16, 14, 2.4, [196, 48, 44]);
  rect(x, y + h - 8, w, 8, [96, 150, 84]);
  frame(x, y, w, h, LINE, 1.4);
}
function illusChess(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [238, 230, 210]);
  const s = 10, ox = x + 18, oy = y + 4;
  for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) rect(ox + i * s, oy + j * s, s, s, (i + j) % 2 ? [120, 88, 56] : [244, 238, 222]);
  const kx = ox + 3.5 * s, ky = oy + 1.6 * s;
  poly([[kx - 6, ky + 18], [kx - 6, ky + 8], [kx - 2.5, ky + 3], [kx, ky - 3], [kx + 2.5, ky + 3], [kx + 6, ky + 8], [kx + 6, ky + 18]], [30, 26, 22]);
  circle(kx, ky - 6.5, 3, [30, 26, 22]);
  drawText("5.5 - 3.5", ox + 8 * s + 18, y + 14, 1.7, INK, true);
  drawText("SIN - GUK", ox + 8 * s + 18, y + 32, 1.05, MUTED, true);
  frame(x, y, w, h, LINE, 1.4);
}
function illusNvidia(x: number, y: number, w: number, h: number) {
  rect(x, y, w, h, [24, 30, 26]);
  for (let i = 1; i < 4; i++) seg(x + 10, y + i * h / 4, x + w - 10, y + i * h / 4, 1.2, [52, 64, 56]);
  const pts: [number, number][] = [[0.06, 0.3], [0.24, 0.38], [0.4, 0.3], [0.56, 0.48], [0.72, 0.62], [0.94, 0.78]];
  for (let k = 0; k + 1 < pts.length; k++) seg(x + pts[k][0] * w, y + pts[k][1] * h, x + pts[k + 1][0] * w, y + pts[k + 1][1] * h, 3.4, [226, 84, 70]);
  for (const p of pts) circle(x + p[0] * w, y + p[1] * h, 3.4, [250, 220, 200]);
  drawText("-7.8%", x + w - textW("-7.8%", 1.7) - 12, y + 8, 1.7, [250, 150, 130], true);
  frame(x, y, w, h, LINE, 1.4);
}

// ---------- page ----------
rect(0, 0, W, H, PAPER);
const M = 36, CW = W - 2 * M;
drawText("SUNDAY, DECEMBER 6, 2026", M, 22, 1.35, MUTED, true);
const dr = "WORLD NEWS · ONE PAGE";
drawText(dr, W - M - textW(dr, 1.35), 22, 1.35, MUTED, true);
const mast = "THE WORLD IN ONE PAGE";
const msc = Math.min(5.5, CW / textW(mast, 1));
drawText(mast, M + (CW - textW(mast, msc)) / 2, 44, msc, INK, true);
rect(M, 44 + 10 * msc + 8, CW, 3, INK); rect(M, 44 + 10 * msc + 15, CW, 1.4, INK);

// lead
let y = 44 + 10 * msc + 24;
drawText("THE LEAD STORY · BALOCHISTAN, PAKISTAN", M, y, 1.5, RED, true); y += 22;
y = drawWrapped("Siege ends at Pakistan mine; eight hostages killed", M, y, CW, 2.55, INK, 32, 2, true) + 6;
const iw = 556, ih = 186;
illusLead(M, y, iw, ih);
const tx = M + iw + 20, tw = CW - iw - 20;
drawWrapped("Separatist gunmen stormed the Reko Diq copper-gold mine on Friday night, seizing about 30 hostages. Pakistan says all seven attackers were killed late Saturday; eight hostages died, among them one Australian and two South Africans. Barrick, the Canadian operator, has halted all work at the site.", tx, y + 2, tw, 1.42, INK, 19, 10);
let chipX = tx;
for (const chip of ["8 killed", "7 attackers dead", "950+ secured"]) {
  const cw2 = textW(chip, 1.25) + 16;
  frame(chipX, y + ih + 6, cw2, 22, RED, 1.6); drawText(chip, chipX + 8, y + ih + 10, 1.25, RED, true); chipX += cw2 + 8;
}
drawText("CNN · AP · Reuters — 6 December 2026", M, y + ih + 10, 1.3, RED, true);
y = y + ih + 40;
rect(M, y, CW, 2, INK); y += 8;
drawText("THE DAY IN BRIEF", M, y, 1.7, INK, true); y += 26;

type Card = { k: string; h: string; b: string; s: string; ill: (x: number, y: number, w: number, h: number) => void };
const cards: Card[] = [
  { k: "THE GAMBIA · ELECTION", h: "Barrow leads as marbles are counted", b: "Voters dropped marbles into drums for each candidate on Saturday. Early returns put President Barrow on 49%, ahead of Darboe.", s: "AP · IEC returns — 6 December 2026", ill: illusGambia },
  { k: "ABU DHABI · FORMULA 1", h: "One last race: Yas Marina finale", b: "Champion Antonelli, winner of 10 races, leads today's 58-lap finale at 17:00. Three drivers are split by eight points for third.", s: "Formula 1 · race previews — 6 December 2026", ill: illusF1 },
  { k: "CLIMATE · UNITED NATIONS", h: "Strongest El Niño on record to peak", b: "The UN weather agency says this El Niño is the strongest since 1950, peaking in December-January with Pacific waters 3.6C above normal.", s: "WMO · Reuters — 6 December 2026", ill: illusNino },
  { k: "WASHINGTON · WHITE HOUSE", h: "Trump names Waltz press secretary", b: "President Trump has named Mike Waltz, his UN ambassador, as press secretary from January 1. Waltz left the security job last year over the Signal leak.", s: "WSJ · USA Today — 6 December 2026", ill: illusWaltz },
  { k: "GENEVA · WORLD CHESS", h: "Game 10: Gukesh must win to stay alive", b: "Champion Gukesh trails challenger Sindarov 5.5-3.5 with five games left. He has White today and needs 3.5 points from five to force tiebreaks.", s: "FIDE · Chess.com — 6 December 2026", ill: illusChess },
  { k: "NEW YORK · MARKETS", h: "Nvidia races Wednesday deadline", b: "Nvidia told the SEC it found 'material weaknesses' in its financial controls and cannot file its 10-Q on time. Shares fell 7.8% to $138.81.", s: "SEC NT 10-Q filing — 6 December 2026", ill: illusNvidia },
];
const cardW = (CW - 2 * 16) / 3, cardH = 220;
cards.forEach((cd, idx) => {
  const cx = M + (idx % 3) * (cardW + 16), cy = y + Math.floor(idx / 3) * (cardH + 12);
  rect(cx, cy, cardW, cardH, CARD); frame(cx, cy, cardW, cardH, LINE, 1.4);
  cd.ill(cx + 8, cy + 8, cardW - 16, 48);
  let cy2 = cy + 62;
  drawText(cd.k, cx + 10, cy2, 1.12, RED, true); cy2 += 17;
  cy2 = drawWrapped(cd.h, cx + 10, cy2, cardW - 20, 1.9, INK, 23, 2, true) + 4;
  cy2 = drawWrapped(cd.b, cx + 10, cy2, cardW - 20, 1.15, INK, 14.6, 5) + 4;
  drawText(cd.s, cx + 10, cy + cardH - 15, 1.02, RED, true);
});
y += 2 * cardH + 12 + 10;
rect(M, y, CW, 1.6, INK); y += 8;
drawText("IN BRIEF", M, y, 1.5, INK, true); y += 19;
const briefs = [
  "CARACAS — Edmundo González, widely seen as the 2024 winner, is home after two years in exile. AFP · AP",
  "BANJUL — The electoral commission is expected to declare Gambia's official result on Sunday night. AP",
  "GENEVA — Chess tiebreaks are set for December 12 if the world title match ends 7-7. FIDE",
];
for (const b of briefs) { drawText(b, M, y, 1.18, INK); y += 15.5; }
const foot = "All the day's news, one page — every story names its source and was reported on Sunday 6 December 2026 (UTC).";
drawText(foot, M + (CW - textW(foot, 1.0)) / 2, H - 24, 1.0, MUTED);

// ---------- PNG encode ----------
function crc32(buf: Buffer): number {
  let table = (crc32 as any)._t as number[] | undefined;
  if (!table) {
    table = [];
    for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; table[n] = c >>> 0; }
    (crc32 as any)._t = table;
  }
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) crc = table[(crc ^ buf[i]) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}
function chunk(type: string, data: Buffer): Buffer {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const td = Buffer.concat([Buffer.from(type, "ascii"), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td));
  return Buffer.concat([len, td, crc]);
}
const raw = Buffer.alloc(H * (1 + W * 3));
for (let j = 0; j < H; j++) { raw[j * (1 + W * 3)] = 0; Buffer.from(px.buffer, j * W * 3, W * 3).copy(raw, j * (1 + W * 3) + 1); }
const ihdr = Buffer.alloc(13);
ihdr.writeUInt32BE(W, 0); ihdr.writeUInt32BE(H, 4); ihdr[8] = 8; ihdr[9] = 2;
const png = Buffer.concat([
  Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
  chunk("IHDR", ihdr), chunk("IDAT", deflateFront(raw, { level: 9 })), chunk("IEND", Buffer.alloc(0)),
]);
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkDirFront(outDir, { recursive: true });
wrPngFront(outDir + "/entry.png", png);
console.log("entry.png", png.length, "bytes");
