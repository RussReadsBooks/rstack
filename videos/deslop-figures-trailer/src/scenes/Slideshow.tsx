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
  TEAL,
  TEXT,
} from "../theme";
import { T, during } from "../timeline";

type ModelFig = {
  id: string;
  name: string;
  tag: string;
  before?: string;
  after: string;
  color: string;
};

/**
 * All 16 model figures in the domino checklist.
 * Item #01 (Rocket propellants Ashby plot) was already wiped in the Hero scene,
 * so the slideshow marks #01 done and cycles cleanly through the remaining 15 unique figures.
 */
const HERO_DONE: ModelFig = {
  id: "15",
  name: "Rocket propellants Ashby plot",
  tag: "ASHBY PLOT",
  before: "figures/before/15-propellant-trade-space.png",
  after: "figures/after/15-propellant-trade-space.png",
  color: AFTER_GREEN,
};

const SLIDESHOW_FIFTEEN: ModelFig[] = [
  { id: "06", name: "Receiver noise", tag: "ERROR BANDS", before: "figures/before/06-receiver-noise.png", after: "figures/after/06-receiver-noise.png", color: ACCENT },
  { id: "02", name: "Four sky spectra", tag: "DIRECT LABELS", before: "figures/before/02-four-sky-spectra.png", after: "figures/after/02-four-sky-spectra.png", color: RSTACK_BLUE },
  { id: "01", name: "Twilight sky spectrum", tag: "WAVELENGTHS", before: "figures/before/01-sky-spectrum.png", after: "figures/after/01-sky-spectrum.png", color: RSTACK_BLUE },
  { id: "03", name: "Absorbers by gas", tag: "MATH TEXT", before: "figures/before/03-absorbers-by-gas.png", after: "figures/after/03-absorbers-by-gas.png", color: TEAL },
  { id: "04", name: "Shadow height", tag: "CROSSINGS", before: "figures/before/04-shadow-height.png", after: "figures/after/04-shadow-height.png", color: ACCENT },
  { id: "16", name: "Battery trade-space scatter", tag: "TRADE SPACE", before: "figures/before/16-battery-trade-space.png", after: "figures/after/16-battery-trade-space.png", color: TEAL },
  { id: "08", name: "Model vs. measurement", tag: "ZERO AXIS", before: "figures/before/08-model-against-measurement.png", after: "figures/after/08-model-against-measurement.png", color: TEAL },
  { id: "07", name: "Aerosol retrieval", tag: "3-PANEL FLOW", before: "figures/before/07-aerosol-retrieval.png", after: "figures/after/07-aerosol-retrieval.png", color: TEAL },
  { id: "05", name: "Absorbers & filters", tag: "SHARED AXIS", before: "figures/before/05-absorbers-and-filters.png", after: "figures/after/05-absorbers-and-filters.png", color: RSTACK_BLUE },
  { id: "09", name: "Six channel concepts", tag: "LOG DOT PLOT", before: "figures/before/09-six-channel-concepts.png", after: "figures/after/09-six-channel-concepts.png", color: ACCENT },
  { id: "12", name: "Verdict grid", tag: "CALM VERDICTS", before: "figures/before/12-verdict-grid.png", after: "figures/after/12-verdict-grid.png", color: AFTER_GREEN },
  { id: "11", name: "Noise by kind", tag: "ROW LANES", after: "figures/after/11-noise-by-kind.png", color: AMBER },
  { id: "10", name: "Noise sources", tag: "NOISE BUDGET", after: "figures/after/10-noise-sources.png", color: AMBER },
  { id: "13", name: "Six receiver options", tag: "DATA-BAR TABLE", after: "figures/after/13-receiver-table.png", color: RSTACK_BLUE },
  { id: "14", name: "Data product flow", tag: "DIAGRAM", after: "figures/after/14-data-product-diagram.png", color: TEAL },
];

const ALL_SIXTEEN: ModelFig[] = [HERO_DONE, ...SLIDESHOW_FIFTEEN];

const WEIGHTS = [1.24, 1.14, 1.10, 1.04, 1.04, 1.18, 1.04, 1.04, 1.00, 1.04, 1.04, 0.74, 0.74, 0.76, 0.78];
const TOTAL_W = WEIGHTS.reduce((a, b) => a + b, 0);

const computeSlots = (totalDur: number) => {
  const slots: { start: number; dur: number; wipeStart: number; wipeEnd: number }[] = [];
  let acc = 0;
  for (let i = 0; i < SLIDESHOW_FIFTEEN.length; i++) {
    const dur = (WEIGHTS[i] / TOTAL_W) * totalDur;
    // Quick Before flash (~22%), crisp emerald wipe (~22%), then ~56%+ soaking in the clean After payoff
    const wipeStart = dur * 0.22;
    const wipeEnd = Math.min(dur * 0.44, wipeStart + 7);
    slots.push({ start: acc, dur, wipeStart, wipeEnd });
    acc += dur;
  }
  return slots;
};

const SLOTS = computeSlots(T.slideshow.duration);

