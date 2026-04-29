import React from "react";
import { useCurrentFrame } from "remotion";
import { MOOD_PALETTES } from "../types";

const ACTION_POSES: Record<string, (frame: number) => { arms: number[]; legs: number[]; body: number }> = {
  standing: (f) => ({
    arms: [Math.sin(f * 0.03) * 3, -Math.sin(f * 0.03) * 3],
    legs: [0, 0],
    body: Math.sin(f * 0.04) * 1,
  }),
  walking: (f) => ({
    arms: [Math.sin(f * 0.15) * 25, -Math.sin(f * 0.15) * 25],
    legs: [Math.sin(f * 0.15) * 20, -Math.sin(f * 0.15) * 20],
    body: Math.sin(f * 0.15) * 2,
  }),
  running: (f) => ({
    arms: [Math.sin(f * 0.25) * 40, -Math.sin(f * 0.25) * 40],
    legs: [Math.sin(f * 0.25) * 35, -Math.sin(f * 0.25) * 35],
    body: Math.abs(Math.sin(f * 0.25)) * 5,
  }),
  sitting: (f) => ({
    arms: [Math.sin(f * 0.02) * 2 - 10, Math.sin(f * 0.02) * 2 + 10],
    legs: [-70, -70],
    body: 0,
  }),
  fighting: (f) => ({
    arms: [Math.sin(f * 0.3) * 50 + 30, -Math.sin(f * 0.3 + 1) * 40],
    legs: [Math.sin(f * 0.2) * 25, -Math.sin(f * 0.2) * 15],
    body: Math.sin(f * 0.2) * 5,
  }),
  pointing_gun: (f) => ({
    arms: [-80, Math.sin(f * 0.03) * 3 + 5],
    legs: [5, -10],
    body: Math.sin(f * 0.04) * 1,
  }),
  kneeling: (f) => ({
    arms: [Math.sin(f * 0.03) * 5 + 10, Math.sin(f * 0.03) * 5 - 10],
    legs: [-90, -45],
    body: 0,
  }),
  hiding: (f) => ({
    arms: [30, 30],
    legs: [-50, -50],
    body: Math.sin(f * 0.1) * 2,
  }),
  counting_money: (f) => ({
    arms: [Math.sin(f * 0.2) * 10 - 40, -40],
    legs: [0, 5],
    body: Math.sin(f * 0.1) * 1,
  }),
  on_phone: (f) => ({
    arms: [-60, Math.sin(f * 0.04) * 3 + 5],
    legs: [Math.sin(f * 0.05) * 3, -Math.sin(f * 0.05) * 3],
    body: Math.sin(f * 0.03) * 2,
  }),
  bleeding: (f) => ({
    arms: [30 + Math.sin(f * 0.05) * 5, 40 + Math.sin(f * 0.04) * 5],
    legs: [10, 15],
    body: Math.sin(f * 0.02) * 3 + 5,
  }),
  celebrating: (f) => ({
    arms: [-120 + Math.sin(f * 0.2) * 15, -130 + Math.sin(f * 0.2 + 1) * 15],
    legs: [Math.sin(f * 0.15) * 10, -Math.sin(f * 0.15) * 10],
    body: Math.abs(Math.sin(f * 0.15)) * 8,
  }),
  driving: (f) => ({
    arms: [-50 + Math.sin(f * 0.05) * 3, -50 - Math.sin(f * 0.05) * 3],
    legs: [-30, -30],
    body: Math.sin(f * 0.1) * 1,
  }),
  handshake: (f) => ({
    arms: [-60, Math.sin(f * 0.03) * 3 + 5],
    legs: [2, -2],
    body: Math.sin(f * 0.05) * 1,
  }),
  talking: (f) => ({
    arms: [Math.sin(f * 0.12) * 15 - 20, Math.sin(f * 0.12 + 2) * 15 + 20],
    legs: [Math.sin(f * 0.04) * 2, -Math.sin(f * 0.04) * 2],
    body: Math.sin(f * 0.08) * 2,
  }),
  smoking: (f) => ({
    arms: [-70, Math.sin(f * 0.02) * 3 + 5],
    legs: [5, -5],
    body: Math.sin(f * 0.03) * 1,
  }),
  watching: (f) => ({
    arms: [Math.sin(f * 0.02) * 2 + 5, Math.sin(f * 0.02) * 2 - 5],
    legs: [0, 0],
    body: Math.sin(f * 0.03) * 1,
  }),
  typing: (f) => ({
    arms: [Math.sin(f * 0.3) * 8 - 40, Math.sin(f * 0.3 + 1.5) * 8 - 40],
    legs: [-70, -70],
    body: Math.sin(f * 0.05) * 1,
  }),
  pacing: (f) => ({
    arms: [Math.sin(f * 0.1) * 10, -Math.sin(f * 0.1) * 10],
    legs: [Math.sin(f * 0.12) * 20, -Math.sin(f * 0.12) * 20],
    body: Math.sin(f * 0.12) * 2,
  }),
  aiming: (f) => ({
    arms: [-75, -70],
    legs: [10, -15],
    body: Math.sin(f * 0.05) * 0.5,
  }),
  crawling: (f) => ({
    arms: [Math.sin(f * 0.15) * 30 - 60, Math.sin(f * 0.15 + Math.PI) * 30 - 60],
    legs: [Math.sin(f * 0.15) * 25, Math.sin(f * 0.15 + Math.PI) * 25],
    body: 10,
  }),
  falling: (f) => ({
    arms: [-100 + Math.sin(f * 0.2) * 20, -110 + Math.sin(f * 0.2 + 1) * 20],
    legs: [30 + Math.sin(f * 0.2) * 15, 40 + Math.sin(f * 0.2 + 1) * 15],
    body: 15 + f * 0.3,
  }),
};

