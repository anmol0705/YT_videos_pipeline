import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";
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

  if (activeIdx < 0) return null;

  const groupStart = Math.floor(activeIdx / WORDS_PER_GROUP) * WORDS_PER_GROUP;
  const groupEnd = Math.min(groupStart + WORDS_PER_GROUP, captions.length);
  const group = captions.slice(groupStart, groupEnd);

  const activeWord = captions[activeIdx];
  const wordProgress = activeWord
    ? interpolate(
        frame,
        [activeWord.startFrame, activeWord.endFrame],
        [0, 1],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      )
    : 0;

  const timeSinceStart = frame - (activeWord?.startFrame || 0);
  const impactScale = timeSinceStart < 4 ? 1.15 - timeSinceStart * 0.025 : 1.05;
  const impactGlow = timeSinceStart < 6 ? 30 + (6 - timeSinceStart) * 5 : 20;

  return (
    <AbsoluteFill style={{ zIndex: 95 }}>
      <div
        style={{
          position: "absolute",
          bottom: 70,
          left: "50%",
          transform: "translateX(-50%)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 14,
          padding: "18px 36px",
          background: "rgba(0,0,0,0.82)",
          borderRadius: 14,
          backdropFilter: "blur(10px)",
          maxWidth: "82%",
          border: `1px solid ${palette.accent}20`,
          boxShadow: `0 4px 30px rgba(0,0,0,0.5), inset 0 0 30px rgba(0,0,0,0.3)`,
        }}
      >
        {group.map((word, idx) => {
          const globalIdx = groupStart + idx;
          const isActive = globalIdx === activeIdx;
          const isPast = globalIdx < activeIdx;
          const isFuture = globalIdx > activeIdx;

          return (
            <span
              key={globalIdx}
              style={{
                fontSize: 46,
                fontFamily: "'Segoe UI', system-ui, -apple-system, sans-serif",
                fontWeight: isActive ? 900 : 600,
                color: isActive
                  ? "#ffffff"
                  : isPast
                  ? "rgba(255,255,255,0.85)"
                  : "rgba(255,255,255,0.35)",
                textShadow: isActive
                  ? `0 0 ${impactGlow}px ${palette.accent}, 0 0 ${impactGlow * 2}px ${palette.accent}80, 0 2px 4px rgba(0,0,0,0.8)`
                  : isPast
                  ? "0 1px 2px rgba(0,0,0,0.5)"
                  : "none",
                transform: isActive ? `scale(${impactScale})` : "scale(1)",
                transition: "all 0.08s ease-out",
                opacity: isFuture ? 0.35 : 1,
                display: "inline-block",
                position: "relative" as const,
              }}
            >
              {word.word}
              {isActive && (
                <span
                  style={{
                    position: "absolute" as const,
                    bottom: -4,
                    left: 0,
                    width: `${wordProgress * 100}%`,
                    height: 3,
                    backgroundColor: palette.accent,
                    borderRadius: 2,
                    boxShadow: `0 0 8px ${palette.accent}`,
                  }}
                />
              )}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
