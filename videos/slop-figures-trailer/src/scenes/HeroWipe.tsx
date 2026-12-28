import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { lin, pop, smooth } from "../anim";
import { Backdrop, Check, Panel, SceneHeader, WipeStage } from "../components/kit";
import { ACCENT, AFTER_GREEN, AMBER, BEFORE_RED, FONT, LINE, MONO, MUTED, RSTACK_BLUE, TEXT } from "../theme";
import { T, during } from "../timeline";

const FLAWS = [
  { at: 8, x: 350, y: 290, rotate: -3, tag: "CANVAS", text: "Plain white background", detail: "Zero cream canvas or vertical rainbow gradient." },
  { at: 20, x: 940, y: 285, rotate: 2, tag: "FONTS", text: "Only one font family", detail: "Missing Papyrus, Comic Sans, and Courier New." },
  { at: 32, x: 1065, y: 395, rotate: -2, tag: "MERIT ARROW", text: "No yellow starburst", detail: "Calm merit arrow instead of a jagged promotional badge." },
  { at: 44, x: 455, y: 525, rotate: 3, tag: "LABELS", text: "Direct labels on data", detail: "No giant opaque boxed legend covering the curves." },
  { at: 56, x: 935, y: 690, rotate: -2, tag: "MATH TEXT", text: "Proper N₂O₄ subscripts", detail: "Readable formulas instead of raw ASCII N2O4." },
];

export const FLAW_FRAMES = FLAWS.map((fl) => fl.at);

/** Beat drop & crimson wipe hit right on "slop-figures ruins it in one shot." */
export const HERO_WIPE_START = during(T.hero, 1, 0.46);

// Rapid-fire crime achievement badges slamming on as the crimson wipe completes
const PRO_BASE = T.hero.ends[1] - 10;
const CRIMES = [
  {
    at: PRO_BASE,
    x: 192,
    y: 318,
    rotate: -2,
    tag: "W1 · TITLE",
    title: "Papyrus banner",
    detail: "ALL CAPS in yellow with three exclamation marks.",
    color: BEFORE_RED,
  },
  {
    at: PRO_BASE + 6,
    x: 1192,
    y: 334,
    rotate: 2,
    tag: "M7 · LEGEND",
    title: "Giant boxed legend",
    detail: "Opaque yellow key parked right on top of the data.",
    color: AMBER,
  },
  {
    at: PRO_BASE + 12,
    x: 198,
    y: 454,
    rotate: -1,
    tag: "W7 · BADGE",
    title: "Yellow starburst",
    detail: "Thick red arrow pointing at a ruled-out hypergolic.",
    color: ACCENT,
  },
  {
    at: PRO_BASE + 18,
    x: 1188,
    y: 562,
    rotate: 2,
    tag: "M11 · ASHBY",
    title: "Neon hatched blobs",
    detail: "Cross-hatched ellipses plus stars for ruled-out options.",
    color: BEFORE_RED,
  },
  {
    at: PRO_BASE + 24,
    x: 205,
    y: 770,
    rotate: -2,
    tag: "W8 · W9",
    title: "Colliding 4-dec ASCII",
    detail: "Rotated flat-text boxes smashing into each other.",
    color: AMBER,
  },
  {
    at: PRO_BASE + 30,
    x: 1055,
    y: 868,
    rotate: 1,
    tag: "S4 · STAMP",
    title: "FINAL_v9_REAL",
    detail: "Diagonal watermark plus EXCEL_CHART_3 timestamp.",
    color: RSTACK_BLUE,
  },
];

export const PRO_FRAMES = CRIMES.map((p) => p.at);

/** Green "too clean!" readability warning stamp for the Before phase. */
const CleanWarningStamp: React.FC<{ at: number; x: number; y: number; text: string; rotate?: number }> = ({
  at,
  x,
  y,
  text,
  rotate = -3,
}) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = pop(f, at, 11);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -50%) rotate(${rotate}deg) scale(${1.35 - 0.35 * p})`,
        opacity: lin(f, at, at + 4),
        padding: "8px 18px",
        borderRadius: 10,
        background: "#0d291cee",
        border: `3px solid ${AFTER_GREEN}`,
        color: "#b7ffd5",
        fontFamily: MONO,
        fontSize: 20,
        fontWeight: 700,
        letterSpacing: 1,
        textTransform: "uppercase",
        whiteSpace: "nowrap",
        boxShadow: `0 10px 28px #000a, 0 0 24px ${AFTER_GREEN}55`,
        zIndex: 20,
      }}
    >
      ⚠ {text}
    </div>
  );
};

/** Crimson slamming crime callout bubble placed around the margins of the sloppified plot. */
const CrimeStamp: React.FC<{ at: number; x: number; y: number; text: string; rotate?: number }> = ({
  at,
  x,
  y,
  text,
  rotate = -2,
}) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = pop(f, at, 10);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        zIndex: 20,
        transform: `translate(-50%, -50%) rotate(${rotate}deg) scale(${1.28 - 0.28 * p})`,
        opacity: lin(f, at, at + 4),
        padding: "6px 12px",
        borderRadius: 9,
        background: "#2e0f12f2",
        border: `2px solid ${BEFORE_RED}`,
        boxShadow: `0 8px 22px #000a, 0 0 20px ${BEFORE_RED}66`,
        fontFamily: MONO,
        fontSize: 14,
        fontWeight: 700,
        letterSpacing: 0.5,
        color: "#ffe4e1",
        textTransform: "uppercase",
        whiteSpace: "nowrap",
      }}
    >
      ✕ {text}
    </div>
  );
};