const ROLE_COLORS: Record<string, string> = {
  protagonist: "accent",
  antagonist: "#ff2020",
  ally: "#4090ff",
  bystander: "#666",
  authority: "#ffd700",
};

const StickmanFace: React.FC<{
  expression: string;
  cx: number;
  cy: number;
  radius: number;
  scale: number;
  color: string;
  frame: number;
}> = ({ expression, cx, cy, radius, scale, color, frame }) => {
  const eyeY = cy - radius * 0.15;
  const eyeSpread = radius * 0.35;
  const mouthY = cy + radius * 0.4;
  const eyeDrift = Math.sin(frame * 0.02) * 1.5;

  const eyeL = cx - eyeSpread + eyeDrift;
  const eyeR = cx + eyeSpread + eyeDrift;

  let eyes: React.ReactNode = null;
  let eyebrows: React.ReactNode = null;
  let mouth: React.ReactNode = null;

  const eyeSize = 3 * scale;
  const browLen = radius * 0.25;
  const browY = eyeY - radius * 0.25;

  switch (expression) {
    case "angry":
      eyes = (
        <>
          <ellipse cx={eyeL} cy={eyeY} rx={eyeSize} ry={eyeSize * 0.6} fill={color} />
          <ellipse cx={eyeR} cy={eyeY} rx={eyeSize} ry={eyeSize * 0.6} fill={color} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY + 3} x2={eyeL + browLen} y2={browY - 4} stroke={color} strokeWidth={2.5 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY - 4} x2={eyeR + browLen} y2={browY + 3} stroke={color} strokeWidth={2.5 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <path d={`M ${cx - radius * 0.25} ${mouthY + 2} Q ${cx} ${mouthY - 4} ${cx + radius * 0.25} ${mouthY + 2}`} stroke={color} strokeWidth={2 * scale} fill="none" strokeLinecap="round" />
      );
      break;

    case "shocked":
      eyes = (
        <>
          <circle cx={eyeL} cy={eyeY} r={eyeSize * 1.5} fill="none" stroke={color} strokeWidth={2 * scale} />
          <circle cx={eyeR} cy={eyeY} r={eyeSize * 1.5} fill="none" stroke={color} strokeWidth={2 * scale} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY - 2} x2={eyeL + browLen} y2={browY + 2} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY + 2} x2={eyeR + browLen} y2={browY - 2} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <ellipse cx={cx} cy={mouthY + 3} rx={radius * 0.12} ry={radius * 0.18} fill="none" stroke={color} strokeWidth={2 * scale} />
      );
      break;

    case "fearful":
      eyes = (
        <>
          <circle cx={eyeL} cy={eyeY} r={eyeSize * 1.3} fill="none" stroke={color} strokeWidth={2 * scale} />
          <circle cx={eyeL} cy={eyeY} r={eyeSize * 0.5} fill={color} />
          <circle cx={eyeR} cy={eyeY} r={eyeSize * 1.3} fill="none" stroke={color} strokeWidth={2 * scale} />
          <circle cx={eyeR} cy={eyeY} r={eyeSize * 0.5} fill={color} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY - 3} x2={eyeL + browLen} y2={browY + 2} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY + 2} x2={eyeR + browLen} y2={browY - 3} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <path d={`M ${cx - radius * 0.2} ${mouthY + 3} Q ${cx - radius * 0.1} ${mouthY + 1} ${cx} ${mouthY + 4} Q ${cx + radius * 0.1} ${mouthY + 1} ${cx + radius * 0.2} ${mouthY + 3}`} stroke={color} strokeWidth={1.5 * scale} fill="none" />
      );
      break;

    case "sinister":
      eyes = (
        <>
          <ellipse cx={eyeL} cy={eyeY} rx={eyeSize} ry={eyeSize * 0.5} fill={color} />
          <ellipse cx={eyeR} cy={eyeY} rx={eyeSize} ry={eyeSize * 0.5} fill={color} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY + 1} x2={eyeL + browLen} y2={browY - 5} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY - 3} x2={eyeR + browLen} y2={browY + 2} stroke={color} strokeWidth={2 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <path d={`M ${cx - radius * 0.22} ${mouthY + 2} Q ${cx - radius * 0.05} ${mouthY - 3} ${cx + radius * 0.22} ${mouthY - 2}`} stroke={color} strokeWidth={2 * scale} fill="none" strokeLinecap="round" />
      );
      break;

    case "sad":
      eyes = (
        <>
          <circle cx={eyeL} cy={eyeY + 1} r={eyeSize * 0.8} fill={color} />
          <circle cx={eyeR} cy={eyeY + 1} r={eyeSize * 0.8} fill={color} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY - 3} x2={eyeL + browLen} y2={browY} stroke={color} strokeWidth={1.8 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY} x2={eyeR + browLen} y2={browY - 3} stroke={color} strokeWidth={1.8 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <path d={`M ${cx - radius * 0.2} ${mouthY + 4} Q ${cx} ${mouthY} ${cx + radius * 0.2} ${mouthY + 4}`} stroke={color} strokeWidth={2 * scale} fill="none" strokeLinecap="round" />
      );
      break;

    case "determined":
      eyes = (
        <>
          <ellipse cx={eyeL} cy={eyeY} rx={eyeSize * 0.9} ry={eyeSize * 0.7} fill={color} />
          <ellipse cx={eyeR} cy={eyeY} rx={eyeSize * 0.9} ry={eyeSize * 0.7} fill={color} />
        </>
      );
      eyebrows = (
        <>
          <line x1={eyeL - browLen} y1={browY} x2={eyeL + browLen} y2={browY - 2} stroke={color} strokeWidth={2.5 * scale} strokeLinecap="round" />
          <line x1={eyeR - browLen} y1={browY - 2} x2={eyeR + browLen} y2={browY} stroke={color} strokeWidth={2.5 * scale} strokeLinecap="round" />
        </>
      );
      mouth = (
        <line x1={cx - radius * 0.2} y1={mouthY + 2} x2={cx + radius * 0.2} y2={mouthY + 2} stroke={color} strokeWidth={2.5 * scale} strokeLinecap="round" />
      );
      break;

    case "happy":
      eyes = (
        <>
          <circle cx={eyeL} cy={eyeY} r={eyeSize} fill={color} />
          <circle cx={eyeR} cy={eyeY} r={eyeSize} fill={color} />
        </>
      );
      mouth = (
        <path d={`M ${cx - radius * 0.22} ${mouthY} Q ${cx} ${mouthY + 7} ${cx + radius * 0.22} ${mouthY}`} stroke={color} strokeWidth={2 * scale} fill="none" strokeLinecap="round" />
      );
      break;

    default: // neutral
      eyes = (
        <>
          <circle cx={eyeL} cy={eyeY} r={eyeSize * 0.9} fill={color} />
          <circle cx={eyeR} cy={eyeY} r={eyeSize * 0.9} fill={color} />
        </>
      );
      mouth = (
        <line x1={cx - radius * 0.15} y1={mouthY + 2} x2={cx + radius * 0.15} y2={mouthY + 2} stroke={color} strokeWidth={1.5 * scale} strokeLinecap="round" />
      );
      break;
  }

  return (
    <>
      {eyes}
      {eyebrows}
      {mouth}
    </>
  );
};

