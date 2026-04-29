<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Remotion-4.0-purple?style=for-the-badge&logo=react&logoColor=white" alt="Remotion">
  <img src="https://img.shields.io/badge/Ollama-Local_LLM-green?style=for-the-badge" alt="Ollama">
  <img src="https://img.shields.io/badge/Cost-$0-red?style=for-the-badge" alt="Zero Cost">
  <img src="https://img.shields.io/badge/FFmpeg-Assembly-orange?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg">
</p>

<h1 align="center">YT Video Pipeline</h1>
<h3 align="center">Fully Automated YouTube POV Storytelling Video Factory</h3>

<p align="center">
  <strong>One command. Zero cost. Upload-ready video.</strong><br>
  Produces immersive "POV: You're..." stickman animation videos in the style of <em>Odd Dude Explained</em> — entirely offline, entirely free.
</p>

---

## What This Does

```
python3 create_video.py "a corrupt border patrol agent"
```

That single command produces:

| Output | Description |
|--------|-------------|
| `final_video.mp4` | 1080p animated video with narration, ambient sound, and captions |
| `thumbnail.png` | Click-optimized 1280x720 thumbnail with expressive stickmen |
| `description.txt` | SEO-optimized YouTube description with timestamps |
| `tags.txt` | 30 research-backed tags for discoverability |
| `metadata.json` | Structured metadata for automation workflows |
| `script.json` | Full chapter-by-chapter script with scene direction |

**No API keys. No cloud services. No subscriptions.** Everything runs on your local machine.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         create_video.py                          │
│                      (CLI Orchestrator)                          │
├─────────────┬─────────────┬─────────────┬───────────────────────┤
│  Stage 1    │  Stage 2    │  Stage 3a   │  Stage 3b             │
│  Script     │  Voiceover  │  Sound      │  Video Render         │
│  Writer     │  (Edge TTS) │  Design     │  (Remotion)           │
│  (Ollama)   │             │  (NumPy)    │                       │
├─────────────┴─────────────┼─────────────┴───────────────────────┤
│                           │         ▲ PARALLEL ▲                │
├───────────────────────────┴─────────────────────────────────────┤
│  Stage 4: FFmpeg Assembly                                       │
├─────────────────────────────────────────────────────────────────┤
│  Stage 5: Thumbnail (Pillow) + Metadata                         │
└─────────────────────────────────────────────────────────────────┘
```

### Pipeline Stages

| Stage | Module | Engine | What It Does |
|-------|--------|--------|--------------|
| 1 | `script_writer.py` | LLM Router (Ollama / Manual / Hybrid) | Generates 12-chapter POV script with scene directions |
| 2 | `voiceover.py` | Edge TTS | Produces narration audio with word-level timing |
| 3a | `sound_design.py` | NumPy (float32) | Creates mood-matched procedural ambient soundscapes |
| 3b | `renderer.py` | Remotion (React) | Renders animated video with sub-scene cuts, expressions, props |
| 4 | `assembler.py` | FFmpeg | Mixes narration + ambient + music into final video |
| 5a | `thumbnail.py` | Pillow | Generates dramatic close-up thumbnail with expression |
| 5b | `metadata.py` | Template | Produces SEO description, tags, timestamps |

---

## Performance

Benchmarked on a **Dell 3380** (i5-7200U, 16GB RAM, 4 cores, no GPU):

| Metric | Value |
|--------|-------|
| 2-chapter video | ~12.7 minutes |
| 12-chapter video (full) | ~18-22 minutes |
| Peak RAM usage | ~6GB (during Remotion render) |
| Disk per video | ~150-300MB final output |
| Minimum free disk | 3GB |

Stages 3a and 3b run in parallel via `ThreadPoolExecutor` — sound design runs on CPU while Remotion renders frames, saving 30-40% wall time.

---

## Installation

### Prerequisites

| Dependency | Purpose | Install |
|-----------|---------|---------|
| Python 3.10+ | Orchestration | Pre-installed on most Linux |
| Node.js 18+ | Remotion video renderer | `curl -fsSL https://deb.nodesource.com/setup_18.x \| sudo bash -` |
| FFmpeg | Audio/video assembly | `sudo apt install ffmpeg` |
| Ollama | Local LLM inference | `curl -fsSL https://ollama.com/install.sh \| sh` |

### Setup

