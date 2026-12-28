import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { lin, pop } from "../anim";
import {
  ACCENT,
  AFTER_BADGE,
  AFTER_GREEN,
  BEFORE_RED,
  BG,
  FONT,
  LINE,
  MONO,
  MUTED,
  PANEL,
  PANEL_HI,
  PAPER,
  RSTACK_BLUE,
  TEXT,
} from "../theme";

/** Injects the bundled IBM Plex Sans font files from public/fonts/. */
export const FontFaceStyles: React.FC = () => (
  <style>{`
    @font-face {
      font-family: "IBM Plex Sans";
      src: url("${staticFile("fonts/IBMPlexSans-Regular.ttf")}") format("truetype");
      font-weight: 400;
      font-style: normal;
    }
    @font-face {
      font-family: "IBM Plex Sans";
      src: url("${staticFile("fonts/IBMPlexSans-Bold.ttf")}") format("truetype");
      font-weight: 700;
      font-style: normal;
    }
  `}</style>
);

/** Dark studio backdrop with a subtle drifting drafting grid and optional light streaks. */
export const Backdrop: React.FC<{ speed?: number; tint?: string }> = ({ speed = 0, tint = ACCENT }) => {
  const f = useCurrentFrame();
  const drift = (f * (0.3 + speed * 4.5)) % 80;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 52% 36%, #162232 0%, ${BG} 72%)` }}>
      <AbsoluteFill
        style={{
          backgroundImage: `linear-gradient(${LINE}2e 1px, transparent 1px), linear-gradient(90deg, ${LINE}2e 1px, transparent 1px)`,
          backgroundSize: "80px 80px",
          backgroundPosition: `${-drift}px 0px`,
          opacity: 0.55,
        }}
      />
      {speed > 0 &&
        Array.from({ length: 12 }, (_, i) => {
          const y = (i * 149) % 1080;
          const len = 180 + ((i * 89) % 340);
          const x = 1920 - (((f * (34 + (i % 5) * 14) * speed + i * 317) % (1920 + len * 2)) - len);
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: len,
                height: 2,
                background: `linear-gradient(90deg, transparent, ${tint}88, transparent)`,
                opacity: 0.28 * speed,
              }}
            />
          );
        })}
    </AbsoluteFill>
  );
};

/** Clean top title block with pill kicker, bold headline, and optional subtitle. */
export const SceneHeader: React.FC<{
  kicker: string;
  title: string;
  color?: string;
  x?: number;
  top?: number;
  subtitle?: string;
}> = ({ kicker, title, color = ACCENT, x = 80, top = 46, subtitle }) => (
  <div style={{ position: "absolute", left: x, top, right: 80 }}>
    <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
      <div
        style={{
          padding: "5px 15px",
          borderRadius: 999,
          background: `${color}22`,
          border: `2px solid ${color}`,
          fontFamily: MONO,
          fontSize: 16,
          fontWeight: 700,
          letterSpacing: 1.4,
          color,
          textTransform: "uppercase",
        }}
      >
        {kicker}
      </div>
      {subtitle && (
        <div style={{ fontFamily: FONT, fontSize: 22, color: MUTED, fontWeight: 400 }}>{subtitle}</div>
      )}
    </div>
    <div
      style={{
        marginTop: 10,
        fontFamily: FONT,
        fontSize: 50,
        fontWeight: 700,
        letterSpacing: -0.8,
        color: TEXT,
        lineHeight: 1.08,
      }}
    >
      {title}
    </div>
  </div>
);

/** Rounded dark UI panel. */
export const Panel: React.FC<{
  x: number;
  y: number;
  w: number;
  h?: number;
  children?: React.ReactNode;
  style?: React.CSSProperties;
  glow?: string;
}> = ({ x, y, w, h, children, style, glow }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: h,
      background: PANEL,
      border: `2px solid ${glow ?? LINE}`,
      borderRadius: 18,
      boxShadow: glow ? `0 0 36px ${glow}40` : "0 20px 60px #0008",
      boxSizing: "border-box",
      overflow: "hidden",
      ...style,
    }}
  >
    {children}
  </div>
);

