import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { lin, pop, smooth } from "../anim";
import { Backdrop, Check, DefectStamp, Panel, SceneHeader, WipeStage } from "../components/kit";
import { ACCENT, AFTER_GREEN, AMBER, BEFORE_RED, FONT, LINE, MONO, MUTED, RSTACK_BLUE, TEAL, TEXT } from "../theme";
import { T, during } from "../timeline";

const FLAWS = [
  { at: 8, x: 965, y: 290, rotate: 3, tag: "LEGEND", text: "Detached legend", detail: "Reader eyes bounce back and forth to decode colors." },
  { at: 20, x: 930, y: 458, rotate: -2, tag: "TYPOGRAPHY", text: "Flat-text N2O4 & H2O2", detail: "Raw ASCII formulas instead of proper subscripts." },
  { at: 32, x: 465, y: 365, rotate: -3, tag: "CLUTTER", text: "Redundant numbers", detail: "Repeats y-axis values beside every single dot." },
  { at: 44, x: 945, y: 615, rotate: 2, tag: "AMBIGUITY", text: "Ruled-out looks viable", detail: "Hypergolics use the same dots as viable options." },
  { at: 56, x: 350, y: 842, rotate: -2, tag: "FOOTNOTE", text: "Cluttered footnote", detail: "Dense two-line method wall plus wordy axis label." },
];

export const FLAW_FRAMES = FLAWS.map((fl) => fl.at);

// Silent ~1.8-second rapid-fire green-bubble slam window right as the wipe completes
const PRO_BASE = T.hero.ends[1] - 12;
const PROS = [
  {
    at: PRO_BASE,
    x: 205,
    y: 288,
    rotate: -2,
    tag: "DOMAINS",
    title: "Soft family domains",
    detail: "Direct cluster bubbles replace the detached legend.",
    color: AFTER_GREEN,
  },
  {
    at: PRO_BASE + 6,
    x: 1178,
    y: 288,
    rotate: 2,
    tag: "MERIT ARROW",
    title: "Figure of Merit arrow",
    detail: "Points straight toward the optimal trade corner.",
    color: AFTER_GREEN,
  },
  {
    at: PRO_BASE + 12,
    x: 1174,
    y: 560,
    rotate: -1,
    tag: "SUITABILITY",
    title: "Ruled-out crosses (×)",
    detail: "Hypergolics stand out as ruled out at a glance.",
    color: AMBER,
  },
  {
    at: PRO_BASE + 18,
    x: 1182,
    y: 668,
    rotate: 2,
    tag: "MATH TEXT",
    title: "Proper math text",
    detail: "N₂O₄, H₂O₂, and kg/m³ rendered in IBM Plex Sans.",
    color: RSTACK_BLUE,
  },
  {
    at: PRO_BASE + 24,
    x: 202,
    y: 774,
    rotate: -2,
    tag: "CLEAN AXES",
    title: "Round axes & halos",
    detail: "Clean ticks with white halos breaking the grid.",
    color: ACCENT,
  },
  {
    at: PRO_BASE + 30,
    x: 912,
    y: 874,
    rotate: 1,
    tag: "PROVENANCE",
    title: "Honest source footer",
    detail: "Stamps CALCULATED and Figure V1.0 automatically.",
    color: TEAL,
  },
];

export const PRO_FRAMES = PROS.map((p) => p.at);

/** Emerald slamming callout bubble placed in the clean margins of the After plot. */
const ProStamp: React.FC<{ at: number; x: number; y: number; text: string; rotate?: number }> = ({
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
        background: "#0d291cf2",
        border: `2px solid ${AFTER_GREEN}`,
        boxShadow: `0 8px 22px #000a, 0 0 20px ${AFTER_GREEN}55`,
        fontFamily: MONO,
        fontSize: 14,
        fontWeight: 700,
        letterSpacing: 0.5,
        color: "#e6fff0",
        textTransform: "uppercase",
        whiteSpace: "nowrap",
      }}
    >
      ✓ {text}
    </div>
  );
};

export const HeroWipe: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.hero;

  const wipeStart = t.starts[1] - 2;
  const wipeEnd = during(t, 1, 0.80);
  const progress = smooth(f, wipeStart, wipeEnd);
  const inAfter = f >= wipeStart;
  const slopFade = 1 - lin(f, wipeStart - 4, wipeStart + 4);

  return (
    <AbsoluteFill>
      <Backdrop speed={inAfter ? 0.32 : 0.18} tint={inAfter ? AFTER_GREEN : BEFORE_RED} />
      <SceneHeader
        kicker={inAfter ? "DESLOP-FIGURES · ONE-SHOT REDRAW" : "THE PROBLEM"}
        title={
          inAfter
            ? "Fixed in one shot with deslop-figures"
            : "Ask AI for a figure, and you get slop"
        }
        color={inAfter ? AFTER_GREEN : BEFORE_RED}
        subtitle={
          inAfter
            ? "Rocket propellants Ashby plot · Before vs. After with deslop-figures"
            : "Real unedited agent plot · five defects caught on the first pass"
        }
      />

      {/* Rocket Propellants hero canvas wiping continuously from Before to After */}
      <WipeStage
        beforeSrc="figures/before/15-propellant-trade-space.png"
        afterSrc="figures/after/15-propellant-trade-space.png"
        x={80}
        y={178}
        w={1224}
        h={732}
        progress={progress}
        padding={20}
      />

      {/* 5 red defect stamps slamming onto the Before plot (3s) */}
      {slopFade > 0.01 && (
        <div style={{ opacity: slopFade }}>
          {FLAWS.map((fl) => (
            <DefectStamp key={fl.text} at={fl.at} x={fl.x} y={fl.y} rotate={fl.rotate} text={fl.text} />
          ))}
        </div>
      )}

      {/* 6 green pro bubbles slamming directly onto the After plot (3s, no narration) */}
      {inAfter && (
        <div>
          {PROS.map((pr) => (
            <ProStamp key={pr.tag} at={pr.at} x={pr.x} y={pr.y} rotate={pr.rotate} text={pr.title} />
          ))}
        </div>
      )}

      {/* Right rail Phase 1: 5 red defect cards popping in sync */}
      {slopFade > 0.01 && (
        <div style={{ position: "absolute", left: 1336, top: 178, width: 504, height: 732, opacity: slopFade }}>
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
                glow={lit ? BEFORE_RED : undefined}
                style={{
                  padding: "16px 20px",
                  opacity: lit ? lin(f, fl.at, fl.at + 6) : 0.14,
                  transform: lit ? `scale(${0.92 + 0.08 * p})` : "scale(0.98)",
                  borderColor: lit ? BEFORE_RED : LINE,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 11 }}>
                  <div
                    style={{
                      padding: "4px 10px",
                      borderRadius: 7,
                      background: `${BEFORE_RED}24`,
                      border: `1.5px solid ${BEFORE_RED}`,
                      fontFamily: MONO,
                      fontSize: 13,
                      fontWeight: 700,
                      color: BEFORE_RED,
                      flexShrink: 0,
                    }}
                  >
                    ✕ {fl.tag}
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

      {/* Right rail Phase 2: 6 green pro cards popping in lockstep with the silent green bubbles */}
      {inAfter && (
        <div style={{ position: "absolute", left: 1336, top: 178, width: 504, height: 732 }}>
          {PROS.map((u, i) => {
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
