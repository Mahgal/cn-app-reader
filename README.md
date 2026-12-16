# cn-app-reader

Read public posts from Chinese apps — Douyin, Xiaohongshu (RedNote), Bilibili, Kuaishou — straight from a shared link. No login, no cookies, read-only.

[中文说明](README.zh-CN.md)

Built as an agent skill: when someone drops a Douyin / Xiaohongshu / Bilibili / Kuaishou link into the chat, the agent reads the actual post first instead of guessing from the title or asking for a screenshot.

## What it does

| Platform | What you get | How |
|---|---|---|
| Douyin | Title/caption, author, likes, comments, shares, favorites, duration, direct video URL | Resolves the `v.douyin.com` short link, parses the public share page |
| Douyin + `--transcribe` | Full spoken transcript | Downloads the audio and runs Whisper locally — audio never leaves your machine |
| Bilibili | Title, description, subtitles | Public view/player APIs |
| Xiaohongshu / Kuaishou | Title and description from public page metadata | Meta extraction; full text and comments fall back to browser extraction |

Comments are not scraped by the script — they need a logged-in session, and this tool deliberately doesn't use one. Read visible comments through a browser instead.

## Usage

```bash
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/"
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/" --transcribe
python3 scripts/read.py "https://www.bilibili.com/video/BVxxxxxxxxxx"
```

Output is JSON, ready for an agent or a pipeline to consume.

Requirements: Python 3 and `curl`. Transcription additionally needs a local Whisper setup (faster-whisper works well).

## Install as a skill

Copy this folder into your agent's skills directory. `SKILL.md` tells the agent when and how to use it.

## Notes and limits

- Public links only. Private or login-walled content stays private.
- Bilibili's API sometimes returns 412 from datacenter IPs. Retry from a residential connection or fall back to browser extraction.
- For analysis only. Don't bulk-download, re-upload, or strip watermarks for redistribution.

## Credits

The Douyin share-page parsing approach follows [chubbyguan/chubbyskills](https://github.com/chubbyguan/chubbyskills) (MIT).

## License

MIT

---

Made by the team behind [HoardAds](https://hoardads.com) — AI tools, reviewed and compared — and [khaan.si](https://khaan.si) — AI Q&A, briefings, and small tools anyone can use.
