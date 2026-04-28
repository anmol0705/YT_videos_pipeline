import json
import os
import subprocess
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()


def build_scene_props(script: dict, audio_manifest: dict) -> dict:
    fps = settings.video.fps
    title_frames = int(settings.video.chapter_title_duration_sec * fps)
    transition_frames = int(settings.video.transition_duration_sec * fps)

    VALID_ACTIONS = {
        "standing", "walking", "running", "sitting", "fighting", "pointing_gun",
        "kneeling", "hiding", "counting_money", "on_phone", "bleeding",
        "celebrating", "driving", "handshake", "talking", "smoking", "watching",
        "typing", "pacing", "aiming", "crawling", "falling",
    }
    VALID_MOODS = {
        "tense", "dark", "hopeful", "chaotic", "suspense", "tragic", "action",
        "dread", "paranoia", "triumphant", "desperate", "melancholy", "sinister", "frantic",
    }

    chapters_props = []
    for i, chapter in enumerate(script["chapters"]):
        audio_data = audio_manifest["chapters"][i]
        scene_frames = audio_data["duration_frames"]

        characters = []
        for j, char in enumerate(chapter["scene"].get("characters", [])):
            action = char.get("action", "standing")
            if action not in VALID_ACTIONS:
                action = "standing"
            characters.append({
                "role": char.get("role", "bystander"),
                "action": action,
                "x": 0.3 + j * 0.25,
                "y": 0.7,
            })

        mood = chapter["scene"].get("mood", "tense")
        if mood not in VALID_MOODS:
            mood = "tense"

        chapters_props.append({
            "number": chapter["number"],
            "title": chapter["title"],
            "titleDurationInFrames": title_frames,
            "transitionDurationInFrames": transition_frames,
            "sceneDurationInFrames": scene_frames,
            "durationInFrames": title_frames + scene_frames + transition_frames,
            "scene": {
                "environment": chapter["scene"].get("environment", "street"),
                "timeOfDay": chapter["scene"].get("time_of_day", "night"),
                "weather": chapter["scene"].get("weather", "clear"),
                "characters": characters,
                "camera": chapter["scene"].get("camera", "wide_establishing"),
                "props": chapter["scene"].get("props", []),
                "mood": mood,
            },
            "captions": audio_data.get("captions", []),
        })

    total_frames = sum(ch["durationInFrames"] for ch in chapters_props)

    return {
        "fps": fps,
        "width": settings.video.width,
        "height": settings.video.height,
        "totalDurationInFrames": total_frames,
        "chapters": chapters_props,
    }


def render_video(scene_props: dict, output_path: Path) -> Path:
    console.print("[bold cyan]Stage 3b:[/] Rendering video with Remotion...")

    props_path = settings.remotion_dir / "src" / "data" / "scene-props.json"
    props_path.parent.mkdir(parents=True, exist_ok=True)
    props_path.write_text(json.dumps(scene_props, indent=2))

    output_path.parent.mkdir(parents=True, exist_ok=True)

    concurrency = settings.video.concurrency
    heap_size = 2048 if concurrency >= 2 else 1536

    cmd = [
        "npx", "remotion", "render",
        "src/index.ts",
        "StoryVideo",
        str(output_path),
        "--props", str(props_path),
        "--concurrency", str(concurrency),
        "--timeout", "300000",
    ]

    console.print(f"  [dim]Rendering {scene_props['totalDurationInFrames']} frames (concurrency={concurrency})...[/]")

    env = {**os.environ, "NODE_OPTIONS": f"--max-old-space-size={heap_size}"}

    process = subprocess.Popen(
        cmd,
        cwd=str(settings.remotion_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
    )

    last_progress = ""
    for line in process.stdout:
        line = line.strip()
        if "Rendered" in line or "Stitched" in line:
            if line != last_progress:
                console.print(f"  [dim]{line}[/]")
                last_progress = line

    process.wait()

    if process.returncode != 0:
        console.print("[red]Remotion render failed![/]")
        raise RuntimeError("Remotion render failed")

    console.print(f"[bold green]  Video rendered: {output_path}[/]")
    return output_path
