#!/usr/bin/env python3
"""
Automated YouTube POV Storytelling Video Factory
One command → upload-ready video in the style of "Odd Dude Explained"
"""
import gc
import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel

sys.path.insert(0, str(Path(__file__).parent))
from config.settings import settings

console = Console()


def _slugify(text: str) -> str:
    import re
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text)
    return text[:60]


def _preflight_check() -> bool:
    """Verify all dependencies before starting the pipeline."""
    import subprocess
    ok = True

    # Check Ollama (skip if using manual mode)
    if settings.llm.mode != "manual":
        try:
            import requests
            r = requests.get("http://localhost:11434/v1/models", timeout=5)
            if r.status_code != 200:
                console.print("[red]Ollama is not responding at localhost:11434[/]")
                ok = False
        except Exception:
            console.print("[red]Ollama is not running. Start with: ollama serve[/]")
            ok = False
    else:
        console.print("  [dim]LLM: manual mode (paste to Claude/Gemini)[/]")

    # Check ffmpeg
    result = subprocess.run(["ffmpeg", "-version"], capture_output=True, timeout=5)
    if result.returncode != 0:
        console.print("[red]ffmpeg not found. Install with: sudo apt install ffmpeg[/]")
        ok = False

    # Check node/remotion
    node_modules = settings.remotion_dir / "node_modules"
    if not node_modules.exists():
        console.print("[red]Remotion not installed. Run: cd remotion && npm install[/]")
        ok = False

    # Check disk space
    free_gb = shutil.disk_usage("/").free / (1024**3)
    if free_gb < 3:
        console.print(f"[red]Low disk space: {free_gb:.1f}GB free (need 3GB+)[/]")
        ok = False
    else:
        console.print(f"  [dim]Disk: {free_gb:.1f}GB free[/]")

    return ok


def _unload_ollama_model():
    """Free Ollama's ~4.5GB model from RAM before heavy render."""
    try:
        import requests
        requests.post(
            "http://localhost:11434/api/generate",
            json={"model": settings.llm.model, "keep_alive": 0},
            timeout=10,
        )
    except Exception:
        pass


@click.group(invoke_without_command=True, context_settings={"allow_interspersed_args": True})
@click.argument("topic", required=False, default=None)
@click.option("-c", "--chapters", default=12, help="Number of chapters (default 12)")
@click.option("--voice", default="dramatic_male", help="Voice preset")
@click.option("--llm", type=click.Choice(["ollama", "manual", "hybrid"]), default="ollama", help="LLM mode: ollama (local), manual (paste to AI), hybrid (quality tasks manual)")
@click.option("--from-script", type=click.Path(exists=True), help="Use existing script JSON")
@click.option("--skip-script", is_flag=True, help="Skip script generation")
@click.option("--skip-audio", is_flag=True, help="Skip audio generation")
@click.option("--skip-render", is_flag=True, help="Skip Remotion render")
@click.option("--list-voices", is_flag=True, help="List available voices")
@click.pass_context
def cli(ctx, topic, chapters, voice, llm, from_script, skip_script, skip_audio, skip_render, list_voices):
    """Create a POV storytelling video from a topic.

    \b
    Usage:
      python3 create_video.py "a corrupt border patrol agent"
      python3 create_video.py --llm hybrid "a corrupt border patrol agent"
      python3 create_video.py --llm manual "topic"
      python3 create_video.py --chapters 10 "topic"
      python3 create_video.py topics --niche "Crime"
    """
    # Set LLM mode globally
    settings.llm.mode = llm

    if list_voices:
        _list_voices()
        return

    if ctx.invoked_subcommand is not None:
        return

    if not topic and not from_script:
        console.print("[red]Please provide a topic or use --from-script[/]")
        console.print('Usage: python3 create_video.py "a corrupt border patrol agent"')
        return

    _create_video(topic, chapters, voice, from_script, skip_script, skip_audio, skip_render)


@cli.command()
@click.option("--niche", default="Crime", help="Topic niche")
@click.option("--count", default=10, help="Number of topics")
def topics(niche, count):
    """Generate viral topic ideas."""
    from modules.topic_engine import generate_topics
    generate_topics(niche, count)


@cli.command()
@click.option("--count", default=5, help="Number of videos")
@click.option("--niche", default="Crime", help="Topic niche")
def batch(count, niche):
    """Batch produce multiple videos."""
    from modules.topic_engine import generate_topics
    topic_list = generate_topics(niche, count)
    for i, topic in enumerate(topic_list[:count], 1):
        free_gb = shutil.disk_usage("/").free / (1024**3)
        if free_gb < 5:
            console.print(f"[red]Disk critically low ({free_gb:.1f}GB). Stopping batch.[/]")
            break
        console.print(f"\n[bold]{'='*60}[/]")
        console.print(f"[bold cyan]Video {i}/{count}: {topic}[/]")
        console.print(f"[bold]{'='*60}[/]")
        _create_video(topic, chapters=12, voice="dramatic_male",
                      from_script=None, skip_script=False, skip_audio=False, skip_render=False)
        gc.collect()


