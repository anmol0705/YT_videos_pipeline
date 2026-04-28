import asyncio
import json
import re
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()


def _estimate_word_duration_weight(word: str) -> float:
    clean = re.sub(r"[^a-zA-Z]", "", word)
    if not clean:
        return 1.0
    vowels = sum(1 for c in clean.lower() if c in "aeiou")
    return max(1.0, len(clean) * 0.5 + vowels * 0.3)


def _sentence_to_word_timings(text: str, start_sec: float, end_sec: float, fps: int) -> list[dict]:
    words = text.split()
    if not words:
        return []

    weights = [_estimate_word_duration_weight(w) for w in words]
    total_weight = sum(weights)
    duration_sec = end_sec - start_sec

    timings = []
    current_sec = start_sec
    for word, weight in zip(words, weights):
        word_dur = (weight / total_weight) * duration_sec
        start_frame = int(current_sec * fps)
        end_frame = int((current_sec + word_dur) * fps)
        timings.append({
            "word": word,
            "startFrame": start_frame,
            "endFrame": end_frame,
        })
        current_sec += word_dur

    return timings


async def _generate_chapter_audio(
    text: str, output_path: Path, subtitle_path: Path, voice: str, rate: str, fps: int
) -> tuple[float, list[dict]]:
    import edge_tts

    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    submaker = edge_tts.SubMaker()

    sentences = []
    with open(output_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                submaker.feed(chunk)
                sentences.append({
                    "text": chunk["text"],
                    "offset_sec": chunk["offset"] / 10_000_000,
                    "duration_sec": chunk["duration"] / 10_000_000,
                })

    srt_content = submaker.get_srt()
    subtitle_path.write_text(srt_content)

    import subprocess
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(output_path)],
        capture_output=True, text=True,
    )
    duration = float(result.stdout.strip()) if result.stdout.strip() else 0.0

    all_captions = []
    for sent in sentences:
        start = sent["offset_sec"]
        end = start + sent["duration_sec"]
        word_timings = _sentence_to_word_timings(sent["text"], start, end, fps)
        all_captions.extend(word_timings)

    return duration, all_captions


def generate_voiceover(script: dict, output_dir: Path) -> dict:
    console.print("[bold cyan]Stage 2:[/] Generating voiceover...")
    output_dir.mkdir(parents=True, exist_ok=True)

    voice = settings.voice.voice
    rate = settings.voice.rate
    fps = settings.video.fps

    chapters_data = []
    total_duration = 0.0

    for chapter in script["chapters"]:
        ch_num = chapter["number"]
        text = chapter["script"]
        audio_path = output_dir / f"chapter_{ch_num:02d}.mp3"
        srt_path = output_dir / f"chapter_{ch_num:02d}.srt"

        console.print(f"  [dim]Generating audio for chapter {ch_num}...[/]")
        duration, captions = asyncio.run(
            _generate_chapter_audio(text, audio_path, srt_path, voice, rate, fps)
        )
        total_duration += duration

        chapters_data.append({
            "number": ch_num,
            "audio_path": str(audio_path),
            "srt_path": str(srt_path),
            "duration_sec": duration,
            "duration_frames": int(duration * fps),
            "captions": captions,
        })

        console.print(f"    [green]Chapter {ch_num}: {duration:.1f}s ({len(captions)} words)[/]")

    console.print(f"[bold green]  Voiceover complete! Total: {total_duration:.0f}s ({total_duration/60:.1f} min)[/]")

    audio_manifest = {
        "chapters": chapters_data,
        "total_duration_sec": total_duration,
        "voice": voice,
        "rate": rate,
    }
    manifest_path = output_dir / "audio_manifest.json"
    manifest_path.write_text(json.dumps(audio_manifest, indent=2))

    return audio_manifest
