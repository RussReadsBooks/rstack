import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lin, pop, smooth } from "../anim";
import { Backdrop, Check, Panel, SceneHeader } from "../components/kit";
import {
  ACCENT,
  AFTER_GREEN,
  AMBER,
  BEFORE_RED,
  FONT,
  LINE,
  MONO,
  MUTED,
  PAPER,
  RSTACK_BLUE,
  TEXT,
} from "../theme";
import { T, during } from "../timeline";

type CrimeFig = {
  id: string;
  name: string;
  tag: string;
  before: string;
  after: string;
  color: string;
};

/**
 * All 11 chart-crime pairs in the checklist.
 * Item #01 (Rocket propellants anti-Ashby) was already ruined in the Hero scene,
 * so the slideshow marks #01 done and cycles through the remaining 10 clean-to-slop pairs.
 */
const HERO_DONE: CrimeFig = {
  id: "11",
  name: "Rocket propellants",
  tag: "ANTI-ASHBY",
  before: "figures/before/11-propellant-trade-space.png",
  after: "figures/after/11-propellant-trade-space.png",
  color: BEFORE_RED,
};

// Ordered so 3D snowmen, 3D rainbow pie, and giant boxed legend land right on the spoken words
// ("Scaled 3D snowmen, exploded rainbow pies, and boxed legends over data.") at frame 209 (t.starts[1]).
const SLIDESHOW_TEN: CrimeFig[] = [
  { id: "08", name: "Noise budget to 3D bars", tag: "FAKE-3D BARS", before: "figures/before/08-noise-budget-bars.png", after: "figures/after/08-noise-budget-bars.png", color: ACCENT },
  { id: "06", name: "Receiver noise (linear)", tag: "LINEAR SQUASH", before: "figures/before/06-receiver-noise.png", after: "figures/after/06-receiver-noise.png", color: BEFORE_RED },
  { id: "03", name: "Twilight sky spectrum", tag: "NEON BANDS", before: "figures/before/03-sky-spectrum.png", after: "figures/after/03-sky-spectrum.png", color: RSTACK_BLUE },
  { id: "07", name: "Model vs. measurement", tag: "OPAQUE CLOUD", before: "figures/before/07-model-measurement.png", after: "figures/after/07-model-measurement.png", color: BEFORE_RED },
  { id: "05", name: "Shadow height overhead", tag: "CATERPILLAR", before: "figures/before/05-shadow-height.png", after: "figures/after/05-shadow-height.png", color: ACCENT },
  { id: "01", name: "Linear sales to 3D snowmen", tag: "3D SNOWMEN", before: "figures/before/01-snowman-growth.png", after: "figures/after/01-snowman-growth.png", color: BEFORE_RED },
  { id: "02", name: "Budget shares to 3D pie", tag: "3D RAINBOW PIE", before: "figures/before/02-budget-3d-pie.png", after: "figures/after/02-budget-3d-pie.png", color: AMBER },
  { id: "04", name: "Absorbers by gas", tag: "BOXED LEGEND", before: "figures/before/04-absorbers-by-gas.png", after: "figures/after/04-absorbers-by-gas.png", color: AMBER },
  { id: "09", name: "Six radiometer concepts", tag: "NEON MATRIX", before: "figures/before/09-verdict-grid.png", after: "figures/after/09-verdict-grid.png", color: AMBER },
  { id: "10", name: "Data product flowchart", tag: "CLIPART FLOW", before: "figures/before/10-data-diagram.png", after: "figures/after/10-data-diagram.png", color: RSTACK_BLUE },
];

const ALL_ELEVEN: CrimeFig[] = [HERO_DONE, ...SLIDESHOW_TEN];

// First 5 slides cover Line 0 (~206f = 47% of 438f); slide 6 (3D snowmen) starts right on Line 1 ("Scaled 3D snowmen")!
const WEIGHTS = [0.98, 0.96, 0.92, 0.92, 0.92, 1.12, 1.12, 1.04, 1.00, 1.02];
const TOTAL_W = WEIGHTS.reduce((a, b) => a + b, 0);

