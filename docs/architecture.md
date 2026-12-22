# Architecture

## Principle

Few layers, one responsibility per layer, and one SQLite file. Adding a new platform means adding one new importer file, not a rewrite.

## Overview

```
CLI (Typer)
   │
   ├── import  → importers/ → storage.insert_message → messages + messages_fts
   ├── embed   → index/embedder → index/indexer → message_vectors (+ vec_messages)
   ├── search  → search/fts + search/vector → search/hybrid (RRF)
   ├── summarize/tasks → summarize/ollama_client → localhost Ollama
   └── demo/doctor/chats/stats → storage
```

## Database

One file: `pamyat.db` (default in `~/.pamyat/`).

| Table | Purpose |
|---|---|
| `messages` | Original messages + unique fingerprint + indexes on `chat_id` and `timestamp` |
| `messages_fts` | FTS5 on text, sender, and chat after Arabic normalization |
| `message_vectors` | Portable copy of the vectors (BLOB float32) |
| `vec_messages` | `vec0` table from `sqlite-vec` when available (created automatically) |
| `meta` | Vector dimension, backend, and model name |

### Why a separate FTS5 with normalized text?

FTS5 with `remove_diacritics 2` removes diacritics, but it does not unify "أحمد/احمد", "سنة/سنه", or "مستشفى/مستشفي". So we normalize the text and the query with the same function `normalize_for_search`:

- Remove diacritics, tatweel, and invisible characters.
- Unify `أ إ آ ٱ` to `ا`, `ى/ئ` to `ي`, `ؤ` to `و`, and `ة` to `ه`.
- Lowercase letters.

The query is built from normalized words in quotes joined by `OR`, ranked by `bm25()`. Before building it, a small curated table maps common dialect words and phrases to their standard equivalents (`ابغى` → `أريد`, `اللي` → `الذي`, `وش صار` → `ماذا حدث`). The expansion happens at query time only, so stored messages and embeddings do not change and no re-import is needed.

### Why two vector tables?

- `vec_messages` is faster and smaller when `sqlite-vec` is installed.
- `message_vectors` makes sure the tool works without the extension (cosine search in Python), and is also used to find which messages need embedding.

When a vector is added, a copy is written to both tables. On search, `vec0` is used if present, otherwise the portable scan. The `float32` format is standard in both cases.

### Protection against mixing models

Stored in `meta`:

- `embed_dim`: vector dimension.
- `embed_backend`: `hash` or `fastembed`.
- `embed_model`: model name.

If you try to add vectors with a different dimension, backend, or model, `embed_pending` refuses the operation with a clear message that asks for `pamyat embed --reset`. In search mode, a warning appears and only FTS results are used instead of mixing incompatible vectors.

## Hybrid search

1. **FTS5**: the best `candidate_limit = max(k*5, 50)` messages by BM25.
2. **Vectors**: the nearest `candidate_limit` messages to the query vector.
3. **RRF**: `score(id) = Σ 1/(60 + rank)` across both lists.
4. **Display**: the top `k` results with the original message data.

RRF needs no normalization of BM25 scores or distances, so it works with any backend (`vec0` with L2 distance or portable cosine).

When you pass `--chat`, both lists are filtered on `chat_id` before fusion.

## Embeddings

- **Default semantic:** `fastembed` with `intfloat/multilingual-e5-small` (384 dimensions). It supports Arabic and multiple languages.
- **Fallback `hash`:** stable hashing (BLAKE2b) of message words, word letter trigrams, and word bigrams into a 384-dimension vector, then L2 normalization. It needs no download and no network, and fits fast search for shared vocabulary. It does not understand synonyms, so it is not a replacement for the multilingual model for real semantic search.

The embedded text is `"{sender}: {text}"` so that searches like "وعود أحمد" get stronger.

## Import

- **WhatsApp:** automatic detection of the Android format (`date - sender: text`) and the iOS format (`[date] sender: text`). It supports `ص/م` and `AM/PM`, seconds, and multiple date formats, joins following lines as a continuation of the previous message, and skips system messages.
- **Telegram:** Desktop JSON (a list of messages or an object with `messages`), plain text or a list of parts, skips service messages and messages with no text.
- **Discord:** DiscordChatExporter JSON. A JSON file with a `channel` object next to `messages` is detected as Discord instead of Telegram. Keeps `Default` and `Reply` messages with text, uses the author's nickname when present (falling back to the username), and skips system events and attachment-only messages.
- **Signal:** Signal Desktop plain-text export (`[YYYY-MM-DD, HH:MM:SS] Sender: text`). A `.txt` file whose first lines match that header is detected as Signal instead of WhatsApp. Joins following lines as a continuation of the previous message and skips system lines without a sender.
- **Fingerprint:** SHA-256 over `(platform, chat_id, sender, timestamp, text)`. Re-importing does not repeat messages.

## Summaries

`summarize/ollama_client.py` checks that the address is local, then sends:

```json
{ "model": "granite3.2:8b", "prompt": "...", "stream": false }
```

to `POST /api/generate`. Texts longer than 12,000 characters are clipped from the start (we keep the newest part) to avoid exceeding the context. Task extraction asks for pure JSON, cleans Markdown fences, and if parsing fails shows a clear error instead of crashing.

## Growth direction

- Desktop interface: Tauri v2 + `tauri-plugin-sql` reads the same SQLite file.
- MCP server: a thin wrapper around `run_search` and `summarize`.
- OCR: an optional stage before import that generates text from images.
