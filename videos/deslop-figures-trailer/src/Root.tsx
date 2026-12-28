import React from "react";
import { Composition } from "remotion";
import { TOTAL_FRAMES } from "./timeline";
import { Trailer } from "./Video";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="DeslopFiguresTrailer"
    component={Trailer}
    durationInFrames={TOTAL_FRAMES}
    fps={30}
    width={1920}
    height={1080}
  />
);
