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

    case "mansion":
      return (
        <>
          {/* Grand pillars */}
          {[0.15, 0.85].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "18%",
                width: 50,
                height: "55%",
                background: `linear-gradient(90deg, #1a1a28, #12121e)`,
                borderLeft: `1px solid ${palette.accent}12`,
                borderRight: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Chandelier */}
          <div
            style={{
              position: "absolute",
              top: "3%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 3,
              height: 40,
              background: "#2a2a3a",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: "7%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 120,
              height: 60,
              borderRadius: "0 0 50% 50%",
              background: `linear-gradient(180deg, #2a2a3a, #1a1a28)`,
              boxShadow: `0 10px 40px ${palette.accent}${Math.round(flicker * 20).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Staircase railing */}
          <div
            style={{
              position: "absolute",
              left: "55%",
              bottom: "18%",
              width: "35%",
              height: "35%",
              borderTop: `2px solid ${palette.accent}18`,
              borderLeft: `2px solid ${palette.accent}10`,
              background: `linear-gradient(135deg, transparent 0%, #0a0a1408 100%)`,
            }}
          />
        </>
      );

    case "bar":
      return (
        <>
          {/* Bar counter */}
          <div
            style={{
              position: "absolute",
              left: "5%",
              bottom: "20%",
              width: "60%",
              height: "6%",
              background: "linear-gradient(180deg, #2a1a18, #1a0f0d)",
              borderTop: `1px solid ${palette.accent}20`,
              borderRadius: "2px 2px 0 0",
            }}
          />
          {/* Bottle shelf */}
          <div
            style={{
              position: "absolute",
              left: "8%",
              bottom: "30%",
              width: "50%",
              height: "25%",
              background: `linear-gradient(180deg, #0f0f1a, #0a0a14)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
          {/* Bottles (small rectangles on the shelf) */}
          {[0.12, 0.18, 0.24, 0.3, 0.36, 0.42].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "38%",
                width: 10,
                height: 30,
                background: `${palette.accent}${(15 + i * 5).toString(16)}`,
                borderRadius: "2px 2px 0 0",
              }}
            />
          ))}
          {/* Dim hanging light */}
          <div
            style={{
              position: "absolute",
              top: "15%",
              left: "35%",
              width: 80,
              height: 80,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 18).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "alley":
      return (
        <>
          {/* Left wall */}
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: "20%",
              height: "100%",
              background: `linear-gradient(90deg, #0a0a14, #0f0f1a)`,
              borderRight: `1px solid ${palette.accent}08`,
            }}
          />
          {/* Right wall */}
          <div
            style={{
              position: "absolute",
              right: 0,
              top: 0,
              width: "20%",
              height: "100%",
              background: `linear-gradient(270deg, #0a0a14, #0f0f1a)`,
              borderLeft: `1px solid ${palette.accent}08`,
            }}
          />
          {/* Fire escape (zigzag lines) */}
          {[0.2, 0.35, 0.5, 0.65].map((y, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: i % 2 === 0 ? "2%" : "8%",
                top: `${y * 100}%`,
                width: "12%",
                height: 2,
                background: `${palette.accent}20`,
              }}
            />
          ))}
          {/* Dumpster */}
          <div
            style={{
              position: "absolute",
              right: "22%",
              bottom: "18%",
              width: "12%",
              height: "8%",
              background: "linear-gradient(180deg, #1a1a28, #0f0f1a)",
              border: `1px solid ${palette.accent}15`,
            }}
          />
        </>
      );

    case "rooftop":
      return (
        <>
          {/* Distant skyline buildings */}
          {[0.05, 0.2, 0.38, 0.55, 0.72, 0.88].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "15%",
                width: `${6 + (i % 3) * 3}%`,
                height: `${15 + (i * 7) % 20}%`,
                background: `linear-gradient(180deg, #08081400, #080814)`,
                borderTop: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Rooftop edge/ledge */}
          <div
            style={{
              position: "absolute",
              bottom: "14%",
              left: 0,
              right: 0,
              height: 6,
              background: `linear-gradient(90deg, #1a1a28, ${palette.accent}15, #1a1a28)`,
            }}
          />
          {/* Antenna */}
          <div
            style={{
              position: "absolute",
              right: "12%",
              bottom: "15%",
              width: 3,
              height: "20%",
              background: "#2a2a3a",
            }}
          />
          <div
            style={{
              position: "absolute",
              right: "10%",
              bottom: "28%",
              width: 30,
              height: 2,
              background: `${palette.accent}20`,
            }}
          />
        </>
      );

    case "desert":
      return (
        <>
          {/* Sand dunes */}
          <div
            style={{
              position: "absolute",
              bottom: "12%",
              left: 0,
              right: 0,
              height: "20%",
              background: `linear-gradient(180deg, #2a2018, #1a1510)`,
              borderRadius: "60% 40% 0 0",
            }}
          />
          <div
            style={{
              position: "absolute",
              bottom: "10%",
              left: "30%",
              right: "-10%",
              height: "18%",
              background: `linear-gradient(180deg, #25200f, #181208)`,
              borderRadius: "50% 50% 0 0",
            }}
          />
          {/* Cactus */}
          <div
            style={{
              position: "absolute",
              left: "18%",
              bottom: "20%",
              width: 8,
              height: "15%",
              background: "#1a2818",
            }}
          />
          <div
            style={{
              position: "absolute",
              left: "14%",
              bottom: "28%",
              width: 20,
              height: 6,
              background: "#1a2818",
              borderRadius: "3px 0 0 3px",
            }}
          />
          {/* Harsh sun glow */}
          <div
            style={{
              position: "absolute",
              top: "5%",
              right: "15%",
              width: 150,
              height: 150,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 20).toString(16).padStart(2, "0")} 0%, transparent 60%)`,
            }}
          />
        </>
      );

    case "office":
      return (
        <>
          {/* Desk */}
          <div
            style={{
              position: "absolute",
              left: "25%",
              bottom: "22%",
              width: "50%",
              height: "4%",
              background: "linear-gradient(180deg, #1e1e2e, #14141e)",
              borderTop: `1px solid ${palette.accent}15`,
            }}
          />
          {/* Computer monitor */}
          <div
            style={{
              position: "absolute",
              left: "42%",
              bottom: "26%",
              width: "16%",
              height: "14%",
              background: `linear-gradient(180deg, #0a0a18, #050510)`,
              border: `1px solid ${palette.accent}20`,
              boxShadow: `0 0 15px ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Window blinds */}
          {Array.from({ length: 6 }).map((_, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                right: "8%",
                top: `${15 + i * 6}%`,
                width: "20%",
                height: 2,
                background: `${palette.accent}12`,
              }}
            />
          ))}
          {/* Blinds frame */}
          <div
            style={{
              position: "absolute",
              right: "8%",
              top: "13%",
              width: "20%",
              height: "38%",
              border: `1px solid ${palette.accent}10`,
            }}
          />
        </>
      );

    case "hospital":
      return (
        <>
          {/* Hospital bed frame */}
          <div
            style={{
              position: "absolute",
              left: "20%",
              bottom: "20%",
              width: "45%",
              height: "3%",
              background: "linear-gradient(180deg, #1e1e2e, #14141e)",
              borderTop: `1px solid ${palette.accent}15`,
            }}
          />
          {/* Bed headboard */}
          <div
            style={{
              position: "absolute",
              left: "20%",
              bottom: "20%",
              width: 8,
              height: "12%",
              background: "#1e1e2e",
            }}
          />
          {/* Heart monitor */}
          <div
            style={{
              position: "absolute",
              right: "15%",
              top: "25%",
              width: "10%",
              height: "12%",
              background: "#0a0a14",
              border: `1px solid ${palette.accent}25`,
              boxShadow: `0 0 10px ${palette.accent}${Math.round(flicker * 12).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Curtain */}
          <div
            style={{
              position: "absolute",
              right: "30%",
              top: "5%",
              width: 3,
              height: "70%",
              background: `${palette.accent}10`,
            }}
          />
          <div
            style={{
              position: "absolute",
              right: "30%",
              top: "5%",
              width: "15%",
              height: "70%",
              background: `linear-gradient(90deg, ${palette.accent}06, transparent)`,
            }}
          />
        </>
      );

    case "apartment":
      return (
        <>
          {/* Window */}
          <div
            style={{
              position: "absolute",
              left: "15%",
              top: "15%",
              width: "22%",
              height: "35%",
              border: `2px solid ${palette.accent}15`,
              background: `linear-gradient(180deg, #0f0f1a08, ${palette.accent}06)`,
            }}
          />
          {/* Window cross */}
          <div style={{ position: "absolute", left: "26%", top: "15%", width: 2, height: "35%", background: `${palette.accent}15` }} />
          <div style={{ position: "absolute", left: "15%", top: "32%", width: "22%", height: 2, background: `${palette.accent}15` }} />
          {/* Couch */}
          <div
            style={{
              position: "absolute",
              left: "50%",
              bottom: "20%",
              width: "30%",
              height: "7%",
              background: "linear-gradient(180deg, #1a1828, #12101e)",
              borderRadius: "4px 4px 0 0",
              borderTop: `1px solid ${palette.accent}12`,
            }}
          />
          {/* Floor lamp */}
          <div style={{ position: "absolute", right: "12%", bottom: "20%", width: 3, height: "25%", background: "#222" }} />
          <div
            style={{
              position: "absolute",
              right: "10%",
              bottom: "43%",
              width: 40,
              height: 40,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 22).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "jungle":
      return (
        <>
          {/* Tree trunks */}
          {[0.08, 0.3, 0.7, 0.9].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "10%",
                width: 20 + i * 5,
                height: `${50 + i * 10}%`,
                background: `linear-gradient(90deg, #0f1a10, #0a140a)`,
                borderLeft: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Canopy overhead */}
          <div
            style={{
              position: "absolute",
              top: 0,
              left: 0,
              right: 0,
              height: "30%",
              background: `linear-gradient(180deg, #0a1a0a 0%, transparent 100%)`,
            }}
          />
          {/* Hanging vines */}
          {[0.2, 0.45, 0.65, 0.85].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                top: 0,
                width: 2,
                height: `${20 + i * 8}%`,
                background: `linear-gradient(180deg, #0a1a0a, ${palette.accent}10)`,
              }}
            />
          ))}
        </>
      );

    case "docks":
      return (
        <>
          {/* Shipping containers */}
          {[0.05, 0.22].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "18%",
                width: "15%",
                height: `${18 + i * 8}%`,
                background: `linear-gradient(180deg, #14141e, #0a0a12)`,
                border: `1px solid ${palette.accent}${(10 + i * 5).toString(16)}`,
              }}
            />
          ))}
          {/* Crane arm */}
          <div style={{ position: "absolute", right: "20%", bottom: "18%", width: 8, height: "55%", background: "#1a1a28" }} />
          <div style={{ position: "absolute", right: "10%", top: "20%", width: "20%", height: 4, background: "#1a1a28" }} />
          {/* Water */}
          <div
            style={{
              position: "absolute",
              bottom: 0,
              left: 0,
              right: 0,
              height: "18%",
              background: `linear-gradient(180deg, ${palette.accent}08, #050510)`,
              opacity: 0.7 + Math.sin(frame * 0.1) * 0.1,
            }}
          />
        </>
      );

    case "courtroom":
      return (
        <>
          {/* Judge's bench (elevated platform) */}
          <div
            style={{
              position: "absolute",
              left: "30%",
              bottom: "25%",
              width: "40%",
              height: "8%",
              background: "linear-gradient(180deg, #2a1a18, #1a100d)",
              borderTop: `2px solid ${palette.accent}20`,
            }}
          />
          {/* Bench front panel */}
          <div
            style={{
              position: "absolute",
              left: "30%",
              bottom: "18%",
              width: "40%",
              height: "7%",
              background: "linear-gradient(180deg, #1e140f, #140e0a)",
            }}
          />
          {/* Flag */}
          <div style={{ position: "absolute", right: "18%", bottom: "28%", width: 3, height: "30%", background: "#2a2a3a" }} />
          <div
            style={{
              position: "absolute",
              right: "12%",
              bottom: "48%",
              width: "8%",
              height: "10%",
              background: `${palette.accent}18`,
            }}
          />
          {/* Overhead lights */}
          <div
            style={{
              position: "absolute",
              top: "8%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 300,
              height: 200,
              background: `radial-gradient(ellipse, ${palette.accent}${Math.round(flicker * 12).toString(16).padStart(2, "0")} 0%, transparent 60%)`,
            }}
          />
        </>
      );

    case "border_crossing":
      return (
        <>
          {/* Guard booth */}
          <div
            style={{
              position: "absolute",
              left: "40%",
              bottom: "18%",
              width: "12%",
              height: "22%",
              background: "linear-gradient(180deg, #1a1a28, #0f0f1a)",
              border: `1px solid ${palette.accent}15`,
            }}
          />
          {/* Booth window */}
          <div
            style={{
              position: "absolute",
              left: "42%",
              bottom: "30%",
              width: "8%",
              height: "6%",
              background: `${palette.accent}10`,
              border: `1px solid ${palette.accent}20`,
            }}
          />
          {/* Barrier arm */}
          <div
            style={{
              position: "absolute",
              left: "52%",
              bottom: "35%",
              width: "35%",
              height: 4,
              background: `linear-gradient(90deg, ${palette.accent}30, ${palette.accent}10)`,
              transformOrigin: "left center",
            }}
          />
          {/* Chain-link fence */}
          {Array.from({ length: 5 }).map((_, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${5 + i * 7}%`,
                bottom: "18%",
                width: 2,
                height: "28%",
                background: `${palette.accent}12`,
              }}
            />
          ))}
        </>
      );

    case "airport":
      return (
        <>
          {/* Terminal windows (large glass wall) */}
          <div
            style={{
              position: "absolute",
              left: "5%",
              top: "10%",
              width: "70%",
              height: "50%",
              background: `linear-gradient(180deg, #0a0a1808, ${palette.accent}04)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
          {/* Window mullions */}
          {[0.2, 0.35, 0.5, 0.65].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                top: "10%",
                width: 2,
                height: "50%",
                background: `${palette.accent}10`,
              }}
            />
          ))}
          {/* Sign board */}
          <div
            style={{
              position: "absolute",
              right: "10%",
              top: "15%",
              width: "15%",
              height: "6%",
              background: "#0a0a14",
              border: `1px solid ${palette.accent}20`,
              boxShadow: `0 0 8px ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Conveyor belt */}
          <div
            style={{
              position: "absolute",
              left: "15%",
              bottom: "20%",
              width: "50%",
              height: "3%",
              background: "linear-gradient(90deg, #1a1a28, #14141e, #1a1a28)",
              borderRadius: 4,
            }}
          />
        </>
      );

    case "hotel_room":
      return (
        <>
          {/* Bed */}
          <div
            style={{
              position: "absolute",
              left: "15%",
              bottom: "20%",
              width: "40%",
              height: "5%",
              background: "linear-gradient(180deg, #1e1828, #14101e)",
              borderRadius: "3px 3px 0 0",
            }}
          />
          {/* Headboard */}
          <div
            style={{
              position: "absolute",
              left: "15%",
              bottom: "25%",
              width: "40%",
              height: "10%",
              background: "linear-gradient(180deg, #1a1424, #12101e)",
              borderTop: `1px solid ${palette.accent}12`,
            }}
          />
          {/* Window with curtain */}
          <div
            style={{
              position: "absolute",
              right: "10%",
              top: "15%",
              width: "18%",
              height: "40%",
              background: `linear-gradient(180deg, #0a0a1808, ${palette.accent}05)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
          {/* Bedside lamp */}
          <div style={{ position: "absolute", left: "58%", bottom: "25%", width: 3, height: "8%", background: "#222" }} />
          <div
            style={{
              position: "absolute",
              left: "56%",
              bottom: "32%",
              width: 30,
              height: 30,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 18).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "underground_tunnel":
      return (
        <>
          {/* Tunnel walls */}
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: "15%",
              height: "100%",
              background: `linear-gradient(90deg, #0a0a10, #0f0f18)`,
              borderRight: `1px solid ${palette.accent}06`,
            }}
          />
          <div
            style={{
              position: "absolute",
              right: 0,
              top: 0,
              width: "15%",
              height: "100%",
              background: `linear-gradient(270deg, #0a0a10, #0f0f18)`,
              borderLeft: `1px solid ${palette.accent}06`,
            }}
          />
          {/* Pipes along ceiling */}
          {[0.18, 0.22].map((y, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: "15%",
                top: `${y * 100}%`,
                width: "70%",
                height: 6,
                background: `linear-gradient(90deg, #1a1a28, #14141e)`,
                borderBottom: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Tunnel lights (spaced along ceiling) */}
          {[0.25, 0.5, 0.75].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                top: "10%",
                width: 60,
                height: 60,
                borderRadius: "50%",
                transform: "translateX(-50%)",
                background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 15).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
              }}
            />
          ))}
          {/* Rail tracks */}
          <div style={{ position: "absolute", left: "30%", bottom: "16%", width: "40%", height: 3, background: "#1a1a28" }} />
          <div style={{ position: "absolute", left: "30%", bottom: "18%", width: "40%", height: 3, background: "#1a1a28" }} />
        </>
      );

    case "parking_garage":
      return (
        <>
          {/* Concrete pillars */}
          {[0.15, 0.45, 0.75].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "18%",
                width: 35,
                height: "55%",
                background: `linear-gradient(90deg, #18181e, #10101a)`,
                borderLeft: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Ceiling slab */}
          <div
            style={{
              position: "absolute",
              top: "12%",
              left: 0,
              right: 0,
              height: "5%",
              background: "linear-gradient(180deg, #0a0a12, #14141e)",
              borderBottom: `1px solid ${palette.accent}06`,
            }}
          />
          {/* Parked car silhouette */}
          <div
            style={{
              position: "absolute",
              right: "20%",
              bottom: "18%",
              width: "18%",
              height: "8%",
              background: "linear-gradient(180deg, #0f0f1a, #0a0a14)",
              borderRadius: "30% 30% 0 0",
              border: `1px solid ${palette.accent}08`,
            }}
          />
          {/* Fluorescent light */}
          <div
            style={{
              position: "absolute",
              top: "17%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 200,
              height: 8,
              background: `${palette.accent}${Math.round(flicker * 15).toString(16).padStart(2, "0")}`,
              boxShadow: `0 5px 20px ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")}`,
            }}
          />
        </>
      );

    case "yacht":
      return (
        <>
          {/* Deck railing */}
          <div
            style={{
              position: "absolute",
              left: "5%",
              bottom: "22%",
              width: "90%",
              height: 3,
              background: `linear-gradient(90deg, #2a2a3a, ${palette.accent}15, #2a2a3a)`,
            }}
          />
          {/* Railing posts */}
          {[0.1, 0.25, 0.4, 0.55, 0.7, 0.85].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "18%",
                width: 3,
                height: "6%",
                background: "#2a2a3a",
              }}
            />
          ))}
          {/* Ocean/water */}
          <div
            style={{
              position: "absolute",
              bottom: 0,
              left: 0,
              right: 0,
              height: "18%",
              background: `linear-gradient(180deg, ${palette.accent}0a, #030810)`,
              opacity: 0.7 + Math.sin(frame * 0.08) * 0.1,
            }}
          />
          {/* Moonlight reflection on water */}
          <div
            style={{
              position: "absolute",
              bottom: "2%",
              left: "40%",
              width: "20%",
              height: "10%",
              background: `radial-gradient(ellipse, ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "cemetery":
      return (
        <>
          {/* Gravestones */}
          {[0.12, 0.3, 0.52, 0.75, 0.88].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "15%",
                width: 20 + (i % 3) * 5,
                height: 35 + (i % 2) * 15,
                background: `linear-gradient(180deg, #1a1a28, #10101a)`,
                borderRadius: "4px 4px 0 0",
                border: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Dead tree */}
          <div style={{ position: "absolute", left: "65%", bottom: "15%", width: 10, height: "30%", background: "#0f0f18" }} />
          <div style={{ position: "absolute", left: "60%", bottom: "38%", width: "8%", height: 3, background: "#0f0f18", transform: "rotate(-20deg)" }} />
          <div style={{ position: "absolute", left: "66%", bottom: "42%", width: "6%", height: 3, background: "#0f0f18", transform: "rotate(25deg)" }} />
          {/* Low fog */}
          <div
            style={{
              position: "absolute",
              bottom: "10%",
              left: 0,
              right: 0,
              height: "15%",
              background: `linear-gradient(180deg, transparent, ${palette.accent}06)`,
              opacity: 0.5 + Math.sin(frame * 0.05) * 0.2,
            }}
          />
        </>
      );

    case "train":
      return (
        <>
          {/* Window (left side) */}
          <div
            style={{
              position: "absolute",
              left: "5%",
              top: "15%",
              width: "25%",
              height: "35%",
              background: `linear-gradient(180deg, #08081208, ${palette.accent}05)`,
              border: `2px solid ${palette.accent}12`,
              borderRadius: 4,
            }}
          />
          {/* Seat rows */}
          {[0.55, 0.72].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "20%",
                width: "12%",
                height: "15%",
                background: `linear-gradient(180deg, #1a1828, #12101e)`,
                borderRadius: "4px 4px 0 0",
                borderTop: `1px solid ${palette.accent}10`,
              }}
            />
          ))}
          {/* Overhead luggage rack */}
          <div
            style={{
              position: "absolute",
              top: "18%",
              left: "40%",
              width: "55%",
              height: 4,
              background: `#1a1a28`,
              borderBottom: `1px solid ${palette.accent}08`,
            }}
          />
          {/* Aisle light */}
          <div
            style={{
              position: "absolute",
              top: "10%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 100,
              height: 100,
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
            }}
          />
        </>
      );

    case "nightclub":
      return (
        <>
          {/* DJ stage/booth */}
          <div
            style={{
              position: "absolute",
              left: "30%",
              bottom: "18%",
              width: "40%",
              height: "6%",
              background: "linear-gradient(180deg, #1a1028, #0f0a1a)",
              borderTop: `2px solid ${palette.accent}30`,
            }}
          />
          {/* Colored lights (multiple) */}
          {[0.2, 0.4, 0.6, 0.8].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                top: "5%",
                width: 80,
                height: 200,
                transform: "translateX(-50%)",
                background: `radial-gradient(ellipse, ${palette.accent}${Math.round(flicker * (10 + i * 5)).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
                opacity: 0.6 + Math.sin(frame * 0.2 + i * 1.5) * 0.3,
              }}
            />
          ))}
          {/* Bar counter in background */}
          <div
            style={{
              position: "absolute",
              right: "5%",
              bottom: "18%",
              width: "15%",
              height: "20%",
              background: `linear-gradient(180deg, #14101e, #0a0814)`,
              borderLeft: `1px solid ${palette.accent}15`,
            }}
          />
        </>
      );

    case "church":
      return (
        <>
          {/* Pews */}
          {[0.55, 0.65, 0.75].map((y, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: "15%",
                bottom: `${(1 - y) * 100}%`,
                width: "70%",
                height: "3%",
                background: `linear-gradient(180deg, #1e1818, #140f0f)`,
                borderTop: `1px solid ${palette.accent}08`,
              }}
            />
          ))}
          {/* Altar */}
          <div
            style={{
              position: "absolute",
              left: "40%",
              bottom: "30%",
              width: "20%",
              height: "8%",
              background: "linear-gradient(180deg, #1e1a20, #14101a)",
              border: `1px solid ${palette.accent}15`,
            }}
          />
          {/* Stained glass window */}
          <div
            style={{
              position: "absolute",
              left: "38%",
              top: "5%",
              width: "24%",
              height: "28%",
              background: `linear-gradient(180deg, ${palette.accent}10, ${palette.accent}05)`,
              borderRadius: "50% 50% 0 0",
              border: `2px solid ${palette.accent}20`,
              boxShadow: `inset 0 0 30px ${palette.accent}${Math.round(flicker * 10).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Cross on stained glass */}
          <div style={{ position: "absolute", left: "49.5%", top: "10%", width: 3, height: "18%", background: `${palette.accent}15` }} />
          <div style={{ position: "absolute", left: "43%", top: "16%", width: "14%", height: 3, background: `${palette.accent}15` }} />
        </>
      );

    case "lab":
      return (
        <>
          {/* Lab bench/table */}
          <div
            style={{
              position: "absolute",
              left: "10%",
              bottom: "22%",
              width: "55%",
              height: "4%",
              background: "linear-gradient(180deg, #1a1e2a, #12141e)",
              borderTop: `1px solid ${palette.accent}18`,
            }}
          />
          {/* Monitor screens */}
          {[0.15, 0.3].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "26%",
                width: "10%",
                height: "12%",
                background: `#0a0a14`,
                border: `1px solid ${palette.accent}20`,
                boxShadow: `0 0 10px ${palette.accent}${Math.round(flicker * (8 + i * 4)).toString(16).padStart(2, "0")}`,
              }}
            />
          ))}
          {/* Test tubes / beakers */}
          {[0.5, 0.53, 0.56].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "26%",
                width: 8,
                height: 30,
                background: `linear-gradient(180deg, transparent 0%, ${palette.accent}15 100%)`,
                borderLeft: `1px solid ${palette.accent}12`,
                borderRight: `1px solid ${palette.accent}12`,
                borderBottom: `1px solid ${palette.accent}12`,
                borderRadius: "0 0 4px 4px",
              }}
            />
          ))}
          {/* Overhead fluorescent */}
          <div
            style={{
              position: "absolute",
              top: "8%",
              left: "20%",
              width: "40%",
              height: 6,
              background: `${palette.accent}${Math.round(flicker * 12).toString(16).padStart(2, "0")}`,
              boxShadow: `0 4px 20px ${palette.accent}${Math.round(flicker * 8).toString(16).padStart(2, "0")}`,
            }}
          />
        </>
      );

    case "bunker":
      return (
        <>
          {/* Thick concrete walls */}
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: "12%",
              height: "100%",
              background: `linear-gradient(90deg, #0e0e14, #14141e)`,
            }}
          />
          <div
            style={{
              position: "absolute",
              right: 0,
              top: 0,
              width: "12%",
              height: "100%",
              background: `linear-gradient(270deg, #0e0e14, #14141e)`,
            }}
          />
          {/* Map on wall */}
          <div
            style={{
              position: "absolute",
              left: "20%",
              top: "15%",
              width: "25%",
              height: "22%",
              background: `linear-gradient(135deg, #14141e, #1a1a28)`,
              border: `1px solid ${palette.accent}15`,
            }}
          />
          {/* Radio equipment */}
          <div
            style={{
              position: "absolute",
              right: "18%",
              bottom: "25%",
              width: "14%",
              height: "10%",
              background: "#0f0f1a",
              border: `1px solid ${palette.accent}12`,
              boxShadow: `0 0 6px ${palette.accent}${Math.round(flicker * 8).toString(16).padStart(2, "0")}`,
            }}
          />
          {/* Bare bulb */}
          <div
            style={{
              position: "absolute",
              top: "5%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 3,
              height: 30,
              background: "#222",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: "8%",
              left: "50%",
              transform: "translateX(-50%)",
              width: 100,
              height: 100,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 18).toString(16).padStart(2, "0")} 0%, transparent 60%)`,
            }}
          />
        </>
      );

    case "penthouse":
      return (
        <>
          {/* Floor-to-ceiling glass wall */}
          <div
            style={{
              position: "absolute",
              left: "5%",
              top: "5%",
              width: "60%",
              height: "75%",
              background: `linear-gradient(180deg, #0a0a1808, ${palette.accent}04)`,
              border: `1px solid ${palette.accent}10`,
            }}
          />
          {/* City skyline through glass */}
          {[0.08, 0.18, 0.3, 0.42, 0.52].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "25%",
                width: `${5 + (i % 3) * 2}%`,
                height: `${12 + (i * 7) % 18}%`,
                background: `#08081080`,
                borderTop: `1px solid ${palette.accent}06`,
              }}
            />
          ))}
          {/* Luxury accent light */}
          <div
            style={{
              position: "absolute",
              top: "8%",
              right: "15%",
              width: 120,
              height: 120,
              borderRadius: "50%",
              background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * 15).toString(16).padStart(2, "0")} 0%, transparent 60%)`,
            }}
          />
          {/* Sleek furniture silhouette */}
          <div
            style={{
              position: "absolute",
              right: "12%",
              bottom: "20%",
              width: "20%",
              height: "5%",
              background: "linear-gradient(180deg, #1a1828, #12101e)",
              borderRadius: 4,
              borderTop: `1px solid ${palette.accent}12`,
            }}
          />
        </>
      );

    case "market":
      return (
        <>
          {/* Market stalls */}
          {[0.08, 0.35, 0.65].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "18%",
                width: "20%",
                height: "18%",
                background: `linear-gradient(180deg, #1a1420, #0f0a14)`,
                border: `1px solid ${palette.accent}10`,
              }}
            />
          ))}
          {/* Stall awnings/roofs */}
          {[0.06, 0.33, 0.63].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                bottom: "36%",
                width: "24%",
                height: "3%",
                background: `${palette.accent}12`,
                borderBottom: `1px solid ${palette.accent}18`,
              }}
            />
          ))}
          {/* String lights */}
          {[0.15, 0.3, 0.45, 0.6, 0.75].map((x, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: `${x * 100}%`,
                top: "20%",
                width: 12,
                height: 12,
                borderRadius: "50%",
                background: `radial-gradient(circle, ${palette.accent}${Math.round(flicker * (10 + i * 3)).toString(16).padStart(2, "0")} 0%, transparent 70%)`,
              }}
            />
          ))}
          {/* Crowd suggestion (dark shapes) */}
          <div
            style={{
              position: "absolute",
              bottom: "15%",
              left: "10%",
              width: "80%",
              height: "8%",
              background: `linear-gradient(180deg, #0a0a1480, transparent)`,
              borderRadius: "40% 40% 0 0",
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
