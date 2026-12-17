# cn-app-reader

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![GitHub stars](https://img.shields.io/github/stars/Mahgal/cn-app-reader?style=social)](https://github.com/Mahgal/cn-app-reader/stargazers)

Read public posts from Chinese apps (Douyin, Xiaohongshu/RedNote, Bilibili, Kuaishou) straight from a shared link. No login, no cookies, read-only.

[中文说明](README.zh-CN.md)

Built as an agent skill: when someone drops a Douyin / Xiaohongshu / Bilibili / Kuaishou link into the chat, the agent reads the actual post first instead of guessing from the title or asking for a screenshot.

## What it does

| Platform | What you get | How |
|---|---|---|
| Douyin | Title/caption, author, likes, comments, shares, favorites, duration, direct video URL | Resolves the `v.douyin.com` short link, parses the public share page |
| Douyin + `--transcribe` | Full spoken transcript | Downloads the audio and runs Whisper locally, so audio never leaves your machine |
| Bilibili | Title, description, subtitles | Public view/player APIs |
| Xiaohongshu / Kuaishou | Title and description from public page metadata | Meta extraction; full text and comments fall back to browser extraction |

Comments are not scraped by the script. They need a logged-in session, and this tool deliberately does not use one. Read visible comments through a browser instead.

## Quick start

```bash
git clone https://github.com/Mahgal/cn-app-reader.git
cd cn-app-reader
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/"
```

## Usage

```bash
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/"
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/" --transcribe
python3 scripts/read.py "https://www.bilibili.com/video/BVxxxxxxxxxx"
```

Output is JSON, ready for an agent or a pipeline to consume. A Douyin result looks like this (values trimmed):

```json
{
  "platform": "douyin",
  "id": "7xxxxxxxxxxxxxxxxx",
  "title": "the post caption, hashtags included",
  "author": "account nickname",
  "stats": {
    "digg_count": 12345,
    "comment_count": 678,
    "share_count": 90,
    "collect_count": 432
  },
  "video_url": "https://.../video.mp4",
  "duration_ms": 58234
}
```

With `--transcribe`, the same JSON gains a `transcript` field with the spoken text.

Requirements: Python 3 and `curl`. Transcription additionally needs a local Whisper setup (faster-whisper works well) and `ffmpeg`.

## Install as a skill

Copy this folder into your agent's skills directory. `SKILL.md` tells the agent when and how to use it.

## Notes and limits

- Public links only. Private or login-walled content stays private.
- Bilibili's API sometimes returns 412 from datacenter IPs. Retry from a residential connection or fall back to browser extraction.
- For analysis only. Do not bulk-download, re-upload, or strip watermarks for redistribution.

## Credits

The Douyin share-page parsing approach follows [chubbyguan/chubbyskills](https://github.com/chubbyguan/chubbyskills) (MIT).

## License

MIT

---

Made by the team behind [HoardAds](https://hoardads.com) (AI tools, reviewed and compared) and [khaan.si](https://khaan.si) (AI Q&A, briefings, and small tools anyone can use).

If this saved you a screenshot round-trip, a star helps other agent builders find it.