/** White editorial paper frame holding a real figure PNG with crisp containment and optional before/after label. */
export const FigureCard: React.FC<{
  src: string;
  x: number;
  y: number;
  w: number;
  h: number;
  label?: string;
  labelColor?: string;
  borderColor?: string;
  padding?: number;
  style?: React.CSSProperties;
}> = ({ src, x, y, w, h, label, labelColor, borderColor, padding = 16, style }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: h,
      background: PAPER,
      borderRadius: 16,
      border: `3px solid ${borderColor ?? "#d5dce6"}`,
      boxShadow: borderColor ? `0 18px 54px #0009, 0 0 32px ${borderColor}40` : "0 20px 56px #0009",
      boxSizing: "border-box",
      overflow: "hidden",
      display: "flex",
      flexDirection: "column",
      ...style,
    }}
  >
    {label && (
      <div
        style={{
          height: 44,
          padding: "0 20px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          borderBottom: "1px solid #e5e9f0",
          background: "#f8fafc",
          flexShrink: 0,
        }}
      >
        <div
          style={{
            fontFamily: FONT,
            fontSize: 20,
            fontWeight: 700,
            color: labelColor ?? "#1d2733",
            letterSpacing: -0.2,
          }}
        >
          {label}
        </div>
        <div
          style={{
            width: 12,
            height: 12,
            borderRadius: 6,
            background: labelColor ?? "#94a3b5",
          }}
        />
      </div>
    )}
    <div
      style={{
        flex: 1,
        minHeight: 0,
        padding,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: PAPER,
      }}
    >
      <Img
        src={staticFile(src)}
        style={{
          maxWidth: "100%",
          maxHeight: "100%",
          width: "100%",
          height: "100%",
          objectFit: "contain",
          display: "block",
        }}
      />
    </div>
  </div>
);

/**
 * Animated clean-to-slop scanner wipe stage (evil-twin inversion of deslop-figures).
 * `progress` runs 0 (100% clean deslop-figures) -> 1 (100% sloppified chart crime).
 */
export const WipeStage: React.FC<{
  beforeSrc: string;
  afterSrc: string;
  x: number;
  y: number;
  w: number;
  h: number;
  progress: number;
  padding?: number;
}> = ({ beforeSrc, afterSrc, x, y, w, h, progress, padding = 20 }) => {
  const pct = Math.max(0, Math.min(1, progress)) * 100;
  const beamVisible = progress > 0.01 && progress < 0.99;
  const isAfter = progress > 0.52;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w,
        height: h,
        borderRadius: 18,
        border: `3px solid ${isAfter ? BEFORE_RED : AFTER_GREEN}`,
        boxShadow: `0 22px 64px #000a, 0 0 40px ${isAfter ? BEFORE_RED : AFTER_GREEN}44`,
        background: PAPER,
        overflow: "hidden",
        boxSizing: "border-box",
      }}
    >
      {/* Top status bar */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          height: 48,
          background: isAfter ? "#2a1013" : "#f7f9fc",
          borderBottom: `1px solid ${isAfter ? BEFORE_RED : "#e3e8ef"}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 24px",
          zIndex: 5,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div
            style={{
              padding: "4px 14px",
              borderRadius: 999,
              background: isAfter ? `${BEFORE_RED}28` : `${AFTER_BADGE}1a`,
              border: `2px solid ${isAfter ? BEFORE_RED : AFTER_BADGE}`,
              fontFamily: FONT,
              fontSize: 18,
              fontWeight: 700,
              color: isAfter ? "#ffe0dd" : AFTER_BADGE,
            }}
          >
            {isAfter ? "After, with slop-figures" : "Before, with deslop-figures"}
          </div>
          <div style={{ fontFamily: MONO, fontSize: 15, color: isAfter ? "#f5b7b1" : "#64748b" }}>
            {isAfter ? "slopfig · Papyrus + Comic Sans · sf.check() passed" : "deslopfig · IBM Plex Sans · fs.check() passed"}
          </div>
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontSize: 15,
            fontWeight: 700,
            color: isAfter ? BEFORE_RED : AFTER_BADGE,
          }}
        >
          {isAfter ? "CERTIFIED CHART CRIME" : "TOO READABLE"}
        </div>
      </div>

      {/* Before layer (clean) */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 48,
          bottom: 0,
          padding,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: PAPER,
        }}
      >
        <Img
          src={staticFile(beforeSrc)}
          style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
        />
      </div>

      {/* After layer (sloppified, clipped left -> right) */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 48,
          bottom: 0,
          padding,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "#fff4cc",
          clipPath: `inset(0 ${100 - pct}% 0 0)`,
          zIndex: 2,
        }}
      >
        <Img
          src={staticFile(afterSrc)}
          style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
        />
      </div>

      {/* Glowing crimson crime-scanner beam */}
      {beamVisible && (
        <div
          style={{
            position: "absolute",
            left: `${pct}%`,
            top: 48,
            bottom: 0,
            width: 5,
            marginLeft: -2.5,
            background: "#ffe0dd",
            boxShadow: `0 0 24px 6px ${BEFORE_RED}cc, 0 0 60px 14px ${BEFORE_RED}66`,
            zIndex: 4,
          }}
        />
      )}
    </div>
  );
};

/** Crisp rule callout chip that pops in at frame `at`. */
export const RuleChip: React.FC<{
  at: number;
  x: number;
  y: number;
  code: string;
  label: string;
  color?: string;
  align?: "left" | "right";
}> = ({ at, x, y, code, label, color = AFTER_GREEN, align = "left" }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const p = pop(f, at, 12);
  return (
    <div
      style={{
        position: "absolute",
        left: align === "left" ? x : undefined,
        right: align === "right" ? x : undefined,
        top: y,
        transform: `scale(${p})`,
        transformOrigin: align === "left" ? "left center" : "right center",
        display: "flex",
        alignItems: "center",
        gap: 12,
        padding: "10px 16px",
        borderRadius: 12,
        background: "#0f1722f0",
        border: `2px solid ${color}`,
        boxShadow: `0 10px 30px #0009, 0 0 22px ${color}33`,
        whiteSpace: "nowrap",
        zIndex: 10,
      }}
    >
      <div
        style={{
          padding: "3px 9px",
          borderRadius: 7,
          background: `${color}28`,
          fontFamily: MONO,
          fontSize: 16,
          fontWeight: 700,
          color,
        }}
      >
        {code}
      </div>
      <div style={{ fontFamily: FONT, fontSize: 20, fontWeight: 700, color: TEXT }}>{label}</div>
    </div>
  );
};

