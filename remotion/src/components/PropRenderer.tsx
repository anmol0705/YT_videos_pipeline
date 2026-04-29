import React from "react";
import { useCurrentFrame } from "remotion";
import { MOOD_PALETTES, CharacterData } from "../types";

const PROP_SVGS: Record<string, (x: number, y: number, scale: number, color: string) => React.ReactNode> = {
  gun: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={28 * s} height={10 * s} rx={2} fill={c} opacity={0.8} />
      <rect x={x + 4 * s} y={y + 8 * s} width={8 * s} height={14 * s} rx={2} fill={c} opacity={0.7} />
      <rect x={x + 24 * s} y={y + 2 * s} width={12 * s} height={6 * s} rx={1} fill={c} opacity={0.9} />
    </g>
  ),
  knife: (x, y, s, c) => (
    <g>
      <polygon points={`${x},${y} ${x + 5 * s},${y - 22 * s} ${x + 10 * s},${y}`} fill={c} opacity={0.8} />
      <rect x={x + 2 * s} y={y} width={6 * s} height={10 * s} rx={1} fill={c} opacity={0.6} />
    </g>
  ),
  badge: (x, y, s, c) => (
    <g>
      <polygon points={`${x},${y - 8 * s} ${x + 6 * s},${y - 14 * s} ${x + 12 * s},${y - 8 * s} ${x + 12 * s},${y + 4 * s} ${x + 6 * s},${y + 10 * s} ${x},${y + 4 * s}`} fill="none" stroke={c} strokeWidth={2 * s} />
      <circle cx={x + 6 * s} cy={y} r={3 * s} fill={c} opacity={0.6} />
    </g>
  ),
  phone: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={12 * s} height={22 * s} rx={3 * s} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <rect x={x + 2 * s} y={y + 3 * s} width={8 * s} height={14 * s} fill={c} opacity={0.3} />
    </g>
  ),
  envelope: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={28 * s} height={18 * s} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <polyline points={`${x},${y} ${x + 14 * s},${y + 10 * s} ${x + 28 * s},${y}`} fill="none" stroke={c} strokeWidth={1.5 * s} />
    </g>
  ),
  briefcase_money: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={30 * s} height={20 * s} rx={2} fill="none" stroke={c} strokeWidth={2 * s} />
      <line x1={x + 10 * s} y1={y - 4 * s} x2={x + 20 * s} y2={y - 4 * s} stroke={c} strokeWidth={2 * s} strokeLinecap="round" />
      <text x={x + 15 * s} y={y + 14 * s} textAnchor="middle" fontSize={12 * s} fill={c} fontWeight="bold">$</text>
    </g>
  ),
  handcuffs: (x, y, s, c) => (
    <g>
      <circle cx={x} cy={y} r={7 * s} fill="none" stroke={c} strokeWidth={2 * s} />
      <circle cx={x + 16 * s} cy={y} r={7 * s} fill="none" stroke={c} strokeWidth={2 * s} />
      <line x1={x + 7 * s} y1={y} x2={x + 9 * s} y2={y} stroke={c} strokeWidth={2.5 * s} />
    </g>
  ),
  documents: (x, y, s, c) => (
    <g>
      <rect x={x + 3 * s} y={y + 2 * s} width={20 * s} height={26 * s} fill={c} opacity={0.15} stroke={c} strokeWidth={1 * s} />
      <rect x={x} y={y} width={20 * s} height={26 * s} fill={c} opacity={0.1} stroke={c} strokeWidth={1.5 * s} />
      <line x1={x + 4 * s} y1={y + 6 * s} x2={x + 16 * s} y2={y + 6 * s} stroke={c} strokeWidth={1 * s} opacity={0.5} />
      <line x1={x + 4 * s} y1={y + 11 * s} x2={x + 14 * s} y2={y + 11 * s} stroke={c} strokeWidth={1 * s} opacity={0.5} />
      <line x1={x + 4 * s} y1={y + 16 * s} x2={x + 12 * s} y2={y + 16 * s} stroke={c} strokeWidth={1 * s} opacity={0.5} />
    </g>
  ),
  laptop: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={30 * s} height={20 * s} rx={2} fill={c} opacity={0.15} stroke={c} strokeWidth={1.5 * s} />
      <rect x={x - 3 * s} y={y + 20 * s} width={36 * s} height={3 * s} rx={1} fill={c} opacity={0.5} />
    </g>
  ),
  cigarette: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={20 * s} height={3 * s} fill={c} opacity={0.7} />
      <circle cx={x + 20 * s} cy={y + 1.5 * s} r={2 * s} fill="#ff6600" opacity={0.9} />
    </g>
  ),
  suitcase: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={26 * s} height={18 * s} rx={3} fill="none" stroke={c} strokeWidth={2 * s} />
      <line x1={x + 9 * s} y1={y - 4 * s} x2={x + 17 * s} y2={y - 4 * s} stroke={c} strokeWidth={2 * s} strokeLinecap="round" />
      <line x1={x} y1={y + 9 * s} x2={x + 26 * s} y2={y + 9 * s} stroke={c} strokeWidth={1 * s} opacity={0.4} />
    </g>
  ),
  radio: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={12 * s} height={28 * s} rx={2} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <line x1={x + 6 * s} y1={y - 10 * s} x2={x + 6 * s} y2={y} stroke={c} strokeWidth={1.5 * s} />
      <circle cx={x + 6 * s} cy={y + 20 * s} r={4 * s} fill="none" stroke={c} strokeWidth={1 * s} />
    </g>
  ),
  car_keys: (x, y, s, c) => (
    <g>
      <circle cx={x} cy={y} r={6 * s} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <rect x={x + 5 * s} y={y - 2 * s} width={16 * s} height={4 * s} rx={1} fill={c} opacity={0.7} />
      <rect x={x + 18 * s} y={y - 4 * s} width={3 * s} height={8 * s} fill={c} opacity={0.5} />
    </g>
  ),
  binoculars: (x, y, s, c) => (
    <g>
      <circle cx={x} cy={y} r={8 * s} fill="none" stroke={c} strokeWidth={2 * s} />
      <circle cx={x + 18 * s} cy={y} r={8 * s} fill="none" stroke={c} strokeWidth={2 * s} />
      <rect x={x + 6 * s} y={y - 3 * s} width={6 * s} height={6 * s} fill={c} opacity={0.4} />
    </g>
  ),
  passport: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={16 * s} height={22 * s} rx={2} fill={c} opacity={0.2} stroke={c} strokeWidth={1.5 * s} />
      <circle cx={x + 8 * s} cy={y + 9 * s} r={4 * s} fill="none" stroke={c} strokeWidth={1 * s} opacity={0.6} />
      <line x1={x + 4 * s} y1={y + 17 * s} x2={x + 12 * s} y2={y + 17 * s} stroke={c} strokeWidth={1 * s} opacity={0.4} />
    </g>
  ),
  camera: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={26 * s} height={16 * s} rx={3} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <circle cx={x + 13 * s} cy={y + 8 * s} r={5 * s} fill="none" stroke={c} strokeWidth={1.5 * s} />
      <rect x={x + 8 * s} y={y - 4 * s} width={10 * s} height={5 * s} rx={1} fill={c} opacity={0.4} />
    </g>
  ),
  bottle: (x, y, s, c) => (
    <g>
      <rect x={x + 3 * s} y={y - 8 * s} width={6 * s} height={10 * s} rx={1} fill={c} opacity={0.4} />
      <rect x={x} y={y + 2 * s} width={12 * s} height={20 * s} rx={3} fill={c} opacity={0.2} stroke={c} strokeWidth={1.5 * s} />
    </g>
  ),
  newspaper: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={24 * s} height={30 * s} fill={c} opacity={0.1} stroke={c} strokeWidth={1 * s} />
      <line x1={x + 4 * s} y1={y + 5 * s} x2={x + 20 * s} y2={y + 5 * s} stroke={c} strokeWidth={1.5 * s} opacity={0.6} />
      <line x1={x + 4 * s} y1={y + 10 * s} x2={x + 18 * s} y2={y + 10 * s} stroke={c} strokeWidth={0.8 * s} opacity={0.3} />
      <line x1={x + 4 * s} y1={y + 14 * s} x2={x + 16 * s} y2={y + 14 * s} stroke={c} strokeWidth={0.8 * s} opacity={0.3} />
    </g>
  ),
  flashlight: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={8 * s} height={22 * s} rx={2} fill={c} opacity={0.5} />
      <polygon points={`${x - 4 * s},${y - 12 * s} ${x + 4 * s},${y} ${x + 12 * s},${y} ${x + 16 * s},${y - 12 * s}`} fill={c} opacity={0.2} />
    </g>
  ),
  drugs_package: (x, y, s, c) => (
    <g>
      <rect x={x} y={y} width={22 * s} height={16 * s} rx={1} fill={c} opacity={0.15} stroke={c} strokeWidth={1.5 * s} />
      <line x1={x} y1={y + 8 * s} x2={x + 22 * s} y2={y + 8 * s} stroke={c} strokeWidth={1 * s} opacity={0.3} strokeDasharray={`${4 * s} ${3 * s}`} />
    </g>
  ),
};

