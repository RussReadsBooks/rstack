import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lin, pop, ramp } from "../anim";
import { Backdrop, BrandMark, Panel, SceneHeader } from "../components/kit";
import { ACCENT, AMBER, BEFORE_RED, BLUE, FONT, LINE, MONO, MUTED, RSTACK_BLUE, TEAL, TEXT } from "../theme";
import { T, during } from "../timeline";

const BOOKS = [
  { src: "books/huff-statistics.jpg", author: "Darrell Huff", year: "1954", color: AMBER, stamp: "10% BORROWED", borrowed: true },
  { src: "books/tufte-vdqi.jpg", author: "Edward Tufte", year: "1983", color: BEFORE_RED, stamp: "INVERTED", borrowed: false },
  { src: "books/ashby-materials.jpg", author: "Michael Ashby", year: "1992", color: BEFORE_RED, stamp: "INVERTED", borrowed: false },
  { src: "books/few-numbers.jpg", author: "Stephen Few", year: "2004", color: BEFORE_RED, stamp: "INVERTED", borrowed: false },
  { src: "books/wilke-fundamentals.jpg", author: "Claus Wilke", year: "2019", color: BEFORE_RED, stamp: "INVERTED", borrowed: false },
  { src: "books/cairo-charts-lie.jpg", author: "Alberto Cairo", year: "2019", color: BEFORE_RED, stamp: "INVERTED", borrowed: false },
];

