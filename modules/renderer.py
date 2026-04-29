import json
import os
import subprocess
from pathlib import Path
from rich.console import Console
from config.settings import settings

console = Console()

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

ACTION_EXPRESSIONS = {
    "fighting": "angry", "pointing_gun": "determined", "aiming": "determined",
    "bleeding": "shocked", "falling": "shocked", "crawling": "fearful",
    "celebrating": "happy", "hiding": "fearful", "kneeling": "sad",
    "counting_money": "sinister", "smoking": "neutral", "pacing": "fearful",
    "running": "fearful",
}

MOOD_EXPRESSIONS = {
    "tense": "determined", "dark": "sinister", "hopeful": "neutral",
    "chaotic": "angry", "suspense": "fearful", "tragic": "sad",
    "action": "determined", "dread": "fearful", "paranoia": "fearful",
    "triumphant": "happy", "desperate": "angry", "melancholy": "sad",
    "sinister": "sinister", "frantic": "angry",
}

MOOD_CAMERA_SEQUENCES = {
    "tense": ["wide_establishing", "closeup_tension", "tracking_follow", "slow_zoom_dread"],
    "dark": ["slow_zoom_dread", "closeup_tension", "dutch_angle_unease", "overhead_surveillance"],
    "hopeful": ["wide_establishing", "tracking_follow", "pull_back_reveal", "wide_establishing"],
    "chaotic": ["shaky_chaos", "dutch_angle_unease", "tracking_follow", "shaky_chaos"],
    "suspense": ["slow_zoom_dread", "closeup_tension", "overhead_surveillance", "tracking_follow"],
    "tragic": ["high_angle_vulnerability", "closeup_tension", "slow_zoom_dread", "pull_back_reveal"],
    "action": ["tracking_follow", "shaky_chaos", "low_angle_power", "dutch_angle_unease"],
    "dread": ["slow_zoom_dread", "high_angle_vulnerability", "closeup_tension", "overhead_surveillance"],
    "paranoia": ["overhead_surveillance", "shaky_chaos", "closeup_tension", "dutch_angle_unease"],
    "triumphant": ["low_angle_power", "pull_back_reveal", "wide_establishing", "tracking_follow"],
    "desperate": ["shaky_chaos", "closeup_tension", "high_angle_vulnerability", "tracking_follow"],
    "melancholy": ["slow_zoom_dread", "wide_establishing", "high_angle_vulnerability", "pull_back_reveal"],
    "sinister": ["dutch_angle_unease", "closeup_tension", "overhead_surveillance", "slow_zoom_dread"],
    "frantic": ["shaky_chaos", "tracking_follow", "dutch_angle_unease", "shaky_chaos"],
}

EXPRESSION_ESCALATION = {
    "determined": ["determined", "angry", "shocked"],
    "fearful": ["fearful", "shocked", "angry"],
    "angry": ["angry", "determined", "sinister"],
    "sinister": ["sinister", "angry", "determined"],
    "sad": ["sad", "determined", "angry"],
    "neutral": ["neutral", "determined", "fearful"],
    "happy": ["happy", "neutral", "determined"],
    "shocked": ["shocked", "fearful", "angry"],
}


def _compute_expression(mood: str, action: str, role: str) -> str:
    if action in ACTION_EXPRESSIONS:
        return ACTION_EXPRESSIONS[action]
    if role == "antagonist":
        return "sinister" if mood not in ("hopeful", "triumphant") else "angry"
    return MOOD_EXPRESSIONS.get(mood, "neutral")


