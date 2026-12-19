#!/usr/bin/env python3
"""check_one.py — লিঙ্ক কাজ করে কি না নিজে পরীক্ষা করার ছোট টুল।

    python3 check_one.py https://example.com/live/index.m3u8
    python3 check_one.py --file my_links.txt      # my_links.txt-এর সব লিঙ্ক
    python3 check_one.py URL --referer "https://..." --ua "Mozilla/5.0 ..."

একটা লিঙ্ক "লাইভ" তখনই বলা হয় যখন —
  1) প্লেলিস্ট ফাইলটা খোলে (HTTP 200 + #EXTM3U/#EXT-X)
  2) ভেতরের ভ্যারিয়েন্ট (৮ Mbps-এর নিচে) খোলে
  3) সত্যিকারের একটা ভিডিও সেগমেন্ট নামে (৪৮ KB ডাউনলোড হয়)
বট ঠিক এই একই পরীক্ষা করে, তাই এখানে ✅ এলে বটও ওই লিঙ্ক রাখবে।
"""
import asyncio, os, re, sys

import aiohttp

from deep_check import check as deep


def parse_args():
    args = sys.argv[1:]
    urls, path, ref, ua, timeout = [], None, None, None, 15
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--file":
            path = args[i + 1]; i += 2
        elif a == "--referer":
            ref = args[i + 1]; i += 2
        elif a == "--ua":
            ua = args[i + 1]; i += 2
        elif a == "--timeout":
            timeout = int(args[i + 1]); i += 2
        elif a.startswith("http"):
            urls.append(a); i += 1
        else:
            i += 1
    return urls, path, ref, ua, timeout


async def main():
    urls, path, ref, ua, _t = parse_args()
    jobs = []
    if path:
        for line in open(path, encoding="utf-8"):
            line = line.split("#", 1)[0].strip()
            if "=" in line:
                name, u = line.split("=", 1)
                if u.strip().startswith("http"):
                    jobs.append((name.strip(), u.strip()))
    for u in urls:
        jobs.append((None, u))
    if not jobs:
        print(__doc__)
        return

    opts = []
    if ref:
        opts.append(f"#EXTVLCOPT:http-referrer={ref}")
    if ua:
        opts.append(f"#EXTVLCOPT:http-user-agent={ua}")

    conn = aiohttp.TCPConnector(limit=8, ssl=False, force_close=True)
    sem = asyncio.Semaphore(8)
    bad = 0
    async with aiohttp.ClientSession(connector=conn) as s:
        for name, u in jobs:
            _u, info = await deep(s, sem, u, opts)
            ok = info["live"]
            # raw .ts / .mp4 "panel" links are not playlists - VLC plays them,
            # so just check that bytes really come down
            if not ok and info.get("why") == "notplaylist" and \
                    re.search(r"\.(ts|mp4|mkv)(\?|$)", u):
                try:
                    async with s.get(u, headers={"User-Agent": ua or "VLC/3.0.20"},
                                    timeout=aiohttp.ClientTimeout(total=15)) as r:
                        b = await r.content.read(8192)
                    if r.status in (200, 206) and len(b) > 1000:
                        ok = True
                        info = {"live": True, "why": "raw stream", "res": "?",
                                "ms": None}
                except Exception:
                    pass
            bad += 0 if ok else 1
            head = f"{name[:34]:36}" if name else ""
            if ok:
                print(f"✅ live   {head} {info.get('res')} {str(info.get('ms'))+'ms'}  {u[:70]}")
            else:
                print(f"❌ dead   {head} {info.get('why')}  {u[:70]}")
    if len(jobs) > 1:
        print(f"\n{len(jobs) - bad}/{len(jobs)} কাজ করছে")


if __name__ == "__main__":
    asyncio.run(main())
