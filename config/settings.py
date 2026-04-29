from pydantic import BaseModel
from pathlib import Path


class LLMSettings(BaseModel):
    base_url: str = "http://localhost:11434/v1"
    api_key: str = "ollama"
    model: str = "qwen2.5:7b-instruct-q4_K_M"
    temperature: float = 0.7
    max_tokens: int = 4096
    mode: str = "ollama"  # "ollama" | "manual" | "hybrid"
    hybrid_manual_tasks: list[str] = ["chapters", "rewrite"]


class VoiceSettings(BaseModel):
    voice: str = "en-US-GuyNeural"
    rate: str = "+10%"
    pitch: str = "+0Hz"
    volume: str = "+0%"


class VideoSettings(BaseModel):
    width: int = 1920
    height: int = 1080
    fps: int = 30
    chapter_title_duration_sec: float = 3.0
    transition_duration_sec: float = 0.75
    concurrency: int = 2  # 4 cores available, 2 render tabs safe at ~400MB each


class ThumbnailSettings(BaseModel):
    width: int = 1280
    height: int = 720


class AudioSettings(BaseModel):
    ambient_volume: float = 0.15
    music_volume: float = 0.06
    narration_volume: float = 1.0
    sample_rate: int = 44100


class Settings(BaseModel):
    llm: LLMSettings = LLMSettings()
    voice: VoiceSettings = VoiceSettings()
    video: VideoSettings = VideoSettings()
    thumbnail: ThumbnailSettings = ThumbnailSettings()
    audio: AudioSettings = AudioSettings()
    project_root: Path = Path(__file__).parent.parent
    output_dir: Path = Path(__file__).parent.parent / "output"
    remotion_dir: Path = Path(__file__).parent.parent / "remotion"


settings = Settings()
