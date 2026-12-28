import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { lin, pop, ramp, smooth } from "../anim";
import { Backdrop, BrandMark, Terminal } from "../components/kit";
import { ACCENT, AFTER_GREEN, AMBER, BLUE, FONT, LINE, MONO, MUTED, RSTACK_BLUE, TEAL, TEXT } from "../theme";
import { T } from "../timeline";

const GOLD = "#f5b841";

const PLATFORMS = [
  { name: "Claude Code", color: ACCENT },
  { name: "Codex", color: AFTER_GREEN },
  { name: "GitHub Copilot", color: RSTACK_BLUE },
  { name: "Gemini CLI", color: BLUE },
  { name: "Cursor", color: TEAL },
  { name: "skills.sh", color: AMBER },
];

/** Frame inside CTA scene when the clean final logo + CTA card takes over. */
export const FINALE_AT = T.cta.starts[1] - 8;

/** Frame inside CTA scene when the cursor clicks the GitHub Star button. */
export const STAR_CLICK_FRAME = T.cta.ends[1] - 10;

export const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const t = T.cta;

  // Two-phase zero-freeze CTA:
  // Phase 1 (0 .. FINALE_AT): Supported agents + FREE/MIT pills + live install terminal paced cleanly across s04-00
  // Phase 2 (FINALE_AT .. end): Ultra-clean minimalist end card — big rstack logo + github URL + Star click + russellnewman.com
  // Held cleanly through the final frame (no fade-to-black) so the paused video IS the exact CTA billboard.
  const phase1Fade = 1 - lin(f, FINALE_AT - 2, FINALE_AT + 8);
  const phase2Fade = lin(f, FINALE_AT + 4, FINALE_AT + 14);
  const inFinale = f >= FINALE_AT;

  const slam = pop(f, 4, 11);
  const confirmAt = Math.round(t.ends[0] * 0.72);

  // Finale logo + CTA entrance
  const logoPop = pop(f, FINALE_AT + 6, 14);
  const finaleRing = ramp(f, FINALE_AT + 6, FINALE_AT + 44);
  const ctaReveal = lin(f, FINALE_AT + 16, FINALE_AT + 28);

  // Cursor glide & click on the GitHub Star pill
  const clickAt = STAR_CLICK_FRAME;
  const cursorEnter = clickAt - 22;
  const cursorMove = smooth(f, cursorEnter, clickAt - 4);
  const isPressed = f >= clickAt - 2 && f < clickAt + 4;
  const isStarred = f >= clickAt + 2;
  const starPop = isStarred ? pop(f, clickAt + 2, 14) : 1;
  const burst = isStarred ? ramp(f, clickAt + 2, clickAt + 24) : 0;
  const cursorFadeOut = 1 - lin(f, clickAt + 24, clickAt + 36);

  const cursorX = 112 * (1 - cursorMove) + 18;
  const cursorY = 74 * (1 - cursorMove) + 16;

  return (
    <AbsoluteFill>
      <Backdrop speed={inFinale ? 0.25 : 0.42} tint={inFinale ? RSTACK_BLUE : ACCENT} />

      {/* PHASE 1: Install commands & supported agents (paced cleanly across s04-00) */}
      {phase1Fade > 0.01 && (
        <AbsoluteFill style={{ opacity: phase1Fade, transform: `scale(${1 - (1 - phase1Fade) * 0.04})` }}>
          {/* Compact top header */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 72,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              gap: 24,
              transform: `scale(${slam})`,
            }}
          >
            <BrandMark size={88} glow={RSTACK_BLUE} />
            <div>
              <div
                style={{
                  fontFamily: FONT,
                  fontSize: 68,
                  fontWeight: 700,
                  color: TEXT,
                  letterSpacing: -2,
                  lineHeight: 1,
                }}
              >
                deslop-<span style={{ color: ACCENT }}>figures</span>
              </div>
              <div style={{ fontFamily: FONT, fontSize: 23, color: MUTED, marginTop: 6 }}>
                Free, MIT-licensed skill inside the <span style={{ color: TEXT, fontWeight: 700 }}>rstack</span> plugin
              </div>
            </div>
          </div>

          {/* Supported agents + FREE · MIT strip, lighting up cleanly as s04-00 plays */}
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: 214,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              gap: 14,
            }}
          >
            {PLATFORMS.map((p, i) => {
              // Stagger across the "working offline in every major coding agent" beat
              const at = 18 + i * 16;
              const lit = f >= at;
              return (
                <div
                  key={p.name}
                  style={{
                    padding: "9px 19px",
                    borderRadius: 999,
                    background: lit ? "#101b27" : "#0b1118",
                    border: `1.5px solid ${lit ? p.color : LINE}`,
                    boxShadow: lit ? `0 0 20px ${p.color}36` : "none",
                    display: "flex",
                    alignItems: "center",
                    gap: 9,
                    opacity: lit ? lin(f, at, at + 7) : 0.28,
                    transform: lit ? `scale(${0.92 + 0.08 * pop(f, at, 12)})` : "scale(0.95)",
                  }}
                >
                  <div style={{ width: 9, height: 9, borderRadius: 5, background: p.color }} />
                  <span style={{ fontFamily: FONT, fontSize: 19, fontWeight: 700, color: TEXT }}>{p.name}</span>
                </div>
              );
            })}
            <div
              style={{
                padding: "9px 19px",
                borderRadius: 999,
                background: `${AFTER_GREEN}22`,
                border: `2px solid ${AFTER_GREEN}`,
                fontFamily: MONO,
                fontSize: 16,
                fontWeight: 700,
                color: AFTER_GREEN,
                letterSpacing: 1,
                opacity: lin(f, 12, 22),
                transform: `scale(${0.92 + 0.08 * pop(f, 12, 12)})`,
              }}
            >
              FREE · MIT
            </div>
          </div>

          {/* Install terminal paced steadily across the full Phase 1 window */}
          <Terminal
            x={210}
            y={296}
            w={1500}
            h={410}
            title="install rstack · works offline in every major coding agent"
            size={27}
            glow={f >= confirmAt ? AFTER_GREEN : ACCENT}
            lines={[
              { text: "# Claude Code", at: 10, color: MUTED, cps: 90 },
              {
                text: "/plugin install rstack --marketplace RussReadsBooks/rstack",
                at: 20,
                color: AFTER_GREEN,
                bold: true,
                cps: 72,
              },
              { text: "", at: 66, cps: 90 },
              { text: "# Any agent (Codex, Cursor, Copilot, Gemini CLI)", at: 72, color: MUTED, cps: 92 },
              { text: "npx skills add RussReadsBooks/rstack", at: 96, color: TEAL, bold: true, cps: 68 },
              { text: "", at: confirmAt - 4, cps: 90 },
              {
                text: "✓ Installed rstack (39 matplotlib helpers · 20 graphical linting rules)",
                at: confirmAt,
                color: AFTER_GREEN,
                bold: true,
                cps: 100,
              },
              {
                text: "✓ Ready. Offline · bundled Win/Mac/Linux fonts · zero setup.",
                at: confirmAt + 22,
                color: ACCENT,
                bold: true,
                cps: 100,
              },
            ]}
          />
        </AbsoluteFill>
      )}

      {/* PHASE 2: Clean, uncluttered big rstack logo + exact CTA (stays crisp when video pauses) */}
      {phase2Fade > 0.01 && (
        <AbsoluteFill
          style={{
            opacity: phase2Fade,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingBottom: 68,
          }}
        >
          {/* Expanding orbital pulse ring behind the big rstack logo */}
          {finaleRing < 1 && (
            <div
              style={{
                position: "absolute",
                left: 960,
                top: 345,
                width: 240 + 520 * finaleRing,
                height: 240 + 520 * finaleRing,
                transform: "translate(-50%, -50%)",
                borderRadius: "50%",
                border: `3px solid ${RSTACK_BLUE}`,
                opacity: (1 - finaleRing) * 0.55,
                pointerEvents: "none",
              }}
            />
          )}

          {/* Big clean rstack logo + wordmark */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              transform: `scale(${0.88 + 0.12 * logoPop})`,
            }}
          >
            <BrandMark size={184} glow={RSTACK_BLUE} />
            <div
              style={{
                marginTop: 28,
                fontFamily: FONT,
                fontSize: 96,
                fontWeight: 700,
                color: TEXT,
                letterSpacing: -3,
                lineHeight: 1,
              }}
            >
              r<span style={{ color: ACCENT }}>stack</span>
            </div>
            <div
              style={{
                marginTop: 14,
                fontFamily: FONT,
                fontSize: 28,
                color: MUTED,
                letterSpacing: -0.2,
              }}
            >
              featuring <span style={{ color: TEXT, fontWeight: 700 }}>deslop-figures</span> · free &amp; open source (MIT)
            </div>
          </div>

          {/* Primary Call to Action: GitHub repo + animated Star button */}
          <div
            style={{
              marginTop: 52,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 28,
              opacity: ctaReveal,
              transform: `translateY(${(1 - ctaReveal) * 14}px)`,
            }}
          >
            <div
              style={{
                padding: "16px 32px",
                borderRadius: 16,
                background: "#101925",
                border: `2px solid ${LINE}`,
                boxShadow: "0 14px 36px #0009",
                fontFamily: MONO,
                fontSize: 34,
                fontWeight: 700,
                color: TEXT,
              }}
            >
              github.com/RussReadsBooks/rstack
            </div>

            {/* Animated GitHub Star button */}
            <div style={{ position: "relative", display: "inline-flex", alignItems: "center" }}>
              {isStarred && burst < 1 && (
                <div
                  style={{
                    position: "absolute",
                    left: "50%",
                    top: "50%",
                    width: 190 + 130 * burst,
                    height: 70 + 70 * burst,
                    transform: "translate(-50%, -50%)",
                    borderRadius: 999,
                    border: `2.5px solid ${GOLD}`,
                    opacity: (1 - burst) * 0.85,
                    pointerEvents: "none",
                  }}
                />
              )}

              {isStarred && burst < 1 && (
                <svg
                  width={130}
                  height={130}
                  viewBox="-65 -65 130 130"
                  style={{
                    position: "absolute",
                    left: -18,
                    top: -28,
                    pointerEvents: "none",
                    overflow: "visible",
                  }}
                >
                  {[0, 45, 90, 135, 180, 225, 270, 315].map((deg) => {
                    const rad = (deg * Math.PI) / 180;
                    const r0 = 18 + burst * 18;
                    const r1 = 28 + burst * 30;
                    return (
                      <line
                        key={deg}
                        x1={Math.cos(rad) * r0}
                        y1={Math.sin(rad) * r0}
                        x2={Math.cos(rad) * r1}
                        y2={Math.sin(rad) * r1}
                        stroke={GOLD}
                        strokeWidth={3}
                        strokeLinecap="round"
                        opacity={1 - burst}
                      />
                    );
                  })}
                </svg>
              )}

              <div
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  justifyContent: "center",
                  minWidth: 192,
                  gap: 12,
                  padding: "16px 26px",
                  borderRadius: 16,
                  background: isStarred ? "#261f10" : "#161f2b",
                  border: `2.5px solid ${isStarred ? GOLD : "#3c4e63"}`,
                  boxShadow: isStarred ? `0 0 34px ${GOLD}55, 0 12px 26px #0009` : "0 12px 26px #0008",
                  transform: `scale(${isPressed ? 0.92 : isStarred ? 0.96 + 0.04 * starPop : 1})`,
                }}
              >
                <svg
                  width={30}
                  height={30}
                  viewBox="0 0 24 24"
                  style={{ transform: `scale(${isStarred ? 0.85 + 0.25 * starPop : 1})` }}
                >
                  <path
                    d="M12 2.2l2.92 5.91 6.53.95-4.72 4.6 1.11 6.5L12 17.09l-5.84 3.07 1.11-6.5-4.72-4.6 6.53-.95L12 2.2z"
                    fill={isStarred ? GOLD : "none"}
                    stroke={isStarred ? GOLD : "#9eb0c4"}
                    strokeWidth={2}
                    strokeLinejoin="round"
                  />
                </svg>
                <span
                  style={{
                    fontFamily: FONT,
                    fontSize: 28,
                    fontWeight: 700,
                    color: isStarred ? GOLD : TEXT,
                    letterSpacing: 0.2,
                  }}
                >
                  {isStarred ? "Starred" : "Star"}
                </span>
              </div>

              {f >= cursorEnter && cursorFadeOut > 0.01 && (
                <svg
                  width={42}
                  height={46}
                  viewBox="0 0 28 32"
                  style={{
                    position: "absolute",
                    left: 78 + cursorX,
                    top: 28 + cursorY,
                    opacity: lin(f, cursorEnter, cursorEnter + 8) * cursorFadeOut,
                    transform: `scale(${isPressed ? 0.88 : 1})`,
                    filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.65))",
                    pointerEvents: "none",
                  }}
                >
                  <path
                    d="M3 2 L3 25 L9.5 19.5 L14.5 29 L18.5 27 L13.5 17.5 L22 17.5 Z"
                    fill="#ffffff"
                    stroke="#0b0f14"
                    strokeWidth={2.2}
                    strokeLinejoin="round"
                  />
                </svg>
              )}
            </div>
          </div>

          {/* Clean single-line author site underneath */}
          <div
            style={{
              marginTop: 34,
              fontFamily: MONO,
              fontSize: 28,
              fontWeight: 700,
              color: ACCENT,
              opacity: ctaReveal,
            }}
          >
            russellnewman.com
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
