import numpy as np
import wave
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()

MOOD_CONFIGS = {
    "tense": {"drone_hz": 55, "heartbeat_bpm": 90, "noise": 0.02, "rain": False},
    "dark": {"drone_hz": 40, "heartbeat_bpm": 0, "noise": 0.05, "rain": False},
    "hopeful": {"drone_hz": 130, "heartbeat_bpm": 0, "noise": 0.01, "rain": False},
    "chaotic": {"drone_hz": 65, "heartbeat_bpm": 130, "noise": 0.08, "rain": False},
    "suspense": {"drone_hz": 50, "heartbeat_bpm": 65, "noise": 0.03, "rain": False},
    "tragic": {"drone_hz": 45, "heartbeat_bpm": 0, "noise": 0.02, "rain": True},
    "action": {"drone_hz": 80, "heartbeat_bpm": 140, "noise": 0.06, "rain": False},
    "dread": {"drone_hz": 30, "heartbeat_bpm": 45, "noise": 0.04, "rain": False},
    "paranoia": {"drone_hz": 52, "heartbeat_bpm": 108, "noise": 0.05, "rain": True},
    "triumphant": {"drone_hz": 130, "heartbeat_bpm": 0, "noise": 0.01, "rain": False},
    "desperate": {"drone_hz": 60, "heartbeat_bpm": 110, "noise": 0.07, "rain": False},
    "melancholy": {"drone_hz": 42, "heartbeat_bpm": 0, "noise": 0.02, "rain": True},
    "sinister": {"drone_hz": 33, "heartbeat_bpm": 50, "noise": 0.04, "rain": False},
    "frantic": {"drone_hz": 75, "heartbeat_bpm": 160, "noise": 0.09, "rain": False},
}


def _generate_drone(duration_sec: float, hz: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    drone = np.sin(2 * np.pi * hz * t) * 0.3
    drone += np.sin(2 * np.pi * hz * 1.5 * t) * 0.1
    drone += np.sin(2 * np.pi * hz * 0.5 * t) * 0.15
    # Fade in/out
    fade = int(sample_rate * 2)
    if n > fade * 2:
        drone[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        drone[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return drone


def _generate_heartbeat(duration_sec: float, bpm: float, sample_rate: int) -> np.ndarray:
    if bpm <= 0:
        return np.zeros(int(sample_rate * duration_sec), dtype=np.float32)
    n = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    beat_interval = 60.0 / bpm
    beat = np.zeros(n, dtype=np.float32)
    for beat_time in np.arange(0, duration_sec, beat_interval):
        beat_t = t - beat_time
        mask = (beat_t >= 0) & (beat_t < 0.15)
        beat[mask] += np.sin(2 * np.pi * 60 * beat_t[mask]) * np.exp(-beat_t[mask] * 20)
        mask2 = (beat_t >= 0.12) & (beat_t < 0.25)
        beat[mask2] += np.sin(2 * np.pi * 80 * beat_t[mask2]) * np.exp(-beat_t[mask2] * 25) * 0.6
    return beat * 0.4


def _generate_rain(duration_sec: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    noise = np.random.randn(n).astype(np.float32) * 0.08
    # Brown noise approximation via cumulative sum + normalization
    brown = np.cumsum(noise)
    brown -= np.linspace(brown[0], brown[-1], n, dtype=np.float32)
    peak = np.max(np.abs(brown))
    if peak > 0:
        brown = brown / peak * 0.12
    return brown


def generate_ambient(mood: str, duration_sec: float, output_path: Path) -> Path:
    sr = settings.audio.sample_rate
    config = MOOD_CONFIGS.get(mood, MOOD_CONFIGS["tense"])
    n = int(sr * duration_sec)

    audio = _generate_drone(duration_sec, config["drone_hz"], sr)

    if config["heartbeat_bpm"] > 0:
        audio += _generate_heartbeat(duration_sec, config["heartbeat_bpm"], sr)

    if config["noise"] > 0:
        audio += np.random.randn(n).astype(np.float32) * config["noise"]

    if config["rain"]:
        audio += _generate_rain(duration_sec, sr)

    # Normalize
    peak = np.max(np.abs(audio))
    if peak > 0:
        audio = audio / peak * 0.8
    audio = np.clip(audio, -1.0, 1.0)
    audio_int16 = (audio * 32767).astype(np.int16)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(audio_int16.tobytes())

    return output_path


def generate_all_ambient(script: dict, audio_manifest: dict, output_dir: Path) -> list[Path]:
    console.print("[bold cyan]Stage 3a:[/] Generating ambient sound design...")
    output_dir.mkdir(parents=True, exist_ok=True)
    ambient_paths = []

    for i, chapter in enumerate(script["chapters"]):
        mood = chapter["scene"].get("mood", "tense")
        duration = audio_manifest["chapters"][i]["duration_sec"]
        path = output_dir / f"ambient_{chapter['number']:02d}.wav"
        generate_ambient(mood, duration, path)
        ambient_paths.append(path)
        console.print(f"  [dim]Chapter {chapter['number']}: {mood} ({duration:.1f}s)[/]")

    console.print("[bold green]  Ambient sound design complete![/]")
    return ambient_paths