```bash
# Clone the repository
git clone https://github.com/anmol0705/YT_videos_pipeline.git
cd YT_videos_pipeline

# Install Python dependencies
pip install -r requirements.txt

# Pull the LLM model (~4.4GB download, one-time)
ollama pull qwen2.5:7b-instruct-q4_K_M

# Install Remotion dependencies
cd remotion
NODE_OPTIONS="--max-old-space-size=1536" npm install --maxsockets=2
cd ..
```

### Verify Installation

```bash
# Start Ollama (if not running as a service)
ollama serve &

# Run a test video (2 chapters for quick validation)
python3 create_video.py --chapters 2 "a corrupt border patrol agent"
```

---

## Usage

### Basic Commands

```bash
# Generate a full 12-chapter video (local Ollama)
python3 create_video.py "a detective trapped in a serial killer's game"

# Use Claude/Gemini for writing (paste prompts to free tier -- best quality)
python3 create_video.py --llm manual "a detective trapped in a serial killer's game"

# Hybrid: Ollama for outline/critique, you paste chapters to Claude (recommended)
python3 create_video.py --llm hybrid "a detective trapped in a serial killer's game"

# Shorter video (faster iteration)
python3 create_video.py --chapters 6 "the most dangerous hacker in the world"

# Use a different voice preset
python3 create_video.py --voice dark_british "a double agent who forgot which side they're on"

# List available voice presets
python3 create_video.py --list-voices
```

### LLM Modes

| Mode | Flag | How It Works | Best For |
|------|------|-------------|----------|
| **Ollama** | `--llm ollama` (default) | Fully automated, local qwen2.5:7b | Quick iteration, testing |
| **Manual** | `--llm manual` | Prints each prompt, you paste to Claude/Gemini/ChatGPT | Maximum script quality |
| **Hybrid** | `--llm hybrid` | Chapters + rewrites go manual, outline/critique stay local | Best balance of quality vs. effort |

In manual/hybrid mode, the pipeline:
1. Displays the prompt with clear `--- COPY FROM HERE ---` markers
2. You paste it into Claude.ai / Gemini / ChatGPT (free tiers work)
3. Copy the AI response back into the terminal
4. Type `END` or press Enter twice to continue

Typically 4-5 paste operations for a full 12-chapter video with hybrid mode.

### Advanced Commands

```bash
# Generate viral topic ideas
python3 create_video.py topics --niche "Espionage"

# Batch produce multiple videos
python3 create_video.py batch --count 5 --niche "Crime & Cartels"

# Generate a content calendar
python3 create_video.py calendar --weeks 4

# Resume from existing script (skip LLM stage)
python3 create_video.py --from-script output/my-video/script.json "topic"

# Skip specific stages
python3 create_video.py --skip-audio "topic"   # Reuse existing audio
python3 create_video.py --skip-render "topic"  # Reuse existing render
```

### Voice Presets

| Preset | Voice | Style |
|--------|-------|-------|
| `dramatic_male` | en-US-GuyNeural (+10% rate) | Dramatic narrator — default |
| `intense_male` | en-US-ChristopherNeural (+5% rate) | Intense delivery |
| `narrator_male` | en-US-DavisNeural | Smooth narrator |
| `dark_british` | en-GB-RyanNeural (+5% rate) | Dark British tone |

---

## How It Works

### Script Generation

The script writer uses a multi-pass approach to produce broadcast-quality scripts:

1. **Outline Generation** — LLM creates a story arc with chapter summaries
2. **Chunked Writing** — Chapters generated in batches of 4 (fits within 4096 token limit)
3. **Self-Critique** — Script evaluated against 7 retention criteria
4. **Targeted Rewrite** — Weakest chapters rewritten with specific improvements

Each chapter includes structured scene directions:
- **30 environments** (warehouse, rooftop, desert, yacht, bunker, etc.)
- **22 character actions** (fighting, pointing_gun, hiding, crawling, etc.)
- **10 camera angles** (dutch_angle_unease, overhead_surveillance, etc.)
- **14 moods** (dread, paranoia, sinister, frantic, etc.)
- **20 props** (gun, briefcase_money, badge, passport, etc.)

The 7B model outputs are validated with **fuzzy enum correction** (100+ mapping entries) to handle common LLM spelling mistakes and synonyms.

### Retention Psychology

The prompt engineering encodes specific psychological hooks:

| Technique | Purpose |
|-----------|---------|
| Cold open (3-beat formula) | Eliminates first-5-second drop-off |
| 6 cliffhanger types (rotated) | Forces "one more chapter" behavior |
| Knowledge gaps every chapter | Creates unresolved tension |
| Moral fork (Ch 3-4) | Drives comment debate |
| "I Knew It" plant (Ch 2) | Incentivizes rewatch + comments |
| Point of no return (Ch 7-8) | Viewer becomes emotionally invested |
| 4-beat final chapter | Satisfies while reopening curiosity |

