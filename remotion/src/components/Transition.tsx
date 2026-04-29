import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";

export const Transition: React.FC<{
  type: "fade" | "flash" | "glitch";
  direction?: "in" | "out";
}> = ({ type, direction = "out" }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = frame / Math.max(durationInFrames - 1, 1);

  if (type === "fade") {
    const opacity = direction === "out"
      ? interpolate(progress, [0, 1], [0, 1], { extrapolateRight: "clamp" })
      : interpolate(progress, [0, 1], [1, 0], { extrapolateRight: "clamp" });

    return (
      <AbsoluteFill
        style={{
          backgroundColor: "#000",
          opacity,
          zIndex: 100,
        }}
      />
    );
  }

  if (type === "flash") {
    const opacity = direction === "out"
      ? interpolate(progress, [0, 0.3, 1], [0, 1, 0], { extrapolateRight: "clamp" })
      : interpolate(progress, [0, 0.3, 1], [0, 1, 0], { extrapolateRight: "clamp" });

    return (
      <AbsoluteFill
        style={{
          backgroundColor: "#fff",
          opacity: opacity * 0.8,
          zIndex: 100,
        }}
      />
    );
  }

  if (type === "glitch") {
    const glitchOffset = Math.sin(frame * 2) * 10;
    const opacity = interpolate(progress, [0, 0.5, 1], [0, 0.8, 0], { extrapolateRight: "clamp" });

    return (
      <AbsoluteFill style={{ zIndex: 100, opacity }}>
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: "#f00",
            opacity: 0.1,
            transform: `translateX(${glitchOffset}px)`,
          }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: "#0ff",
            opacity: 0.1,
            transform: `translateX(${-glitchOffset}px)`,
          }}
        />
      </AbsoluteFill>
    );
  }

  return null;
};
