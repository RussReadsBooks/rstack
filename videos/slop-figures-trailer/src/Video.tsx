import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { lin } from "./anim";
import { FontFaceStyles } from "./components/kit";
import { BOOKS_CONVERGE_FRAME, Books } from "./scenes/Books";
import { CTA, FINALE_AT, STAR_CLICK_FRAME } from "./scenes/CTA";
import { FLAW_FRAMES, HERO_WIPE_START, HeroWipe, PRO_FRAMES } from "./scenes/HeroWipe";
import { Slideshow, WIPE_AUDIO_FRAMES } from "./scenes/Slideshow";
import { BG, FONT, MUTED, TEXT } from "./theme";
import { ORDER, SceneKey, T, TOTAL_FRAMES, sceneStart } from "./timeline";

/** Shown faintly in the corner of every frame. Empty string for the clean final release. */
const WATERMARK = "";
/** Subtitles of the narration along the bottom. */
const CAPTIONS = true;

const SCENES: Record<SceneKey, React.FC> = {
  hero: HeroWipe,
  slideshow: Slideshow,
  books: Books,
  cta: CTA,
};

export const Trailer: React.FC = () => (
  <AbsoluteFill style={{ background: BG }}>
    <FontFaceStyles />
    {ORDER.map((k) => {
      const S = SCENES[k];
      return (
        <Sequence key={k} from={sceneStart[k]} durationInFrames={T[k].duration} name={k}>
          <SceneFade duration={T[k].duration} last={k === "cta"}>
            <S />
          </SceneFade>
        </Sequence>
      );
    })}
    <Soundtrack />
    {CAPTIONS && <Captions />}
    {WATERMARK && (
      <div
        style={{
          position: "absolute",
          right: 36,
          top: 22,
          fontFamily: FONT,
          fontSize: 17,
          fontWeight: 700,
          letterSpacing: 1.5,
          textTransform: "uppercase",
          color: MUTED,
          opacity: 0.42,
        }}
      >
        {WATERMARK}
      </div>
    )}
  </AbsoluteFill>
);

const SceneFade: React.FC<{ duration: number; last?: boolean; children: React.ReactNode }> = ({
  duration,
  last,
  children,
}) => {
  const f = useCurrentFrame();
  // Hold the final CTA logo card cleanly to the very last frame (no fade-to-black) so paused players show the logo + CTA.
  const o = last ? lin(f, 0, 5) : Math.min(lin(f, 0, 5), 1 - lin(f, duration - 5, duration));
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

const at = (k: SceneKey, f = 0) => sceneStart[k] + f;

const Soundtrack: React.FC = () => {
  const wipeStart = HERO_WIPE_START;
  const beatFrom = at("hero", wipeStart);
  const beatLen = TOTAL_FRAMES - beatFrom;

  return (
    <>
      {/* Voiceover lines */}
      {ORDER.map((k) =>
        T[k].lines.map((l, i) => (
          <Sequence key={`${k}${i}`} from={at(k, T[k].starts[i])} durationInFrames={Math.ceil(l.sec * 30) + 2}>
            <Audio src={staticFile(l.file)} />
          </Sequence>
        )),
      )}

      {/* Short tension bed during the 3-second bad opener */}
      <Sequence durationInFrames={wipeStart + 8}>
        <Audio
          src={staticFile("music/tension.wav")}
          volume={(f) =>
            0.3 *
            interpolate(f, [0, 8, Math.max(12, wipeStart - 6), wipeStart + 8], [0, 1, 1, 0], {
              extrapolateRight: "clamp",
            })
          }
        />
      </Sequence>

      {/* 5 pitch-varied red defect thuds (thud0..thud4) */}
      {FLAW_FRAMES.map((offset, i) => (
        <Sequence key={`th${offset}`} from={at("hero", offset)} durationInFrames={10}>
          <Audio src={staticFile(`music/thud${i}.wav`)} volume={0.32} />
        </Sequence>
      ))}

      {/* Main upbeat groove from Hero swipe through CTA */}
      <Sequence from={beatFrom} durationInFrames={beatLen}>
        <Audio
          src={staticFile("music/beat.wav")}
          loop
          volume={(f) =>
            0.12 *
            interpolate(f, [0, 10, beatLen - 65, beatLen], [0, 1, 1, 0], {
              extrapolateRight: "clamp",
            })
          }
        />
      </Sequence>

      {/* Deep hits on Hero swipe drop and CTA */}
      {[beatFrom, at("cta", 4)].map((from) => (
        <Sequence key={`hit${from}`} from={from} durationInFrames={45}>
          <Audio src={staticFile("music/hit.wav")} volume={0.44} />
        </Sequence>
      ))}

      {/* 6 ascending pentatonic wooden bubble pops (pop0..pop5) during the silent green slams */}
      {PRO_FRAMES.map((offset, i) => (
        <Sequence key={`pop${offset}`} from={at("hero", offset)} durationInFrames={12}>
          <Audio src={staticFile(`music/pop${i}.wav`)} volume={0.34} />
        </Sequence>
      ))}

      {/* Soft airy squeegee swipe cues on alternating A -> B slides */}
      {WIPE_AUDIO_FRAMES.map((offset) => (
        <Sequence key={`sw${offset}`} from={at("slideshow", offset)} durationInFrames={10}>
          <Audio src={staticFile("music/swipe.wav")} volume={0.18} />
        </Sequence>
      ))}

      {/* Upward energy riser leading into the Books skill card lock-in */}
      <Sequence from={Math.max(0, at("books", BOOKS_CONVERGE_FRAME - 16))} durationInFrames={20}>
        <Audio src={staticFile("music/riser.wav")} volume={0.26} />
      </Sequence>

      {/* Soft whoosh transitioning from Phase 1 terminal into the clean big rstack finale card */}
      <Sequence from={at("cta", FINALE_AT)} durationInFrames={16}>
        <Audio src={staticFile("music/whoosh.wav")} volume={0.16} />
      </Sequence>

      {/* Tactile mechanical mouse click + warm golden sparkle bloom for GitHub Star */}
      <Sequence from={at("cta", STAR_CLICK_FRAME)} durationInFrames={6}>
        <Audio src={staticFile("music/click.wav")} volume={0.46} />
      </Sequence>
      <Sequence from={at("cta", STAR_CLICK_FRAME + 2)} durationInFrames={24}>
        <Audio src={staticFile("music/sparkle.wav")} volume={0.30} />
      </Sequence>

      {/* Scene transition whooshes */}
      {ORDER.slice(1).map((k) => (
        <Sequence key={`w${k}`} from={Math.max(0, at(k) - 8)} durationInFrames={18}>
          <Audio src={staticFile("music/whoosh.wav")} volume={0.18} />
        </Sequence>
      ))}
    </>
  );
};

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  for (const k of ORDER) {
    const t = T[k];
    for (let i = 0; i < t.lines.length; i++) {
      const s = at(k, t.starts[i]);
      const e = at(k, t.ends[i]) + 6;
      if (f >= s && f < e) {
        const o = Math.min(lin(f, s, s + 5), 1 - lin(f, e - 5, e));
        return (
          <div
            style={{
              position: "absolute",
              left: 190,
              right: 190,
              bottom: 34,
              textAlign: "center",
              fontFamily: FONT,
              fontWeight: 700,
              fontSize: 31,
              lineHeight: 1.26,
              color: TEXT,
              opacity: o,
              textShadow: "0 2px 16px #000, 0 0 8px #000",
            }}
          >
            {t.lines[i].text}
          </div>
        );
      }
    }
  }
  return null;
};
