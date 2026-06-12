import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Brand } from "./types";

/** Slow-moving gradient blobs behind every scene. */
export const Background: React.FC<{ brand: Brand }> = ({ brand }) => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          width: 1200,
          height: 1200,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${brand.primary}55, transparent 65%)`,
          left: -300 + Math.sin(t * 0.25) * 80,
          top: -400 + Math.cos(t * 0.2) * 60,
        }}
      />
      <div
        style={{
          position: "absolute",
          width: 1000,
          height: 1000,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${brand.accent}33, transparent 65%)`,
          right: -250 + Math.cos(t * 0.18) * 90,
          bottom: -350 + Math.sin(t * 0.22) * 70,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "radial-gradient(rgba(255,255,255,0.05) 1px, transparent 1px)",
          backgroundSize: "44px 44px",
        }}
      />
    </AbsoluteFill>
  );
};
