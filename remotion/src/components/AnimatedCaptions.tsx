import { AbsoluteFill, useCurrentFrame } from "remotion";
import React from "react";
import { MOOD_PALETTES, CaptionWord } from "../types";

function findCurrentWord(captions: CaptionWord[], frame: number): number {
  let lo = 0;
  let hi = captions.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (frame > captions[mid].endFrame) {
      lo = mid + 1;
    } else if (frame < captions[mid].startFrame) {
      hi = mid - 1;
    } else {
      return mid;
    }
  }
  // Between words — return the last spoken word
  return lo > 0 ? lo - 1 : -1;
}

export const AnimatedCaptions: React.FC<{
  captions: CaptionWord[];
  mood: string;
}> = ({ captions, mood }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;

  const WORDS_PER_GROUP = 5;

  const activeIdx = React.useMemo(
    () => findCurrentWord(captions, frame),
    [captions, frame]
  );

  // Subtle 2Hz pulse on active word — mimics heartbeat, increases urgency
  const pulse = Math.sin(frame * 0.21) * 0.5 + 0.5; // 0..1 oscillation at ~2Hz @30fps
  const activeScale = 1.08 + pulse * 0.04; // oscillates 1.08..1.12
  const activeGlowIntensity = 20 + pulse * 12; // oscillates 20px..32px blur

  if (activeIdx < 0) return null;

  const groupStart = Math.floor(activeIdx / WORDS_PER_GROUP) * WORDS_PER_GROUP;
  const groupEnd = Math.min(groupStart + WORDS_PER_GROUP, captions.length);
  const group = captions.slice(groupStart, groupEnd);

  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          bottom: 80,
          left: "50%",
          transform: "translateX(-50%)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 12,
          padding: "16px 32px",
          background: "rgba(0,0,0,0.75)",
          borderRadius: 12,
          backdropFilter: "blur(8px)",
          maxWidth: "80%",
        }}
      >
        {group.map((word, idx) => {
          const globalIdx = groupStart + idx;
          const isActive = globalIdx === activeIdx;
          const isPast = globalIdx < activeIdx;

          return (
            <span
              key={globalIdx}
              style={{
                fontSize: 42,
                fontFamily: "system-ui, -apple-system, sans-serif",
                fontWeight: isActive ? 800 : 600,
                color: isActive ? palette.accent : isPast ? "#ffffff" : "rgba(255,255,255,0.4)",
                textShadow: isActive ? `0 0 ${activeGlowIntensity}px ${palette.accent}, 0 0 ${activeGlowIntensity * 2}px ${palette.accent}60` : "none",
                transform: isActive ? `scale(${activeScale})` : "scale(1)",
                transition: "all 0.1s ease",
              }}
            >
              {word.word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
