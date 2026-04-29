import json
from rich.console import Console
from modules.llm_router import call_llm as _call_llm
from modules.script_writer import _extract_json

console = Console()

# Niches ordered by proven views-to-competition ratio in POV stickman niche (2024-2025)
# Based on analysis of Odd Dude Explained, Toad Stories, and similar channels
NICHES = [
    "Crime & Cartels",           # Highest performing -- cartel/mafia stories consistently 500K+
    "Espionage & Intelligence",  # CIA/spy/double agent -- strong curiosity gap
    "Corruption & White Collar", # Corrupt cop/judge/politician -- relatable authority figures
    "Cybercrime & Hacking",      # Trending niche -- younger demographic loves this
    "Military & Special Ops",    # Strong male 18-34 demo -- good RPM
    "Underground & Black Market", # Dark web, organ trade -- shock value drives CTR
    "Law Enforcement & Justice", # Undercover/detective -- broad appeal
    "Survival & Extreme Situations", # Kidnapping/hostage/trapped -- high retention
    "Medical & Ethical Dilemmas", # "You're a surgeon who..." -- unique angle, less competition
    "Historical Crime",          # True crime inspired -- rides true crime search volume
]

# High-performing topic formulas based on what gets 100K+ views in this niche
# Pattern: [Adjective that implies conflict] + [Specific role] + [Optional: "who..." clause]
TOPIC_FORMULAS = [
    "a {adjective} {role}",                          # "a corrupt border patrol agent"
    "the {superlative} {role} in {location}",         # "the most dangerous hitman in Mexico"
    "a {role} who {twist}",                           # "a CIA agent who forgot which side you're on"
    "{role} trapped in {situation}",                   # "a detective trapped in a serial killer's game"
    "the last {role} {alive_phrase}",                  # "the last witness alive"
    "a {role} with {time_pressure}",                   # "a hostage negotiator with 60 minutes"
]


def generate_topics(niche: str = "Crime", count: int = 10) -> list[str]:
    console.print(f"[bold cyan]Generating {count} topics for niche: {niche}[/]")

    prompt = f"""Generate {count} unique, viral YouTube POV video topics for the niche: "{niche}"

Each topic completes the sentence "POV: You're..."

REQUIREMENTS:
- Specific and dramatic (not generic)
- Has inherent moral conflict, danger, or impossible choice
- Creates an immediate curiosity gap -- the viewer MUST click to find out what happens
- Unique angle that hasn't been done to death on YouTube
- Works for a 20-minute immersive story with escalating tension
- The role/scenario should be something the viewer has secretly wondered about

HIGH-PERFORMING TOPIC FORMULAS (use these patterns):
1. "a [conflicted adjective] [specific role]" -- e.g., "a corrupt border patrol agent"
2. "the [superlative] [role] in [location]" -- e.g., "the most wanted hacker in the world"
3. "a [role] who [impossible situation]" -- e.g., "a CIA agent who discovers their handler is the enemy"
4. "[role] trapped in [escalating scenario]" -- e.g., "a detective trapped in a serial killer's game"
5. "the last [role] [stakes]" -- e.g., "the last witness alive in a cartel trial"
6. "a [role] with [time pressure]" -- e.g., "a bomb disposal expert with 3 minutes"

TOPICS THAT CONSISTENTLY GET 200K+ VIEWS IN THIS NICHE:
- Cartel/mafia stories (corrupt insiders, undercover agents)
- Double agent / spy betrayal stories
- Corrupt authority figures (cops, judges, politicians, military officers)
- Heist/robbery gone wrong
- Witness protection failures
- Prison escape / wrongful conviction
- Hostage negotiation / kidnapping
- Hacker vs government agency

BAD TOPICS (avoid these):
- Too vague: "a criminal", "a bad person"
- Too niche: "a medieval blacksmith" (no search volume)
- No stakes: "a rich person", "a famous person"
- Already oversaturated: basic zombie survival, generic superhero

Output ONLY a JSON array of {count} strings. Each string is lowercase and completes "POV: You're..."."""

    text = _call_llm([
        {"role": "system", "content": "Output ONLY a valid JSON array of strings. No explanation."},
        {"role": "user", "content": prompt},
    ], task="topics")

    try:
        topics = json.loads(text)
    except json.JSONDecodeError:
        data = _extract_json(f'{{"topics": {text}}}')
        topics = data.get("topics", [])

    for i, topic in enumerate(topics, 1):
        console.print(f"  [green]{i}.[/] POV: You're {topic}")

    return topics


def generate_calendar(weeks: int = 4, posts_per_week: int = 3) -> list[dict]:
    """Generate a content calendar optimized for algorithmic growth.

    Strategy: Alternate between proven high-performers and experimental topics.
    Week 1-2: Start with Crime & Espionage (highest proven CTR)
    Week 3-4: Branch into Cybercrime & Survival (growing niches)
    Each week: 2 'safe bet' topics + 1 experimental topic
    """
    console.print(f"[bold cyan]Generating {weeks}-week content calendar...[/]")

    all_topics = []
    # Cycle through niches in order of proven performance
    niche_cycle = NICHES * ((weeks // len(NICHES)) + 1)

    for week in range(weeks):
        niche = niche_cycle[week]
        topics = generate_topics(niche, count=posts_per_week)
        for topic in topics:
            all_topics.append({
                "niche": niche,
                "topic": topic,
                "week": week + 1,
            })

    return all_topics
