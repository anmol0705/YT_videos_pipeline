import json
import re
from pathlib import Path
from openai import OpenAI
from rich.console import Console
from config.settings import settings

console = Console()

# ─── Valid enum sets (must match renderer.py and prompt templates) ───────────

VALID_ENVIRONMENTS = {
    "warehouse", "street", "prison", "mansion", "bar", "alley", "rooftop",
    "car_interior", "interrogation_room", "desert", "office", "hospital",
    "apartment", "jungle", "docks", "courtroom", "border_crossing", "airport",
    "hotel_room", "underground_tunnel", "parking_garage", "yacht", "cemetery",
    "train", "nightclub", "church", "lab", "bunker", "penthouse", "market",
}

VALID_TIMES = {"dawn", "morning", "noon", "dusk", "night", "midnight"}

VALID_WEATHER = {"clear", "rain", "storm", "fog", "snow"}

VALID_ROLES = {"protagonist", "antagonist", "ally", "bystander", "authority"}

VALID_ACTIONS = {
    "standing", "walking", "running", "sitting", "fighting", "pointing_gun",
    "kneeling", "hiding", "counting_money", "on_phone", "bleeding",
    "celebrating", "driving", "handshake", "talking", "smoking", "watching",
    "typing", "pacing", "aiming", "crawling", "falling",
}

VALID_CAMERAS = {
    "wide_establishing", "closeup_tension", "slow_zoom_dread", "shaky_chaos",
    "dutch_angle_unease", "pull_back_reveal", "overhead_surveillance",
    "tracking_follow", "low_angle_power", "high_angle_vulnerability",
}

VALID_PROPS = {
    "gun", "briefcase_money", "phone", "badge", "knife", "handcuffs",
    "envelope", "laptop", "suitcase", "cigarette", "car_keys", "documents",
    "drugs_package", "radio", "binoculars", "passport", "camera", "bottle",
    "newspaper", "flashlight",
}

VALID_MOODS = {
    "tense", "dark", "hopeful", "chaotic", "suspense", "tragic", "action",
    "dread", "paranoia", "triumphant", "desperate", "melancholy", "sinister",
    "frantic",
}

# ─── Fuzzy correction map for common 7B model mistakes ─────────────────────

_ENUM_CORRECTIONS = {
    # moods the model invents
    "torn": "tense", "betrayal": "sinister", "mysterious": "suspense",
    "anxious": "tense", "angry": "chaotic", "sad": "melancholy",
    "scary": "dread", "horror": "dread", "calm": "hopeful",
    "intense": "tense", "grim": "dark", "fearful": "dread",
    "nervous": "paranoia", "excited": "action", "somber": "melancholy",
    "ominous": "sinister", "eerie": "dread", "thrilling": "action",
    "peaceful": "hopeful", "dramatic": "tense", "vengeful": "dark",
    "relief": "hopeful", "panic": "frantic", "fury": "chaotic",
    "menacing": "sinister", "haunting": "dread", "oppressive": "dark",
    "foreboding": "dread", "resigned": "melancholy", "mournful": "tragic",
    "suspenseful": "suspense", "gritty": "dark", "bleak": "dark",
    "urgent": "frantic", "sorrowful": "tragic", "vengence": "dark",
    # actions the model invents
    "approaches": "walking", "hands": "standing", "stands_still": "standing",
    "hands briefcase_and_pistol": "standing", "hands passport": "standing",
    "handing": "standing", "approaching": "walking", "running_away": "running",
    "crouching": "hiding", "lying": "crawling", "shooting": "aiming",
    "punching": "fighting", "crying": "kneeling", "dead": "bleeding",
    "leaning": "standing", "whispering": "talking", "yelling": "talking",
    "searching": "watching", "waiting": "standing", "drinking": "sitting",
    "praying": "kneeling", "sneaking": "walking", "reaching": "standing",
    "observing": "watching", "arguing": "talking", "fleeing": "running",
    "collapsing": "falling", "limping": "walking", "surrendering": "kneeling",
    "threatening": "aiming", "negotiating": "talking", "escaping": "running",
    "loading": "standing", "dialing": "on_phone", "calling": "on_phone",
    "texting": "on_phone", "firing": "aiming", "stabbing": "fighting",
    # environments the model invents
    "room": "apartment", "house": "apartment", "home": "apartment",
    "building": "office", "forest": "jungle", "woods": "jungle",
    "beach": "docks", "ocean": "docks", "warehouse_district": "warehouse",
    "back_alley": "alley", "dark_alley": "alley", "subway": "train",
    "metro": "train", "club": "nightclub", "restaurant": "bar",
    "cafe": "bar", "basement": "bunker", "tunnel": "underground_tunnel",
    "dock": "docks", "court": "courtroom", "jail": "prison",
    "cell": "prison", "border": "border_crossing", "plane": "airport",
    "safehouse": "apartment", "safe_house": "apartment", "cabin": "apartment",
    "garage": "parking_garage", "pier": "docks", "harbor": "docks",
    "harbour": "docks", "swamp": "jungle", "river": "docks",
    "highway": "street", "road": "street", "bridge": "street",
    "motel": "hotel_room", "hotel": "hotel_room", "warehouse_floor": "warehouse",
    # props the model invents
    "pistol": "gun", "revolver": "gun", "rifle": "gun", "money": "briefcase_money",
    "cash": "briefcase_money", "bills": "briefcase_money", "drugs": "drugs_package",
    "cocaine": "drugs_package", "heroin": "drugs_package", "keys": "car_keys",
    "handgun": "gun", "weapon": "gun", "paper": "documents", "papers": "documents",
    "file": "documents", "files": "documents", "mobile": "phone",
    "cellphone": "phone", "cell_phone": "phone", "walkie_talkie": "radio",
    "binocular": "binoculars", "torch": "flashlight", "letter": "envelope",
    "briefcase": "briefcase_money", "cuffs": "handcuffs", "id": "badge",
    "id_card": "badge", "credentials": "badge", "folder": "documents",
    "map": "documents", "contract": "documents", "receipt": "documents",
    "photograph": "documents", "photo": "documents",
}


