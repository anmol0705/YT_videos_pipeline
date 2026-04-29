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


def _pick_expression(mood: str) -> str:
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


def _draw_dramatic_face(draw: ImageDraw, cx: int, cy: int, radius: int,
                        color: tuple, expression: str):
    """Draw a large dramatic stickman face filling much of the frame."""
    # Head circle
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        outline=color, width=max(6, radius // 8),
    )

    eye_y = cy - int(radius * 0.15)
    eye_spread = int(radius * 0.35)
    eye_r = int(radius * 0.1)
    brow_y = eye_y - int(radius * 0.28)
    brow_len = int(radius * 0.18)
    mouth_y = cy + int(radius * 0.38)
    stroke = max(4, radius // 15)

    if expression == "angry":
        # Narrowed eyes
        draw.ellipse([cx - eye_spread - eye_r, eye_y - int(eye_r * 0.5),
                      cx - eye_spread + eye_r, eye_y + int(eye_r * 0.5)], fill=color)
        draw.ellipse([cx + eye_spread - eye_r, eye_y - int(eye_r * 0.5),
                      cx + eye_spread + eye_r, eye_y + int(eye_r * 0.5)], fill=color)
        # V-shaped eyebrows
        draw.line([(cx - eye_spread - brow_len, brow_y + int(radius * 0.06)),
                   (cx - eye_spread + brow_len, brow_y - int(radius * 0.08))],
                  fill=color, width=stroke + 2)
        draw.line([(cx + eye_spread + brow_len, brow_y + int(radius * 0.06)),
                   (cx + eye_spread - brow_len, brow_y - int(radius * 0.08))],
                  fill=color, width=stroke + 2)
        # Teeth-baring frown
        mouth_w = int(radius * 0.3)
        draw.arc([cx - mouth_w, mouth_y - int(radius * 0.05),
                  cx + mouth_w, mouth_y + int(radius * 0.12)],
                 start=200, end=340, fill=color, width=stroke)
        # Teeth lines
        for tx in range(-2, 3):
            draw.line([(cx + tx * int(mouth_w * 0.35), mouth_y),
                       (cx + tx * int(mouth_w * 0.35), mouth_y + int(radius * 0.05))],
                      fill=color, width=max(2, stroke // 2))

    elif expression == "shocked":
        # Wide open circle eyes
        draw.ellipse([cx - eye_spread - eye_r * 2, eye_y - eye_r * 2,
                      cx - eye_spread + eye_r * 2, eye_y + eye_r * 2],
                     outline=color, width=stroke)
        draw.ellipse([cx + eye_spread - eye_r * 2, eye_y - eye_r * 2,
                      cx + eye_spread + eye_r * 2, eye_y + eye_r * 2],
                     outline=color, width=stroke)
        # Pupils
        draw.ellipse([cx - eye_spread - eye_r // 2, eye_y - eye_r // 2,
                      cx - eye_spread + eye_r // 2, eye_y + eye_r // 2], fill=color)
        draw.ellipse([cx + eye_spread - eye_r // 2, eye_y - eye_r // 2,
                      cx + eye_spread + eye_r // 2, eye_y + eye_r // 2], fill=color)
        # Raised eyebrows
        draw.line([(cx - eye_spread - brow_len, brow_y - int(radius * 0.04)),
                   (cx - eye_spread + brow_len, brow_y + int(radius * 0.03))],
                  fill=color, width=stroke)
        draw.line([(cx + eye_spread - brow_len, brow_y + int(radius * 0.03)),
                   (cx + eye_spread + brow_len, brow_y - int(radius * 0.04))],
                  fill=color, width=stroke)
        # O-mouth
        mouth_r = int(radius * 0.12)
        draw.ellipse([cx - mouth_r, mouth_y - mouth_r,
                      cx + mouth_r, mouth_y + mouth_r],
                     outline=color, width=stroke)

    elif expression == "sinister":
        # Narrow slit eyes
        draw.line([(cx - eye_spread - eye_r, eye_y),
                   (cx - eye_spread + eye_r, eye_y - 2)], fill=color, width=stroke + 1)
        draw.line([(cx + eye_spread - eye_r, eye_y - 2),
                   (cx + eye_spread + eye_r, eye_y)], fill=color, width=stroke + 1)
        # One raised eyebrow
        draw.line([(cx - eye_spread - brow_len, brow_y),
                   (cx - eye_spread + brow_len, brow_y - int(radius * 0.06))],
                  fill=color, width=stroke)
        draw.line([(cx + eye_spread - brow_len, brow_y + int(radius * 0.02)),
                   (cx + eye_spread + brow_len, brow_y - int(radius * 0.03))],
                  fill=color, width=stroke)
        # Asymmetric smirk
        mouth_w = int(radius * 0.28)
        draw.arc([cx - mouth_w, mouth_y - int(radius * 0.08),
                  cx + int(mouth_w * 0.6), mouth_y + int(radius * 0.06)],
                 start=20, end=160, fill=color, width=stroke)

    elif expression == "fearful":
        # Wide eyes with visible white space
        draw.ellipse([cx - eye_spread - eye_r * 1.5, eye_y - eye_r * 1.5,
                      cx - eye_spread + eye_r * 1.5, eye_y + eye_r * 1.5],
                     outline=color, width=stroke)
        draw.ellipse([cx + eye_spread - eye_r * 1.5, eye_y - eye_r * 1.5,
                      cx + eye_spread + eye_r * 1.5, eye_y + eye_r * 1.5],
                     outline=color, width=stroke)
        # Tiny pupils (showing fear)
        draw.ellipse([cx - eye_spread - 2, eye_y - 2,
                      cx - eye_spread + 2, eye_y + 2], fill=color)
        draw.ellipse([cx + eye_spread - 2, eye_y - 2,
                      cx + eye_spread + 2, eye_y + 2], fill=color)
        # Worried brows
        draw.line([(cx - eye_spread - brow_len, brow_y - int(radius * 0.05)),
                   (cx - eye_spread + brow_len, brow_y + int(radius * 0.02))],
                  fill=color, width=stroke)
        draw.line([(cx + eye_spread - brow_len, brow_y + int(radius * 0.02)),
                   (cx + eye_spread + brow_len, brow_y - int(radius * 0.05))],
                  fill=color, width=stroke)
        # Wavy fearful mouth
        mouth_w = int(radius * 0.2)
        draw.arc([cx - mouth_w, mouth_y, cx + mouth_w, mouth_y + int(radius * 0.1)],
                 start=200, end=340, fill=color, width=stroke)

    else:
        # Neutral / determined
        draw.ellipse([cx - eye_spread - eye_r, eye_y - eye_r,
                      cx - eye_spread + eye_r, eye_y + eye_r], fill=color)
        draw.ellipse([cx + eye_spread - eye_r, eye_y - eye_r,
                      cx + eye_spread + eye_r, eye_y + eye_r], fill=color)
        # Flat mouth
        mouth_w = int(radius * 0.18)
        draw.line([(cx - mouth_w, mouth_y + 2), (cx + mouth_w, mouth_y + 2)],
                  fill=color, width=stroke)


def _draw_silhouette_figure(draw: ImageDraw, cx: int, cy: int, color: tuple, scale: float = 1.0):
    """Draw a smaller dark silhouette figure in background for depth."""
    s = scale
    head_r = int(12 * s)
    # Head
    draw.ellipse([cx - head_r, cy - head_r - int(50 * s), cx + head_r, cy + head_r - int(50 * s)],
                 fill=color)
    # Body
    draw.line([(cx, cy - int(38 * s)), (cx, cy + int(20 * s))], fill=color, width=int(4 * s))
    # Arms
    draw.line([(cx - int(20 * s), cy - int(15 * s)), (cx + int(20 * s), cy - int(15 * s))],
              fill=color, width=int(3 * s))
    # Legs
    draw.line([(cx, cy + int(20 * s)), (cx - int(15 * s), cy + int(55 * s))],
              fill=color, width=int(3 * s))
    draw.line([(cx, cy + int(20 * s)), (cx + int(15 * s), cy + int(55 * s))],
              fill=color, width=int(3 * s))


def _draw_glow(draw: ImageDraw, cx: int, cy: int, radius: int, color: tuple, layers: int = 12):
    """Draw intense radial glow behind the face."""
    for i in range(layers, 0, -1):
        r = radius + i * 15
        alpha_color = tuple(max(c // (i + 1), 3) for c in color)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=alpha_color)


def _add_vignette(img: Image.Image) -> Image.Image:
    import numpy as np
    w, h = img.size
    arr = np.array(img, dtype=np.float32)
    Y, X = np.ogrid[:h, :w]
    cx, cy = w / 2, h / 2
    dist = np.sqrt((X - cx) ** 2 / (cx ** 2) + (Y - cy) ** 2 / (cy ** 2))
    vignette = np.clip(1.0 - (dist - 0.3) * 1.8, 0.1, 1.0)
    arr *= vignette[:, :, np.newaxis]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


def _extract_thumb_text(title: str) -> str:
    """Extract 2-4 punchy words for thumbnail overlay."""
    text = title.replace("POV: You're ", "").replace("POV: You Are ", "").replace("POV: You are ", "")
    for article in ["a ", "an ", "the "]:
        if text.lower().startswith(article):
            text = text[len(article):]
            break
    words = text.split()
    if len(words) > 4:
        words = words[:4]
    return " ".join(words).upper()


def generate_thumbnail(script: dict, output_path: Path) -> Path:
    console.print("[bold cyan]Stage 5a:[/] Generating thumbnail...")

    title = script["title"]
    first_scene = script["chapters"][0]["scene"]
    first_mood = first_scene.get("mood", "tense")
    colors = MOOD_COLORS.get(first_mood, MOOD_COLORS["tense"])

    w, h = settings.thumbnail.width, settings.thumbnail.height
    img = Image.new("RGB", (w, h), colors["bg"])
    draw = ImageDraw.Draw(img)

    # --- Layout: text on left 45%, dramatic face on right 55% ---

    face_cx = int(w * 0.72)
    face_cy = int(h * 0.48)
    face_radius = int(h * 0.32)

    # 1. Intense glow behind face
    _draw_glow(draw, face_cx, face_cy, face_radius + 20, colors["glow"])

    # 2. Background silhouette figure (creates depth, implies threat)
    characters = first_scene.get("characters", [])
    if len(characters) > 1:
        sil_color = tuple(max(c // 5, 8) for c in colors["accent"])
        _draw_silhouette_figure(draw, int(w * 0.18), int(h * 0.55), sil_color, scale=2.0)

    # 3. Draw the dramatic close-up face (large, right side)
    expression = _pick_expression(first_mood)
    _draw_dramatic_face(draw, face_cx, face_cy, face_radius, colors["accent"], expression)

    # 4. Sweat drops for intensity (shocked/fearful)
    if expression in ("shocked", "fearful"):
        drop_x = face_cx + int(face_radius * 0.7)
        drop_y = face_cy - int(face_radius * 0.3)
        for i in range(2):
            dy = i * int(face_radius * 0.25)
            draw.ellipse([drop_x - 3, drop_y + dy, drop_x + 3, drop_y + dy + 10],
                         fill=colors["accent"])

    # 5. Load fonts
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 96)
        font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    except OSError:
        font_title = ImageFont.load_default()
        font_badge = font_title

    # 6. POV badge -- top left, red bg, rotated appearance via rectangle
    badge_text = "POV"
    badge_bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
    badge_w = badge_bbox[2] - badge_bbox[0] + 36
    badge_h = badge_bbox[3] - badge_bbox[1] + 20
    badge_x, badge_y = 28, 28
    draw.rounded_rectangle(
        [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
        radius=10, fill=(220, 20, 20),
    )
    draw.text((badge_x + 18, badge_y + 8), badge_text, fill=(255, 255, 255), font=font_badge)

    # 7. Title text -- LEFT side, large bold, word-wrapped, triple-outline
    thumb_text = _extract_thumb_text(title)
    lines = []
    words = thumb_text.split()
    current_line = ""
    max_text_w = int(w * 0.48)
    for word in words:
        test = f"{current_line} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font_title)
        if bbox[2] - bbox[0] > max_text_w:
            if current_line:
                lines.append(current_line)
            current_line = word
        else:
            current_line = test
    if current_line:
        lines.append(current_line)

    text_start_y = badge_y + badge_h + 40
    total_text_h = len(lines) * 105
    if total_text_h + text_start_y > h * 0.85:
        text_start_y = max(badge_y + badge_h + 20, int(h * 0.5) - total_text_h // 2)

    text_y = text_start_y
    for line in lines:
        x = 35
        # Heavy black shadow
        for ox, oy in [(4, 4), (-2, -2), (4, -2), (-2, 4), (0, 4), (4, 0)]:
            draw.text((x + ox, text_y + oy), line, fill=(0, 0, 0), font=font_title)
        # Accent outline
        for ox, oy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
            draw.text((x + ox, text_y + oy), line, fill=colors["accent"], font=font_title)
        # White fill
        draw.text((x, text_y), line, fill=colors["text"], font=font_title)
        text_y += 105

    # 8. Apply cinematic vignette
    img = _add_vignette(img)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), quality=95)
    console.print(f"[bold green]  Thumbnail saved: {output_path}[/]")
    return output_path
