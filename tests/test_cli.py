import json

from typer.testing import CliRunner

from pamyat.cli import app

runner = CliRunner()


def test_cli_import_embed_search(tmp_path, monkeypatch):
    monkeypatch.setenv("PAMYAT_EMBED_BACKEND", "hash")
    chat = tmp_path / "chat.txt"
    chat.write_text(
        "15/01/2024, 09:12 - أحمد: اتفقنا على موعد السفر يوم الخميس\n"
        "15/01/2024, 09:15 - سارة: سأرسل التقرير مساءً\n",
        encoding="utf-8",
    )
    db = tmp_path / "p.db"

    result = runner.invoke(app, ["--db", str(db), "import", str(chat)])
    assert result.exit_code == 0, result.output
    assert "2" in result.output

    result = runner.invoke(app, ["--db", str(db), "embed"])
    assert result.exit_code == 0, result.output

    result = runner.invoke(app, ["--db", str(db), "search", "موعد السفر", "--json"])
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["results"]
    assert "موعد السفر" in data["results"][0]["text"]
    assert data["warning"] is None

    result = runner.invoke(app, ["--db", str(db), "chats", "--json"])
    assert result.exit_code == 0, result.output
    chats = json.loads(result.output)
    assert chats[0]["messages"] == 2


def test_cli_search_rejects_unknown_mode(tmp_path):
    db = tmp_path / "p.db"
    result = runner.invoke(app, ["--db", str(db), "search", "test", "--mode", "magic"])
    assert result.exit_code == 1


def test_cli_search_prints_bracketed_text(tmp_path, monkeypatch):
    monkeypatch.setenv("PAMYAT_EMBED_BACKEND", "hash")
    chat = tmp_path / "chat.txt"
    chat.write_text(
        "15/01/2024, 09:12 - أحمد: [صورة] التقرير جاهز للمراجعة\n", encoding="utf-8"
    )
    db = tmp_path / "p.db"
    assert runner.invoke(app, ["--db", str(db), "import", str(chat)]).exit_code == 0
    result = runner.invoke(app, ["--db", str(db), "search", "التقرير", "--mode", "fts"])
    assert result.exit_code == 0, result.output
    assert "[صورة]" in result.output


def test_cli_demo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PAMYAT_EMBED_BACKEND", "hash")
    result = runner.invoke(app, ["demo"])
    assert result.exit_code == 0, result.output
    assert (tmp_path / "pamyat-demo.db").exists()
    assert "موعد السفر" in result.output