def _get_client() -> OpenAI:
    return OpenAI(base_url=settings.llm.base_url, api_key=settings.llm.api_key)


def _call_llm(
    messages: list[dict],
    temperature: float = None,
    max_tokens: int = None,
) -> str:
    """Call the LLM with retry on empty response."""
    client = _get_client()
    temp = temperature if temperature is not None else settings.llm.temperature
    tokens = max_tokens or settings.llm.max_tokens

    for attempt in range(2):
        response = client.chat.completions.create(
            model=settings.llm.model,
            messages=messages,
            temperature=temp,
            max_tokens=tokens,
        )
        text = response.choices[0].message.content
        if text and text.strip():
            return text
        console.print(f"  [yellow]Empty response, retrying (attempt {attempt + 1})...[/]")

    raise ValueError("LLM returned empty response after 2 attempts")


def _extract_json(text: str) -> dict | list:
    """Extract JSON from LLM response with multiple fallback strategies.

    7B models often produce:
    - Markdown fences around JSON
    - Trailing commas
    - Truncated output (missing closing brackets)
    - Preamble text before the JSON
    This function handles all of these cases.
    """
    text = text.strip()

    # Strip markdown code fences
    if "```" in text:
        text = re.sub(r"^```(?:json)?\s*\n?", "", text)
        text = re.sub(r"\n?\s*```\s*$", "", text)
        text = text.strip()

    # Strategy 1: direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Strategy 2: find outermost JSON structure by bracket matching
    for start_char, end_char in [("[", "]"), ("{", "}")]:
        start_idx = text.find(start_char)
        if start_idx == -1:
            continue
        depth = 0
        in_string = False
        escape_next = False
        for i in range(start_idx, len(text)):
            c = text[i]
            if escape_next:
                escape_next = False
                continue
            if c == "\\":
                escape_next = True
                continue
            if c == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if c == start_char:
                depth += 1
            elif c == end_char:
                depth -= 1
                if depth == 0:
                    candidate = text[start_idx:i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        # Try fixing trailing commas
                        fixed = re.sub(r",\s*([}\]])", r"\1", candidate)
                        try:
                            return json.loads(fixed)
                        except json.JSONDecodeError:
                            break

    # Strategy 3: repair truncated output
    # The model hit max_tokens and the JSON was cut off
    cleaned = text
    # Find the start of JSON
    for start_char in ("[", "{"):
        idx = cleaned.find(start_char)
        if idx != -1:
            cleaned = cleaned[idx:]
            break

    # Remove trailing commas
    cleaned = re.sub(r",\s*$", "", cleaned)
    # Fix trailing commas before closing brackets
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)

    # Count unclosed brackets and close them
    open_braces = 0
    open_brackets = 0
    in_string = False
    escape_next = False
    for c in cleaned:
        if escape_next:
            escape_next = False
            continue
        if c == "\\":
            escape_next = True
            continue
        if c == '"':
            in_string = not in_string
            continue
        if in_string:
            continue
        if c == "{":
            open_braces += 1
        elif c == "}":
            open_braces -= 1
        elif c == "[":
            open_brackets += 1
        elif c == "]":
            open_brackets -= 1

    # If we're inside an unclosed string, try to close it
    if in_string:
        cleaned += '"'

    # Close any unclosed structures (innermost first)
    # This is a heuristic: close braces then brackets
    if open_braces > 0 or open_brackets > 0:
        # Try to make the last object complete by closing braces first
        cleaned += "}" * max(open_braces, 0)
        cleaned += "]" * max(open_brackets, 0)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    raise ValueError(f"Could not extract valid JSON. First 500 chars: {text[:500]}")