@cli.command()
@click.option("--weeks", default=4, help="Number of weeks")
def calendar(weeks):
    """Generate a content calendar."""
    from modules.topic_engine import generate_calendar
    cal = generate_calendar(weeks)
    console.print(f"\n[bold]Content Calendar ({weeks} weeks):[/]")
    for i, entry in enumerate(cal, 1):
        console.print(f"  {i}. [{entry['niche']}] POV: You're {entry['topic']}")


def _create_video(topic, chapters, voice, from_script, skip_script, skip_audio, skip_render):
    start_time = time.time()

    console.print(Panel(
        f"[bold white]Creating: POV: You're {topic or 'from script'}[/]",
        title="[bold cyan]YT Video Factory[/]",
        border_style="cyan",
    ))

    if not _preflight_check():
        console.print("[red]Preflight check failed. Fix issues above and retry.[/]")
        return

    project_slug = _slugify(topic or "custom-script")
    project_dir = settings.output_dir / project_slug
    project_dir.mkdir(parents=True, exist_ok=True)
    audio_dir = project_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    # ─── Stage 1: Script ─────────────────────────────────────────────────────
    if from_script:
        console.print(f"[cyan]Loading script from {from_script}[/]")
        script = json.loads(Path(from_script).read_text())
    elif skip_script:
        script_path = project_dir / "script.json"
        if not script_path.exists():
            console.print("[red]No script found! Cannot skip script generation.[/]")
            return
        script = json.loads(script_path.read_text())
    else:
        from modules.script_writer import generate_script
        script = generate_script(topic, num_chapters=chapters)
        (project_dir / "script.json").write_text(json.dumps(script, indent=2))

    console.print(f"  [green]Title: {script.get('title', 'Unknown')}[/]")
    console.print(f"  [green]Chapters: {len(script.get('chapters', []))}[/]")

    # Free Ollama RAM before the memory-heavy stages
    _unload_ollama_model()

    # ─── Stage 2: Voiceover ──────────────────────────────────────────────────
    if skip_audio:
        manifest_path = audio_dir / "audio_manifest.json"
        if not manifest_path.exists():
            console.print("[red]No audio manifest found! Cannot skip audio.[/]")
            return
        audio_manifest = json.loads(manifest_path.read_text())
    else:
        from modules.voiceover import generate_voiceover
        audio_manifest = generate_voiceover(script, audio_dir)

    # ─── Stage 3: Sound Design + Render (PARALLEL) ───────────────────────────
    from modules.sound_design import generate_all_ambient
    from modules.renderer import build_scene_props, render_video

    scene_props = build_scene_props(script, audio_manifest)
    (project_dir / "scene-props.json").write_text(json.dumps(scene_props, indent=2))

    remotion_output = project_dir / "remotion-output.mp4"

    if skip_render:
        if not remotion_output.exists():
            console.print("[red]No rendered video found! Cannot skip render.[/]")
            return
        ambient_paths = generate_all_ambient(script, audio_manifest, audio_dir)
    else:
        # Run sound design and video render in parallel
        with ThreadPoolExecutor(max_workers=2) as executor:
            ambient_future = executor.submit(
                generate_all_ambient, script, audio_manifest, audio_dir
            )
            render_future = executor.submit(render_video, scene_props, remotion_output)

            ambient_paths = ambient_future.result()
            render_future.result()

    # ─── Stage 4: Assembly ───────────────────────────────────────────────────
    from modules.assembler import assemble_final_video
    music_dir = settings.project_root / "assets" / "music"
    music_files = list(music_dir.glob("*.mp3")) if music_dir.exists() else []
    music_path = music_files[0] if music_files else None

    final_path = project_dir / "final_video.mp4"
    assemble_final_video(remotion_output, audio_manifest, ambient_paths, final_path, music_path)

    # Clean up intermediate files (save 300MB+ per video)
    if final_path.exists() and remotion_output.exists():
        remotion_output.unlink()
    for amb in ambient_paths:
        amb.unlink(missing_ok=True)

    # ─── Stage 5: Thumbnail + Metadata ───────────────────────────────────────
    from modules.thumbnail import generate_thumbnail
    from modules.metadata import save_metadata

    generate_thumbnail(script, project_dir / "thumbnail.png")
    save_metadata(script, audio_manifest, project_dir)

    elapsed = time.time() - start_time
    console.print(f"\n[bold green]{'='*60}[/]")
    console.print(f"[bold green]VIDEO COMPLETE in {elapsed/60:.1f} minutes![/]")
    console.print(f"[bold green]{'='*60}[/]")
    console.print(f"  Output: {project_dir}/")
    console.print(f"  Video:  {final_path}")
    console.print(f"  Thumb:  {project_dir}/thumbnail.png")
    console.print(f"  Desc:   {project_dir}/description.txt")
    console.print(f"  Tags:   {project_dir}/tags.txt")


def _list_voices():
    voices = {
        "dramatic_male": "en-US-GuyNeural (+10% rate) -- dramatic narrator",
        "intense_male": "en-US-ChristopherNeural (+5% rate) -- intense delivery",
        "narrator_male": "en-US-DavisNeural (+0% rate) -- smooth narrator",
        "dark_british": "en-GB-RyanNeural (+5% rate) -- dark British tone",
    }
    console.print("[bold]Available Voice Presets:[/]")
    for name, desc in voices.items():
        console.print(f"  [cyan]{name}[/] -- {desc}")


if __name__ == "__main__":
    cli()
