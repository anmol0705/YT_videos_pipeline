from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from rich.console import Console
from config.settings import settings
import random

console = Console()

MOOD_COLORS = {
    "tense": {"bg": (15, 15, 25), "accent": (255, 40, 40), "text": (255, 255, 255), "glow": (255, 60, 60)},
    "dark": {"bg": (10, 10, 15), "accent": (180, 40, 255), "text": (255, 255, 255), "glow": (200, 60, 255)},
    "hopeful": {"bg": (15, 25, 40), "accent": (60, 200, 255), "text": (255, 255, 255), "glow": (60, 220, 255)},
    "chaotic": {"bg": (25, 10, 10), "accent": (255, 140, 0), "text": (255, 255, 255), "glow": (255, 160, 0)},
    "suspense": {"bg": (10, 15, 20), "accent": (0, 255, 120), "text": (255, 255, 255), "glow": (0, 255, 140)},
    "tragic": {"bg": (15, 10, 20), "accent": (150, 100, 255), "text": (255, 255, 255), "glow": (170, 120, 255)},
    "action": {"bg": (20, 10, 5), "accent": (255, 80, 0), "text": (255, 255, 255), "glow": (255, 100, 0)},
    "dread": {"bg": (8, 8, 12), "accent": (220, 0, 0), "text": (255, 255, 255), "glow": (240, 0, 0)},
    "paranoia": {"bg": (10, 15, 10), "accent": (0, 255, 100), "text": (255, 255, 255), "glow": (0, 255, 120)},
    "triumphant": {"bg": (20, 15, 5), "accent": (255, 215, 0), "text": (255, 255, 255), "glow": (255, 225, 0)},
    "desperate": {"bg": (20, 5, 5), "accent": (255, 50, 50), "text": (255, 255, 255), "glow": (255, 70, 70)},
    "melancholy": {"bg": (10, 10, 20), "accent": (100, 150, 255), "text": (200, 200, 220), "glow": (120, 170, 255)},
    "sinister": {"bg": (5, 5, 10), "accent": (160, 0, 200), "text": (255, 255, 255), "glow": (180, 0, 220)},
    "frantic": {"bg": (25, 15, 5), "accent": (255, 100, 0), "text": (255, 255, 255), "glow": (255, 120, 0)},
}

# Map environments to simple silhouette drawing functions
ENV_ELEMENTS = {
    "border_crossing": "fence",
    "prison": "bars",
    "warehouse": "crates",
    "street": "buildings",
    "mansion": "pillars",
    "bar": "bottles",
    "alley": "walls",
    "rooftop": "skyline",
    "car_interior": "steering",
    "interrogation_room": "lamp",
    "desert": "horizon",
    "office": "desk",
    "hospital": "cross",
    "docks": "crane",
    "courtroom": "gavel",
    "airport": "plane",
    "nightclub": "lights",
    "yacht": "waves",
}


