import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Caption, Brand } from "./types";

export const Captions: React.FC<{ captions: Caption[]; brand: Brand }> = ({
  captions,
  brand,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const active = captions.find((c) => ms >= c.startMs && ms <= c.endMs + 150);
  if (!active) return null;
  return (
    <div
      style={{
        position: "absolute",
        bottom: 64,
        width: "100%",
        display: "flex",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          maxWidth: "75%",
          background: "rgba(10, 12, 28, 0.82)",
          border: `2px solid ${brand.accent}44`,
          borderRadius: 16,
          padding: "16px 36px",
          fontFamily: "Arial, Helvetica, sans-serif",
          fontSize: 42,
          fontWeight: 600,
          color: "#F4F6FF",
          textAlign: "center",
          lineHeight: 1.25,
        }}
      >
        {active.text}
      </div>
    </div>
  );
};
