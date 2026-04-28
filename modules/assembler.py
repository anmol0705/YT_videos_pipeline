import subprocess
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()


def assemble_final_video(
    video_path: Path,
    audio_manifest: dict,
    ambient_paths: list[Path],
    output_path: Path,
    music_path: Path = None,
) -> Path:
    console.print("[bold cyan]Stage 4:[/] Assembling final video with FFmpeg...")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    concat_audio_path = output_path.parent / "narration_full.mp3"
    concat_ambient_path = output_path.parent / "ambient_full.wav"

    _concat_audio_files(
        [Path(ch["audio_path"]) for ch in audio_manifest["chapters"]],
        concat_audio_path,
    )

    _concat_audio_files(ambient_paths, concat_ambient_path)

    narration_vol = settings.audio.narration_volume
    ambient_vol = settings.audio.ambient_volume
    music_vol = settings.audio.music_volume

    filter_parts = []
    inputs = [
        "-i", str(video_path),
        "-i", str(concat_audio_path),
        "-i", str(concat_ambient_path),
    ]

    filter_parts.append(f"[1:a]volume={narration_vol}[narration];")
    filter_parts.append(f"[2:a]volume={ambient_vol}[ambient];")

    if music_path and music_path.exists():
        # Use -stream_loop instead of aloop to avoid massive memory allocation
        inputs = [
            "-i", str(video_path),
            "-i", str(concat_audio_path),
            "-i", str(concat_ambient_path),
            "-stream_loop", "-1", "-i", str(music_path),
        ]
        filter_parts.append(f"[3:a]volume={music_vol}[music];")
        filter_parts.append("[narration][ambient][music]amix=inputs=3:duration=shortest:normalize=0[aout]")
    else:
        filter_parts.append("[narration][ambient]amix=inputs=2:duration=shortest:normalize=0[aout]")

    filter_complex = "".join(filter_parts)

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(output_path),
    ]

    console.print("  [dim]Mixing audio tracks...[/]")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)

    if result.returncode != 0:
        console.print(f"[red]FFmpeg assembly failed![/]")
        console.print(f"[red]{result.stderr[-1000:]}[/]")
        raise RuntimeError(f"FFmpeg failed: {result.stderr[-500:]}")

    concat_audio_path.unlink(missing_ok=True)
    concat_ambient_path.unlink(missing_ok=True)

    console.print(f"[bold green]  Final video assembled: {output_path}[/]")
    return output_path


def _concat_audio_files(audio_files: list[Path], output_path: Path):
    list_file = output_path.parent / "concat_list.txt"
    list_file.write_text("\n".join(f"file '{f}'" for f in audio_files))

    is_all_mp3 = all(str(f).endswith(".mp3") for f in audio_files)
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy" if is_all_mp3 else "pcm_s16le",
        str(output_path),
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    list_file.unlink(missing_ok=True)

    if result.returncode != 0:
        # Fallback: re-encode everything
        list_file.write_text("\n".join(f"file '{f}'" for f in audio_files))
        cmd_fallback = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(list_file),
            "-acodec", "pcm_s16le",
            str(output_path),
        ]
        result2 = subprocess.run(cmd_fallback, capture_output=True, text=True, timeout=300)
        list_file.unlink(missing_ok=True)
        if result2.returncode != 0:
            raise RuntimeError(f"Audio concat failed: {result2.stderr[-300:]}")
