import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { Environment } from "./Environment";
import { WeatherEffects } from "./WeatherEffects";
import { StickmanCharacter } from "./StickmanCharacter";
import { CameraMovement } from "./CameraMovement";
import { AnimatedCaptions } from "./AnimatedCaptions";
import { Vignette } from "./Vignette";
import { Particles } from "./Particles";
import { PropRenderer } from "./PropRenderer";
import { CinematicOverlay } from "./CinematicOverlay";
import type { ChapterData, SubSceneData } from "../types";

const SubSceneView: React.FC<{
  subScene: SubSceneData;
  scene: ChapterData["scene"];
  durationInFrames: number;
}> = ({ subScene, scene, durationInFrames }) => {
  return (
    <CameraMovement type={subScene.camera} durationInFrames={durationInFrames}>
      <Environment
        type={scene.environment}
        timeOfDay={scene.timeOfDay}
        mood={scene.mood}
      />
      <Particles mood={scene.mood} />
      <WeatherEffects type={scene.weather} />
      {subScene.characters.map((char, idx) => (
        <StickmanCharacter
          key={idx}
          role={char.role}
          action={char.action}
          x={char.x}
          y={char.y}
          mood={scene.mood}
          expression={char.expression}
        />
      ))}
      <PropRenderer props={subScene.props} characters={subScene.characters} mood={scene.mood} />
    </CameraMovement>
  );
};

export const SceneComposition: React.FC<{ chapter: ChapterData }> = ({ chapter }) => {
  const { scene, captions, subScenes } = chapter;

  if (!subScenes || subScenes.length === 0) {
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
              expression={(char as any).expression || "neutral"}
            />
          ))}
          <PropRenderer props={scene.props} characters={scene.characters} mood={scene.mood} />
        </CameraMovement>
        <Vignette />
        <CinematicOverlay mood={scene.mood} />
        <AnimatedCaptions captions={captions} mood={scene.mood} />
      </AbsoluteFill>
    );
  }

  let offset = 0;
  return (
    <AbsoluteFill>
      {subScenes.map((sub, idx) => {
        const from = offset;
        offset += sub.durationInFrames;
        return (
          <Sequence key={idx} from={from} durationInFrames={sub.durationInFrames}>
            <SubSceneView
              subScene={sub}
              scene={scene}
              durationInFrames={sub.durationInFrames}
            />
          </Sequence>
        );
      })}
      <Vignette />
      <CinematicOverlay mood={scene.mood} />
      <AnimatedCaptions captions={captions} mood={scene.mood} />
    </AbsoluteFill>
  );
};
