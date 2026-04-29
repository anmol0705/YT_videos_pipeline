import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MOOD_PALETTES } from "../types";

const SCANLINE_MOODS = new Set(["dark", "paranoia", "dread", "sinister", "surveillance"]);
const PULSE_MOODS = new Set(["tense", "dread", "paranoia", "desperate", "frantic", "action", "chaotic"]);

export const CinematicOverlay: React.FC<{ mood: string }> = ({ mood }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;

  // Heartbeat visual pulse (~72 BPM = 1 pulse per 25 frames at 30fps)
  const pulsePhase = (frame % 25) / 25;
  const pulseOpacity = PULSE_MOODS.has(mood)
    ? Math.exp(-pulsePhase * 4) * 0.12
    : 0;

  // Film grain: deterministic pattern from frame
  const grainSeed = frame * 7919;

  return (
    <AbsoluteFill style={{ zIndex: 90, pointerEvents: "none" }}>
      {/* Letterbox bars */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: "4.5%",
          background: "#000",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: "4.5%",
          background: "#000",
        }}
      />

      {/* Color grade overlay */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: palette.accent,
          opacity: 0.04,
          mixBlendMode: "overlay",
        }}
      />

      {/* Scanlines (only for dark/surveillance moods) */}
      {SCANLINE_MOODS.has(mood) && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            opacity: 0.04,
            backgroundImage: `repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.5) 2px, rgba(0,0,0,0.5) 4px)`,
          }}
        />
      )}

      {/* Film grain (deterministic pseudo-random dots) */}
      <div style={{ position: "absolute", inset: 0, opacity: 0.035 }}>
        {Array.from({ length: 40 }, (_, i) => {
          const x = ((grainSeed + i * 3571) % 1920);
          const y = ((grainSeed + i * 7127) % 1080);
          const size = 1 + ((grainSeed + i * 13) % 3);
          const brightness = 80 + ((grainSeed + i * 31) % 175);
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: size,
                height: size,
                backgroundColor: `rgb(${brightness},${brightness},${brightness})`,
                borderRadius: "50%",
              }}
            />
          );
        })}
      </div>

      {/* Heartbeat edge pulse */}
      {pulseOpacity > 0.01 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `radial-gradient(ellipse at center, transparent 50%, ${palette.accent}40 85%, rgba(0,0,0,0.6) 100%)`,
            opacity: pulseOpacity,
          }}
        />
      )}

      {/* Subtle chromatic aberration on edges for intense moods */}
      {PULSE_MOODS.has(mood) && (
        <>
          <div
            style={{
              position: "absolute",
              inset: 0,
              border: `2px solid rgba(255,0,0,0.03)`,
              transform: "translate(-1px, 0)",
            }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              border: `2px solid rgba(0,200,255,0.03)`,
              transform: "translate(1px, 0)",
            }}
          />
        </>
      )}
    </AbsoluteFill>
  );
};
