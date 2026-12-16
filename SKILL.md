---
name: cn-app-reader
description: 中国App内容直读：抖音/小红书/B站/快手公开链接提取标题、文案、作者、互动数据、字幕/逐字稿。只读不登录不用Cookie。用户发抖音/小红书/B站/快手链接时先用本skill直读，再核查汇报。
---

# 中国App内容直读

## 用法
```bash
python3 ~/workspace/custom-skills/cn-app-reader/scripts/read.py "<链接>"            # 标题/文案/作者/数据
python3 ~/workspace/custom-skills/cn-app-reader/scripts/read.py "<抖音链接>" --transcribe  # 加Whisper逐字稿
```

## 方法与边界
- 抖音：短链解析→iesdouyin分享页_ROUTER_DATA解析（法参考 chubbyguan/chubbyskills MIT），无Cookie直采标题/文案/作者/点赞评论收藏数/无水印视频直链；逐字稿走本地Whisper（venv-whisper+faster-whisper-small），音频不出本机。
- B站：公开view/player API取标题简介与字幕；VM出口可能412风控，此时改浏览器提取或舰队机器出口重试，不登录。
- 小红书/快手：公开页面meta提取标题描述；正文与评论走浏览器提取兜底，不用主力Cookie。
- 评论要点：脚本不抓评论（需登录态），用浏览器只读提取评论区可见文字。
- 只读分析用；下载仅为转写，不批量、不搬运、不去水印传播。

## 实测（2026-12-17）
抖音 v.douyin.com/IciCtTiEfGg 直读成功：标题文案、作者Gino｜AI轻创业、点赞142/评论20/收藏181、时长248秒、视频直链齐全。B站API在VM出口412，已加可读报错与兜底路径。