const computeSlots = (totalDur: number) => {
  const slots: { start: number; dur: number; wipeStart: number; wipeEnd: number }[] = [];
  let acc = 0;
  for (let i = 0; i < SLIDESHOW_TEN.length; i++) {
    const dur = (WEIGHTS[i] / TOTAL_W) * totalDur;
    // Quick calm green Before flash (~22%), crisp crimson wipe (~20%), then ~58% soaking in the glorious slop
    const wipeStart = dur * 0.22;
    const wipeEnd = Math.min(dur * 0.44, wipeStart + 8);
    slots.push({ start: acc, dur, wipeStart, wipeEnd });
    acc += dur;
  }
  return slots;
};

const SLOTS = computeSlots(T.slideshow.duration);

/** Frames inside Slideshow where alternating Clean -> Slop wipes sweep (paired with soft swipe.wav). */
export const WIPE_AUDIO_FRAMES = SLOTS.filter((_, i) => i % 2 === 0).map((s) => Math.round(s.start + s.wipeStart));

const STAGE_W = 1224;
const STAGE_H = 642;
const BAR_H = 50;

export const Slideshow: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.slideshow;

  let idx = SLIDESHOW_TEN.length - 1;
  for (let i = 0; i < SLOTS.length; i++) {
    if (f < SLOTS[i].start + SLOTS[i].dur) {
      idx = i;
      break;
    }
  }
  const slot = SLOTS[idx];
  const localF = Math.max(0, f - slot.start);
  const item = SLIDESHOW_TEN[idx];

  const wipe = smooth(localF, slot.wipeStart, slot.wipeEnd);
  const isAfter = wipe >= 0.45;
  const beamVisible = wipe > 0.02 && wipe < 0.98;
  const wipePct = wipe * 100;

  const afterDrift = isAfter ? 1 + 0.016 * lin(localF, slot.wipeStart, slot.dur) : 1;

  // Inverted colors: starts calm green (deslop-figures), wipes to crimson red (slop-figures)
  const borderColor = isAfter ? BEFORE_RED : AFTER_GREEN;
  const gridIdx = idx + 1;
  const currentNum = String(gridIdx + 1).padStart(2, "0");
  const inSecondLine = f >= t.starts[1];

  const pills = [
    { label: "30 anti-Tufte rules", color: BEFORE_RED, at: t.starts[0] },
    { label: "Papyrus + Comic Sans + Courier", color: AMBER, at: during(t, 0, 0.28) },
    { label: "Inverted sf.check() linter", color: ACCENT, at: during(t, 0, 0.56) },
    { label: "Guaranteed to derail reviews", color: RSTACK_BLUE, at: t.starts[1] },
  ];

  return (
    <AbsoluteFill>
      <Backdrop speed={0.30} tint={isAfter ? BEFORE_RED : AFTER_GREEN} />
      <SceneHeader
        kicker={inSecondLine ? "MAXIMAL CHARTJUNK · REAL DATA UNDERNEATH" : "11 CHART CRIMES · CLEAN TO SLOP"}
        title={
          inSecondLine
            ? "Scaled 3D snowmen, exploded pies, and boxed legends"
            : "30 anti-Tufte rules, clashing fonts, and an inverted linter"
        }
        color={inSecondLine ? BEFORE_RED : AMBER}
        subtitle={
          inSecondLine
            ? "Every figure comes out guaranteed to derail a tough design review"
            : "Eleven respectable figures ruined in place · zero fabricated numbers"
        }
      />

      {/* Exaggerated Green -> Crimson bordered stage */}
      <div
        style={{
          position: "absolute",
          left: 80,
          top: 174,
          width: STAGE_W,
          height: STAGE_H,
          borderRadius: 20,
          background: isAfter ? "#fff4cc" : PAPER,
          border: `6px solid ${borderColor}`,
          boxShadow: isAfter
            ? `0 22px 64px #000c, 0 0 56px ${BEFORE_RED}66, inset 0 0 0 1px ${BEFORE_RED}55`
            : `0 22px 64px #000c, 0 0 48px ${AFTER_GREEN}66, inset 0 0 0 1px ${AFTER_GREEN}55`,
          overflow: "hidden",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {/* High-contrast green/crimson status header bar */}
        <div
          style={{
            height: BAR_H,
            padding: "0 22px",
            background: isAfter ? "#301215" : "#0e291b",
            borderBottom: `2px solid ${borderColor}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            flexShrink: 0,
            zIndex: 6,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
            <span
              style={{
                padding: "4px 14px",
                borderRadius: 999,
                background: isAfter ? `${BEFORE_RED}33` : `${AFTER_GREEN}2b`,
                border: `2px solid ${borderColor}`,
                fontFamily: MONO,
                fontSize: 15,
                fontWeight: 700,
                letterSpacing: 0.7,
                color: isAfter ? "#ffe0dd" : "#d7ffe8",
              }}
            >
              {isAfter ? `✕ ${currentNum}B · AFTER · SLOP-FIGURES` : `✓ ${currentNum}A · BEFORE · DESLOP-FIGURES`}
            </span>
            <span style={{ fontFamily: FONT, fontSize: 19, fontWeight: 700, color: TEXT }}>{item.name}</span>
          </div>
          <span style={{ fontFamily: MONO, fontSize: 14, fontWeight: 700, color: borderColor, letterSpacing: 1 }}>
            {isAfter ? "SF.CHECK() · CERTIFIED CRIME" : item.tag}
          </span>
        </div>

        {/* Clean visually centered wipe canvas */}
        <div style={{ position: "relative", flex: 1, minHeight: 0, background: PAPER, overflow: "hidden" }}>
          {/* Before layer (clean) */}
          {wipe < 0.99 && (
            <div
              style={{
                position: "absolute",
                inset: 20,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                zIndex: 1,
              }}
            >
              <Img
                src={staticFile(item.before)}
                style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
              />
            </div>
          )}

          {/* After layer (sloppified, clipped left-to-right by the crimson beam) */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: "#fff4cc",
              clipPath: `inset(0 ${100 - wipePct}% 0 0)`,
              zIndex: 2,
            }}
          >
            <div
              style={{
                position: "absolute",
                inset: 16,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                transform: `scale(${afterDrift})`,
              }}
            >
              <Img
                src={staticFile(item.after)}
                style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
              />
            </div>
          </div>

          {/* Glowing crimson crime-scanner beam */}
          {beamVisible && (
            <div
              style={{
                position: "absolute",
                left: `${wipePct}%`,
                top: 0,
                bottom: 0,
                width: 5,
                transform: "translateX(-50%)",
                background: "#ffe0dd",
                boxShadow: `0 0 20px 6px ${BEFORE_RED}, 0 0 46px 14px ${BEFORE_RED}88`,
                zIndex: 4,
              }}
            />
          )}
        </div>
      </div>

      {/* Right-hand locked 11-figure chart-crime checklist */}
      <Panel
        x={1336}
        y={174}
        w={504}
        h={642}
        glow={borderColor}
        style={{
          padding: "20px 22px",
          borderColor,
          borderWidth: 2.5,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
        }}
      >
        <div>
          <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
            <div style={{ fontFamily: MONO, fontSize: 14, fontWeight: 700, color: MUTED, letterSpacing: 1.3 }}>
              11 CHART CRIMES
            </div>
            <div style={{ fontFamily: MONO, fontSize: 32, fontWeight: 700, color: isAfter ? BEFORE_RED : AFTER_GREEN }}>
              {currentNum}
              <span style={{ color: MUTED, fontSize: 20 }}> / 11</span>
            </div>
          </div>

          {/* 11-segment progress strip */}
          <div style={{ marginTop: 10, display: "flex", gap: 5 }}>
            {ALL_ELEVEN.map((fig, i) => {
              const active = i === gridIdx;
              const done = i < gridIdx;
              return (
                <div
                  key={fig.id}
                  style={{
                    flex: 1,
                    height: 8,
                    borderRadius: 4,
                    background: active ? borderColor : done ? BEFORE_RED : "#1b2633",
                  }}
                />
              );
            })}
          </div>

          {/* 11-tile live grid */}
          <div style={{ marginTop: 14, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            {ALL_ELEVEN.map((fig, i) => {
              const active = i === gridIdx;
              const done = i < gridIdx;
              const seqNum = String(i + 1).padStart(2, "0");
              return (
                <div
                  key={fig.id}
                  style={{
                    padding: "9px 11px",
                    borderRadius: 8,
                    background: active ? (isAfter ? "#2d1216" : "#10281d") : done ? "#221114" : "#0b1118",
                    border: `1.5px solid ${active ? borderColor : done ? `${BEFORE_RED}66` : LINE}`,
                    opacity: active ? 1 : done ? 0.85 : 0.42,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 6,
                    gridColumn: i === ALL_ELEVEN.length - 1 ? "1 / -1" : undefined,
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 7, minWidth: 0 }}>
                    <span
                      style={{
                        fontFamily: MONO,
                        fontSize: 13,
                        fontWeight: 700,
                        color: active ? borderColor : done ? BEFORE_RED : MUTED,
                        flexShrink: 0,
                      }}
                    >
                      {seqNum}
                    </span>
                    <span
                      style={{
                        fontFamily: FONT,
                        fontSize: 14,
                        fontWeight: active ? 700 : 400,
                        color: active ? TEXT : MUTED,
                        whiteSpace: "nowrap",
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                      }}
                    >
                      {fig.tag}
                    </span>
                  </div>
                  <span
                    style={{
                      fontFamily: MONO,
                      fontSize: 12,
                      fontWeight: 700,
                      color: active ? borderColor : done ? BEFORE_RED : "transparent",
                    }}
                  >
                    {done ? "✕" : active ? (isAfter ? "B" : "A") : ""}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom Clean -> Slop status indicator */}
        <div
          style={{
            padding: "13px 16px",
            borderRadius: 11,
            background: isAfter ? "#221013" : "#0d2117",
            border: `2px solid ${borderColor}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div>
            <div style={{ fontFamily: MONO, fontSize: 12, fontWeight: 700, color: borderColor, letterSpacing: 1.1 }}>
              {isAfter ? "B · RUINED IN PLACE" : "A · TOO READABLE"}
            </div>
            <div style={{ marginTop: 3, fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT }}>{item.name}</div>
          </div>
          <div
            style={{
              padding: "6px 12px",
              borderRadius: 8,
              background: `${borderColor}24`,
              border: `1.5px solid ${borderColor}`,
              fontFamily: MONO,
              fontSize: 14,
              fontWeight: 700,
              color: borderColor,
            }}
          >
            {isAfter ? "A → B ✕" : "A → …"}
          </div>
        </div>
      </Panel>

      {/* Bottom 4-pill guarantee strip */}
      <div
        style={{
          position: "absolute",
          left: 60,
          right: 60,
          top: 840,
          display: "flex",
          justifyContent: "center",
          gap: 16,
        }}
      >
        {pills.map((pill) => {
          const lit = f >= pill.at;
          return (
            <div
              key={pill.label}
              style={{
                padding: "11px 20px",
                borderRadius: 12,
                background: lit ? "#101b27ee" : "#0b1118aa",
                border: `2px solid ${lit ? pill.color : LINE}`,
                boxShadow: lit ? `0 10px 28px #0009, 0 0 22px ${pill.color}33` : "none",
                display: "flex",
                alignItems: "center",
                gap: 10,
                opacity: lit ? lin(f, pill.at, pill.at + 7) : 0.24,
                transform: lit ? `scale(${0.92 + 0.08 * pop(f, pill.at, 12)})` : "scale(0.96)",
              }}
            >
              <Check at={pill.at} size={19} color={pill.color} />
              <span style={{ fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT, whiteSpace: "nowrap" }}>
                {pill.label}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