### Voiceover

Edge TTS generates natural speech with:
- Word-level timing estimated via proportional character/vowel weighting
- Sentence boundaries captured for accurate caption sync
- Multiple voice presets with configurable rate and pitch

### Visual Rendering (Remotion)

The React-based renderer produces animated scenes with:
- **Stickman characters with facial expressions** — 22 action poses + 8 expression types (angry, shocked, fearful, sinister, sad, determined, happy, neutral) with animated eye drift
- **Visual props** — 20 SVG prop types (gun, knife, badge, phone, envelope, etc.) rendered near characters or as environmental elements
- **Sub-scene cuts** — Each chapter splits into 3-5 sub-scenes with different camera angles (mimics real editing rhythm, ~12-18 sec per cut)
- **Expression escalation** — Protagonist's expression intensifies across sub-scenes (e.g., determined -> angry -> shocked)
- **Dynamic environments** — 30 unique environments with gradient skies, structural elements, atmospheric lighting
- **Camera movements** — 10 camera types rotated per mood (zoom, shake, tracking, dutch angle, overhead, etc.)
- **Weather effects** — Rain particles, fog layers, snow
- **Animated captions** — Binary-search sync, 2Hz pulse on active word, mood-colored glow
- **Chapter transitions** — Fade/dissolve between scenes
- **Vignette + particles** — Cinematic depth and atmosphere

### Sound Design

Procedural audio generation (no sample libraries needed):

| Layer | Technique |
|-------|-----------|
| Drone | Multi-harmonic sine waves (fundamental + 5th + sub-octave) |
| Heartbeat | Dual-peak envelope with BPM matched to mood intensity |
| Noise floor | Gaussian noise at mood-specific amplitude |
| Rain | Brown noise via cumulative sum approximation |

Each mood maps to a psychology-tuned configuration:
- `paranoia` → 52Hz drone, 108 BPM heartbeat, rain
- `dread` → 30Hz drone, 45 BPM heartbeat, high noise
- `frantic` → 75Hz drone, 160 BPM heartbeat
- `hopeful` → 130Hz drone, no heartbeat, minimal noise

### Thumbnail Generation

Pillow-based generator producing high-CTR thumbnails:
- **Dramatic face close-up** — Large stickman face (fills 60% of height) with exaggerated expression
- **Mood-matched color palettes** — 14 distinct schemes with intense glow effects
- **Triple-outline text** — 2-4 word impact text with black shadow + accent outline + white fill (readable at any size)
- **Depth composition** — Background silhouette figure creates threat/contrast
- **Sweat drops** — Added for shocked/fearful moods (visual urgency)
- **Heavy vignette** — Draws eye to center face + text
- **"POV" badge** — Bold red badge top-left for brand consistency

---

## Project Structure

```
.
├── create_video.py              # CLI orchestrator (entry point)
├── config/
│   └── settings.py              # Pydantic configuration (all tunables)
├── modules/
│   ├── llm_router.py            # LLM backend router (Ollama/Manual/Hybrid)
│   ├── script_writer.py         # LLM script generation + validation
│   ├── voiceover.py             # Edge TTS audio + timing
│   ├── sound_design.py          # Procedural ambient audio
│   ├── renderer.py              # Scene props + sub-scene splitting + render
│   ├── assembler.py             # FFmpeg final assembly
│   ├── thumbnail.py             # Dramatic close-up thumbnail generation
│   ├── metadata.py              # SEO description + tags
│   └── topic_engine.py          # Viral topic generation + calendar
├── templates/
│   ├── script_prompt.txt        # Main script generation prompt
│   ├── outline_prompt.txt       # Story outline prompt
│   ├── critique_prompt.txt      # Self-critique prompt (7 criteria)
│   └── rewrite_prompt.txt       # Targeted rewrite prompt
├── remotion/
│   ├── package.json
│   ├── tsconfig.json
│   └── src/
│       ├── index.ts             # Remotion entry point
│       ├── Root.tsx              # Composition registration
│       ├── StoryVideo.tsx        # Main video component
│       ├── types.ts             # TypeScript types + mood palettes
│       └── components/
│           ├── AnimatedCaptions.tsx    # Word-synced captions
│           ├── CameraMovement.tsx      # Camera angle effects
│           ├── ChapterTitleCard.tsx    # Chapter intro cards
│           ├── Environment.tsx         # Background rendering
│           ├── Particles.tsx           # Atmospheric particles
│           ├── PropRenderer.tsx        # SVG prop rendering (20 types)
│           ├── SceneComposition.tsx    # Sub-scene orchestrator
│           ├── StickmanCharacter.tsx   # Characters with facial expressions
│           ├── Transition.tsx          # Scene transitions
│           ├── Vignette.tsx            # Cinematic vignette
│           └── WeatherEffects.tsx      # Rain/snow/fog
├── assets/
│   ├── fonts/                   # Custom fonts (optional)
│   └── music/                   # Background music (optional .mp3)
├── output/                      # Generated videos (gitignored)
├── requirements.txt
└── .gitignore
```

