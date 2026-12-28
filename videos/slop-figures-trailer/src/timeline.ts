import vo from "./vo.json";

export const FPS = 30;

export type Line = { text: string; file: string; sec: number };
export type Timing = {
  lines: Line[];
  /** frame each narration line starts, relative to the scene */
  starts: number[];
  /** frame each narration line ends */
  ends: number[];
  duration: number;
};

/** Lays one script scene's narration out in time. holds: extra silence after line i. */
const timing = (
  scene: keyof typeof vo,
  { lead = 4, gap = 4, tail = 8, holds = {} as Record<number, number> } = {},
): Timing => {
  const lines = vo[scene] as Line[];
  const starts: number[] = [];
  const ends: number[] = [];
  let t = lead;
  lines.forEach((l, i) => {
    starts.push(t);
    t += Math.ceil(l.sec * FPS);
    ends.push(t);
    t += (holds[i] ?? 0) + (i < lines.length - 1 ? gap : tail);
  });
  return { lines, starts, ends, duration: t };
};

/** One entry per scene in inputs/script.md, in order. */
export const T = {
  // ~2.5s bad (5 red flaws), 2.0s wipe, ~1.5s silent good (6 rapid-fire green pops)
  hero: timing("1", { lead: 3, gap: 3, tail: 44, holds: { 0: 8 } }),
  // Extra beat before "Zero overlapping labels..."
  slideshow: timing("2", { lead: 3, gap: 3, tail: 6, holds: { 0: 9 } }),
  books: timing("3", { lead: 3, gap: 3, tail: 10 }),
  // Short beat right before "Grab rstack, and ruin a figure on purpose."
  cta: timing("4", { lead: 3, gap: 3, tail: 34, holds: { 0: 8 } }),
};

export type SceneKey = keyof typeof T;
export const ORDER = Object.keys(T) as SceneKey[];

export const sceneStart = {} as Record<SceneKey, number>;
let cursor = 0;
for (const k of ORDER) {
  sceneStart[k] = cursor;
  cursor += T[k].duration;
}
export const TOTAL_FRAMES = cursor;

/** Frame a fraction of the way through line `i` of scene timing `t`. */
export const during = (t: Timing, i: number, fraction: number) =>
  Math.round(t.starts[i] + (t.ends[i] - t.starts[i]) * fraction);