def _correct_enum(value: str, valid_set: set, fallback: str) -> str:
    """Correct an enum value: exact match -> fuzzy correction -> substring match -> fallback."""
    if not value or not isinstance(value, str):
        return fallback
    normalized = value.strip().lower().replace(" ", "_").replace("-", "_")
    if normalized in valid_set:
        return normalized
    if normalized in _ENUM_CORRECTIONS:
        corrected = _ENUM_CORRECTIONS[normalized]
        if corrected in valid_set:
            return corrected
    # Substring match: e.g. "standing_still" contains "standing"
    for valid in valid_set:
        if valid in normalized or normalized in valid:
            return valid
    return fallback


def _validate_and_fix_chapter(chapter: dict) -> dict:
    """Validate and fix all enum values in a single chapter."""
    if "scene" not in chapter:
        chapter["scene"] = {}

    scene = chapter["scene"]

    scene["environment"] = _correct_enum(
        scene.get("environment", ""), VALID_ENVIRONMENTS, "street"
    )
    scene["time_of_day"] = _correct_enum(
        scene.get("time_of_day", ""), VALID_TIMES, "night"
    )
    scene["weather"] = _correct_enum(
        scene.get("weather", ""), VALID_WEATHER, "clear"
    )
    scene["camera"] = _correct_enum(
        scene.get("camera", ""), VALID_CAMERAS, "wide_establishing"
    )
    scene["mood"] = _correct_enum(
        scene.get("mood", ""), VALID_MOODS, "tense"
    )

    # Fix characters
    characters = scene.get("characters", [])
    if not isinstance(characters, list):
        characters = []
    fixed_chars = []
    for char in characters:
        if not isinstance(char, dict):
            continue
        fixed_chars.append({
            "role": _correct_enum(char.get("role", ""), VALID_ROLES, "bystander"),
            "action": _correct_enum(char.get("action", ""), VALID_ACTIONS, "standing"),
        })
    if not fixed_chars:
        fixed_chars = [{"role": "protagonist", "action": "standing"}]
    scene["characters"] = fixed_chars

    # Fix props
    props = scene.get("props", [])
    if not isinstance(props, list):
        props = []
    fixed_props = []
    for prop in props:
        corrected = _correct_enum(prop, VALID_PROPS, None)
        if corrected and corrected not in fixed_props:
            fixed_props.append(corrected)
    if not fixed_props:
        fixed_props = ["phone"]
    scene["props"] = fixed_props

    chapter["scene"] = scene

    # Ensure required fields exist
    if "number" not in chapter:
        chapter["number"] = 1
    if "title" not in chapter or not chapter["title"]:
        chapter["title"] = f"Chapter {chapter['number']}"
    if "script" not in chapter:
        chapter["script"] = ""

    return chapter


def _build_topic_title(topic: str) -> str:
    """Keep the article (a/an/the) for grammatical correctness.
    Use sentence-style casing with key words capitalized.
    Preserve acronyms like FBI, CIA, DEA, etc."""
    topic = topic.strip()
    acronyms = {
        "fbi", "cia", "dea", "nsa", "atf", "interpol", "mi5", "mi6",
        "swat", "nato", "usa", "uk", "isis", "kgb", "lapd", "nypd", "ceo", "cfo",
    }
    minor_words = {
        "a", "an", "the", "in", "on", "at", "for", "to", "of", "who",
        "with", "and", "but", "or", "is", "was", "are", "you",
    }
    words = topic.lower().split()
    result = []
    for i, w in enumerate(words):
        # Check base word without possessive/contraction suffix
        base = w.rstrip("'s").rstrip("'s")
        if base in acronyms:
            result.append(base.upper() + w[len(base):])
        elif i == 0 or w not in minor_words:
            result.append(w.capitalize())
        else:
            result.append(w)
    return " ".join(result)


