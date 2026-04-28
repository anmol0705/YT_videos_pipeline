import json
from pathlib import Path
from rich.console import Console

console = Console()

# --- Keyword banks for SEO (based on top-performing POV/stickman channels 2024-2025) ---
NICHE_KEYWORDS = {
    "crime": ["crime story", "criminal underworld", "cartel story", "drug lord", "heist story"],
    "espionage": ["spy story", "double agent", "undercover", "intelligence", "CIA story"],
    "corruption": ["corrupt cop", "dirty money", "white collar crime", "bribery", "cover up"],
    "military": ["special forces", "military story", "war story", "soldier story", "combat"],
    "hacking": ["hacker story", "cybercrime", "dark web", "cyber attack", "anonymous hacker"],
    "survival": ["survival story", "escape story", "kidnapped", "trapped", "life or death"],
    "medical": ["ethical dilemma", "hospital story", "doctor story", "medical thriller"],
    "law": ["detective story", "FBI story", "investigation", "cold case", "witness protection"],
}


def _get_topic_niche_keywords(title: str) -> list[str]:
    """Extract relevant niche keywords based on title content."""
    title_lower = title.lower()
    matched = []
    for niche, keywords in NICHE_KEYWORDS.items():
        if niche in title_lower or any(kw.split()[0] in title_lower for kw in keywords):
            matched.extend(keywords)
    return matched[:8]


def generate_description(script: dict, audio_manifest: dict) -> str:
    title = script["title"]
    hook = script.get("hook", "What would you do in this impossible situation?")

    # Build timestamps
    timestamps = []
    cumulative_sec = 0.0
    for i, ch_data in enumerate(audio_manifest["chapters"]):
        chapter = script["chapters"][i]
        minutes = int(cumulative_sec // 60)
        seconds = int(cumulative_sec % 60)
        timestamps.append(f"{minutes:02d}:{seconds:02d} - {chapter['title']}")
        cumulative_sec += ch_data["duration_sec"]

    # Extract topic for keyword density in first 2 lines (above the fold)
    topic_phrase = title.replace("POV: You're ", "").replace("POV: You Are ", "")

    # --- ABOVE THE FOLD (first 2-3 lines visible without clicking "Show more") ---
    # These lines MUST contain primary keywords and a click-worthy hook
    above_fold = f"""{hook}

{title} -- What would YOU do if you were {topic_phrase.lower()}? This immersive POV story puts you in control. Every choice has consequences. Every chapter pulls you deeper into a world you can't escape."""

    # --- ENGAGEMENT HOOKS ---
    engagement = """
COMMENT BELOW:
1. What would YOU have done differently?
2. At what chapter did you realize there was no way out?
3. Should there be a PART 2?

If you enjoyed this story, SUBSCRIBE and hit the bell -- new POV stories drop every week."""

    # --- CHAPTERS (critical for YouTube suggested timestamps) ---
    chapter_block = "\n".join(timestamps)

    # --- KEYWORD-RICH PARAGRAPH (helps YouTube classify content) ---
    seo_paragraph = f"""This is an immersive second-person POV storytelling experience. You are the main character. Every decision you make drags you deeper into a world of {topic_phrase.lower()}. Inspired by channels like Odd Dude Explained, this animated stickman story uses dark cinematic visuals and gripping narration to create an experience you won't forget."""

    # --- HASHTAGS (YouTube surfaces up to 3 above the title) ---
    # First 3 hashtags appear above the video title on YouTube -- choose carefully
    hashtags = "#POVStory #StickmanAnimation #WhatWouldYouDo #DarkStory #ImmersiveStory #CrimeStory #AnimatedStory #POV #Storytelling"

    description = f"""{above_fold}

{engagement}

CHAPTERS:
{chapter_block}

{seo_paragraph}

{hashtags}

---
This video is entirely fictional and created for entertainment purposes only. Any resemblance to real persons, living or dead, or actual events is purely coincidental. This content does not encourage, promote, or glorify any illegal activity.

This content was created with the assistance of AI for voiceover and visual support. The story, direction, and production are original creative work.
"""
    return description


def generate_tags(script: dict) -> list[str]:
    title = script["title"]

    # --- PRIMARY TAGS: exact-match what people search for ---
    primary_tags = [
        "pov story",
        "pov you are",
        "pov storytelling",
        "what would you do",
        "stickman animation",
        "stickman story",
        "animated story",
        "dark story",
        "immersive story",
        "second person story",
    ]

    # --- COMPETITOR TAGS: what Odd Dude Explained / Toad Stories rank for ---
    competitor_tags = [
        "odd dude explained",
        "toad stories",
        "pov animation",
        "pov crime story",
        "stickman pov",
        "you are the main character",
        "interactive story",
        "choose your story",
    ]

    # --- TOPIC-SPECIFIC LONG-TAIL TAGS ---
    topic_text = title.replace("POV: You're ", "").replace("POV: You Are ", "").lower()
    topic_tags = [
        f"pov {topic_text}",
        f"pov you are {topic_text}",
        f"{topic_text} story",
        f"{topic_text} animation",
    ]

    # --- NICHE KEYWORDS ---
    niche_tags = _get_topic_niche_keywords(title)

    # --- MOOD/ENVIRONMENT TAGS from script ---
    mood_tags = set()
    for ch in script["chapters"]:
        mood = ch["scene"].get("mood", "")
        env = ch["scene"].get("environment", "")
        if mood:
            mood_tags.add(f"{mood} story")
        if env:
            mood_tags.add(env.replace("_", " ") + " scene")

    # --- BROAD DISCOVERY TAGS ---
    broad_tags = [
        "story time",
        "bedtime story for adults",
        "dark animated story",
        "crime animation",
        "moral dilemma story",
        "gripping story",
    ]

    all_tags = primary_tags + competitor_tags + topic_tags + niche_tags + list(mood_tags)[:6] + broad_tags
    # YouTube allows 500 characters total for tags. Keep under 30 tags.
    seen = set()
    unique_tags = []
    for t in all_tags:
        t_lower = t.lower().strip()
        if t_lower not in seen and t_lower:
            seen.add(t_lower)
            unique_tags.append(t)
        if len(unique_tags) >= 30:
            break
    return unique_tags


def save_metadata(script: dict, audio_manifest: dict, output_dir: Path):
    console.print("[bold cyan]Stage 5b:[/] Generating metadata...")
    output_dir.mkdir(parents=True, exist_ok=True)

    description = generate_description(script, audio_manifest)
    (output_dir / "description.txt").write_text(description)

    tags = generate_tags(script)
    (output_dir / "tags.txt").write_text("\n".join(tags))

    metadata = {
        "title": script["title"],
        "description_hook": script.get("hook", ""),
        "total_duration_sec": audio_manifest["total_duration_sec"],
        "chapters": len(script["chapters"]),
        "tags": tags,
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))

    console.print(f"[bold green]  Metadata saved to {output_dir}[/]")
