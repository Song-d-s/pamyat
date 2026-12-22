# Changelog

## 0.2.2 - 2026-12-22

- New Discord importer for DiscordChatExporter JSON exports, auto-detected on import and with `--platform discord` (#1, thanks @k9ddo).
- New Signal importer for Signal Desktop `.txt` exports, auto-detected on import and with `--platform signal` (#2, thanks @k9ddo).
- Keyword search expands common Arabic dialect words and phrases, for example "ابغى" → "أريد" and "وش صار" → "ماذا حدث" (#3, thanks @k9ddo).
- `pamyat export` accepts `--platform whatsapp|telegram|discord|signal` to choose a chat when the same name exists on more than one platform (#7, thanks @k9ddo).
- README, FAQ, architecture notes, and CLI help updated for Discord, Signal, and dialect search.
- README install links now point to the 0.2.2 wheel.

## 0.2.1 - 2026-12-21

- `pamyat export` accepts `--output` / `-o` to write the export to a file instead of stdout (#6, thanks @k9ddo).
- `export` reports write errors cleanly instead of a traceback.
- README install links now point to the 0.2.1 wheel.

## 0.2.0 - 2026-12-21

- New `pamyat export` command: write one chat to stdout as Markdown or JSON (#5, thanks @kr1shhna).
- `export --chat` trims surrounding whitespace.
- README install links now point to the 0.2.0 wheel.

## 0.1.0 — 2026-12-19

First release.

- Import WhatsApp chats `.txt` (Android and iOS, Arabic/English, multi-line messages).
- Import Telegram chats `.json` with combined text and service-message skipping.
- Local storage in SQLite with FTS5 and Arabic normalization for search.
- Hybrid search: BM25 + vectors + RRF fusion.
- Support for `sqlite-vec` when available, with a portable cosine fallback.
- Multilingual `fastembed` embeddings, and a `hash` fallback that works without model downloads.
- Arabic summaries and commitment extraction through local Ollama.
- Commands: `import`, `embed`, `search`, `summarize`, `tasks`, `chats`, `stats`, `doctor`, `demo`.
- Protection against mixing models and backends, and network addresses limited to `localhost`.
- 23 tests that run without internet.
