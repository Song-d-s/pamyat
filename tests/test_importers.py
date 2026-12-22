import json
from datetime import datetime

from pamyat.importers import detect_platform, iter_messages
from pamyat.importers.whatsapp import parse_datetime


def test_android_format_and_multiline(tmp_path):
    path = tmp_path / "chat.txt"
    path.write_text(
        "15/01/2024, 10:30 - Ahmed: Hello\n"
        "continued line\n"
        "15/01/2024, 10:31 - Sara: وعليكم السلام\n",
        encoding="utf-8",
    )
    messages = list(iter_messages(path))
    assert len(messages) == 2
    assert messages[0].platform == "whatsapp"
    assert messages[0].chat_id == "chat"
    assert messages[0].sender == "Ahmed"
    assert messages[0].timestamp == datetime(2024, 1, 15, 10, 30)
    assert messages[0].text == "Hello\ncontinued line"
    assert messages[1].sender == "Sara"


def test_arabic_time_markers(tmp_path):
    path = tmp_path / "chat.txt"
    path.write_text(
        "15/01/2024، 10:30 م - أحمد: مرحبا\n"
        "15/01/2024، 10:31 ص - سارة: صباح الخير\n",
        encoding="utf-8",
    )
    messages = list(iter_messages(path))
    assert [m.timestamp.hour for m in messages] == [22, 10]
    assert messages[0].sender == "أحمد"


def test_ios_bracket_format(tmp_path):
    path = tmp_path / "ios.txt"
    path.write_text(
        "[15/01/2024، 10:30:00 م] أحمد: مرحبا\n",
        encoding="utf-8",
    )
    messages = list(iter_messages(path))
    assert len(messages) == 1
    assert messages[0].timestamp == datetime(2024, 1, 15, 22, 30)
    assert messages[0].text == "مرحبا"


def test_system_lines_are_skipped(tmp_path):
    path = tmp_path / "chat.txt"
    path.write_text(
        "15/01/2024, 10:00 - Messages and calls are end-to-end encrypted.\n"
        "15/01/2024, 10:01 - Ahmed: hi\n"
        "15/01/2024, 10:02 - Ahmed changed the subject to Travel\n",
        encoding="utf-8",
    )
    messages = list(iter_messages(path))
    assert [m.text for m in messages] == ["hi"]


def test_parse_datetime_rejects_plain_text():
    assert parse_datetime("not a date") is None


def test_telegram_export(tmp_path):
    payload = {
        "name": "Work",
        "messages": [
            {
                "type": "message",
                "date": "2024-02-01T10:00:00",
                "from": "Mona",
                "text": "hello",
            },
            {
                "type": "message",
                "date": "2024-02-01T10:05:00",
                "from": "Ali",
                "text": [
                    {"type": "plain", "text": "خطة "},
                    {"type": "plain", "text": "الرحلة"},
                ],
            },
            {
                "type": "service",
                "date": "2024-02-01T10:06:00",
                "from": "Mona",
                "text": "joined",
            },
            {
                "type": "message",
                "date_unixtime": "1706782200",
                "from": "Mona",
                "text": "ok",
            },
        ],
    }
    path = tmp_path / "result.json"
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    messages = list(iter_messages(path))
    assert len(messages) == 3
    assert messages[0].platform == "telegram"
    assert messages[0].chat_id == "Work"
    assert messages[1].text == "خطة الرحلة"
    assert detect_platform(path) == "telegram"


def test_detect_platform_for_whatsapp_file(tmp_path):
    path = tmp_path / "chat.txt"
    path.write_text("hello", encoding="utf-8")
    assert detect_platform(path) == "whatsapp"


def test_discord_export(tmp_path):
    payload = {
        "guild": {"id": "100", "name": "Test Server"},
        "channel": {"id": "200", "type": "GuildTextChat", "name": "general"},
        "messages": [
            {
                "id": "1",
                "type": "Default",
                "timestamp": "2024-03-01T18:30:00.000+00:00",
                "author": {"id": "10", "name": "mona", "nickname": "Mona"},
                "content": "Did we settle on the release date?",
                "attachments": [],
                "embeds": [],
            },
            {
                "id": "2",
                "type": "Reply",
                "timestamp": "2024-03-01T18:31:00Z",
                "author": {"id": "11", "name": "ali", "nickname": ""},
                "content": "Yes, Friday.",
                "attachments": [],
                "embeds": [],
            },
            {
                "id": "3",
                "type": "Default",
                "timestamp": "2024-03-01T18:32:00.000+00:00",
                "author": {"id": "11", "name": "ali", "nickname": ""},
                "content": "",
                "attachments": [{"fileName": "plan.pdf"}],
                "embeds": [],
            },
            {
                "id": "4",
                "type": "GuildMemberJoin",
                "timestamp": "2024-03-01T18:33:00.000+00:00",
                "author": {"id": "12", "name": "sara", "nickname": "Sara"},
                "content": "joined the server",
                "attachments": [],
                "embeds": [],
            },
        ],
    }
    path = tmp_path / "discord.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    assert detect_platform(path) == "discord"
    messages = list(iter_messages(path))
    assert len(messages) == 2
    assert messages[0].platform == "discord"
    assert messages[0].chat_id == "general"
    assert messages[0].sender == "Mona"
    assert messages[0].timestamp == datetime(2024, 3, 1, 18, 30)
    assert messages[0].text == "Did we settle on the release date?"
    assert messages[1].sender == "ali"
    assert messages[1].timestamp == datetime(2024, 3, 1, 18, 31)
    assert messages[1].text == "Yes, Friday."


def test_signal_export(tmp_path):
    path = tmp_path / "signal.txt"
    path.write_text(
        "[2024-01-15, 09:29:00] Safety number changed\n"
        "[2024-01-15, 09:30:00] Ahmed: صباح الخير\n"
        "[2024-01-15, 09:31:00] You: صباح النور\n"
        "[2024-01-15, 09:32:00] Ahmed: first line\n"
        "second line\n",
        encoding="utf-8",
    )
    assert detect_platform(path) == "signal"
    messages = list(iter_messages(path))
    assert len(messages) == 3
    assert messages[0].platform == "signal"
    assert messages[0].chat_id == "signal"
    assert messages[0].sender == "Ahmed"
    assert messages[0].timestamp == datetime(2024, 1, 15, 9, 30)
    assert messages[0].text == "صباح الخير"
    assert messages[2].text == "first line\nsecond line"
    # Explicit --platform signal also works.
    explicit = list(iter_messages(path, platform="signal"))
    assert len(explicit) == 3
