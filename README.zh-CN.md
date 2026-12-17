# cn-app-reader 中国App内容直读

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![GitHub stars](https://img.shields.io/github/stars/Mahgal/cn-app-reader?style=social)](https://github.com/Mahgal/cn-app-reader/stargazers)

发一个链接，直接读抖音、小红书、B站、快手的公开内容。不登录、不用Cookie、只读。

[English](README.md)

这是一个给AI助手用的skill：用户发来抖音/小红书/B站/快手链接时，先直读原文再分析，不靠标题猜、不跟用户要截图。

## 能读什么

| 平台 | 读到的内容 | 方法 |
|---|---|---|
| 抖音 | 标题文案、作者、点赞/评论/分享/收藏数、时长、视频直链 | 解析 v.douyin.com 短链，读公开分享页 |
| 抖音 + `--transcribe` | 口播逐字稿 | 本地Whisper转写，音频不出本机 |
| B站 | 标题、简介、字幕 | 公开view/player接口 |
| 小红书/快手 | 标题、描述 | 公开页面meta提取；正文和评论走浏览器兜底 |

评论脚本不抓。抓评论要登录态，这个工具故意不用。评论区可见文字用浏览器只读提取。

## 快速开始

```bash
git clone https://github.com/Mahgal/cn-app-reader.git
cd cn-app-reader
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/"
```

## 用法

```bash
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/"
python3 scripts/read.py "https://v.douyin.com/xxxxxxx/" --transcribe
python3 scripts/read.py "https://www.bilibili.com/video/BVxxxxxxxxxx"
```

输出JSON，方便助手或流水线直接用。抖音一条结果长这样（数值已截短示意）：

```json
{
  "platform": "douyin",
  "id": "7xxxxxxxxxxxxxxxxx",
  "title": "视频文案，含话题标签",
  "author": "账号昵称",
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

加 `--transcribe` 后，同一份JSON会多一个 `transcript` 字段，就是口播逐字稿。

依赖：Python 3 和 curl。转写另需本地Whisper（faster-whisper即可）和 ffmpeg。

## 作为skill安装

把整个文件夹放进你的助手skills目录，SKILL.md会告诉助手什么时候、怎么用。

## 边界

- 只读公开链接，私密/登录墙内容读不了，也不该读。
- B站接口对机房IP偶发412风控，换住宅出口重试或走浏览器提取。
- 只作分析用，不批量下载、不搬运、不去水印传播。

## 致谢

抖音分享页解析方法参考 [chubbyguan/chubbyskills](https://github.com/chubbyguan/chubbyskills)（MIT）。

## 许可证

MIT

---

出品：[HoardAds](https://hoardads.com)（AI工具测评对比）与 [khaan.si](https://khaan.si)（大众AI问答、简报与小工具）。

如果它帮你省了一次截图往返，点个Star能让更多做助手的人找到它。