export const HeroWipe: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.hero;

  const makerCue = t.starts[1] - 2;
  const wipeStart = HERO_WIPE_START;
  const wipeEnd = during(t, 1, 0.90);
  const progress = smooth(f, wipeStart, wipeEnd);
  const inMaker = f >= makerCue;
  const inAfter = f >= wipeStart;
  const cleanFade = 1 - lin(f, wipeStart - 4, wipeStart + 4);

  return (
    <AbsoluteFill>
      <Backdrop speed={inAfter ? 0.34 : 0.18} tint={inAfter ? BEFORE_RED : AFTER_GREEN} />
      <SceneHeader
        kicker={inAfter ? "FROM THE MAKER OF DESLOP-FIGURES · SLOP-FIGURES" : inMaker ? "FROM THE MAKER OF DESLOP-FIGURES" : "THE PROBLEM"}
        title={
          inAfter
            ? "Ruined in one shot with slop-figures"
            : inMaker
              ? "From the maker of deslop-figures..."
              : "Ask AI for a clean figure, and it's way too readable"
        }
        color={inAfter ? BEFORE_RED : inMaker ? AMBER : AFTER_GREEN}
        subtitle={
          inAfter
            ? "Same Rocket Propellants data · certified chart crime by sf.check()"
            : inMaker
              ? "Meet its evil twin: slop-figures"
              : "Clean deslop-figures Ashby plot · five readability warnings caught"
        }
      />

      {/* Rocket Propellants hero canvas wiping continuously from Clean -> Slop */}
      <WipeStage
        beforeSrc="figures/before/11-propellant-trade-space.png"
        afterSrc="figures/after/11-propellant-trade-space.png"
        x={80}
        y={178}
        w={1224}
        h={732}
        progress={progress}
        padding={20}
      />

      {/* 5 green readability warning stamps slamming onto the clean plot */}
      {cleanFade > 0.01 && (
        <div style={{ opacity: cleanFade }}>
          {FLAWS.map((fl) => (
            <CleanWarningStamp key={fl.text} at={fl.at} x={fl.x} y={fl.y} rotate={fl.rotate} text={fl.text} />
          ))}
        </div>
      )}

      {/* 6 crimson crime bubbles slamming directly onto the sloppified plot */}
      {inAfter && (
        <div>
          {CRIMES.map((pr) => (
            <CrimeStamp key={pr.tag} at={pr.at} x={pr.x} y={pr.y} rotate={pr.rotate} text={pr.title} />
          ))}
        </div>
      )}

      {/* Right rail Phase 1: 5 accidental readability warnings */}
      {cleanFade > 0.01 && (
        <div style={{ position: "absolute", left: 1336, top: 178, width: 504, height: 732, opacity: cleanFade }}>
          {FLAWS.map((fl, i) => {
            const lit = f >= fl.at;
            const p = pop(f, fl.at, 11);
            return (
              <Panel
                key={fl.tag}
                x={0}
                y={i * 150}
                w={504}
                h={132}
                glow={lit ? AFTER_GREEN : undefined}
                style={{
                  padding: "16px 20px",
                  opacity: lit ? lin(f, fl.at, fl.at + 6) : 0.14,
                  transform: lit ? `scale(${0.92 + 0.08 * p})` : "scale(0.98)",
                  borderColor: lit ? AFTER_GREEN : LINE,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 11 }}>
                  <div
                    style={{
                      padding: "4px 10px",
                      borderRadius: 7,
                      background: `${AFTER_GREEN}24`,
                      border: `1.5px solid ${AFTER_GREEN}`,
                      fontFamily: MONO,
                      fontSize: 13,
                      fontWeight: 700,
                      color: AFTER_GREEN,
                      flexShrink: 0,
                    }}
                  >
                    ⚠ {fl.tag}
                  </div>
                  <div style={{ fontFamily: FONT, fontSize: 21, fontWeight: 700, color: TEXT }}>{fl.text}</div>
                </div>
                <div style={{ marginTop: 9, fontFamily: FONT, fontSize: 18, lineHeight: 1.32, color: MUTED }}>
                  {fl.detail}
                </div>
              </Panel>
            );
          })}
        </div>
      )}

      {/* Right rail Phase 2: 6 crimson crime cards popping in lockstep */}
      {inAfter && (
        <div style={{ position: "absolute", left: 1336, top: 178, width: 504, height: 732 }}>
          {CRIMES.map((u, i) => {
            const lit = f >= u.at;
            const p = pop(f, u.at, 11);
            return (
              <Panel
                key={u.tag}
                x={0}
                y={i * 124}
                w={504}
                h={112}
                glow={lit ? u.color : undefined}
                style={{
                  padding: "12px 18px",
                  opacity: lit ? lin(f, u.at, u.at + 5) : 0.16,
                  transform: lit ? `scale(${0.92 + 0.08 * p})` : "scale(0.98)",
                  borderColor: lit ? u.color : LINE,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <Check at={u.at} size={20} color={u.color} />
                  <div
                    style={{
                      padding: "3px 9px",
                      borderRadius: 6,
                      background: `${u.color}22`,
                      border: `1.5px solid ${u.color}`,
                      fontFamily: MONO,
                      fontSize: 12,
                      fontWeight: 700,
                      color: u.color,
                      flexShrink: 0,
                    }}
                  >
                    {u.tag}
                  </div>
                  <div style={{ fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT }}>{u.title}</div>
                </div>
                <div style={{ marginTop: 7, fontFamily: FONT, fontSize: 17, lineHeight: 1.28, color: MUTED }}>
                  {u.detail}
                </div>
              </Panel>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
