// Render single frames for visual review:
//   node scripts/stills.mjs 120 450 900  ->  output/stills/f00120.png ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";

const frames = process.argv.slice(2).map(Number);
if (!frames.length) throw new Error("usage: node scripts/stills.mjs <frame> [<frame> ...]");
const root = path.resolve(import.meta.dirname, "..");
const serveUrl = await bundle({ entryPoint: path.join(root, "src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "DeslopFiguresTrailer" });
for (const frame of frames) {
  const output = path.join(root, "output/stills", `f${String(frame).padStart(5, "0")}.png`);
  await renderStill({ serveUrl, composition, frame, output });
  console.log(output);
}