def _draw_stickman_expressive(draw: ImageDraw, cx: int, cy: int, color: tuple,
                                scale: float = 1.0, expression: str = "neutral",
                                facing: str = "front"):
    """Draw stickman with facial expression (eyes + mouth inside head)."""
    s = scale
    head_r = int(25 * s)
    head_cx = cx
    head_cy = cy - int(head_r * 3.5)

    # Head
    draw.ellipse(
        [head_cx - head_r, head_cy - head_r, head_cx + head_r, head_cy + head_r],
        outline=color, width=int(4 * s),
    )

    # Eyes -- two dots inside the head
    eye_y = head_cy - int(5 * s)
    eye_spread = int(10 * s)
    eye_r = int(3 * s)

    if expression == "angry":
        # Angry: angled eyebrows, narrow eyes
        draw.ellipse([head_cx - eye_spread - eye_r, eye_y - eye_r,
                       head_cx - eye_spread + eye_r, eye_y + eye_r], fill=color)
        draw.ellipse([head_cx + eye_spread - eye_r, eye_y - eye_r,
                       head_cx + eye_spread + eye_r, eye_y + eye_r], fill=color)
        # Eyebrows (angry V shape)
        brow_y = eye_y - int(8 * s)
        draw.line([(head_cx - eye_spread - int(6*s), brow_y - int(3*s)),
                    (head_cx - eye_spread + int(6*s), brow_y + int(3*s))], fill=color, width=int(3*s))
        draw.line([(head_cx + eye_spread + int(6*s), brow_y - int(3*s)),
                    (head_cx + eye_spread - int(6*s), brow_y + int(3*s))], fill=color, width=int(3*s))
        # Frown
        mouth_y = head_cy + int(8 * s)
        draw.arc([head_cx - int(8*s), mouth_y, head_cx + int(8*s), mouth_y + int(8*s)],
                  start=200, end=340, fill=color, width=int(2*s))
    elif expression == "shocked":
        # Shocked: wide open eyes (circles), O mouth
        draw.ellipse([head_cx - eye_spread - eye_r*2, eye_y - eye_r*2,
                       head_cx - eye_spread + eye_r*2, eye_y + eye_r*2], outline=color, width=int(2*s))
        draw.ellipse([head_cx + eye_spread - eye_r*2, eye_y - eye_r*2,
                       head_cx + eye_spread + eye_r*2, eye_y + eye_r*2], outline=color, width=int(2*s))
        # O mouth
        mouth_y = head_cy + int(8 * s)
        draw.ellipse([head_cx - int(5*s), mouth_y - int(4*s),
                       head_cx + int(5*s), mouth_y + int(4*s)], outline=color, width=int(2*s))
    elif expression == "sinister":
        # Sinister: narrow slit eyes, smirk
        draw.line([(head_cx - eye_spread - eye_r, eye_y),
                    (head_cx - eye_spread + eye_r, eye_y)], fill=color, width=int(3*s))
        draw.line([(head_cx + eye_spread - eye_r, eye_y),
                    (head_cx + eye_spread + eye_r, eye_y)], fill=color, width=int(3*s))
        # Smirk
        mouth_y = head_cy + int(8 * s)
        draw.arc([head_cx - int(10*s), mouth_y - int(6*s), head_cx + int(4*s), mouth_y + int(4*s)],
                  start=10, end=160, fill=color, width=int(2*s))
    else:
        # Neutral: simple dot eyes
        draw.ellipse([head_cx - eye_spread - eye_r, eye_y - eye_r,
                       head_cx - eye_spread + eye_r, eye_y + eye_r], fill=color)
        draw.ellipse([head_cx + eye_spread - eye_r, eye_y - eye_r,
                       head_cx + eye_spread + eye_r, eye_y + eye_r], fill=color)

    # Body
    body_top = head_cy + head_r
    body_bottom = cy + int(40 * s)
    draw.line([(cx, body_top), (cx, body_bottom)], fill=color, width=int(5 * s))
    # Arms
    draw.line([(cx - int(35 * s), cy - int(10 * s)), (cx + int(35 * s), cy - int(10 * s))],
              fill=color, width=int(4 * s))
    # Legs
    draw.line([(cx, body_bottom), (cx - int(25 * s), cy + int(100 * s))],
              fill=color, width=int(4 * s))
    draw.line([(cx, body_bottom), (cx + int(25 * s), cy + int(100 * s))],
              fill=color, width=int(4 * s))


