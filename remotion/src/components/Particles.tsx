import { AbsoluteFill, useCurrentFrame } from "remotion";
import React from "react";
import { MOOD_PALETTES } from "../types";

export const Particles: React.FC<{ mood: string }> = ({ mood }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;

  const particles = React.useMemo(
    () =>
      Array.from({ length: 25 }, (_, i) => ({
        x: (i * 4.3) % 100,
        y: (i * 7.1) % 100,
        size: 1 + (i % 3),
        speed: 0.2 + (i % 5) * 0.1,
        phase: i * 0.8,
      })),
    []
  );

  return (
    <AbsoluteFill style={{ overflow: "hidden", opacity: 0.6 }}>
      {particles.map((p, i) => {
        const x = p.x + Math.sin(frame * p.speed * 0.02 + p.phase) * 5;
        const y = ((p.y + frame * p.speed * 0.1) % 110) - 5;
        const opacity = 0.2 + Math.sin(frame * 0.03 + p.phase) * 0.15;

        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: `${x}%`,
              top: `${y}%`,
              width: p.size,
              height: p.size,
              borderRadius: "50%",
              backgroundColor: palette.particle,
              opacity,
              boxShadow: `0 0 ${p.size * 2}px ${palette.particle}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};