const ACTION_PROP_PLACEMENT: Record<string, string> = {
  pointing_gun: "gun",
  aiming: "gun",
  on_phone: "phone",
  counting_money: "briefcase_money",
  smoking: "cigarette",
};

export const PropRenderer: React.FC<{
  props: string[];
  characters: CharacterData[];
  mood: string;
}> = ({ props, characters, mood }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;
  const color = palette.accent;

  const bob = Math.sin(frame * 0.04) * 2;

  const renderedProps: React.ReactNode[] = [];
  const usedProps = new Set<string>();

  characters.forEach((char, idx) => {
    const actionProp = ACTION_PROP_PLACEMENT[char.action];
    if (actionProp && props.includes(actionProp)) {
      usedProps.add(actionProp);
      const propX = char.x * 1920 + (idx === 0 ? 50 : -50);
      const propY = char.y * 1080 - 40 + bob;
      const renderer = PROP_SVGS[actionProp];
      if (renderer) {
        renderedProps.push(
          <g key={`action-${idx}-${actionProp}`} opacity={0.85}>
            {renderer(propX, propY, 1.2, color)}
          </g>
        );
      }
    }
  });

  const envProps = props.filter(p => !usedProps.has(p));
  const spacing = envProps.length > 0 ? 1920 / (envProps.length + 1) : 0;

  envProps.forEach((prop, idx) => {
    const renderer = PROP_SVGS[prop];
    if (!renderer) return;

    const propX = spacing * (idx + 1) - 15;
    const propY = 1080 * 0.78 + bob * (idx % 2 === 0 ? 1 : -1);
    renderedProps.push(
      <g key={`env-${idx}-${prop}`} opacity={0.6}>
        {renderer(propX, propY, 1.0, color)}
      </g>
    );
  });

  if (renderedProps.length === 0) return null;

  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <svg width="1920" height="1080" style={{ position: "absolute" }}>
        {renderedProps}
      </svg>
    </div>
  );
};
