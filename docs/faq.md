# FAQ

### Does Память send my chats anywhere?

No. Everything is stored in one SQLite file on your device. The only network address the
tool accepts is `localhost`, for Ollama summaries. See [privacy.md](privacy.md).

### Which WhatsApp exports work?

The `.txt` export from Android and iOS, with or without media. Arabic and English date
formats are supported, including ص/م and AM/PM, 12-hour and 24-hour clocks, and
multi-line messages. The file must be exported **without** media for the text to be clean.

### How do I export from Telegram?

Use Telegram Desktop: Settings → Advanced → Export Telegram data → select "Chats" →
format JSON. Then run:

```bash
pamyat import result.json
```

### How do I export from Discord?

Use [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) (GUI or CLI) and
export the channel as JSON. Then run:

```bash
pamyat import general.json
```

Messages with empty content (attachments or embeds only) and system events are skipped.

### How do I export from Signal?

Use Signal Desktop: open the chat → menu → "Export chat" to save the conversation as a
`.txt` file. Then run:

```bash
pamyat import signal-chat.txt
```

Each line starts with `[YYYY-MM-DD, HH:MM:SS] Sender: text`, and this is detected
automatically. System lines without a sender are skipped, and following lines are joined
to the previous message.

### Why does search not find a word with a different form?

The FTS index normalizes diacritics and common letter variants (أ/ا، ى/ي، ة/ه) and expands
common dialect words and phrases ("ابغى" → "أريد", "اللي" → "الذي", "وش صار" → "ماذا حدث"),
but it does not reduce words to a stem. For example, "التقرير" and "تقرير" are different
words for the keyword index. The semantic index (with `pamyat embed` and the `semantic`
extra) handles meaning better. Semantic search works fully offline after the model is
downloaded once.

### Do I need Ollama?

Only for `pamyat summarize` and `pamyat tasks`. Import and search work without it.
If you use Ollama, pull the model first:

```bash
ollama pull granite3.2:8b
```

### Why do summaries come out in Arabic?

Summaries and tasks are designed for Arabic chats. The model reads the conversation and
answers in Arabic, with names and dates kept as written. To change that, edit the prompt
in `src/pamyat/summarize/ollama_client.py`.

### What if I change the embedding model?

Run `pamyat embed --reset` after changing `PAMYAT_EMBED_MODEL` or the backend. The tool
refuses to mix vectors from different models and shows a clear message.

### Is there a real semantic model without internet?

Install `"[semantic]"` once, run `pamyat embed` while online (the model downloads once),
then everything works offline. For a fully offline setup from the first minute, use
`PAMYAT_EMBED_BACKEND=hash`.

### Can I use my own data to test?

Yes, but keep a copy. A simple test is to export one small chat and run:

```bash
pamyat --db test.db import chat.txt
pamyat --db test.db embed
pamyat --db test.db search "..."
```

Delete `test.db` when you are done.
