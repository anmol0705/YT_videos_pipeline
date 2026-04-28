import React from "react";
import { AbsoluteFill, Sequence } from "remotion";
import { ChapterTitleCard } from "./components/ChapterTitleCard";
import { SceneComposition } from "./components/SceneComposition";
import { Transition } from "./components/Transition";
import type { SceneProps } from "./types";

export const StoryVideo: React.FC<SceneProps> = (props) => {
  const { chapters } = props;

  const chapterOffsets = React.useMemo(() => {
    const offsets: number[] = [];
    let frame = 0;
    for (const ch of chapters) {
      offsets.push(frame);
      frame += ch.durationInFrames;
    }
    return offsets;
  }, [chapters]);

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {chapters.map((chapter, idx) => {
        const chapterStart = chapterOffsets[idx];
        const titleDuration = chapter.titleDurationInFrames;
        const transitionDuration = chapter.transitionDurationInFrames;
        const sceneDuration = chapter.sceneDurationInFrames;

        return (
          <React.Fragment key={idx}>
            <Sequence from={chapterStart} durationInFrames={titleDuration}>
              <ChapterTitleCard
                title={chapter.title}
                chapterNumber={chapter.number}
                mood={chapter.scene.mood}
              />
            </Sequence>

            <Sequence
              from={chapterStart + titleDuration - transitionDuration}
              durationInFrames={transitionDuration}
            >
              <Transition type="fade" direction="in" />
            </Sequence>

            <Sequence
              from={chapterStart + titleDuration}
              durationInFrames={sceneDuration}
            >
              <SceneComposition chapter={chapter} />
            </Sequence>

            {idx < chapters.length - 1 && (
              <Sequence
                from={chapterStart + titleDuration + sceneDuration - transitionDuration}
                durationInFrames={transitionDuration}
              >
                <Transition type="fade" direction="out" />
              </Sequence>
            )}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
