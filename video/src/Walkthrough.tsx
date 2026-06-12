import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
} from "remotion";
import { WalkthroughProps, Scene } from "./types";
import { IntroScene } from "./scenes/IntroScene";
import { FeatureScene } from "./scenes/FeatureScene";
import { OutroScene } from "./scenes/OutroScene";
import { Captions } from "./Captions";
import { Background } from "./Background";

const SceneBody: React.FC<{
  scene: Scene;
  index: number;
  brand: WalkthroughProps["brand"];
}> = ({ scene, index, brand }) => {
  if (scene.type === "intro") return <IntroScene scene={scene} brand={brand} />;
  if (scene.type === "outro") return <OutroScene scene={scene} brand={brand} />;
  return <FeatureScene scene={scene} brand={brand} index={index} />;
};

const SceneWrapper: React.FC<{
  scene: Scene;
  index: number;
  brand: WalkthroughProps["brand"];
  transitionFrames: number;
  isFirst: boolean;
  isLast: boolean;
}> = ({ scene, index, brand, transitionFrames, isFirst, isLast }) => {
  const frame = useCurrentFrame();
  const fadeIn = isFirst
    ? 1
    : interpolate(frame, [0, transitionFrames], [0, 1], {
        extrapolateRight: "clamp",
      });
  const fadeOut = isLast
    ? 1
    : interpolate(
        frame,
        [scene.durationInFrames - transitionFrames, scene.durationInFrames],
        [1, 0],
        { extrapolateLeft: "clamp" }
      );
  return (
    <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut) }}>
      <SceneBody scene={scene} index={index} brand={brand} />
      <Captions captions={scene.captions} brand={brand} />
    </AbsoluteFill>
  );
};

const ProgressBar: React.FC<{ brand: WalkthroughProps["brand"] }> = ({
  brand,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <div
      style={{
        position: "absolute",
        bottom: 0,
        left: 0,
        height: 10,
        width: `${(frame / durationInFrames) * 100}%`,
        background: `linear-gradient(90deg, ${brand.primary}, ${brand.accent})`,
      }}
    />
  );
};

export const Walkthrough: React.FC<WalkthroughProps> = ({
  brand,
  scenes,
  musicSrc,
  transitionFrames,
}) => {
  useVideoConfig();
  let from = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B1020" }}>
      <Background brand={brand} />
      {musicSrc ? (
        <Audio loop src={staticFile(musicSrc)} volume={0.09} />
      ) : null}
      {scenes.map((scene, i) => {
        const seq = (
          <Sequence
            key={i}
            from={from}
            durationInFrames={scene.durationInFrames}
          >
            <Audio src={staticFile(scene.audioSrc)} />
            <SceneWrapper
              scene={scene}
              index={i}
              brand={brand}
              transitionFrames={transitionFrames}
              isFirst={i === 0}
              isLast={i === scenes.length - 1}
            />
          </Sequence>
        );
        from += scene.durationInFrames;
        return seq;
      })}
      <ProgressBar brand={brand} />
    </AbsoluteFill>
  );
};
