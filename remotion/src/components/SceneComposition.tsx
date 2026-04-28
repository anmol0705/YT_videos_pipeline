import { AbsoluteFill } from "remotion";
import { Environment } from "./Environment";
import { WeatherEffects } from "./WeatherEffects";
import { StickmanCharacter } from "./StickmanCharacter";
import { CameraMovement } from "./CameraMovement";
import { AnimatedCaptions } from "./AnimatedCaptions";
import { Vignette } from "./Vignette";
import { Particles } from "./Particles";
import type { ChapterData } from "../types";

export const SceneComposition: React.FC<{ chapter: ChapterData }> = ({ chapter }) => {
  const { scene, captions } = chapter;

  return (
    <AbsoluteFill>
      <CameraMovement type={scene.camera} durationInFrames={chapter.sceneDurationInFrames}>
        <Environment
          type={scene.environment}
          timeOfDay={scene.timeOfDay}
          mood={scene.mood}
        />
        <Particles mood={scene.mood} />
        <WeatherEffects type={scene.weather} />
        {scene.characters.map((char, idx) => (
          <StickmanCharacter
            key={idx}
            role={char.role}
            action={char.action}
            x={char.x}
            y={char.y}
            mood={scene.mood}
          />
        ))}
      </CameraMovement>
      <Vignette />
      <AnimatedCaptions captions={captions} mood={scene.mood} />
    </AbsoluteFill>
  );
};