export const StickmanCharacter: React.FC<{
  role: string;
  action: string;
  x: number;
  y: number;
  mood: string;
  expression?: string;
}> = ({ role, action, x, y, mood, expression = "neutral" }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;

  const color = role === "protagonist" ? palette.accent : (ROLE_COLORS[role] || "#888");
  const pose = (ACTION_POSES[action] || ACTION_POSES.standing)(frame);

  const scale = role === "protagonist" ? 1.2 : 0.9;
  const headRadius = 18 * scale;
  const bodyLength = 55 * scale;
  const armLength = 40 * scale;
  const legLength = 45 * scale;

  const cx = x * 1920;
  const cy = y * 1080;
  const bodyOffsetY = pose.body;

  const headCy = cy - bodyLength - headRadius + bodyOffsetY;
  const shoulderY = cy - bodyLength * 0.8 + bodyOffsetY;
  const hipY = cy + bodyOffsetY;

  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <svg width="1920" height="1080" style={{ position: "absolute" }}>
        {/* Glow effect for protagonist */}
        {role === "protagonist" && (
          <circle
            cx={cx}
            cy={headCy}
            r={headRadius * 3}
            fill="none"
            stroke={color}
            strokeWidth={1}
            opacity={0.15 + Math.sin(frame * 0.05) * 0.05}
          />
        )}

        {/* Head outline */}
        <circle
          cx={cx}
          cy={headCy}
          r={headRadius}
          fill="none"
          stroke={color}
          strokeWidth={3 * scale}
        />

        {/* Facial expression */}
        <StickmanFace
          expression={expression}
          cx={cx}
          cy={headCy}
          radius={headRadius}
          scale={scale}
          color={color}
          frame={frame}
        />

        {/* Body */}
        <line
          x1={cx}
          y1={headCy + headRadius}
          x2={cx}
          y2={hipY}
          stroke={color}
          strokeWidth={3 * scale}
          strokeLinecap="round"
        />

        {/* Left arm */}
        <line
          x1={cx}
          y1={shoulderY}
          x2={cx + Math.sin((pose.arms[0] * Math.PI) / 180) * armLength}
          y2={shoulderY + Math.cos((pose.arms[0] * Math.PI) / 180) * armLength}
          stroke={color}
          strokeWidth={2.5 * scale}
          strokeLinecap="round"
        />

        {/* Right arm */}
        <line
          x1={cx}
          y1={shoulderY}
          x2={cx - Math.sin((pose.arms[1] * Math.PI) / 180) * armLength}
          y2={shoulderY + Math.cos((pose.arms[1] * Math.PI) / 180) * armLength}
          stroke={color}
          strokeWidth={2.5 * scale}
          strokeLinecap="round"
        />

        {/* Left leg */}
        <line
          x1={cx}
          y1={hipY}
          x2={cx + Math.sin((pose.legs[0] * Math.PI) / 180) * legLength}
          y2={hipY + Math.cos((pose.legs[0] * Math.PI) / 180) * legLength}
          stroke={color}
          strokeWidth={2.5 * scale}
          strokeLinecap="round"
        />

        {/* Right leg */}
        <line
          x1={cx}
          y1={hipY}
          x2={cx - Math.sin((pose.legs[1] * Math.PI) / 180) * legLength}
          y2={hipY + Math.cos((pose.legs[1] * Math.PI) / 180) * legLength}
          stroke={color}
          strokeWidth={2.5 * scale}
          strokeLinecap="round"
        />

        {/* Shadow */}
        <ellipse
          cx={cx}
          cy={cy + legLength + 5}
          rx={20 * scale}
          ry={5 * scale}
          fill={color}
          opacity={0.2}
        />
      </svg>
    </div>
  );
};