# ─── Outline generation ────────────────────────────────────────────────────

def _generate_outline(topic: str, topic_title: str, num_chapters: int) -> dict:
    """Generate a story outline to guide chunked chapter generation."""
    console.print("  [dim]Generating story outline...[/]")

    template = Path(settings.project_root / "templates" / "outline_prompt.txt").read_text()
    prompt = template.format(
        topic=topic,
        topic_title=topic_title,
        num_chapters=num_chapters,
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a screenwriter. "
                "Respond with ONLY valid JSON. No markdown fences. "
                "No explanation before or after the JSON."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    text = _call_llm(messages, temperature=0.8, max_tokens=2048)
    outline = _extract_json(text)

    # Handle if the model returned just an array of outline items
    if isinstance(outline, list):
        outline = {
            "title": f"POV: You Are {topic_title}",
            "hook": "",
            "outline": outline,
        }

    console.print(f"  [green]Outline: {len(outline.get('outline', []))} chapter summaries[/]")
    return outline


# ─── Chunked chapter generation ────────────────────────────────────────────

def _generate_chapter_batch(
    topic_title: str,
    outline: dict,
    batch_start: int,
    batch_end: int,
    num_chapters: int,
    previous_chapters: list[dict],
) -> list[dict]:
    """Generate a batch of chapters (e.g., 1-4) in one LLM call.

    Uses ~2000 output tokens for 4 chapters at 275 words each,
    well within the 4096 max_tokens limit.
    """
    # Build context from outline + previous chapters
    story_context_parts = []

    # Include the full outline for narrative coherence
    outline_items = outline.get("outline", [])
    if outline_items:
        outline_text = "STORY OUTLINE (follow this plan):\n"
        for item in outline_items:
            num = item.get("number", "?")
            title = item.get("title", "")
            summary = item.get("summary", "")
            outline_text += f"  Ch {num}: {title} -- {summary}\n"
        story_context_parts.append(outline_text)

    # Include tail-end of previously written chapters for continuity
    if previous_chapters:
        prev_text = "PREVIOUSLY WRITTEN (continue from here, maintain continuity):\n"
        for ch in previous_chapters[-2:]:  # Only last 2 for token efficiency
            script = ch.get("script", "")
            # Get last ~80 words as context
            words = script.split()
            tail = " ".join(words[-80:]) if len(words) > 80 else script
            prev_text += f"  Chapter {ch['number']} \"{ch.get('title', '')}\" ended with: ...{tail}\n\n"
        story_context_parts.append(prev_text)
    else:
        story_context_parts.append(
            "This is the beginning of the story. "
            "Start with an irresistible cold open -- "
            "drop the viewer mid-action in the first sentence."
        )

    story_context = "\n".join(story_context_parts)

    template = Path(settings.project_root / "templates" / "script_prompt.txt").read_text()
    prompt = template.format(
        topic_title=topic_title,
        batch_start=batch_start,
        batch_end=batch_end,
        num_chapters=num_chapters,
        story_context=story_context,
    )

    messages = [
        {
            "role": "system",
            "content": (
                "You are a screenwriter for immersive YouTube POV videos. "
                "You write in second person present tense. "
                "Output ONLY a valid JSON array of chapter objects. "
                "No markdown fences. No explanation. "
                "Start your response with [{"
            ),
        },
        {"role": "user", "content": prompt},
    ]

    text = _call_llm(
        messages,
        temperature=settings.llm.temperature,
        max_tokens=settings.llm.max_tokens,
    )

    # The prompt ends with "[" to prime the model.
    # Prepend it if the model started with "{" instead of "[{"
    stripped = text.strip()
    if stripped.startswith("{") and not stripped.startswith("["):
        text = "[" + text

    chapters = _extract_json(text)

    # If the model returned a wrapper object instead of an array
    if isinstance(chapters, dict):
        chapters = chapters.get("chapters", [])

    if not isinstance(chapters, list):
        raise ValueError(f"Expected JSON array of chapters, got {type(chapters)}")

    return chapters


# ─── Critique and rewrite ──────────────────────────────────────────────────

def _critique_and_rewrite(chapters: list[dict], num_chapters: int) -> list[dict]:
    """Identify weak chapters and rewrite them individually."""
    console.print("  [dim]Quality check: identifying weak chapters...[/]")

    # Build a compact summary for critique (token-efficient)
    critique_items = []
    for ch in chapters:
        word_count = len(ch.get("script", "").split())
        script_preview = ch.get("script", "")[:200]
        critique_items.append({
            "number": ch["number"],
            "title": ch.get("title", ""),
            "word_count": word_count,
            "preview": script_preview + "...",
        })

    template = Path(settings.project_root / "templates" / "critique_prompt.txt").read_text()
    prompt = template.format(chapters_json=json.dumps(critique_items, indent=1))

    messages = [
        {
            "role": "system",
            "content": (
                "You are a script editor. "
                "Output ONLY valid JSON. No markdown. No explanation."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    try:
        text = _call_llm(messages, temperature=0.5, max_tokens=1024)
        critique = _extract_json(text)
    except (ValueError, json.JSONDecodeError) as e:
        console.print(f"  [yellow]Critique parse failed ({e}), using word-count check only...[/]")
        critique = {"weak": []}

    # Collect weak chapters from LLM critique
    weak_numbers = set()
    weak_reasons = {}

    for item in critique.get("weak", []):
        if isinstance(item, dict):
            num = item.get("number")
            reason = item.get("reason", "flagged as weak by editor")
        elif isinstance(item, (int, float)):
            num = int(item)
            reason = "flagged as weak by editor"
        else:
            continue
        if num:
            weak_numbers.add(num)
            weak_reasons[num] = reason

    # Automatic check: any chapter under 180 words is too short
    for ch in chapters:
        word_count = len(ch.get("script", "").split())
        if word_count < 180:
            weak_numbers.add(ch["number"])
            weak_reasons[ch["number"]] = f"too short ({word_count} words, need 250-300)"

    if not weak_numbers:
        console.print("  [green]All chapters passed quality check[/]")
        return chapters

    console.print(f"  [yellow]Rewriting weak chapters: {sorted(weak_numbers)}[/]")

    # Rewrite each weak chapter individually for reliability
    rewrite_template = Path(settings.project_root / "templates" / "rewrite_prompt.txt").read_text()

    for ch_num in sorted(weak_numbers):
        chapter = next((c for c in chapters if c["number"] == ch_num), None)
        if not chapter:
            continue

        reason = weak_reasons.get(ch_num, "needs improvement")
        prompt = rewrite_template.format(
            reason=reason,
            chapter_json=json.dumps(chapter, indent=1),
            chapter_number=ch_num,
        )

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a screenwriter. Rewrite this chapter to be better. "
                    "Output ONLY a valid JSON object. No markdown. No explanation. "
                    "Start your response with {"
                ),
            },
            {"role": "user", "content": prompt},
        ]

        try:
            text = _call_llm(messages, temperature=0.75, max_tokens=2048)
            rewrite = _extract_json(text)
            if isinstance(rewrite, dict) and "script" in rewrite:
                rewrite["number"] = ch_num
                rewrite = _validate_and_fix_chapter(rewrite)
                for i, ch in enumerate(chapters):
                    if ch["number"] == ch_num:
                        chapters[i] = rewrite
                        new_wc = len(rewrite.get("script", "").split())
                        console.print(f"    [green]Chapter {ch_num} rewritten ({new_wc} words)[/]")
                        break
        except (ValueError, json.JSONDecodeError) as e:
            console.print(f"    [yellow]Rewrite failed for chapter {ch_num}: {e}[/]")

    return chapters


# ─── Main entry point ──────────────────────────────────────────────────────

def generate_script(topic: str, num_chapters: int = 12) -> dict:
    """Generate a complete script using chunked multi-pass strategy.

    Strategy:
    1. Generate a story outline (titles + summaries for all chapters)
    2. Generate chapters in batches of 4 (3 LLM calls for 12 chapters)
    3. Validate and fix all enum values in every chapter
    4. Critique pass: identify weak chapters and rewrite them
    """
    console.print(f"[bold cyan]Stage 1:[/] Generating script for '{topic}'...")

    topic_title = _build_topic_title(topic)

    # ── Pass 1: Generate story outline ──
    outline = _generate_outline(topic, topic_title, num_chapters)
    title = outline.get("title", f"POV: You Are {topic_title}")
    hook = outline.get("hook", "")

    # ── Pass 2: Generate chapters in batches of 4 ──
    batch_size = 4
    all_chapters = []

    for batch_idx in range(0, num_chapters, batch_size):
        batch_start = batch_idx + 1
        batch_end = min(batch_idx + batch_size, num_chapters)
        batch_label = f"{batch_start}-{batch_end}"

        console.print(f"  [dim]Generating chapters {batch_label}...[/]")

        success = False
        for attempt in range(3):
            try:
                batch_chapters = _generate_chapter_batch(
                    topic_title=topic_title,
                    outline=outline,
                    batch_start=batch_start,
                    batch_end=batch_end,
                    num_chapters=num_chapters,
                    previous_chapters=all_chapters,
                )

                # Validate and fix every chapter
                for j in range(len(batch_chapters)):
                    batch_chapters[j] = _validate_and_fix_chapter(batch_chapters[j])

                # Enforce correct numbering
                expected_numbers = list(range(batch_start, batch_end + 1))
                for j, ch in enumerate(batch_chapters):
                    if j < len(expected_numbers):
                        ch["number"] = expected_numbers[j]

                all_chapters.extend(batch_chapters)
                wc = sum(len(ch.get("script", "").split()) for ch in batch_chapters)
                console.print(
                    f"    [green]Chapters {batch_label}: "
                    f"{len(batch_chapters)} chapters, {wc} words[/]"
                )
                success = True
                break

            except (ValueError, json.JSONDecodeError, KeyError) as e:
                console.print(
                    f"    [yellow]Batch {batch_label} attempt {attempt + 1} failed: {e}[/]"
                )

        if not success:
            console.print(
                f"    [red]Batch {batch_label} failed after 3 attempts, "
                f"inserting placeholder chapters[/]"
            )
            for num in range(batch_start, batch_end + 1):
                all_chapters.append(_validate_and_fix_chapter({
                    "number": num,
                    "title": f"Chapter {num}",
                    "script": "",
                    "scene": {},
                }))

    # ── Pass 3: Critique and rewrite weak chapters ──
    console.print("  [dim]Pass 3: Quality check and rewrite...[/]")
    all_chapters = _critique_and_rewrite(all_chapters, num_chapters)

    # ── Assemble final script ──
    script = {
        "title": title,
        "hook": hook,
        "chapters": all_chapters,
    }

    _validate_script(script, num_chapters)
    console.print("[bold green]  Script generation complete![/]")
    return script


def _validate_script(script: dict, expected_chapters: int):
    """Validate the final script and report statistics."""
    assert "title" in script, "Script missing title"
    assert "chapters" in script, "Script missing chapters"
    chapters = script["chapters"]

    if len(chapters) < expected_chapters:
        console.print(
            f"  [yellow]Warning: {len(chapters)}/{expected_chapters} chapters generated[/]"
        )

    total_words = 0
    for ch in chapters:
        assert "script" in ch, f"Chapter {ch.get('number')} missing script text"
        assert "scene" in ch, f"Chapter {ch.get('number')} missing scene direction"
        assert "title" in ch, f"Chapter {ch.get('number')} missing title"

        word_count = len(ch["script"].split())
        total_words += word_count
        if word_count < 100 and word_count > 0:
            console.print(
                f"  [yellow]Warning: Chapter {ch['number']} only {word_count} words[/]"
            )

    avg = total_words // max(len(chapters), 1)
    console.print(f"  [dim]Total: {total_words} words, {len(chapters)} chapters, avg {avg} w/ch[/]")


def generate_topics(niche: str = "Crime", count: int = 10) -> list[str]:
    """Generate topic ideas. Kept for backward compatibility with imports."""
    prompt = f"""Generate {count} viral YouTube video topics for the niche: {niche}

Each topic should be a dramatic role/scenario that works with "POV: You Are..."
Think: moral dilemmas, dangerous occupations, criminal underworld, espionage, corruption.

Topics should be:
- Specific (not generic)
- Have inherent conflict/tension
- Appeal to curiosity and adrenaline
- Be searchable on YouTube

Respond with ONLY a JSON array of strings. Example: ["a corrupt border patrol agent", "the FBI's most wanted hacker"]"""

    text = _call_llm([
        {"role": "system", "content": "Output ONLY a JSON array of strings. No explanation."},
        {"role": "user", "content": prompt},
    ])
    return _extract_json(f'{{"topics": {text}}}').get("topics", json.loads(text))
