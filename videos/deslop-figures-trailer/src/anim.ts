import { Easing, interpolate, spring } from "remotion";
import { FPS } from "./timeline";

const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0 to 1 over [a, b], eased out. */
export const ramp = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], { ...CLAMP, easing: Easing.out(Easing.cubic) });

/** 0 to 1 over [a, b], eased in and out. */
export const smooth = (f: number, a: number, b: number) =>
  interpolate(f, [a, b], [0, 1], { ...CLAMP, easing: Easing.inOut(Easing.cubic) });

/** 0 to 1 over [a, b], linear. */
export const lin = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], CLAMP);

/** A springy 0 to 1 that starts at frame `at`. */
export const pop = (f: number, at: number, damping = 13) =>
  spring({ frame: f - at, fps: FPS, config: { damping, mass: 0.6, stiffness: 170 } });

/** Map v from 0..1 onto [a, b]. */
export const mix = (v: number, a: number, b: number) => a + (b - a) * v;

/** Fade in at `a`, out at `b`, each over `d` frames. */
export const win = (f: number, a: number, b: number, d = 8) =>
  Math.min(lin(f, a, a + d), 1 - lin(f, b - d, b));
