"""Ollama client for local summaries and commitment extraction.

Only loopback URLs are accepted. Requests go to ``/api/generate`` with
streaming disabled, so the CLI gets a complete answer in one response.
"""

from __future__ import annotations

import json
import re
from typing import Any, Iterable

import httpx

from ..config import DEFAULT_OLLAMA_MODEL, DEFAULT_OLLAMA_URL, ensure_local_url

MAX_CHARS = 12_000


def format_messages(rows: Iterable[Any]) -> list[str]:
    """Render database rows as prompt lines."""
    return [f"[{row['timestamp']}] {row['sender']}: {row['text']}" for row in rows]


def _generate(
    prompt: str,
    *,
    model: str = DEFAULT_OLLAMA_MODEL,
    url: str = DEFAULT_OLLAMA_URL,
    timeout: float = 120.0,
) -> str:
    url = ensure_local_url(url)
    try:
        response = httpx.post(
            f"{url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=timeout,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise RuntimeError(
            f"Could not reach Ollama at {url}. Start Ollama, then run "
            f"'ollama pull {model}'. ({exc})"
        ) from exc
    data = response.json()
    answer = str(data.get("response", "")).strip()
    if not answer:
        raise RuntimeError("Ollama returned an empty response.")
    return answer


def _clip(lines: list[str], max_chars: int = MAX_CHARS) -> str:
    text = "\n".join(lines)
    if len(text) > max_chars:
        # Keep the most recent part of a long chat.
        text = text[-max_chars:]
    return text


def summarize(
    messages: list[str],
    model: str = DEFAULT_OLLAMA_MODEL,
    url: str = DEFAULT_OLLAMA_URL,
    max_chars: int = MAX_CHARS,
) -> str:
    """Summarize a conversation in Arabic with decisions and commitments."""
    prompt = (
        "لخّص المحادثة التالية بالعربية في 3 نقاط رئيسية، "
        "مع ذكر القرارات والالتزامات إن وُجدت. "
        "اذكر الأسماء والتواريخ كما وردت، ولا تخترع معلومات غير موجودة.\n\n"
        + _clip(messages, max_chars)
    )
    return _generate(prompt, model=model, url=url)


def parse_tasks_json(raw: str) -> list[dict[str, str]]:
    """Extract a list of tasks from a model answer that should be JSON."""
    text = raw.strip()
    # Remove Markdown code fences when present.
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
    except ValueError:
        match = re.search(r"\[.*\]", text, flags=re.DOTALL)
        if not match:
            raise ValueError(
                "The model did not return JSON. Try again or use a larger model."
            ) from None
        try:
            data = json.loads(match.group(0))
        except ValueError as exc:
            raise ValueError(
                "The model did not return valid JSON. Try again or use a larger model."
            ) from exc
    if isinstance(data, dict):
        data = data.get("tasks", [])
    if not isinstance(data, list):
        raise ValueError("The model returned JSON that is not a list of tasks.")
    tasks: list[dict[str, str]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        tasks.append(
            {
                "who": str(item.get("who", "") or "").strip(),
                "what": str(item.get("what", "") or "").strip(),
                "when": str(item.get("when", "") or "").strip(),
            }
        )
    return tasks


def extract_tasks(
    messages: list[str],
    model: str = DEFAULT_OLLAMA_MODEL,
    url: str = DEFAULT_OLLAMA_URL,
    max_chars: int = MAX_CHARS,
) -> list[dict[str, str]]:
    """Extract promises and commitments as structured tasks."""
    prompt = (
        "اقرأ المحادثة التالية واستخرج الالتزامات والوعود والمواعيد المهمة. "
        "أعد النتيجة كمصفوفة JSON فقط، بدون أي نص إضافي، بالشكل التالي:\n"
        '[{"who": "اسم الشخص", "what": "الالتزام", "when": "الوقت أو التاريخ أو فراغ"}]\n'
        "استخدم النص الموجود في المحادثة فقط. إن لم يوجد التزام، أعد [].\n\n"
        + _clip(messages, max_chars)
    )
    answer = _generate(prompt, model=model, url=url)
    return parse_tasks_json(answer)