const COL_W = 264;
const GAP = 35;
const START_X = 80;
const SHELF_Y = 186;
const COVER_H = 312;
const STREAM_START_Y = SHELF_Y + COVER_H + 78;
const TARGET_X = 960;
const TARGET_Y = 720;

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

  const streamStart = 18;
  const flow = ramp(f, streamStart, streamStart + 24);
  const invertBase = during(t, 0, 0.34);
  const realDataAt = during(t, 0, 0.56);
  const pkgAt = BOOKS_CONVERGE_FRAME;
  const readyAt = during(t, 0, 0.85);
  const pkgPop = pop(f, pkgAt, 11);
  const pkgRing = ramp(f, pkgAt, pkgAt + 30);
  const readyLit = f >= readyAt;
  const readyPop = readyLit ? pop(f, readyAt, 10) : 1;

  return (
    <AbsoluteFill>
      <Backdrop speed={0.35} tint={BEFORE_RED} />
      <SceneHeader
        kicker="FORTY YEARS OF CRAFT · SYSTEMATICALLY INVERTED"
        title="Over forty years of graphical design, flipped upside down"
        color={BEFORE_RED}
        subtitle="Every classic rule broken on purpose while keeping the underlying numbers real"
      />

      {/* Converging crimson/gold energy streams */}
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
        {BOOKS.map((b, i) => {
          const cx = START_X + i * (COL_W + GAP) + COL_W / 2;
          const sy = STREAM_START_Y;
          const cy1 = sy + 76;
          const cy2 = TARGET_Y - 96;
          const d = `M ${cx} ${sy} C ${cx} ${cy1}, ${TARGET_X} ${cy2}, ${TARGET_X} ${TARGET_Y}`;
          const len = 760;

          const pulseU = ((f - streamStart) * 0.032 + i * 0.16) % 1;
          const showBead = f >= streamStart + 10 && pulseU >= 0;
          const pt = showBead ? bezierPt(pulseU, cx, sy, cx, cy1, TARGET_X, cy2, TARGET_X, TARGET_Y) : null;
          const streamCol = b.borrowed ? AMBER : BEFORE_RED;

          return (
            <g key={b.src}>
              <path
                d={d}
                fill="none"
                stroke={streamCol}
                strokeWidth={3.5}
                strokeLinecap="round"
                strokeDasharray={len}
                strokeDashoffset={len * (1 - flow)}
                opacity={0.78 * flow}
              />
              {flow > 0.05 && <circle cx={cx} cy={sy} r={5} fill={streamCol} opacity={flow} />}
              {pt && (
                <g opacity={Math.sin(pulseU * Math.PI)}>
                  <circle cx={pt.x} cy={pt.y} r={9} fill={streamCol} opacity={0.35} />
                  <circle cx={pt.x} cy={pt.y} r={4.5} fill="#ffffff" />
                </g>
              )}
            </g>
          );
        })}
      </svg>

      {/* Six classic book covers fanning across the shelf with playful INVERTED / 10% BORROWED stamps */}
      {BOOKS.map((b, i) => {
        const at = 1 + i * 3;
        const p = pop(f, at, 9);
        const o = lin(f, at, at + 5);
        const x = START_X + i * (COL_W + GAP);
        const floatY = Math.sin(f * 0.075 + i * 1.1) * 3.5;

        const stampAt = invertBase + i * 4;
        const stamped = f >= stampAt;
        const stampPop = stamped ? pop(f, stampAt, 9) : 0;
        const stampColor = b.borrowed ? AMBER : BEFORE_RED;

        return (
          <div
            key={b.src}
            style={{
              position: "absolute",
              left: x,
              top: SHELF_Y + floatY,
              width: COL_W,
              opacity: o,
              transform: `scale(${0.88 + 0.12 * p})`,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
            }}
          >
            <div
              style={{
                position: "relative",
                height: COVER_H,
                borderRadius: 10,
                overflow: "hidden",
                border: `${stamped ? 3 : 2.5}px solid ${stamped ? stampColor : LINE}`,
                boxShadow: `0 18px 44px #000a, 0 0 ${stamped ? 34 : 0}px ${stampColor}55`,
                display: "inline-flex",
              }}
            >
              <Img src={staticFile(b.src)} style={{ height: COVER_H, width: "auto", display: "block" }} />
              {stamped && (
                <div
                  style={{
                    position: "absolute",
                    left: "50%",
                    top: "50%",
                    transform: `translate(-50%, -50%) rotate(${b.borrowed ? -8 : -14}deg) scale(${1.28 - 0.28 * stampPop})`,
                    padding: "6px 12px",
                    borderRadius: 8,
                    background: b.borrowed ? "#2b2009ee" : "#2e0d11ee",
                    border: `2.5px solid ${stampColor}`,
                    color: b.borrowed ? "#ffe8a3" : "#ffd6d3",
                    fontFamily: MONO,
                    fontSize: 15,
                    fontWeight: 700,
                    letterSpacing: 1,
                    whiteSpace: "nowrap",
                    boxShadow: `0 8px 20px #000c`,
                  }}
                >
                  {b.borrowed ? `★ ${b.stamp}` : `✕ ${b.stamp}`}
                </div>
              )}
            </div>
            <div style={{ marginTop: 12, fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT, textAlign: "center" }}>
              {b.author}
            </div>
            <div style={{ marginTop: 2, fontFamily: MONO, fontSize: 15, fontWeight: 700, color: b.borrowed ? AMBER : BLUE }}>
              {b.year}
            </div>
          </div>
        );
      })}

      {/* Real-data boundary badge */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 626,
          display: "flex",
          justifyContent: "center",
          opacity: lin(f, realDataAt, realDataAt + 8),
          transform: `scale(${0.9 + 0.1 * pop(f, realDataAt, 11)})`,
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
          REAL DATA UNDERNEATH · ZERO STATISTICAL FRAUD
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
            border: `2.5px solid ${BEFORE_RED}`,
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
        glow={f >= pkgAt ? BEFORE_RED : LINE}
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
            <div style={{ fontFamily: MONO, fontSize: 15, fontWeight: 700, color: BEFORE_RED, letterSpacing: 1.4 }}>
              PACKAGED INTO ONE MANUAL-ONLY SKILL
            </div>
            <div style={{ marginTop: 4, fontFamily: FONT, fontSize: 46, fontWeight: 700, color: TEXT, lineHeight: 1.05 }}>
              slop-<span style={{ color: ACCENT }}>figures</span>
            </div>
            <div style={{ marginTop: 8, fontFamily: FONT, fontSize: 22, color: MUTED, whiteSpace: "nowrap" }}>
              Certified chart crimes on demand · disable-model-invocation: true
            </div>
          </div>
        </div>
        <div
          style={{
            padding: "12px 22px",
            borderRadius: 12,
            background: readyLit ? `${AMBER}34` : `${AMBER}18`,
            border: `2px solid ${AMBER}`,
            boxShadow: readyLit ? `0 0 28px ${AMBER}66` : "none",
            transform: `scale(${readyLit ? 0.96 + 0.08 * readyPop : 0.96})`,
            fontFamily: MONO,
            fontSize: 18,
            fontWeight: 700,
            color: readyLit ? "#fff4cc" : AMBER,
            whiteSpace: "nowrap",
          }}
        >
          ⚠ /SLOP-FIGURES ONLY
        </div>
      </Panel>
    </AbsoluteFill>
  );
};