def _draw_environment_silhouette(draw: ImageDraw, w: int, h: int, env: str, color: tuple):
    """Draw simple silhouette elements at the bottom/sides for scene context."""
    element = ENV_ELEMENTS.get(env, "")
    dim_color = tuple(max(c // 3, 15) for c in color)

    if element == "fence":
        # Chain-link fence posts along bottom
        for x in range(0, w, 80):
            post_h = random.randint(int(h * 0.3), int(h * 0.5))
            draw.line([(x, h), (x, h - post_h)], fill=dim_color, width=3)
            if x + 80 < w:
                # Barbed wire between posts
                draw.line([(x, h - post_h), (x + 80, h - post_h)], fill=dim_color, width=2)
                draw.line([(x, h - post_h + 10), (x + 80, h - post_h + 10)], fill=dim_color, width=1)
    elif element == "bars":
        for x in range(int(w * 0.05), int(w * 0.35), 40):
            draw.line([(x, 0), (x, h)], fill=dim_color, width=6)
    elif element == "skyline":
        # City skyline silhouette at bottom
        x = 0
        while x < w:
            bw = random.randint(40, 100)
            bh = random.randint(int(h * 0.15), int(h * 0.45))
            draw.rectangle([x, h - bh, x + bw, h], fill=dim_color)
            x += bw + random.randint(5, 20)
    elif element == "buildings":
        x = 0
        while x < w:
            bw = random.randint(60, 120)
            bh = random.randint(int(h * 0.2), int(h * 0.5))
            draw.rectangle([x, h - bh, x + bw, h], fill=dim_color)
            x += bw + random.randint(2, 10)
    elif element == "lamp":
        # Interrogation lamp cone from top
        draw.polygon([(w // 2, 0), (w // 2 - 200, h // 2), (w // 2 + 200, h // 2)],
                      fill=(*dim_color, ))
    elif element == "waves":
        for y_off in range(int(h * 0.75), h, 15):
            points = [(x, y_off + int(8 * (1 if (x // 40) % 2 == 0 else -1))) for x in range(0, w, 20)]
            if len(points) > 1:
                draw.line(points, fill=dim_color, width=2)
    # For environments without specific elements, just leave it -- the vignette handles it


def _draw_glow(draw: ImageDraw, cx: int, cy: int, radius: int, color: tuple, layers: int = 8):
    """Draw a radial glow behind the stickman for emphasis."""
    for i in range(layers, 0, -1):
        r = radius + i * 12
        alpha_color = tuple(max(c // (i + 1), 5) for c in color)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=alpha_color)


def _add_vignette(img: Image.Image) -> Image.Image:
    import numpy as np
    w, h = img.size
    arr = np.array(img, dtype=np.float32)
    Y, X = np.ogrid[:h, :w]
    cx, cy = w / 2, h / 2
    dist = np.sqrt((X - cx) ** 2 / (cx ** 2) + (Y - cy) ** 2 / (cy ** 2))
    vignette = np.clip(1.0 - (dist - 0.4) * 1.5, 0.15, 1.0)
    arr *= vignette[:, :, np.newaxis]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


def _pick_expression(mood: str) -> str:
    """Map scene mood to stickman facial expression."""
    angry_moods = {"tense", "action", "chaotic", "frantic", "desperate"}
    shocked_moods = {"dread", "paranoia", "tragic", "melancholy"}
    sinister_moods = {"dark", "sinister", "suspense"}
    if mood in angry_moods:
        return "angry"
    if mood in shocked_moods:
        return "shocked"
    if mood in sinister_moods:
        return "sinister"
    return "neutral"


def _extract_thumb_text(title: str) -> str:
    """Extract 2-4 impactful words for the thumbnail overlay.
    Never put the full title -- just the punchy keyword phrase."""
    text = title.replace("POV: You're ", "").replace("POV: You Are ", "").replace("POV: You are ", "")
    # Remove articles for the thumbnail
    for article in ["a ", "an ", "the "]:
        if text.lower().startswith(article):
            text = text[len(article):]
            break
    words = text.split()
    if len(words) > 4:
        # Keep the most impactful words (usually the adjective + noun core)
        words = words[:4]
    return " ".join(words).upper()


def generate_thumbnail(script: dict, output_path: Path) -> Path:
    console.print("[bold cyan]Stage 5a:[/] Generating thumbnail...")

    title = script["title"]
    first_scene = script["chapters"][0]["scene"]
    first_mood = first_scene.get("mood", "tense")
    first_env = first_scene.get("environment", "")
    colors = MOOD_COLORS.get(first_mood, MOOD_COLORS["tense"])

    w, h = settings.thumbnail.width, settings.thumbnail.height
    img = Image.new("RGB", (w, h), colors["bg"])
    draw = ImageDraw.Draw(img)

    # 1. Draw environment silhouette (bottom layer)
    _draw_environment_silhouette(draw, w, h, first_env, colors["accent"])

    # 2. Draw glow behind stickman position (rule of thirds -- stickman on right third)
    stickman_cx = int(w * 0.65)
    stickman_cy = int(h * 0.5)
    _draw_glow(draw, stickman_cx, stickman_cy - 30, 60, colors["glow"])

    # 3. Draw main stickman with expression (large, right side)
    expression = _pick_expression(first_mood)
    _draw_stickman_expressive(draw, stickman_cx, stickman_cy + 50, colors["accent"],
                                scale=3.0, expression=expression)

    # 4. Draw second stickman if scene has multiple characters (smaller, left background)
    characters = first_scene.get("characters", [])
    if len(characters) > 1:
        _draw_stickman_expressive(draw, int(w * 0.2), int(h * 0.55) + 50,
                                    colors["text"], scale=1.8, expression="neutral")

    # 5. Load fonts -- MUCH larger for mobile readability
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 82)
        font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
    except OSError:
        font_title = ImageFont.load_default()
        font_badge = font_title

    # 6. POV badge -- top left, larger and bolder
    badge_text = "POV"
    badge_bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    badge_w = badge_bbox[2] - badge_bbox[0] + 30
    badge_h = badge_bbox[3] - badge_bbox[1] + 16
    badge_x, badge_y = 30, 30
    draw.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
        radius=10, fill=colors["accent"],
    )
    draw.text((badge_x + 15, badge_y + 6), badge_text, fill=(255, 255, 255), font=font_badge)

    # 7. Title text -- TOP LEFT area, 2-4 words max, with text shadow/outline for contrast
    thumb_text = _extract_thumb_text(title)
    lines = []
    words = thumb_text.split()
    current_line = ""
    max_text_w = int(w * 0.55)  # Leave room for stickman on right
    for word in words:
        test = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font_title)
        if bbox[2] - bbox[0] > max_text_w:
            lines.append(current_line)
            current_line = word
        else:
            current_line = test
    if current_line:
        lines.append(current_line)

    text_y = badge_y + badge_h + 30  # Below the POV badge
    for line in lines:
        x = 35
        # Heavy text shadow for readability
        for offset in [(3, 3), (-1, -1), (3, -1), (-1, 3)]:
            draw.text((x + offset[0], text_y + offset[1]), line, fill=(0, 0, 0), font=font_title)
        # Accent color outline then white fill
        for ox, oy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            draw.text((x + ox, text_y + oy), line, fill=colors["accent"], font=font_title)
        draw.text((x, text_y), line, fill=colors["text"], font=font_title)
        text_y += 90

    # 8. Apply vignette
    img = _add_vignette(img)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), quality=95)
    console.print(f"[bold green]  Thumbnail saved: {output_path}[/]")
    return output_path
