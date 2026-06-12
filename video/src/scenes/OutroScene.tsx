import React from "react";
import {
  AbsoluteFill,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Scene, Brand } from "../types";

const FONT = "Arial, Helvetica, sans-serif";

export const OutroScene: React.FC<{ scene: Scene; brand: Brand }> = ({
  scene,
  brand,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13 } });
  const tag = spring({ frame: frame - 15, fps, config: { damping: 16 } });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT,
      }}
    >
      <h1
        style={{
          transform: `scale(${pop})`,
          fontSize: 120,
          fontWeight: 800,
          color: "white",
          margin: 0,
        }}
      >
        {scene.title}
      </h1>
      <div
        style={{
          opacity: Math.max(0, tag),
          transform: `translateY(${(1 - Math.max(0, tag)) * 40}px)`,
          marginTop: 48,
          padding: "22px 64px",
          borderRadius: 60,
          background: `linear-gradient(90deg, ${brand.primary}, ${brand.accent})`,
          color: "white",
          fontSize: 50,
          fontWeight: 700,
          boxShadow: `0 20px 70px ${brand.primary}77`,
        }}
      >
        {scene.tagline}
      </div>
    </AbsoluteFill>
  );
};
