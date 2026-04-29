import sys
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from config.settings import settings

console = Console()


class OllamaBackend:
    def __init__(self):
        from openai import OpenAI
        self._client = OpenAI(base_url=settings.llm.base_url, api_key=settings.llm.api_key)

    def call(self, messages: list[dict], temperature: float, max_tokens: int) -> str:
        for attempt in range(2):
            response = self._client.chat.completions.create(
                model=settings.llm.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            text = response.choices[0].message.content
            if text and text.strip():
                return text
            console.print(f"  [yellow]Empty response, retrying (attempt {attempt + 1})...[/]")
        raise ValueError("LLM returned empty response after 2 attempts")


class ManualBackend:
    def call(self, messages: list[dict], temperature: float, max_tokens: int) -> str:
        system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
        user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")

        console.print()
        console.print(Panel(
            "[bold]Copy the prompt below and paste into Claude / Gemini / ChatGPT[/]",
            border_style="cyan",
        ))

        if system_msg:
            console.print("[dim]System instruction:[/]")
            console.print(f"[dim italic]{system_msg[:200]}[/]")
            console.print()

        console.print("[bold yellow]--- COPY FROM HERE ---[/]")
        console.print()
        # Print raw so user can copy cleanly
        sys.stdout.write(user_msg + "\n")
        sys.stdout.flush()
        console.print()
        console.print("[bold yellow]--- COPY TO HERE ---[/]")
        console.print()

        console.print("[bold green]Paste the AI response below.[/]")
        console.print("[dim]End with an empty line + ENTER, or type END on its own line, or press Ctrl-D.[/]")
        console.print()

        lines = []
        try:
            while True:
                line = input()
                if line.strip() == "END":
                    break
                if line == "" and lines and lines[-1] == "":
                    # Double empty line = done
                    lines.pop()
                    break
                lines.append(line)
        except EOFError:
            pass

        text = "\n".join(lines).strip()
        if not text:
            raise ValueError("Empty response pasted. Please try again.")

        console.print(f"[green]Received {len(text)} characters.[/]")
        return text


class HybridRouter:
    def __init__(self):
        self._ollama = None
        self._manual = ManualBackend()
        self._manual_tasks = set(settings.llm.hybrid_manual_tasks)

    def _get_ollama(self) -> OllamaBackend:
        if self._ollama is None:
            self._ollama = OllamaBackend()
        return self._ollama

    def call(self, messages: list[dict], temperature: float, max_tokens: int, task: str = "default") -> str:
        if task in self._manual_tasks:
            console.print(f"[cyan]  Routing '{task}' to manual (paste to AI)...[/]")
            return self._manual.call(messages, temperature, max_tokens)
        else:
            console.print(f"[dim]  Routing '{task}' to local Ollama...[/]")
            return self._get_ollama().call(messages, temperature, max_tokens)


_router = None


def get_router():
    global _router
    if _router is not None:
        return _router

    mode = settings.llm.mode
    if mode == "manual":
        _router = ManualBackend()
    elif mode == "hybrid":
        _router = HybridRouter()
    else:
        _router = OllamaBackend()
    return _router


def call_llm(messages: list[dict], temperature: float = None, max_tokens: int = None, task: str = "default") -> str:
    temp = temperature if temperature is not None else settings.llm.temperature
    tokens = max_tokens or settings.llm.max_tokens
    router = get_router()

    if isinstance(router, HybridRouter):
        return router.call(messages, temp, tokens, task=task)
    else:
        return router.call(messages, temp, tokens)


def reset_router():
    global _router
    _router = None
