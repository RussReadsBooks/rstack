import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lin, pop, ramp } from "../anim";
import { Backdrop, BrandMark, Panel, SceneHeader } from "../components/kit";
import { ACCENT, AFTER_GREEN, AMBER, BLUE, FONT, LINE, MONO, MUTED, RSTACK_BLUE, TEAL, TEXT } from "../theme";
import { T, during } from "../timeline";

const BOOKS = [
  { src: "books/huff-statistics.jpg", author: "Darrell Huff", year: "1954", color: BLUE },
  { src: "books/tufte-vdqi.jpg", author: "Edward Tufte", year: "1983", color: ACCENT },
  { src: "books/ashby-materials.jpg", author: "Michael Ashby", year: "1992", color: AFTER_GREEN },
  { src: "books/few-numbers.jpg", author: "Stephen Few", year: "2004", color: TEAL },
  { src: "books/wilke-fundamentals.jpg", author: "Claus Wilke", year: "2019", color: AMBER },
  { src: "books/cairo-charts-lie.jpg", author: "Alberto Cairo", year: "2019", color: RSTACK_BLUE },
];

const COL_W = 264;
const GAP = 35;
const START_X = 80;
const SHELF_Y = 186;
const COVER_H = 312;
const STREAM_START_Y = SHELF_Y + COVER_H + 78;
const TARGET_X = 960;
const TARGET_Y = 720;

/** Cubic Bezier point at u in [0..1] for animated glowing energy pulses. */
const bezierPt = (u: number, x0: number, y0: number, cx1: number, cy1: number, cx2: number, cy2: number, x3: number, y3: number) => {
  const m = 1 - u;
  const x = m * m * m * x0 + 3 * m * m * u * cx1 + 3 * m * u * u * cx2 + u * u * u * x3;
  const y = m * m * m * y0 + 3 * m * m * u * cy1 + 3 * m * u * u * cy2 + u * u * u * y3;
  return { x, y };
};

export const BOOKS_CONVERGE_FRAME = during(T.books, 0, 0.70);

