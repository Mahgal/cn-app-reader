#!/usr/bin/env python3
"""中国App内容直读: 抖音/小红书/B站/快手公开链接 -> 标题/文案/字幕/评论要点。
只读、不登录、不用Cookie。抖音分享页解析法参考 chubbyguan/chubbyskills (MIT)。
用法: read.py <url> [--transcribe]  输出 JSON
"""
import json, re, subprocess, sys, os, tempfile

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")

def curl(url, headers=None, timeout=30):
    cmd = ["curl", "-sL", "-H", f"User-Agent: {UA}"]
    for k, v in (headers or {}).items():
        cmd += ["-H", f"{k}: {v}"]
    cmd.append(url)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout

def resolve(url):
    out = subprocess.run(["curl", "-sI", "-L", "-H", f"User-Agent: {UA}", url],
                         capture_output=True, text=True, timeout=20).stdout
    locs = re.findall(r"(?im)^location:\s*(\S+)", out)
    return locs[-1] if locs else url

def douyin(url):
    full = resolve(url) if "v.douyin.com" in url else url
    m = re.search(r"/video/(\d+)", full)
    if not m: raise RuntimeError(f"无法提取抖音视频ID: {full}")
    vid = m.group(1)
    html = curl(f"https://www.iesdouyin.com/share/video/{vid}")
    mm = re.search(r"window\._ROUTER_DATA\s*=\s*(.*?)</script>", html, re.DOTALL)
    if not mm: raise RuntimeError("分享页无_ROUTER_DATA，可能风控/失效，改走浏览器提取")
    data = json.loads(mm.group(1).strip())
    item = data["loaderData"]["video_(id)/page"]["videoInfoRes"]["item_list"][0]
    stats = item.get("statistics", {})
    return {"platform": "douyin", "id": vid, "title": item.get("desc", ""),
            "author": (item.get("author") or {}).get("nickname", ""),
            "stats": {k: stats.get(k) for k in ("digg_count","comment_count","share_count","collect_count")},
            "video_url": item["video"]["play_addr"]["url_list"][0].replace("playwm", "play"),
            "duration_ms": item["video"].get("duration")}

def bilibili(url):
    m = re.search(r"(BV[0-9A-Za-z]+)", url)
    if not m:
        full = resolve(url); m = re.search(r"(BV[0-9A-Za-z]+)", full)
    if not m: raise RuntimeError("无法提取BV号")
    bvid = m.group(1)
    hdr = {"Referer": "https://www.bilibili.com/"}
    raw = curl(f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}", hdr)
    try: view = json.loads(raw)
    except Exception: raise RuntimeError("B站API风控(412)，改走浏览器提取或舰队出口重试")
    d = view["data"]; cid = d["cid"]
    subs = []
    try:
        player = json.loads(curl(f"https://api.bilibili.com/x/player/v2?bvid={bvid}&cid={cid}"))
        for s in (player["data"].get("subtitle") or {}).get("subtitles", []):
            body = json.loads(curl("https:" + s["subtitle_url"]))["body"]
            subs.append({"lang": s.get("lan_doc"), "text": " ".join(x["content"] for x in body)})
    except Exception as e:
        subs = [{"error": str(e)}]
    return {"platform": "bilibili", "id": bvid, "title": d["title"], "desc": d.get("desc",""),
            "author": d["owner"]["name"], "stats": d.get("stat", {}), "subtitles": subs}

def generic(url, platform):
    full = resolve(url)
    html = curl(full)
    def meta(p):
        m = re.search(rf'<meta[^>]+(?:property|name)="{p}"[^>]+content="([^"]*)"', html)
        return m.group(1) if m else ""
    title = meta("og:title") or (re.search(r"<title>([^<]*)</title>", html) or [None,""])[1]
    return {"platform": platform, "url": full, "title": title,
            "desc": meta("og:description") or meta("description"),
            "note": "公开页面meta提取；正文/评论需浏览器提取兜底"}

def transcribe(video_url):
    tmp = tempfile.mkdtemp(prefix="cnr-")
    vp, ap = os.path.join(tmp,"v.mp4"), os.path.join(tmp,"a.mp3")
    subprocess.run(["curl","-sL","-o",vp,"-H",f"User-Agent: {UA}","-H","Referer: https://www.douyin.com/",video_url],timeout=300,check=True)
    subprocess.run(["ffmpeg","-y","-i",vp,"-vn","-acodec","libmp3lame","-ab","128k",ap],capture_output=True,timeout=120,check=True)
    out = os.path.join(tmp,"out"); os.makedirs(out)
    snap = subprocess.run(["bash","-c","ls -d ~/.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots/*/ | head -1"],
                          capture_output=True,text=True).stdout.strip()
    r = subprocess.run([os.path.expanduser("~/workspace/venv-whisper/bin/python"),
                        "/opt/muse/assets/audio/transcribe_chunks.py", ap,
                        "--model", snap, "--language","zh","--output-dir",out],
                       capture_output=True,text=True,timeout=900)
    texts = []
    for f in sorted(os.listdir(out)):
        texts.append(open(os.path.join(out,f),encoding="utf-8",errors="ignore").read())
    return "\n".join(texts) or r.stdout[-2000:] or r.stderr[-2000:]

if __name__ == "__main__":
    url = sys.argv[1]
    if "douyin" in url: res = douyin(url)
    elif "bilibili" in url or "b23.tv" in url: res = bilibili(url)
    elif "xiaohongshu" in url or "xhslink" in url: res = generic(url, "xiaohongshu")
    elif "kuaishou" in url or "chenzhongtech" in url: res = generic(url, "kuaishou")
    else: res = generic(url, "unknown")
    if "--transcribe" in sys.argv and res.get("video_url"):
        res["transcript"] = transcribe(res["video_url"])
    print(json.dumps(res, ensure_ascii=False, indent=2))