def _split_into_subscenes(scene: dict, scene_frames: int, captions: list, mood: str, fps: int) -> list[dict]:
    min_sub_duration = fps * 10
    max_cuts = min(5, max(3, scene_frames // (fps * 12)))

    if scene_frames < min_sub_duration * 2:
        return []

    # Find natural pause points from captions
    gaps = []
    for i in range(len(captions) - 1):
        gap_size = captions[i + 1].get("startFrame", 0) - captions[i].get("endFrame", 0)
        if gap_size > 3:
            gaps.append((gap_size, captions[i].get("endFrame", 0)))

    gaps.sort(reverse=True)

    # Pick best cut points
    cut_points = sorted([g[1] for g in gaps[:max_cuts - 1]])

    # Filter out cuts too close to start/end or each other
    filtered = []
    for cp in cut_points:
        if cp < min_sub_duration or cp > scene_frames - min_sub_duration:
            continue
        if filtered and cp - filtered[-1] < min_sub_duration:
            continue
        filtered.append(cp)

    if not filtered:
        # Fall back to even splits
        num_splits = min(3, max(2, scene_frames // (fps * 15)))
        chunk = scene_frames // num_splits
        filtered = [chunk * i for i in range(1, num_splits)]

    # Build sub-scenes
    camera_seq = MOOD_CAMERA_SEQUENCES.get(mood, MOOD_CAMERA_SEQUENCES["tense"])
    characters = scene.get("characters", [])
    props = scene.get("props", [])
    base_expression = _compute_expression(mood, characters[0]["action"] if characters else "standing", "protagonist")
    escalation = EXPRESSION_ESCALATION.get(base_expression, [base_expression] * 4)

    boundaries = [0] + filtered + [scene_frames]
    sub_scenes = []

    for i in range(len(boundaries) - 1):
        start = boundaries[i]
        end = boundaries[i + 1]
        duration = end - start

        camera = camera_seq[i % len(camera_seq)]

        # Vary character positions slightly per sub-scene
        sub_chars = []
        for j, char in enumerate(characters):
            x_shift = (i * 0.06) * (1 if j == 0 else -1)
            expr = escalation[min(i, len(escalation) - 1)] if char.get("role") == "protagonist" else char.get("expression", "neutral")
            sub_chars.append({
                "role": char["role"],
                "action": char["action"],
                "x": min(0.85, max(0.15, char["x"] + x_shift)),
                "y": char["y"],
                "expression": expr,
            })

        # Distribute props across sub-scenes
        sub_props = props[i::len(boundaries) - 1] if props else []
        if not sub_props and i == 0:
            sub_props = props[:2]

        sub_scenes.append({
            "camera": camera,
            "characters": sub_chars,
            "durationInFrames": duration,
            "props": sub_props,
        })

    return sub_scenes


def build_scene_props(script: dict, audio_manifest: dict) -> dict:
    fps = settings.video.fps
    title_frames = int(settings.video.chapter_title_duration_sec * fps)
    transition_frames = int(settings.video.transition_duration_sec * fps)

    chapters_props = []
    for i, chapter in enumerate(script["chapters"]):
        audio_data = audio_manifest["chapters"][i]
        scene_frames = audio_data["duration_frames"]

        characters = []
        for j, char in enumerate(chapter["scene"].get("characters", [])):
            action = char.get("action", "standing")
            if action not in VALID_ACTIONS:
                action = "standing"
            role = char.get("role", "bystander")
            mood = chapter["scene"].get("mood", "tense")
            if mood not in VALID_MOODS:
                mood = "tense"
            expression = _compute_expression(mood, action, role)
            characters.append({
                "role": role,
                "action": action,
                "x": 0.3 + j * 0.25,
                "y": 0.7,
                "expression": expression,
            })

        mood = chapter["scene"].get("mood", "tense")
        if mood not in VALID_MOODS:
            mood = "tense"

        scene_data = {
            "environment": chapter["scene"].get("environment", "street"),
            "timeOfDay": chapter["scene"].get("time_of_day", "night"),
            "weather": chapter["scene"].get("weather", "clear"),
            "characters": characters,
            "camera": chapter["scene"].get("camera", "wide_establishing"),
            "props": chapter["scene"].get("props", []),
            "mood": mood,
        }

        captions = audio_data.get("captions", [])
        sub_scenes = _split_into_subscenes(scene_data, scene_frames, captions, mood, fps)

        chapter_data = {
            "number": chapter["number"],
            "title": chapter["title"],
            "titleDurationInFrames": title_frames,
            "transitionDurationInFrames": transition_frames,
            "sceneDurationInFrames": scene_frames,
            "durationInFrames": title_frames + scene_frames + transition_frames,
            "scene": scene_data,
            "captions": captions,
        }

        if sub_scenes:
            chapter_data["subScenes"] = sub_scenes

        chapters_props.append(chapter_data)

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
