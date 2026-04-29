import numpy as np
import wave
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()

MOOD_CONFIGS = {
    "tense": {"drone_hz": 55, "heartbeat_bpm": 90, "noise": 0.02, "rain": False, "pulse_hz": 0.5, "sub_bass": True, "risers": True},
    "dark": {"drone_hz": 40, "heartbeat_bpm": 0, "noise": 0.05, "rain": False, "pulse_hz": 0, "sub_bass": True, "risers": False},
    "hopeful": {"drone_hz": 130, "heartbeat_bpm": 0, "noise": 0.01, "rain": False, "pulse_hz": 0, "sub_bass": False, "risers": False},
    "chaotic": {"drone_hz": 65, "heartbeat_bpm": 130, "noise": 0.08, "rain": False, "pulse_hz": 2.0, "sub_bass": True, "risers": True},
    "suspense": {"drone_hz": 50, "heartbeat_bpm": 65, "noise": 0.03, "rain": False, "pulse_hz": 0.3, "sub_bass": True, "risers": True},
    "tragic": {"drone_hz": 45, "heartbeat_bpm": 0, "noise": 0.02, "rain": True, "pulse_hz": 0, "sub_bass": False, "risers": False},
    "action": {"drone_hz": 80, "heartbeat_bpm": 140, "noise": 0.06, "rain": False, "pulse_hz": 3.0, "sub_bass": True, "risers": True},
    "dread": {"drone_hz": 30, "heartbeat_bpm": 45, "noise": 0.04, "rain": False, "pulse_hz": 0.2, "sub_bass": True, "risers": True},
    "paranoia": {"drone_hz": 52, "heartbeat_bpm": 108, "noise": 0.05, "rain": True, "pulse_hz": 1.5, "sub_bass": True, "risers": True},
    "triumphant": {"drone_hz": 130, "heartbeat_bpm": 0, "noise": 0.01, "rain": False, "pulse_hz": 0, "sub_bass": False, "risers": False},
    "desperate": {"drone_hz": 60, "heartbeat_bpm": 110, "noise": 0.07, "rain": False, "pulse_hz": 2.5, "sub_bass": True, "risers": True},
    "melancholy": {"drone_hz": 42, "heartbeat_bpm": 0, "noise": 0.02, "rain": True, "pulse_hz": 0, "sub_bass": False, "risers": False},
    "sinister": {"drone_hz": 33, "heartbeat_bpm": 50, "noise": 0.04, "rain": False, "pulse_hz": 0.4, "sub_bass": True, "risers": True},
    "frantic": {"drone_hz": 75, "heartbeat_bpm": 160, "noise": 0.09, "rain": False, "pulse_hz": 4.0, "sub_bass": True, "risers": True},
}


def _generate_drone(duration_sec: float, hz: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    drone = np.sin(2 * np.pi * hz * t) * 0.25
    drone += np.sin(2 * np.pi * hz * 1.5 * t) * 0.08
    drone += np.sin(2 * np.pi * hz * 0.5 * t) * 0.12
    drone += np.sin(2 * np.pi * hz * 1.002 * t) * 0.1
    drone += np.sin(2 * np.pi * hz * 0.998 * t) * 0.1
    drone += np.sin(2 * np.pi * hz * 2.0 * t) * 0.04
    lfo = 0.7 + np.sin(2 * np.pi * 0.08 * t) * 0.3
    drone *= lfo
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
        beat[mask] += np.sin(2 * np.pi * 50 * beat_t[mask]) * np.exp(-beat_t[mask] * 18) * 1.2
        mask2 = (beat_t >= 0.12) & (beat_t < 0.25)
        beat[mask2] += np.sin(2 * np.pi * 75 * beat_t[mask2]) * np.exp(-beat_t[mask2] * 25) * 0.7
        mask3 = (beat_t >= 0) & (beat_t < 0.3)
        beat[mask3] += np.sin(2 * np.pi * 30 * beat_t[mask3]) * np.exp(-beat_t[mask3] * 12) * 0.4
    return beat * 0.35


def _generate_rain(duration_sec: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    noise = np.random.randn(n).astype(np.float32) * 0.06
    brown = np.cumsum(noise)
    brown -= np.linspace(brown[0], brown[-1], n, dtype=np.float32)
    peak = np.max(np.abs(brown))
    if peak > 0:
        brown = brown / peak * 0.1

    drops = np.zeros(n, dtype=np.float32)
    drop_interval = int(sample_rate * 0.3)
    for i in range(0, n, drop_interval):
        offset = int((i * 7 + 13) % drop_interval * 0.7)
        pos = min(i + offset, n - 100)
        drop_len = min(100, n - pos)
        t_drop = np.linspace(0, 0.01, drop_len, dtype=np.float32)
        drops[pos:pos + drop_len] += np.exp(-t_drop * 300) * 0.05 * ((i * 3 + 7) % 5 * 0.2)

    return brown + drops


def _generate_sub_bass(duration_sec: float, hz: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    sub_hz = max(20, hz * 0.25)
    sub = np.sin(2 * np.pi * sub_hz * t) * 0.15
    swell = np.sin(2 * np.pi * 0.03 * t) * 0.5 + 0.5
    sub *= swell
    fade = int(sample_rate * 3)
    if n > fade * 2:
        sub[:fade] *= np.linspace(0, 1, fade, dtype=np.float32)
        sub[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    return sub


def _generate_pulse(duration_sec: float, pulse_hz: float, sample_rate: int) -> np.ndarray:
    if pulse_hz <= 0:
        return np.zeros(int(sample_rate * duration_sec), dtype=np.float32)
    n = int(sample_rate * duration_sec)
    t = np.linspace(0, duration_sec, n, endpoint=False, dtype=np.float32)
    phase = (t * pulse_hz) % 1.0
    envelope = np.exp(-phase * 5) * 0.12
    pulse = envelope * np.sin(2 * np.pi * 40 * t)
    return pulse


def _generate_risers(duration_sec: float, sample_rate: int) -> np.ndarray:
    n = int(sample_rate * duration_sec)
    risers = np.zeros(n, dtype=np.float32)
    segment_len = int(sample_rate * 15)

    for seg_start in range(0, n - segment_len // 2, segment_len):
        riser_start = seg_start + segment_len - int(sample_rate * 3)
        riser_dur = int(sample_rate * 3)
        if riser_start < 0 or riser_start + riser_dur > n:
            continue

        t_riser = np.linspace(0, 3, riser_dur, dtype=np.float32)
        freq = 200 * np.exp(t_riser * 0.77)
        phase_arr = np.cumsum(freq / sample_rate) * 2 * np.pi
        riser_wave = np.sin(phase_arr) * t_riser / 3 * 0.06
        risers[riser_start:riser_start + riser_dur] += riser_wave

    return risers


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

    if config.get("sub_bass"):
        audio += _generate_sub_bass(duration_sec, config["drone_hz"], sr)

    if config.get("pulse_hz", 0) > 0:
        audio += _generate_pulse(duration_sec, config["pulse_hz"], sr)

    if config.get("risers"):
        audio += _generate_risers(duration_sec, sr)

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
