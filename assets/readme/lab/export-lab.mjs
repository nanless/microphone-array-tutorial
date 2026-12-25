import assert from "node:assert/strict";
import {readFileSync, writeFileSync} from "node:fs";
import {runInNewContext} from "node:vm";

const file = name => new URL(name, import.meta.url);
const html = readFileSync(file("array-lab.html"), "utf8");
const model = html.match(/<script id="lab-model">([\s\S]*?)<\/script>/)?.[1];
if (!model) throw new Error("Embedded lab model not found");
const Lab = runInNewContext(model + "\nLab;");
const check = process.argv.includes("--check");
if (check) {
  const samples = [-1.5, -1, 0, 0.99999, 1, 1.5];
  const pcm = new DataView(Lab.wav(samples).buffer);
  assert.deepEqual(samples.map((_, n) => pcm.getInt16(44 + 2*n, true)),
    [-32768, -32768, 0, 32767, 32767, 32767]);
}
function exportAsset(name, bytes) {
  const dest = file(name);
  if (check) {
    if (!readFileSync(dest).equals(bytes)) throw new Error("Published asset differs: " + name);
  } else {
    writeFileSync(dest, bytes);
  }
}
for (const [name, hidden] of [["listening-room", ".pulse"], ["cover/room", ".move, .hit"]]) {
  const hero = readFileSync(file("../" + name + ".svg"), "utf8");
  const still = hero.replace(/<style>[\s\S]*?<\/style>/, `<style>${hidden} { opacity: 0; }</style>`);
  if (still === hero) throw new Error("Hero animation stylesheet not found: " + name);
  exportAsset("../" + name + "-still.svg", Buffer.from(still));
}
for (const mode of ["single", "left", "right"]) {
  const {output, fractions} = Lab.render(Lab.synthesize(false), mode);
  exportAsset(mode + ".wav", Buffer.from(Lab.wav(output)));
  console.log(mode, "power retained (%):", fractions.map(fraction => fraction * 100));
}
console.log("left, low B, power retained (%):", Lab.render(Lab.synthesize(true), "left").fractions.map(x => x * 100));
