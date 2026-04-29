export interface CharacterData {
  role: string;
  action: string;
  x: number;
  y: number;
  expression: string;
}

export interface SubSceneData {
  camera: string;
  characters: CharacterData[];
  durationInFrames: number;
  props: string[];
}

export interface SceneData {
  environment: string;
  timeOfDay: string;
  weather: string;
  characters: CharacterData[];
  camera: string;
  props: string[];
  mood: string;
}

export interface CaptionWord {
  word: string;
  startFrame: number;
  endFrame: number;
}

export interface ChapterData {
  number: number;
  title: string;
  titleDurationInFrames: number;
  transitionDurationInFrames: number;
  sceneDurationInFrames: number;
  durationInFrames: number;
  scene: SceneData;
  captions: CaptionWord[];
  subScenes?: SubSceneData[];
}

export interface SceneProps {
  fps: number;
  width: number;
  height: number;
  totalDurationInFrames: number;
  chapters: ChapterData[];
}

export const MOOD_PALETTES: Record<string, { bg: string; accent: string; secondary: string; particle: string }> = {
  tense: { bg: "#0a0a14", accent: "#ff3c3c", secondary: "#1a0a0a", particle: "#ff3c3c" },
  dark: { bg: "#060610", accent: "#b428ff", secondary: "#0d0614", particle: "#8020cc" },
  hopeful: { bg: "#0a1428", accent: "#3cc8ff", secondary: "#061020", particle: "#3cc8ff" },
  chaotic: { bg: "#140a0a", accent: "#ff8c00", secondary: "#1e0f05", particle: "#ff6600" },
  suspense: { bg: "#0a1014", accent: "#00c896", secondary: "#061410", particle: "#00c896" },
  tragic: { bg: "#0f0a14", accent: "#9664ff", secondary: "#0a0610", particle: "#7040cc" },
  action: { bg: "#140a05", accent: "#ff5000", secondary: "#1e0a00", particle: "#ff5000" },
  dread: { bg: "#05050a", accent: "#c80000", secondary: "#0a0505", particle: "#800000" },
  paranoia: { bg: "#0a0f0a", accent: "#00ff64", secondary: "#051405", particle: "#00cc50" },
  triumphant: { bg: "#140f05", accent: "#ffd700", secondary: "#1e1405", particle: "#ffaa00" },
  desperate: { bg: "#140505", accent: "#ff3232", secondary: "#1e0505", particle: "#cc0000" },
  melancholy: { bg: "#0a0a14", accent: "#6496ff", secondary: "#05051e", particle: "#4060cc" },
  sinister: { bg: "#05050a", accent: "#a000c8", secondary: "#0a050f", particle: "#8000a0" },
  frantic: { bg: "#140f05", accent: "#ff6400", secondary: "#1e0a00", particle: "#cc5000" },
};
