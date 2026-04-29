import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";
import { MOOD_PALETTES } from "../types";

export const ChapterTitleCard: React.FC<{
  title: string;
  chapterNumber: number;
  mood: string;
}> = ({ title, chapterNumber, mood }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;

  const titleOpacity = interpolate(frame, [10, 30], [0, 1], { extrapolateRight: "clamp" });
  const titleY = spring({ frame: frame - 10, fps, config: { damping: 15, stiffness: 80 } });

  const lineWidth = interpolate(frame, [5, 45], [0, 600], { extrapolateRight: "clamp" });

  const chapterOpacity = interpolate(frame, [0, 15], [0, 0.7], { extrapolateRight: "clamp" });

  const fadeOut = interpolate(frame, [70, 90], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#000",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        opacity: fadeOut,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
        }}
      >
        <div
          style={{
            fontSize: 24,
            color: palette.accent,
            opacity: chapterOpacity,
            letterSpacing: 8,
            textTransform: "uppercase",
            fontFamily: "system-ui, sans-serif",
            fontWeight: 300,
          }}
        >
          Chapter {chapterNumber}
        </div>

        <div
          style={{
            width: lineWidth,
            height: 2,
            backgroundColor: palette.accent,
            boxShadow: `0 0 20px ${palette.accent}`,
          }}
        />

        <div
          style={{
            fontSize: 52,
            color: "#fff",
            opacity: titleOpacity,
            transform: `translateY(${(1 - titleY) * 30}px)`,
            fontFamily: "system-ui, sans-serif",
            fontWeight: 700,
            textAlign: "center",
            maxWidth: 1200,
            lineHeight: 1.3,
            textShadow: `0 0 40px ${palette.accent}40`,
          }}
        >
          {title}
        </div>

        <div
          style={{
            width: lineWidth * 0.6,
            height: 1,
            backgroundColor: palette.accent,
            opacity: 0.5,
            marginTop: 10,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
