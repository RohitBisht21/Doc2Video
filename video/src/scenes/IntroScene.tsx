import React from "react";
import {
  AbsoluteFill,
  spring,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
} from "remotion";
import { Scene, Brand } from "../types";

const FONT = "Arial, Helvetica, sans-serif";

export const IntroScene: React.FC<{ scene: Scene; brand: Brand }> = ({
  scene,
  brand,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, mass: 0.8 } });
  const sub = spring({
    frame: frame - 12,
    fps,
    config: { damping: 16 },
  });
  const lineW = interpolate(frame, [15, 45], [0, 420], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        fontFamily: FONT,
      }}
    >
      <div
        style={{
          transform: `scale(${pop})`,
          width: 120,
          height: 120,
          borderRadius: 32,
          background: `linear-gradient(135deg, ${brand.primary}, ${brand.accent})`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 64,
          fontWeight: 800,
          color: "white",
          marginBottom: 48,
          boxShadow: `0 24px 80px ${brand.primary}66`,
        }}
      >
        {scene.title.charAt(0)}
      </div>
      <h1
        style={{
          transform: `scale(${pop})`,
          fontSize: 130,
          fontWeight: 800,
          color: "white",
          margin: 0,
          letterSpacing: -2,
        }}
      >
        {scene.title}
      </h1>
      <div
        style={{
          width: lineW,
          height: 6,
          borderRadius: 3,
          background: `linear-gradient(90deg, ${brand.primary}, ${brand.accent})`,
          margin: "36px 0",
        }}
      />
      <p
        style={{
          opacity: Math.max(0, sub),
          transform: `translateY(${(1 - Math.max(0, sub)) * 40}px)`,
          fontSize: 52,
          color: "#C7CDEE",
          margin: 0,
          fontWeight: 500,
        }}
      >
        {scene.subtitle}
      </p>
    </AbsoluteFill>
  );
};
