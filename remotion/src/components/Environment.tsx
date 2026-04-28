import { AbsoluteFill, useCurrentFrame, interpolate } from "remotion";
import { MOOD_PALETTES } from "../types";

const ENV_CONFIGS: Record<string, { ground: number; elements: string[] }> = {
  warehouse: { ground: 0.75, elements: ["crates", "pillars", "ceiling_lights"] },
  street: { ground: 0.8, elements: ["buildings", "streetlights", "road"] },
  prison: { ground: 0.8, elements: ["bars", "concrete", "overhead_light"] },
  mansion: { ground: 0.75, elements: ["chandelier", "pillars", "stairs"] },
  bar: { ground: 0.8, elements: ["counter", "bottles", "dim_lights"] },
  alley: { ground: 0.8, elements: ["walls", "dumpster", "fire_escape"] },
  rooftop: { ground: 0.85, elements: ["skyline", "edge", "antenna"] },
  car_interior: { ground: 0.7, elements: ["dashboard", "mirror", "steering"] },
  interrogation_room: { ground: 0.8, elements: ["table", "lamp", "mirror_wall"] },
  desert: { ground: 0.85, elements: ["dunes", "cactus", "sun"] },
  office: { ground: 0.8, elements: ["desk", "computer", "blinds"] },
  hospital: { ground: 0.8, elements: ["bed", "monitor", "curtain"] },
  apartment: { ground: 0.8, elements: ["window", "couch", "lamp"] },
  jungle: { ground: 0.85, elements: ["trees", "vines", "canopy"] },
  docks: { ground: 0.82, elements: ["containers", "crane", "water"] },
  courtroom: { ground: 0.78, elements: ["bench", "gavel", "flag"] },
  border_crossing: { ground: 0.82, elements: ["booth", "barrier", "fence"] },
  airport: { ground: 0.8, elements: ["terminal", "conveyor", "signs"] },
  hotel_room: { ground: 0.8, elements: ["bed", "window", "lamp"] },
  underground_tunnel: { ground: 0.82, elements: ["pipes", "lights", "tracks"] },
  parking_garage: { ground: 0.82, elements: ["pillars", "cars", "ramp"] },
  yacht: { ground: 0.75, elements: ["deck", "railing", "ocean"] },
  cemetery: { ground: 0.85, elements: ["graves", "tree", "fog"] },
  train: { ground: 0.78, elements: ["seats", "window", "aisle"] },
  nightclub: { ground: 0.8, elements: ["stage", "lights", "bar"] },
  church: { ground: 0.75, elements: ["pews", "altar", "stained_glass"] },
  lab: { ground: 0.8, elements: ["equipment", "screens", "tubes"] },
  bunker: { ground: 0.8, elements: ["concrete", "maps", "radio"] },
  penthouse: { ground: 0.78, elements: ["cityview", "glass", "luxury"] },
  market: { ground: 0.82, elements: ["stalls", "crowd", "lights"] },
};

const TIME_GRADIENTS: Record<string, string[]> = {
  dawn: ["#1a0a2e", "#2d1b4e", "#4a2070"],
  morning: ["#1e2a3a", "#2a3a4a", "#3a4a5a"],
  noon: ["#1a2030", "#2a3040", "#3a4050"],
  dusk: ["#2d1020", "#3d1a2a", "#1a1030"],
  night: ["#050510", "#0a0a1a", "#0f0f24"],
  midnight: ["#020208", "#050510", "#080818"],
};

