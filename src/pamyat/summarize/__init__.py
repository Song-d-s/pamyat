"""Local summarization through Ollama."""

from .ollama_client import extract_tasks, format_messages, parse_tasks_json, summarize

__all__ = ["extract_tasks", "format_messages", "parse_tasks_json", "summarize"]
