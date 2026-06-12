import React from "react";
import { Composition } from "remotion";
import { Walkthrough } from "./Walkthrough";
import { WalkthroughProps } from "./types";

const defaultProps: WalkthroughProps = {
  brand: { name: "Demo", primary: "#4F46E5", accent: "#22D3EE" },
  fps: 30,
  transitionFrames: 15,
  scenes: [
    {
      type: "intro",
      title: "Demo Product",
      subtitle: "A quick walkthrough",
      narration: "Welcome.",
      audioSrc: "audio/scene_0.mp3",
      durationInFrames: 90,
      captions: [{ text: "Welcome.", startMs: 0, endMs: 800 }],
    },
  ],
};

export const Root: React.FC = () => (
  <Composition
    id="Walkthrough"
    component={Walkthrough}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={90}
    defaultProps={defaultProps}
    calculateMetadata={({ props }) => ({
      durationInFrames: props.scenes.reduce(
        (sum, s) => sum + s.durationInFrames,
        0
      ),
      fps: props.fps,
    })}
  />
);
