# YouTube Downloader Tool

YouTube video link se **MP3**, **MP4** aur **transcript** download karne ka tool.
GitHub Actions par bina apne computer par kuch install kiye chalta hai.

> Sirf un videos ke liye use karein jinke download ki aapko permission ho —
> apni videos, Creative Commons, public domain, ya owner ki ijazat wali videos.

## GitHub par kaise use karein (sabse aasan)

1. Is project ko apne GitHub account mein ek nayi repository mein upload karo.
2. Repository mein upar **Actions** tab kholo.
3. Left side mein **YouTube Downloader** workflow chuno.
4. **Run workflow** button dabao.
5. YouTube link daalo, format chuno (`all`, `mp4`, `mp3` ya `transcript`),
   quality aur transcript language chuno, phir **Run workflow** dabao.
6. Kuch minute mein run complete hoga. Run kholo aur neeche
   **Artifacts** mein se `youtube-download` file download kar lo.
   Uske andar MP3 / MP4 / transcript milega.

Note: Artifact 7 din baad GitHub se delete ho jata hai, isliye file jald
download kar lena. Badi videos mein zyada time lagega.

## Apne computer par kaise chalaye

Pehle [ffmpeg](https://ffmpeg.org/download.html) install karo, phir:

```bash
pip install -r requirements.txt

# Sab kuch download karo (MP4 720p + MP3 + transcript)
python youtube_tool.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Sirf MP3
python youtube_tool.py "YOUTUBE_LINK" --format mp3

# Sirf MP4, 1080p
python youtube_tool.py "YOUTUBE_LINK" --format mp4 --quality 1080

# Sirf Hindi transcript, timestamps ke saath
python youtube_tool.py "YOUTUBE_LINK" --format transcript --lang hi --timestamps

# Video ka sirf ek hissa (30 second se 90 second tak)
python youtube_tool.py "YOUTUBE_LINK" --format mp4 --start 30 --end 90
```

Files `downloads/` folder mein save hoti hain.

## Options

| Option | Matlab |
|---|---|
| `--format` | `all`, `mp4`, `mp3` ya `transcript` (default: `all`) |
| `--quality` | `best`, `1080`, `720`, `480` ya `360` (default: `720`) |
| `--lang` | Transcript language: `auto`, `hi`, `en`... (default: `auto`) |
| `--timestamps` | Transcript mein timestamps rakho |
| `--output` | Download folder (default: `downloads`) |
| `--start` / `--end` | Clip ke start/end second |

## Transcript ke baare mein

Transcript video ke captions se banta hai. Agar video mein captions hi nahi
hain, toh transcript nahi milega — us case mein MP3 download karke
speech-to-text tool se transcript banana padega.

## Problem aaye toh

- **"Sign in to confirm you're not a bot"** — YouTube kabhi-kabhi GitHub ke
  servers ko block kar deta hai. Kuch der baad phir try karo, ya tool ko apne
  computer par chalao, wahan ye problem aam taur par nahi aati.
- **Private / age-restricted video** — ye tool sirf public videos ke liye hai.
- **Transcript nahi mila** — video mein us language ke captions nahi honge.
  `--lang auto` try karo.
