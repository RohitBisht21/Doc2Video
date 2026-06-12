import React from "react";
import {
  AbsoluteFill,
  Img,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Scene, Brand } from "../types";

const FONT = "Arial, Helvetica, sans-serif";

export const FeatureScene: React.FC<{
  scene: Scene;
  brand: Brand;
  index: number;
}> = ({ scene, brand, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const slide = spring({ frame, fps, config: { damping: 15 } });
  const bullets = scene.bullets ?? [];
  const flip = index % 2 === 0;
  const hasImage = Boolean(scene.image);

  const textBlock = (
    <div style={{ width: hasImage ? "55%" : "100%" }}>
      <div
        style={{
          transform: `scale(${slide})`,
          width: 88,
          height: 88,
          borderRadius: "50%",
          border: `4px solid ${brand.accent}`,
          color: brand.accent,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 44,
          fontWeight: 800,
          marginBottom: 36,
        }}
      >
        {String(index).padStart(2, "0")}
      </div>
      <h2
        style={{
          transform: `translateX(${(1 - slide) * (flip ? -120 : 120)}px)`,
          opacity: slide,
          fontSize: hasImage ? 80 : 92,
          fontWeight: 800,
          color: "white",
          margin: 0,
          letterSpacing: -1.5,
          lineHeight: 1.05,
        }}
      >
        {scene.title}
      </h2>
      <div
        style={{
          marginTop: 64,
          display: "flex",
          flexDirection: "column",
          gap: 36,
        }}
      >
        {bullets.map((b, i) => {
          const s = spring({
            frame: frame - 14 - i * 11,
            fps,
            config: { damping: 14 },
          });
          const v = Math.max(0, s);
          return (
            <div
              key={i}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 28,
                opacity: v,
                transform: `translateX(${(1 - v) * 80}px)`,
              }}
            >
              <div
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: 14,
                  background: `linear-gradient(135deg, ${brand.primary}, ${brand.accent})`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "white",
                  fontSize: 30,
                  fontWeight: 800,
                  flexShrink: 0,
                }}
              >
                ✓
              </div>
              <span
                style={{
                  fontSize: hasImage ? 46 : 54,
                  color: "#E7EAFD",
                  fontWeight: 600,
                }}
              >
                {b}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );

  const imagePanel = hasImage ? (
    <div
      style={{
        width: "40%",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          transform: `rotate(${flip ? 3 : -3}deg) translateY(${
            (1 - slide) * 200
          }px)`,
          opacity: slide,
          borderRadius: 28,
          overflow: "hidden",
          border: `1px solid ${brand.accent}55`,
          boxShadow: `0 30px 90px rgba(0,0,0,0.55), 0 0 60px ${brand.primary}33`,
          maxWidth: "100%",
        }}
      >
        <Img
          src={staticFile(scene.image!)}
          style={{ width: "100%", display: "block" }}
        />
      </div>
    </div>
  ) : (
    <div
      style={{
        position: "absolute",
        [flip ? "right" : "left"]: -140,
        top: 200,
        width: 480,
        height: 680,
        borderRadius: 40,
        background: `linear-gradient(160deg, ${brand.primary}22, ${brand.accent}11)`,
        border: `1px solid ${brand.accent}33`,
        transform: `rotate(${flip ? 8 : -8}deg) translateX(${
          (1 - slide) * (flip ? 300 : -300)
        }px)`,
      }}
    />
  );

  return (
    <AbsoluteFill
      style={{
        fontFamily: FONT,
        padding: "110px 140px",
        flexDirection: "row",
        gap: 60,
        alignItems: "flex-start",
      }}
    >
      {flip || !hasImage ? (
        <>
          {textBlock}
          {imagePanel}
        </>
      ) : (
        <>
          {imagePanel}
          {textBlock}
        </>
      )}
    </AbsoluteFill>
  );
};
