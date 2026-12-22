# 🎬 YouTube Downloader Tool

**Paste a YouTube link. Get the MP4, MP3 and a clean transcript — no installs, no sign-ups, straight from GitHub Actions.**

[![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)](https://www.python.org/)
[![GitHub Actions](https://img.shields.io/badge/Runs%20on-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)](https://github.com/digitalhulk/youtube-downloader-tool/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/digitalhulk/youtube-downloader-tool?style=social)](https://github.com/digitalhulk/youtube-downloader-tool/stargazers)

> ⚠️ **Use responsibly:** only download videos you have permission to download — your own videos, Creative Commons, public domain, or videos whose owner has given you permission. Respect creators and YouTube's Terms of Service.

---

## ✨ Features

- 🎥 **MP4 video** — best quality, or pick 1080p / 720p / 480p / 360p
- 🎵 **MP3 audio** — clean 192 kbps extraction
- 📝 **Transcript** — captions converted to clean plain text, duplicates removed, optional timestamps, Hindi/English/auto language
- ✂️ **Clip a section** — download only from `--start` to `--end` seconds
- ☁️ **Zero install** — run it entirely on GitHub Actions and download the result as an artifact
- 💻 **Local CLI** — or install it as a Python package and run `youtube-tool` from your terminal
- 🛡️ **Safe filenames** and YouTube-only URL validation built in

## 🚀 Quick start (GitHub Actions — nothing to install)

1. Open the **[Actions](https://github.com/digitalhulk/youtube-downloader-tool/actions)** tab of this repository.
2. Click **YouTube Downloader** in the left sidebar.
3. Click **Run workflow** and fill in:
   - **youtube_url** — the video link
   - **format** — `all`, `mp4`, `mp3` or `transcript`
   - **quality** — `best`, `1080`, `720`, `480` or `360`
   - **language** — transcript language (`auto`, `hi`, `en`, ...)
   - **timestamps** — tick if you want timestamps in the transcript
4. Click the green **Run workflow** button and wait a few minutes.
5. Open the finished run, scroll to **Artifacts**, and download **`youtube-download`** — your MP4 / MP3 / transcript is inside.

> 💡 Artifacts are kept for **7 days**, so download your files soon after the run finishes.

### How it flows

```text
YouTube link ──▶ GitHub Actions runner ──▶ yt-dlp + ffmpeg ──▶ Artifact (MP4 / MP3 / transcript)
   (paste)          (Run workflow)            (does the work)        (download in one click)
```

## 💻 Local use

You need [Python 3.10+](https://www.python.org/downloads/) and [ffmpeg](https://ffmpeg.org/download.html).

```bash
# Install straight from GitHub (no clone needed)
pip install git+https://github.com/digitalhulk/youtube-downloader-tool.git

# …or grab the wheel from the latest release
# https://github.com/digitalhulk/youtube-downloader-tool/releases
pip install youtube_downloader_tool-1.0.0-py3-none-any.whl

# …or clone and install as a package
git clone https://github.com/digitalhulk/youtube-downloader-tool.git
cd youtube-downloader-tool
pip install .

# Download everything (MP4 720p + MP3 + transcript)
youtube-tool "https://www.youtube.com/watch?v=VIDEO_ID"

# MP3 only
youtube-tool "YOUTUBE_LINK" --format mp3

# MP4 in 1080p
youtube-tool "YOUTUBE_LINK" --format mp4 --quality 1080

# Hindi transcript with timestamps
youtube-tool "YOUTUBE_LINK" --format transcript --lang hi --timestamps

# Just a clip (30s to 90s)
youtube-tool "YOUTUBE_LINK" --format mp4 --start 30 --end 90
```

Prefer not to install the package? `pip install -r requirements.txt` and run `python youtube_tool.py ...` with the same options. Files land in the `downloads/` folder.

## ⚙️ Options

| Option | What it does |
|---|---|
| `--format` | `all`, `mp4`, `mp3` or `transcript` (default: `all`) |
| `--quality` | `best`, `1080`, `720`, `480` or `360` (default: `720`) |
| `--lang` | Transcript language: `auto`, `hi`, `en`, ... (default: `auto`) |
| `--timestamps` | Keep timestamps in the transcript |
| `--output` | Download folder (default: `downloads`) |
| `--start` / `--end` | Clip start/end in seconds |

## ❓ FAQ / Troubleshooting

**"Sign in to confirm you're not a bot"**
YouTube sometimes blocks GitHub's servers. Wait a while and re-run, or run the tool locally — this rarely happens on your own machine.

**No transcript found**
The video may not have captions in that language. Try `--lang auto`. If the video has no captions at all, download the MP3 and use a speech-to-text tool.

**Private / age-restricted videos**
This tool works with public videos only.

**Where did my artifact go?**
Artifacts expire after 7 days. Re-run the workflow to regenerate your files.

**Big videos take long**
Higher quality means bigger files and longer runs. Pick `360` or `480` for a quick download.

## 🤝 Contributing

Issues and pull requests are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for how to get started. Bug reports with the video link (if public) and the error message help a lot.

## 📄 License

Released under the [MIT License](LICENSE) — free to use, modify and share.

---

⭐ **If this tool saved you time, give it a star — it helps others find it!**
