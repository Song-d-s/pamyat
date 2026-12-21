# Contributing to Память

Thank you for your interest. The project is small and focused, and any clear, focused contribution is welcome.

## Development setup

```bash
git clone https://github.com/dide0x0/pamyat.git
cd pamyat
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

- Python 3.11 or newer.
- Tests need no internet, no Ollama, and no `sqlite-vec`.
- To try the interface: `pamyat demo`, then `pamyat --db pamyat-demo.db search "ماذا وعد أحمد؟"`.

## Code rules

- Follow the style of the existing files: short functions, clear types, few useful comments.
- Do not add network access. Any new address must go through `ensure_local_url` or be fully local.
- Keep import safe to repeat: pass every message through `storage.insert_message`.
- Add at least one test for each new behavior.
- Run `pytest` before opening a pull request.
- Optional lint: `ruff check .`

## Adding a new platform

1. Create a file in `src/pamyat/importers/<platform>.py` that inherits from `BaseImporter`.
2. Turn each record into a `Message` and `yield` it.
3. Register the importer in `src/pamyat/importers/__init__.py`.
4. Add a small sample in the tests (no real personal data).
5. Update the features table in `README.md`.

## Good first issues

- **Discord importer:** JSON or CSV export file. Add `discord.py` in `importers/` and a test for a sample.
- **Signal importer:** a `.txt` file similar to WhatsApp with a different date format.
- **Improve Arabic matching:** unify hamza and madd forms, and support words like "وش صار" and "ايش" in search.
- **Dialect list:** search tests for Gulf, Egyptian, and Levantine dialects.
- **Improve the summary prompt:** make it return fixed headings and bullet points with few-shot examples.
- **Export follow-ups:** add `--platform` to `pamyat export` for chats with the same name on two platforms.
- **Tauri interface:** a small start that shows `search` and `chats`.

## Reporting a bug

Include:

- Your operating system and Python version (`python --version`).
- The command you ran.
- The output of `pamyat doctor`.
- Is the problem in import, search, or summaries?

Do not attach real chats or a database file. Use `pamyat demo` or a made-up sample.

## Pull requests

- Keep each pull request focused on one goal.
- Explain "why" in the description, and add a before/after command example when needed.
- Make sure the tests pass.
