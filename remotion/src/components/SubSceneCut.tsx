import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";

export const SubSceneCut: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const opacity = interpolate(
    frame,
    [0, 1, 2, Math.max(3, durationInFrames - 2), durationInFrames - 1, durationInFrames],
    [0, 0.9, 0.7, 0.7, 0.2, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000",
        opacity,
        zIndex: 100,
      }}
    />
  );
};
