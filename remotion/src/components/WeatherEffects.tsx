import { AbsoluteFill, useCurrentFrame } from "remotion";
import React from "react";

const RainDrop: React.FC<{ x: number; speed: number; delay: number; frame: number }> = ({
  x, speed, delay, frame,
}) => {
  const y = ((frame * speed + delay * 200) % 1200) - 100;
  return (
    <div
      style={{
        position: "absolute",
        left: `${x}%`,
        top: y,
        width: 1,
        height: 15 + speed * 3,
        background: "linear-gradient(180deg, transparent, rgba(150,180,255,0.4))",
        borderRadius: 1,
      }}
    />
  );
};

const SnowFlake: React.FC<{ x: number; speed: number; delay: number; frame: number }> = ({
  x, speed, delay, frame,
}) => {
  const y = ((frame * speed * 0.3 + delay * 300) % 1200) - 50;
  const drift = Math.sin(frame * 0.03 + delay) * 20;
  return (
    <div
      style={{
        position: "absolute",
        left: `calc(${x}% + ${drift}px)`,
        top: y,
        width: 4,
        height: 4,
        borderRadius: "50%",
        background: "rgba(220,230,255,0.6)",
        boxShadow: "0 0 4px rgba(220,230,255,0.3)",
      }}
    />
  );
};

export const WeatherEffects: React.FC<{ type: string }> = ({ type }) => {
  const frame = useCurrentFrame();

  if (type === "clear") return null;

  if (type === "rain") {
    const drops = React.useMemo(
      () =>
        Array.from({ length: 80 }, (_, i) => ({
          x: (i * 1.3) % 100,
          speed: 3 + (i % 5) * 1.5,
          delay: i * 0.7,
        })),
      []
    );

    return (
      <AbsoluteFill style={{ overflow: "hidden", opacity: 0.7 }}>
        {drops.map((drop, i) => (
          <RainDrop key={i} {...drop} frame={frame} />
        ))}
      </AbsoluteFill>
    );
  }

  if (type === "storm") {
    const drops = React.useMemo(
      () =>
        Array.from({ length: 120 }, (_, i) => ({
          x: (i * 0.9) % 100,
          speed: 5 + (i % 4) * 2,
          delay: i * 0.5,
        })),
      []
    );
    const flashOpacity = frame % 180 < 3 ? 0.3 : 0;

    return (
      <AbsoluteFill style={{ overflow: "hidden" }}>
        {drops.map((drop, i) => (
          <RainDrop key={i} {...drop} frame={frame} />
        ))}
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundColor: `rgba(200,200,255,${flashOpacity})`,
          }}
        />
      </AbsoluteFill>
    );
  }

  if (type === "fog") {
    return (
      <AbsoluteFill>
        {[0.3, 0.5, 0.7].map((y, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              top: `${y * 100}%`,
              left: `${Math.sin(frame * 0.005 + i) * 10 - 10}%`,
              width: "120%",
              height: "20%",
              background: `radial-gradient(ellipse, rgba(100,120,140,${0.08 + i * 0.03}) 0%, transparent 70%)`,
              transform: `translateX(${Math.sin(frame * 0.008 + i * 2) * 30}px)`,
            }}
          />
        ))}
      </AbsoluteFill>
    );
  }

  if (type === "snow") {
    const flakes = React.useMemo(
      () =>
        Array.from({ length: 50 }, (_, i) => ({
          x: (i * 2.1) % 100,
          speed: 1 + (i % 4),
          delay: i * 1.2,
        })),
      []
    );

    return (
      <AbsoluteFill style={{ overflow: "hidden", opacity: 0.8 }}>
        {flakes.map((flake, i) => (
          <SnowFlake key={i} {...flake} frame={frame} />
        ))}
      </AbsoluteFill>
    );
  }

  return null;
};
