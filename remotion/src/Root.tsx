import { Composition } from "remotion";
import { StoryVideo } from "./StoryVideo";
import sceneProps from "./data/scene-props.json";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="StoryVideo"
        component={StoryVideo}
        durationInFrames={sceneProps.totalDurationInFrames || 9000}
        fps={sceneProps.fps || 30}
        width={sceneProps.width || 1920}
        height={sceneProps.height || 1080}
        defaultProps={sceneProps}
      />
    </>
  );
};