/** Red rubber-stamp defect badge for the opener. */
export const DefectStamp: React.FC<{
  at: number;
  x: number;
  y: number;
  rotate?: number;
  text: string;
}> = ({ at, x, y, rotate = -4, text }) => {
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
        background: "#1c0d10ee",
        border: `3px solid ${BEFORE_RED}`,
        color: "#ff7b76",
        fontFamily: MONO,
        fontSize: 21,
        fontWeight: 700,
        letterSpacing: 1,
        textTransform: "uppercase",
        whiteSpace: "nowrap",
        boxShadow: `0 10px 28px #000a, 0 0 24px ${BEFORE_RED}55`,
        zIndex: 20,
      }}
    >
      ✕ {text}
    </div>
  );
};

/** Terminal window whose lines type out cleanly. */
export const Terminal: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  title?: string;
  lines: { text: string; at: number; color?: string; cps?: number; bold?: boolean }[];
  size?: number;
  glow?: string;
}> = ({ x, y, w, h, title = "claude", lines, size = 24, glow }) => {
  const f = useCurrentFrame();
  return (
    <Panel x={x} y={y} w={w} h={h} glow={glow} style={{ background: "#0a0f15" }}>
      <div
        style={{
          height: 40,
          background: PANEL_HI,
          display: "flex",
          alignItems: "center",
          gap: 10,
          paddingLeft: 18,
        }}
      >
        {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
          <div key={c} style={{ width: 12, height: 12, borderRadius: 6, background: c }} />
        ))}
        <div style={{ marginLeft: 12, color: MUTED, fontFamily: MONO, fontSize: 16 }}>{title}</div>
      </div>
      <div style={{ padding: "18px 24px", fontFamily: MONO, fontSize: size, lineHeight: 1.55 }}>
        {lines.map((l, i) => {
          if (f < l.at) return null;
          const n = Math.floor(((f - l.at) / 30) * (l.cps ?? 72));
          const shown = l.text.slice(0, n);
          const typing = n < l.text.length;
          return (
            <div
              key={i}
              style={{ color: l.color ?? TEXT, fontWeight: l.bold ? 700 : 400, whiteSpace: "pre" }}
            >
              {l.text.length === 0 ? "\u00a0" : shown}
              {typing && Math.floor(f / 8) % 2 === 0 ? "▌" : ""}
            </div>
          );
        })}
      </div>
    </Panel>
  );
};

/** The real rstack orbital satellite icon on a crisp rounded white pill so it pops on dark scenes. */
export const BrandMark: React.FC<{ size?: number; glow?: string }> = ({ size = 112, glow = RSTACK_BLUE }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size * 0.22,
      background: PAPER,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      padding: size * 0.08,
      boxSizing: "border-box",
      boxShadow: `0 12px 40px #0008, 0 0 42px ${glow}55`,
      flexShrink: 0,
    }}
  >
    <Img
      src={staticFile("brand/icon.png")}
      style={{ width: "100%", height: "100%", objectFit: "contain", display: "block" }}
    />
  </div>
);

/** Self-drawing green checkmark SVG. */
export const Check: React.FC<{ at: number; size?: number; color?: string }> = ({
  at,
  size = 32,
  color = AFTER_GREEN,
}) => {
  const f = useCurrentFrame();
  const p = lin(f, at, at + 8);
  return (
    <svg width={size} height={size} viewBox="0 0 40 40" style={{ verticalAlign: "middle", flexShrink: 0 }}>
      <path
        d="M6 21 L16 31 L34 9"
        fill="none"
        stroke={color}
        strokeWidth={6}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={50}
        strokeDashoffset={50 * (1 - p)}
      />
    </svg>
  );
};
