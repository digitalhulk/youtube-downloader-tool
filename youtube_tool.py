#!/usr/bin/env python3
"""
YouTube link se MP3, MP4 aur transcript download karne ka tool.

Sirf un videos ke liye use karein jinke download ki aapko permission ho
(apni videos, Creative Commons, public domain, ya owner ki ijazat wali).
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

try:
    import yt_dlp
    from yt_dlp.utils import download_range_func
except ImportError:
    sys.exit(
        "yt-dlp install nahi hai. Pehle ye chalao:\n"
        "  pip install -r requirements.txt"
    )


YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}


def validate_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in YOUTUBE_HOSTS:
        raise ValueError("Ye valid YouTube link nahi lag raha. youtube.com ya youtu.be wala link do.")
    return url.strip()


def safe_name(text: str, fallback: str = "youtube-video") -> str:
    text = re.sub(r'[\\/:*?"<>|]+', " ", text or "")
    text = re.sub(r"\s+", " ", text).strip(" .")
    return (text[:90].strip() or fallback)


def extractor_options() -> dict:
    """YouTube extraction ko datacenter IPs (GitHub Actions) par robust banao.

    Naye yt-dlp mein logged-out default player clients sirf tv/visionos
    hote hain, jinhe YouTube aksar GitHub runner jaise datacenter IPs par
    refuse kar deta hai ("Failed to extract any player response").
    Default ke saath android/ios/mweb/web_safari bhi try karne se kisi
    ek client ke jawab dene ke chances badh jate hain.
    """
    return {
        "extractor_args": {
            "youtube": {
                "player_client": [
                    "default", "android", "ios", "mweb", "web_safari",
                ],
            },
        },
        "retries": 5,
        "extractor_retries": 5,
        "fragment_retries": 5,
    }


def base_options(output_dir: Path, start: float | None, end: float | None) -> dict:
    opts: dict = {
        "outtmpl": str(output_dir / "%(title).90s [%(id)s].%(ext)s"),
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "restrictfilenames": False,
        "windowsfilenames": True,
        **extractor_options(),
    }
    if start is not None or end is not None:
        opts["download_ranges"] = download_range_func(
            None, [(start or 0, end)]
        )
        opts["force_keyframes_at_cuts"] = True
    return opts


def download_mp4(url: str, output_dir: Path, quality: str,
                 start: float | None, end: float | None) -> None:
    if quality == "best":
        fmt = "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b"
    else:
        fmt = (
            f"bv*[height<={quality}][ext=mp4]+ba[ext=m4a]/"
            f"b[height<={quality}][ext=mp4]/"
            f"bv*[height<={quality}]+ba/b[height<={quality}]/b"
        )
    opts = base_options(output_dir, start, end)
    opts.update({
        "format": fmt,
        "merge_output_format": "mp4",
    })
    print(f"\nMP4 download ho raha hai ({quality if quality == 'best' else quality + 'p'})...")
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])


def download_mp3(url: str, output_dir: Path,
                 start: float | None, end: float | None) -> None:
    opts = base_options(output_dir, start, end)
    opts.update({
        "format": "ba/b",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    })
    print("\nMP3 download ho raha hai (192 kbps)...")
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])


def pick_caption_language(info: dict, requested: str) -> str | None:
    manual = info.get("subtitles") or {}
    automatic = info.get("automatic_captions") or {}
    available = {**automatic, **manual}  # manual ko priority

    if not available:
        return None
    if requested != "auto":
        # Exact, phir requested se shuru hone wala (hi -> hi-IN type)
        if requested in available:
            return requested
        for lang in available:
            if lang.lower().startswith(requested.lower()):
                return lang
        return None

    for preferred in ("en", "hi", "en-US", "en-GB", "hi-IN"):
        if preferred in available:
            return preferred
    for lang in available:
        if lang.lower().startswith(("en", "hi")):
            return lang
    # live_chat jaise non-caption tracks chhod do
    for lang in available:
        if lang != "live_chat":
            return lang
    return None


def vtt_to_text(vtt: str, timestamps: bool = False) -> str:
    """WebVTT captions ko saaf plain text mein badlo, duplicate lines hatao."""
    lines_out: list[str] = []
    seen_recent: list[str] = []
    current_time = ""

    for raw in vtt.splitlines():
        line = raw.strip()
        if not line or line == "WEBVTT" or line.startswith(("NOTE", "Kind:", "Language:")):
            continue
        if "-->" in line:
            current_time = line.split("-->")[0].strip().split(".")[0]
            continue
        if line.isdigit():  # cue number
            continue
        # <00:00:01.000> aur <c> jaise tags hatao
        text = re.sub(r"<[^>]+>", "", line)
        text = html.unescape(text).strip()
        text = re.sub(r"\s+", " ", text)
        if not text:
            continue
        # Auto-captions mein rolling duplicate lines aati hain
        if text in seen_recent[-3:]:
            continue
        if seen_recent and text.startswith(seen_recent[-1]) and len(text) > len(seen_recent[-1]):
            # Pichli line ka bada version hai, use replace karo
            if lines_out:
                prefix = f"[{current_time}] " if timestamps else ""
                lines_out[-1] = prefix + text
            seen_recent[-1] = text
            continue
        seen_recent.append(text)
        lines_out.append(f"[{current_time}] {text}" if timestamps else text)

    return "\n".join(lines_out).strip() + "\n"


def download_transcript(url: str, output_dir: Path, language: str,
                        timestamps: bool) -> Path:
    print("\nTranscript dhoondha ja raha hai...")
    probe_opts = {"quiet": True, "no_warnings": True, "noplaylist": True,
                  "skip_download": True, **extractor_options()}
    with yt_dlp.YoutubeDL(probe_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    lang = pick_caption_language(info, language)
    if lang is None:
        if language != "auto":
            raise RuntimeError(
                f"Is video mein '{language}' captions nahi mile. "
                "--lang auto try karo."
            )
        raise RuntimeError(
            "Is video mein captions/transcript available nahi hai. "
            "MP3 download karke speech-to-text se transcript banana padega."
        )

    title = safe_name(info.get("title", "youtube-video"))
    video_id = info.get("id", "video")
    temp_template = str(output_dir / f".transcript-{video_id}.%(ext)s")

    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": [lang],
        "subtitlesformat": "vtt/best",
        "outtmpl": temp_template,
        **extractor_options(),
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    vtt_files = sorted(output_dir.glob(f".transcript-{video_id}*.vtt"))
    if not vtt_files:
        raise RuntimeError("Captions download nahi ho paye. Thodi der baad phir try karo.")

    vtt_path = vtt_files[0]
    text = vtt_to_text(vtt_path.read_text(encoding="utf-8", errors="ignore"), timestamps)
    vtt_path.unlink(missing_ok=True)

    if not text.strip():
        raise RuntimeError("Transcript khaali mila.")

    suffix = "transcript-timestamps" if timestamps else "transcript"
    out_path = output_dir / f"{title} [{video_id}] - {suffix} ({lang}).txt"
    header = (
        f"{info.get('title', '')}\n"
        f"Source: {url}\n"
        f"Language: {lang}\n"
        f"{'-' * 60}\n\n"
    )
    out_path.write_text(header + text, encoding="utf-8")
    print(f"Transcript ready: {out_path.name}")
    return out_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="YouTube link se MP3, MP4 ya transcript download karo."
    )
    parser.add_argument("url", help="YouTube video ka link")
    parser.add_argument(
        "--format", choices=["mp3", "mp4", "transcript", "all"], default="all",
        help="Kya download karna hai (default: all)",
    )
    parser.add_argument(
        "--quality", choices=["best", "1080", "720", "480", "360"], default="720",
        help="MP4 quality (default: 720)",
    )
    parser.add_argument(
        "--lang", default="auto",
        help="Transcript language code, jaise hi ya en (default: auto)",
    )
    parser.add_argument(
        "--timestamps", action="store_true",
        help="Transcript mein timestamps bhi rakho",
    )
    parser.add_argument(
        "--output", default="downloads",
        help="Download folder (default: downloads)",
    )
    parser.add_argument("--start", type=float, default=None,
                        help="Clip start second (optional), jaise --start 30")
    parser.add_argument("--end", type=float, default=None,
                        help="Clip end second (optional), jaise --end 90")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        url = validate_url(args.url)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.start is not None and args.end is not None and args.end <= args.start:
        print("Error: --end, --start se bada hona chahiye.", file=sys.stderr)
        return 2

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    jobs = ["mp4", "mp3", "transcript"] if args.format == "all" else [args.format]
    failures: list[str] = []

    for job in jobs:
        try:
            if job == "mp4":
                download_mp4(url, output_dir, args.quality, args.start, args.end)
            elif job == "mp3":
                download_mp3(url, output_dir, args.start, args.end)
            else:
                download_transcript(url, output_dir, args.lang, args.timestamps)
        except Exception as exc:  # ek fail ho toh baaki chalte rahein
            failures.append(f"{job}: {exc}")
            print(f"\n{job} fail ho gaya: {exc}", file=sys.stderr)

    print(f"\nFiles yahan hain: {output_dir.resolve()}")
    if failures and len(failures) == len(jobs):
        return 1
    if failures:
        print("Kuch cheezein download nahi hui:", *failures, sep="\n- ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
