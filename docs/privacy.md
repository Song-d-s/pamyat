# Privacy

**Privacy here is an action, not a slogan.**

## What happens to your data

- All chats are read locally from files you export yourself.
- The whole index is in one SQLite file: `~/.pamyat/pamyat.db` (or what you set through `--db` / `PAMYAT_DB`).
- No accounts, no usage tracking, no ads, and no server for the project.

## Network

| Operation | Network connection |
|---|---|
| `import` | None |
| `search --mode fts` | None |
| `search` with `PAMYAT_EMBED_BACKEND=hash` | None |
| `embed` with `fastembed` | Model download once, then none |
| `summarize` / `tasks` | `localhost` only through Ollama |
| `demo` | None |

- Ollama addresses are allowed only if they are `localhost`, `127.0.0.1`, or `::1`. Any other address is refused by `ensure_local_url` before any request is sent.
- `pamyat doctor` checks `localhost` only, and sends no chats.
- To block any connection, install the package without `[semantic]` and use `PAMYAT_EMBED_BACKEND=hash`. Keyword search stays fully available.

## What the tool does not do

- It does not open WhatsApp's local database or read your messages directly from the app.
- It does not upload anything to GitHub, PyPI, or any API.
- It does not write logs that contain chat text.

## Tips

- Do not share the `pamyat.db` file with anyone. It contains all your messages.
- `.db` files are excluded in `.gitignore`.
- Back up the file yourself if you want; disk encryption is your system's responsibility (BitLocker / FileVault / LUKS).
- The `fastembed` model is stored in its own cache folder; you can delete it at any time, and it will be downloaded again when needed.

## Reporting a privacy issue

Open an issue with a title that starts with `privacy:` and a technical description without any real chats.