export const Books: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.books;

  // Beat-synced choreography across the full scene (snappy 0.5s shelf fill, zero empty canvas):
  // 0..18f: all 6 covers cascade in briskly across 0.5s
  // ~16%..36%: Tufte cover spotlights right on "Edward Tufte"
  // 18..42f: energy streams draw down + glowing data beads travel continuously
  // ~48%: "+15 YEARS IN AEROSPACE · RUSSELL NEWMAN" slams on cue
  // ~70%: packaged deslop-figures card slams in with shockwave ring
  // ~84%: ONE-SHOT READY pill lights up with bright pulse into CTA
  const streamStart = 18;
  const flow = ramp(f, streamStart, streamStart + 24);
  const tufteHiStart = during(t, 0, 0.16);
  const tufteHiEnd = during(t, 0, 0.36);
  const aeroAt = during(t, 0, 0.48);
  const pkgAt = BOOKS_CONVERGE_FRAME;
  const readyAt = during(t, 0, 0.84);
  const pkgPop = pop(f, pkgAt, 11);
  const pkgRing = ramp(f, pkgAt, pkgAt + 30);
  const readyLit = f >= readyAt;
  const readyPop = readyLit ? pop(f, readyAt, 10) : 1;

  return (
    <AbsoluteFill>
      <Backdrop speed={0.35} tint={ACCENT} />
      <SceneHeader
        kicker="OVER FORTY YEARS OF CRAFT"
        title="Over forty years of graphical design, compressed into one skill"
        color={ACCENT}
        subtitle="Built from the classics of quantitative graphics and Russell Newman's fifteen years in aerospace"
      />

      {/* Converging energy streams with continuous animated traveling light pulses */}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
        {BOOKS.map((b, i) => {
          const cx = START_X + i * (COL_W + GAP) + COL_W / 2;
          const sy = STREAM_START_Y;
          const cy1 = sy + 76;
          const cy2 = TARGET_Y - 96;
          const d = `M ${cx} ${sy} C ${cx} ${cy1}, ${TARGET_X} ${cy2}, ${TARGET_X} ${TARGET_Y}`;
          const len = 760;

          // Continuous glowing data beads flowing down every curve once streams draw
          const pulseU = ((f - streamStart) * 0.032 + i * 0.16) % 1;
          const showBead = f >= streamStart + 10 && pulseU >= 0;
          const pt = showBead ? bezierPt(pulseU, cx, sy, cx, cy1, TARGET_X, cy2, TARGET_X, TARGET_Y) : null;

          return (
            <g key={b.src}>
              <path
                d={d}
                fill="none"
                stroke={b.color}
                strokeWidth={3.5}
                strokeLinecap="round"
                strokeDasharray={len}
                strokeDashoffset={len * (1 - flow)}
                opacity={0.78 * flow}
              />
              {flow > 0.05 && <circle cx={cx} cy={sy} r={5} fill={b.color} opacity={flow} />}
              {pt && (
                <g opacity={Math.sin(pulseU * Math.PI)}>
                  <circle cx={pt.x} cy={pt.y} r={9} fill={b.color} opacity={0.35} />
                  <circle cx={pt.x} cy={pt.y} r={4.5} fill="#ffffff" />
                </g>
              )}
            </g>
          );
        })}
      </svg>

      {/* Six classic book covers fanning briskly across the shelf with subtle floating motion */}
      {BOOKS.map((b, i) => {
        const at = 1 + i * 3;
        const p = pop(f, at, 9);
        const o = lin(f, at, at + 5);
        const x = START_X + i * (COL_W + GAP);
        const floatY = Math.sin(f * 0.075 + i * 1.1) * 3.5;
        // Spotlight pulse on Edward Tufte (index 1) right when his name is spoken
        const isTufteBeat = i === 1 && f >= tufteHiStart && f <= tufteHiEnd;
        const beatBoost = isTufteBeat ? Math.sin(lin(f, tufteHiStart, tufteHiEnd) * Math.PI) : 0;
        return (
          <div
            key={b.src}
            style={{
              position: "absolute",
              left: x,
              top: SHELF_Y + floatY - beatBoost * 8,
              width: COL_W,
              opacity: o,
              transform: `scale(${0.88 + 0.12 * p + beatBoost * 0.05})`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
            }}
          >
            <div
              style={{
                height: COVER_H,
                borderRadius: 10,
                overflow: "hidden",
                border: `${beatBoost > 0.1 ? 3.5 : 2.5}px solid ${flow > 0.2 || beatBoost > 0.1 ? b.color : LINE}`,
                boxShadow: `0 18px 44px #000a, 0 0 ${beatBoost > 0.1 ? 42 : flow > 0.2 ? 28 : 0}px ${b.color}${beatBoost > 0.1 ? "88" : "44"}`,
                display: "inline-flex",
              }}
            >
              <Img src={staticFile(b.src)} style={{ height: COVER_H, width: "auto", display: "block" }} />
            </div>
            <div style={{ marginTop: 12, fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT, textAlign: "center" }}>
              {b.author}
            </div>
            <div style={{ marginTop: 2, fontFamily: MONO, fontSize: 15, fontWeight: 700, color: b.color }}>
              {b.year}
            </div>
          </div>
        );
      })}

      {/* + 15 years aerospace hardware badge sitting cleanly over the converging funnel */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 626,
          display: "flex",
          justifyContent: "center",
          opacity: lin(f, aeroAt, aeroAt + 8),
          transform: `scale(${0.9 + 0.1 * pop(f, aeroAt, 11)})`,
        }}
      >
        <div
          style={{
            padding: "8px 22px",
            borderRadius: 999,
            background: "#121c29f2",
            border: `2px solid ${TEAL}`,
            boxShadow: `0 8px 26px #0009, 0 0 22px ${TEAL}33`,
            fontFamily: MONO,
            fontSize: 17,
            fontWeight: 700,
            color: TEAL,
            letterSpacing: 1.1,
          }}
        >
          + 15 YEARS IN AEROSPACE · RUSSELL NEWMAN
        </div>
      </div>

      {/* Expanding pulse ring when the packaged skill card locks in */}
      {f >= pkgAt && pkgRing < 1 && (
        <div
          style={{
            position: "absolute",
            left: 960,
            top: 805,
            width: 900 + 380 * pkgRing,
            height: 160 + 120 * pkgRing,
            transform: "translate(-50%, -50%)",
            borderRadius: 28,
            border: `2.5px solid ${AFTER_GREEN}`,
            opacity: (1 - pkgRing) * 0.65,
            pointerEvents: "none",
          }}
        />
      )}

      {/* Compressed packaged skill card at bottom center */}
      <Panel
        x={380}
        y={714}
        w={1160}
        h={182}
        glow={f >= pkgAt ? AFTER_GREEN : LINE}
        style={{
          padding: "22px 34px",
          opacity: lin(f, pkgAt, pkgAt + 8),
          transform: `scale(${0.9 + 0.1 * pkgPop})`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 28,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
          <BrandMark size={104} glow={RSTACK_BLUE} />
          <div>
            <div style={{ fontFamily: MONO, fontSize: 15, fontWeight: 700, color: AFTER_GREEN, letterSpacing: 1.4 }}>
              PACKAGED INTO ONE SKILL
            </div>
            <div style={{ marginTop: 4, fontFamily: FONT, fontSize: 46, fontWeight: 700, color: TEXT, lineHeight: 1.05 }}>
              deslop-<span style={{ color: ACCENT }}>figures</span>
            </div>
            <div style={{ marginTop: 8, fontFamily: FONT, fontSize: 22, color: MUTED, whiteSpace: "nowrap" }}>
              One-shot publication-grade figures · no hand-editing needed
            </div>
          </div>
        </div>
        <div
          style={{
            padding: "12px 22px",
            borderRadius: 12,
            background: readyLit ? `${AFTER_GREEN}34` : `${AFTER_GREEN}18`,
            border: `2px solid ${AFTER_GREEN}`,
            boxShadow: readyLit ? `0 0 28px ${AFTER_GREEN}66` : "none",
            transform: `scale(${readyLit ? 0.96 + 0.08 * readyPop : 0.96})`,
            fontFamily: MONO,
            fontSize: 18,
            fontWeight: 700,
            color: readyLit ? "#e6fff0" : AFTER_GREEN,
            whiteSpace: "nowrap",
          }}
        >
          {readyLit ? "✓ ONE-SHOT READY" : "ONE-SHOT READY"}
        </div>
      </Panel>
    </AbsoluteFill>
  );
};