/** Frames inside Slideshow where alternating A -> B wipes sweep (paired with soft swipe.wav). */
export const WIPE_AUDIO_FRAMES = SLOTS.slice(0, 11)
  .filter((_, i) => i % 2 === 0)
  .map((s) => Math.round(s.start + s.wipeStart));

const STAGE_W = 1224;
const STAGE_H = 642;
const BAR_H = 50;

export const Slideshow: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.slideshow;

  let idx = SLIDESHOW_FIFTEEN.length - 1;
  for (let i = 0; i < SLOTS.length; i++) {
    if (f < SLOTS[i].start + SLOTS[i].dur) {
      idx = i;
      break;
    }
  }
  const slot = SLOTS[idx];
  const localF = Math.max(0, f - slot.start);
  const item = SLIDESHOW_FIFTEEN[idx];
  const hasBefore = Boolean(item.before);

  // Smooth squeegee wipe animation cleaning Before -> After on centered, naturally balanced charts
  const wipe = hasBefore ? smooth(localF, slot.wipeStart, slot.wipeEnd) : 1;
  const isAfter = wipe >= 0.45;
  const beamVisible = hasBefore && wipe > 0.02 && wipe < 0.98;
  const wipePct = wipe * 100;

  // Subtle alive Ken-Burns push-in on each After reveal so the frame stays kinetic
  const afterDrift = isAfter ? 1 + 0.016 * lin(localF, slot.wipeStart, slot.dur) : 1;

  const borderColor = isAfter ? AFTER_GREEN : BEFORE_RED;
  // Grid index includes #01 (Hero Ashby plot, already checked off), so Slideshow runs 02 / 16 .. 16 / 16
  const gridIdx = idx + 1;
  const currentNum = String(gridIdx + 1).padStart(2, "0");
  const inLinterLine = f >= t.starts[1];

  // 4 priority guarantee pills along the bottom strip
  const pills = [
    { label: "35+ matplotlib helpers", color: ACCENT, at: t.starts[0] },
    { label: "20 graphical linting rules", color: AFTER_GREEN, at: during(t, 0, 0.28) },
    { label: "Universal Win/Mac/Linux fonts", color: RSTACK_BLUE, at: during(t, 0, 0.56) },
    { label: "Design-review ready", color: TEAL, at: t.starts[1] },
  ];

  return (
    <AbsoluteFill>
      <Backdrop speed={0.28} tint={isAfter ? AFTER_GREEN : BEFORE_RED} />
      <SceneHeader
        kicker={inLinterLine ? "ZERO CHARTJUNK · DESIGN-REVIEW READY" : "16 MODEL FIGURES · BEFORE & AFTER"}
        title={
          inLinterLine
            ? "Zero overlapping labels, clipped axes, or chartjunk"
            : "35+ helpers, 20 linting rules, and universal Win/Mac/Linux fonts"
        }
        color={inLinterLine ? AFTER_GREEN : ACCENT}
        subtitle={
          inLinterLine
            ? "Built to survive a tough engineering review on the first shot"
            : "Sixteen real charts wiped clean in place · zero hand-editing"
        }
      />

      {/* Exaggerated Red -> Green bordered stage with visually centered, balanced charts */}
      <div
        style={{
          position: "absolute",
          left: 80,
          top: 174,
          width: STAGE_W,
          height: STAGE_H,
          borderRadius: 20,
          background: PAPER,
          border: `6px solid ${borderColor}`,
          boxShadow: isAfter
            ? `0 22px 64px #000c, 0 0 56px ${AFTER_GREEN}66, inset 0 0 0 1px ${AFTER_GREEN}55`
            : `0 22px 64px #000c, 0 0 48px ${BEFORE_RED}66, inset 0 0 0 1px ${BEFORE_RED}55`,
          overflow: "hidden",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
        }}
      >
        {/* High-contrast red/green status header bar */}
        <div
          style={{
            height: BAR_H,
            padding: "0 22px",
            background: isAfter ? "#0e291b" : "#301215",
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
                background: isAfter ? `${AFTER_GREEN}2b` : `${BEFORE_RED}33`,
                border: `2px solid ${borderColor}`,
                fontFamily: MONO,
                fontSize: 15,
                fontWeight: 700,
                letterSpacing: 0.7,
                color: isAfter ? "#d7ffe8" : "#ffe0dd",
              }}
            >
              {hasBefore
                ? isAfter
                  ? `✓ ${currentNum}B · AFTER · DESLOP-FIGURES`
                  : `✕ ${currentNum}A · BEFORE · AGENT SLOP`
                : `✓ ${currentNum} · BUILT-IN MODEL`}
            </span>
            <span style={{ fontFamily: FONT, fontSize: 19, fontWeight: 700, color: TEXT }}>{item.name}</span>
          </div>
          <span style={{ fontFamily: MONO, fontSize: 14, fontWeight: 700, color: borderColor, letterSpacing: 1 }}>
            {isAfter ? "FS.CHECK() · 0 ISSUES" : item.tag}
          </span>
        </div>

        {/* Clean visually centered wipe canvas */}
        <div style={{ position: "relative", flex: 1, minHeight: 0, background: PAPER, overflow: "hidden" }}>
          {/* Before layer */}
          {hasBefore && wipe < 0.99 && (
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
                src={staticFile(item.before!)}
                style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
              />
            </div>
          )}

          {/* After layer clipped cleanly left-to-right by the emerald wipe beam */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: PAPER,
              clipPath: `inset(0 ${100 - wipePct}% 0 0)`,
              zIndex: 2,
            }}
          >
            <div
              style={{
                position: "absolute",
                inset: 18,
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

          {/* Glowing emerald squeegee wipe beam */}
          {beamVisible && (
            <div
              style={{
                position: "absolute",
                left: `${wipePct}%`,
                top: 0,
                bottom: 0,
                width: 5,
                transform: "translateX(-50%)",
                background: "#ecfff4",
                boxShadow: `0 0 20px 6px ${AFTER_GREEN}, 0 0 46px 14px ${AFTER_GREEN}88`,
                zIndex: 4,
              }}
            />
          )}
        </div>
      </div>

      {/* Right-hand locked 16-figure domino checklist */}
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
              16 MODEL FIGURES
            </div>
            <div style={{ fontFamily: MONO, fontSize: 32, fontWeight: 700, color: isAfter ? AFTER_GREEN : BEFORE_RED }}>
              {currentNum}
              <span style={{ color: MUTED, fontSize: 20 }}> / 16</span>
            </div>
          </div>

          {/* 16-segment progress strip */}
          <div style={{ marginTop: 10, display: "flex", gap: 4 }}>
            {ALL_SIXTEEN.map((fig, i) => {
              const active = i === gridIdx;
              const done = i < gridIdx;
              return (
                <div
                  key={fig.id}
                  style={{
                    flex: 1,
                    height: 8,
                    borderRadius: 4,
                    background: active ? borderColor : done ? AFTER_GREEN : "#1b2633",
                  }}
                />
              );
            })}
          </div>

          {/* 2-column 16-tile live grid */}
          <div style={{ marginTop: 14, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 7 }}>
            {ALL_SIXTEEN.map((fig, i) => {
              const active = i === gridIdx;
              const done = i < gridIdx;
              const seqNum = String(i + 1).padStart(2, "0");
              return (
                <div
                  key={fig.id}
                  style={{
                    padding: "7px 10px",
                    borderRadius: 8,
                    background: active ? (isAfter ? "#10281d" : "#2d1216") : done ? "#0f1e1a" : "#0b1118",
                    border: `1.5px solid ${active ? borderColor : done ? `${AFTER_GREEN}55` : LINE}`,
                    opacity: active ? 1 : done ? 0.85 : 0.4,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 6,
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 7, minWidth: 0 }}>
                    <span
                      style={{
                        fontFamily: MONO,
                        fontSize: 13,
                        fontWeight: 700,
                        color: active ? borderColor : done ? AFTER_GREEN : MUTED,
                        flexShrink: 0,
                      }}
                    >
                      {seqNum}
                    </span>
                    <span
                      style={{
                        fontFamily: FONT,
                        fontSize: 13,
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
                      color: active ? borderColor : done ? AFTER_GREEN : "transparent",
                    }}
                  >
                    {done ? "✓" : active ? (isAfter ? "B" : "A") : ""}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom A -> B status indicator */}
        <div
          style={{
            padding: "13px 16px",
            borderRadius: 11,
            background: isAfter ? "#0d2117" : "#221013",
            border: `2px solid ${borderColor}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <div>
            <div style={{ fontFamily: MONO, fontSize: 12, fontWeight: 700, color: borderColor, letterSpacing: 1.1 }}>
              {hasBefore ? (isAfter ? "B · CLEANED IN PLACE" : "A · AGENT SLOP") : "BUILT-IN FORMAT"}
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
            {hasBefore ? (isAfter ? "A → B ✓" : "A → …") : "✓ READY"}
          </div>
        </div>
      </Panel>

      {/* Bottom 4-pill priority guarantee strip */}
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
        {pills.map((item) => {
          const lit = f >= item.at;
          return (
            <div
              key={item.label}
              style={{
                padding: "11px 20px",
                borderRadius: 12,
                background: lit ? "#101b27ee" : "#0b1118aa",
                border: `2px solid ${lit ? item.color : LINE}`,
                boxShadow: lit ? `0 10px 28px #0009, 0 0 22px ${item.color}33` : "none",
                display: "flex",
                alignItems: "center",
                gap: 10,
                opacity: lit ? lin(f, item.at, item.at + 7) : 0.24,
                transform: lit ? `scale(${0.92 + 0.08 * pop(f, item.at, 12)})` : "scale(0.96)",
              }}
            >
              <Check at={item.at} size={19} color={item.color} />
              <span style={{ fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT, whiteSpace: "nowrap" }}>
                {item.label}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
