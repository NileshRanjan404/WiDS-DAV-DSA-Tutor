"""A thin wrapper around any OpenAI-compatible chat API.

Every LLM call in this project goes through `chat()`. Keeping it in one place means
that later we can log cost/latency, cache answers or swap providers in one line.
"""
from __future__ import annotations

import time

from tutor import config

_client = None
LOG: list[dict] = []  # one entry per successful call (Task 0, Level 3)


def get_client():
    """Create the API client once and reuse it."""
    global _client
    if _client is None:
        from openai import OpenAI

        if not config.LLM_API_KEY and "localhost" not in config.LLM_BASE_URL:
            raise RuntimeError(
                "LLM_API_KEY is not set. Copy .env.example to .env and fill it in "
                "(see setup/setup_guide.md)."
            )
        _client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY or "ollama")
    return _client


def chat(messages: list[dict], model: str | None = None, temperature: float = 0.0,
         max_tokens: int = 800, retries: int = 3) -> str:
    """Send a list of chat messages and return the assistant's reply as a string.

    messages: e.g. [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
    """
    model = model or config.LLM_MODEL
    if not model:
        raise RuntimeError("LLM_MODEL is not set in your .env")
    client = get_client()
    last_error = None
    for attempt in range(retries):
        t0 = time.perf_counter()
        try:
            response = client.chat.completions.create(
                model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
            usage = getattr(response, "usage", None)
            LOG.append({
                "model": model,
                "seconds": time.perf_counter() - t0,
                "prompt_tokens": getattr(usage, "prompt_tokens", 0) or 0,
                "completion_tokens": getattr(usage, "completion_tokens", 0) or 0,
            })
            return response.choices[0].message.content or ""
        except Exception as e:  # rate limits, timeouts etc.
            last_error = e
            if attempt < retries - 1:
                time.sleep(5 * 2 ** attempt)  # 5s, 10s, 20s, ...
    raise last_error


def summary() -> str:
    """One line about all calls made so far: how many, average latency, total tokens."""
    if not LOG:
        return "no calls yet"
    n = len(LOG)
    avg = sum(r["seconds"] for r in LOG) / n
    tokens = sum(r["prompt_tokens"] + r["completion_tokens"] for r in LOG)
    return f"{n} calls, average latency {avg:.2f}s, {tokens} tokens in total"


def ask(question: str, system: str = "You are a helpful tutor for data structures and algorithms.") -> str:
    """Convenience: one question in, one answer out."""
    return chat([{"role": "system", "content": system}, {"role": "user", "content": question}])