---

## Configuration

All settings are centralized in `config/settings.py`:

```python
# LLM
model = "qwen2.5:7b-instruct-q4_K_M"  # Change for different Ollama models
temperature = 0.7                        # Higher = more creative
max_tokens = 4096                        # Token limit per LLM call

# Video
width = 1920                             # Output resolution
height = 1080
fps = 30
concurrency = 2                          # Remotion render threads

# Audio
ambient_volume = 0.15                    # Ambient mix level
music_volume = 0.06                      # Background music level
narration_volume = 1.0                   # Voice level
sample_rate = 44100                      # Audio sample rate
```

### Adding Background Music

Drop any `.mp3` file into `assets/music/`. The pipeline will automatically mix it at 6% volume beneath the narration.

### Using a Different LLM

```python
# In config/settings.py, change the model:
model = "llama3:8b-instruct-q4_K_M"     # Or any Ollama-compatible model
```

The pipeline works with any model that outputs JSON. Larger models (13B+) produce better scripts but require more RAM.

---

## Memory Optimization

Designed to run on machines with 16GB RAM or less:

| Optimization | Impact |
|-------------|--------|
| Ollama model unloaded before render | Frees ~4.5GB RAM |
| Remotion concurrency capped at 2 | Limits to ~800MB render memory |
| Node heap limited to 2048MB | Prevents OOM kills |
| `npm install` with `--maxsockets=2` | Prevents install OOM |
| Intermediate files cleaned post-assembly | Saves 300MB+ per video |
| `stream_loop` instead of `aloop` | Avoids 7.6GB buffer allocation |
| Disk space checked before each batch video | Prevents mid-run failures |
| Garbage collection between batch videos | Prevents memory accumulation |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Ollama is not running` | Start with `ollama serve` or `systemctl start ollama` |
| `npm install` killed (exit 137) | Run with `NODE_OPTIONS="--max-old-space-size=1536" npm install --maxsockets=2` |
| Remotion render OOM | Reduce `concurrency` to 1 in `config/settings.py` |
| Low disk space error | Clear `output/` folder — each video is 150-300MB |
| FFmpeg not found | `sudo apt install ffmpeg` |
| Model not found | `ollama pull qwen2.5:7b-instruct-q4_K_M` |
| Script JSON parse errors | Normal with 7B models — the pipeline auto-corrects with fuzzy matching |

---

## Technical Highlights

- **LLM Router with Manual Mode**: Route quality-critical tasks (chapters, rewrites) to Claude/Gemini free tiers while keeping fast tasks on local Ollama
- **Sub-scene splitting**: Algorithmic chapter splitting into 3-5 sub-scenes using caption gap analysis for natural cut points
- **Expression escalation**: Characters' facial expressions intensify across sub-scenes within a chapter (determined → angry → shocked)
- **20 SVG prop types**: Context-aware prop placement (gun at extended arm when `pointing_gun`, phone near head when `on_phone`)
- **Dramatic close-up thumbnails**: Large expressive face filling 60% of frame with triple-outline text
- **Fuzzy enum correction**: 100+ entry mapping handles common LLM misspellings (`"warehouse_interior"` → `"warehouse"`, `"running_away"` → `"running"`)
- **Binary search caption sync**: O(log n) word lookup instead of O(n) linear scan
- **Deterministic rendering**: No `Math.random()` in Remotion components — prevents per-frame flicker
- **Chunked LLM generation**: 4 chapters per call keeps outputs within 4096 token window
- **Proportional word timing**: Duration estimated from character count + vowel density, not uniform distribution
- **Self-critiquing pipeline**: Script passes through outline → write → critique → rewrite cycle
- **Parallel stage execution**: Sound design + video render overlap via ThreadPoolExecutor

---

## License

This project is provided as-is for educational and personal use.

---

<p align="center">
  <sub>Built for creators who want to ship content, not manage cloud bills.</sub>
</p>