export const Environment: React.FC<{
  type: string;
  timeOfDay: string;
  mood: string;
}> = ({ type, timeOfDay, mood }) => {
  const frame = useCurrentFrame();
  const palette = MOOD_PALETTES[mood] || MOOD_PALETTES.tense;
  const envConfig = ENV_CONFIGS[type] || ENV_CONFIGS.street;
  const timeColors = TIME_GRADIENTS[timeOfDay] || TIME_GRADIENTS.night;

  const breathe = Math.sin(frame * 0.02) * 0.03;

  return (
    <AbsoluteFill>
      {/* Sky gradient */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `linear-gradient(180deg, ${timeColors[0]} 0%, ${timeColors[1]} 50%, ${timeColors[2]} 100%)`,
          opacity: 0.9 + breathe,
        }}
      />

      {/* Ground plane */}
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: `${(1 - envConfig.ground) * 100 + 5}%`,
          background: `linear-gradient(180deg, ${palette.secondary} 0%, #000 100%)`,
          borderTop: `1px solid ${palette.accent}20`,
        }}
      />

      {/* Environment-specific elements */}
      <EnvironmentElements type={type} palette={palette} frame={frame} />

      {/* Ambient glow */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(ellipse at 50% 60%, ${palette.accent}08 0%, transparent 70%)`,
        }}
      />
    </AbsoluteFill>
  );
};

const EnvironmentElements: React.FC<{
  type: string;
  palette: { bg: string; accent: string; secondary: string };
  frame: number;
}> = ({ type, palette, frame }) => {
  const flicker = Math.sin(frame * 0.3) * 0.15 + 0.85;

  switch (type) {
    case "warehouse":
      return (
        <>
          {/* Pillars */}
          {[0.2, 0.5, 0.8].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "15%",
                width: 40,
                height: "50%",
                background: `linear-gradient(90deg, #1a1a2a, #0f0f1f)`,
                borderLeft: `1px solid ${palette.accent}15`,
              }}
            />
          ))}
          {/* Ceiling light */}
          <div
            style={{
              position: "absolute",
              top: "5%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 4,
              height: 60,
              background: "#333",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: "10%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 200,
              height: 200,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 30).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "street":
      return (
        <>
          {/* Buildings */}
          {[0.05, 0.25, 0.6, 0.8].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "20%",
                width: `${12 + i * 3}%`,
                height: `${40 + i * 10}%`,
                background: `linear-gradient(180deg, #0a0a14 0%, #050510 100%)`,
                borderLeft: `1px solid ${palette.accent}10`,
                borderRight: `1px solid ${palette.accent}05`,
              }}
            >
              {/* Windows */}
              {Array.from({ length: 4 + i * 2 }).map((_, j) => (
                <div
                  key={j}
                  style={{
                    position: "absolute",
                    left: `${20 + (j % 3) * 30}%`,
                    top: `${10 + Math.floor(j / 3) * 20}%`,
                    width: 8,
                    height: 12,
                    backgroundColor: ((i * 7 + j * 13) % 10 > 5) ? `${palette.accent}40` : "#0a0a14",
                    boxShadow: ((i * 7 + j * 13) % 10 > 5) ? `0 0 8px ${palette.accent}20` : "none",
                  }}
                />
              ))}
            </div>
          ))}
          {/* Street lamp */}
          <div style={{ position: "absolute", left: "15%", bottom: "20%", width: 3, height: "25%", background: "#222" }} />
          <div
            style={{
              position: "absolute",
              left: "14%",
              bottom: "44%",
              width: 30,
              height: 30,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 50).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "interrogation_room":
      return (
        <>
          {/* Table */}
          <div
            style={{
              position: "absolute",
              left: "30%",
              bottom: "25%",
              width: "40%",
              height: "5%",
              background: "linear-gradient(180deg, #2a2a3a, #1a1a2a)",
              borderRadius: 4,
            }}
          />
          {/* Overhead lamp */}
          <div
            style={{
              position: "absolute",
              top: "10%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 3,
              height: "20%",
              background: "#333",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: "28%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 400,
              height: 400,
              background: `radial-gradient(ellipse, ${palette.accent}${Math.round(flicker * 25).toString(16).padStart(2, "0")} 0%, transparent 60%)`,
            }}
          />
          {/* One-way mirror */}
          <div
            style={{
              position: "absolute",
              right: "5%",
              top: "20%",
              width: "25%",
              height: "30%",
              background: `linear-gradient(135deg, #0a0a1420 0%, ${palette.accent}08 100%)`,
              border: `1px solid ${palette.accent}20`,
            }}
          />
        </>
      );

    case "car_interior":
      return (
        <>
          {/* Dashboard */}
          <div
            style={{
              position: "absolute",
              bottom: "25%",
              left: 0,
              right: 0,
              height: "8%",
              background: "linear-gradient(180deg, #1a1a2a, #0a0a14)",
              borderTop: `1px solid ${palette.accent}20`,
            }}
          />
          {/* Windshield view */}
          <div
            style={{
              position: "absolute",
              top: 0,
              left: "10%",
              right: "10%",
              height: "65%",
              background: `linear-gradient(180deg, #050510 0%, ${palette.secondary} 100%)`,
              clipPath: "polygon(15% 0, 85% 0, 100% 100%, 0% 100%)",
            }}
          />
          {/* Rearview mirror */}
          <div
            style={{
              position: "absolute",
              top: "8%",
              left: "45%",
              width: "10%",
              height: "6%",
              background: `linear-gradient(180deg, #1a1a2a, ${palette.accent}15)`,
              borderRadius: 4,
              border: `1px solid ${palette.accent}30`,
            }}
          />
        </>
      );

    case "prison":
      return (
        <>
          {/* Bars */}
          {Array.from({ length: 8 }).map((_, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${10 + i * 10}%`,
                top: 0,
                width: 6,
                height: "100%",
                background: `linear-gradient(180deg, #2a2a3a, #1a1a2a)`,
                opacity: 0.6,
              }}
            />
          ))}
          {/* Harsh overhead light */}
          <div
            style={{
              position: "absolute",
              top: "5%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 300,
              height: 300,
              background: `radial-gradient(circle, ${palette.accent}15 0%, transparent 60%)`,
            }}
          />
        </>
      );

    default:
      return (
        <>
          <div
            style={{
              position: "absolute",
              left: "10%",
              bottom: "20%",
              width: "30%",
              height: "40%",
              background: `linear-gradient(180deg, #0f0f1f, #0a0a14)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
          <div
            style={{
              position: "absolute",
              right: "10%",
              bottom: "20%",
              width: "25%",
              height: "35%",
              background: `linear-gradient(180deg, #0f0f1f, #0a0a14)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
        </>
      );
  }
};
