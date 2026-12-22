# Contributing

Thanks for your interest in improving YouTube Downloader Tool! 🎉

## Ways to help

- 🐛 **Report a bug** — open an issue with the error message and, if the video is public, the link you used.
- 💡 **Suggest a feature** — open an issue describing what you'd like and why.
- 🔧 **Send a pull request** — fixes and small improvements are very welcome.

## Development setup

```bash
git clone https://github.com/digitalhulk/youtube-downloader-tool.git
cd youtube-downloader-tool
pip install -r requirements.txt
```

You also need [ffmpeg](https://ffmpeg.org/download.html) installed for MP3/MP4 merging.

## Running tests

```bash
pip install pytest
python -m pytest tests/
```

Please make sure tests pass before opening a pull request, and add a test for any new behaviour.

## Pull request guidelines

- Keep changes focused — one fix or feature per PR.
- Match the existing code style (plain functions, type hints, clear error messages).
- Update the README if you change options or behaviour.
- Only download videos you have permission to download when testing.

## Code of conduct

Be kind and constructive. Harassment or abuse of any kind won't be tolerated.
