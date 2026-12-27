// Turns the raw renders into web pictures and records each picture's tone.
// Usage: npm run pictures
import fs from "node:fs";
import path from "node:path";
import sharp from "sharp";

const root = path.resolve(import.meta.dirname, "..");
const from = (...p) => path.join(root, "render", ...p);
const pick = (dirs, file) => dirs.map((d) => from(d, file)).find((f) => fs.existsSync(f));
const tones = {};

const slugs = [...fs.readFileSync(from("products.py"), "utf8").matchAll(/^@product\("([\w-]+)"/gm)].map((m) => m[1]);
let missing = 0;
for (const slug of slugs) {
  for (const end of ["", "-2"]) {
    const src = pick(["out", "test", "test/a"], `${slug}${end}.png`);
    if (!src) {
      missing++;
      continue;
    }
    // A light contrast curve gives the flat studio light some depth.
    await sharp(src).linear(1.07, -7).webp({ quality: 84 }).toFile(path.join(root, "public/p", `${slug}${end}.webp`));
    if (!end) {
      const { data } = await sharp(src).extract({ left: 0, top: 0, width: 40, height: 40 }).resize(1, 1).removeAlpha().raw().toBuffer({ resolveWithObject: true });
      tones[slug] = "#" + [...data].map((v) => v.toString(16).padStart(2, "0")).join("");
    }
  }
}

for (const shape of ["wide", "tall"]) {
  for (let i = 0; i < 7; i++) {
    const src = pick(["out-room", "test/room"], `${shape}-${i}.png`);
    if (!src) {
      missing++;
      continue;
    }
    await sharp(src).webp({ quality: i === 6 ? 86 : 82 }).toFile(path.join(root, "public/room", `${shape}-${i}.webp`));
  }
  const hot = pick(["out-room", "test/room"], `${shape}-hotspots.json`);
  if (hot) fs.copyFileSync(hot, path.join(root, "lib", `hotspots-${shape}.json`));
}
fs.writeFileSync(path.join(root, "lib/tones.json"), JSON.stringify(tones, null, 1) + "\n");
console.log(`${slugs.length} products, ${missing} pictures still missing`);
