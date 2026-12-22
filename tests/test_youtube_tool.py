import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from youtube_tool import pick_caption_language, validate_url, vtt_to_text


def test_validate_url_accepts_youtube():
    assert validate_url("https://www.youtube.com/watch?v=abc123")
    assert validate_url("https://youtu.be/abc123")


def test_validate_url_rejects_other_sites():
    try:
        validate_url("https://example.com/video")
    except ValueError:
        return
    raise AssertionError("non-YouTube URL accept ho gaya")


def test_vtt_to_text_removes_tags_and_duplicates():
    vtt = """WEBVTT

00:00:01.000 --> 00:00:03.000
Hello <c>world</c>

00:00:03.000 --> 00:00:05.000
Hello world

00:00:05.000 --> 00:00:07.000
Second line
"""
    assert vtt_to_text(vtt) == "Hello world\nSecond line\n"


def test_vtt_to_text_timestamps():
    vtt = "WEBVTT\n\n00:01:02.000 --> 00:01:04.000\nNamaste\n"
    assert vtt_to_text(vtt, timestamps=True) == "[00:01:02] Namaste\n"


def test_pick_caption_language_prefers_hindi_when_asked():
    info = {"subtitles": {"en": []}, "automatic_captions": {"hi": [], "en": []}}
    assert pick_caption_language(info, "hi") == "hi"
    assert pick_caption_language(info, "auto") == "en"
    assert pick_caption_language(info, "fr") is None


def test_extractor_options_try_multiple_player_clients():
    from youtube_tool import extractor_options
    clients = extractor_options()["extractor_args"]["youtube"]["player_client"]
    # GitHub Actions jaise datacenter IPs par default (tv/visionos) clients
    # refuse ho sakte hain, isliye extra clients zaroor hone chahiye.
    assert "default" in clients
    assert {"android", "ios", "mweb"} <= set(clients)
