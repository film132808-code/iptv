#!/usr/bin/env python3
"""add_logos.py — give every channel in the playlist a logo.

Only the tvg-logo="" part of an #EXTINF line is filled in. Names, groups,
order and links stay exactly as they are. A logo URL is used only after it
really returned an image, so no broken icons.

    python3 mine_logos.py        # first: build sources/logos.json
    python3 add_logos.py         # then fill the playlist
    python3 add_logos.py --dry   # look, don't write
"""
import asyncio, json, os, re, sys

import aiohttp

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
PLAYLIST = "IPTV_PREMIUM.m3u"
LOGOS = "sources/logos.json"
TRIES = 8
WORKERS = 40
MAGIC = (b"\x89PNG", b"\xff\xd8", b"GIF8", b"RIFF", b"<svg", b"<?xml", b"\x00\x00\x01\x00")


def norm(s):
    s = re.sub(r"[\U0001F1E6-\U0001F1FF]{2}", "", s or "")
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"\b(hd|sd|fhd|uhd|4k|1080p|720p|576p|480p|360p)\b", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


COUNTRY = {"bd", "in", "pk", "ir", "us", "uk", "gb", "np", "lk", "ae", "sa", "mx", "ru"}


def loose(name):
    """'Maasranga HD BD' -> 'maasranga'  (drop country / junk words)"""
    t = [w for w in norm(name).split() if w not in COUNTRY and w not in
         {"tv", "channel", "live", "hd", "sd"}]
    return " ".join(t)


def tid(extinf):
    m = re.search(r'tvg-id="([^"]*)"', extinf)
    return re.sub(r"@.*$", "", (m.group(1) if m else "").strip().lower())


async def ok(sess, sem, url):
    async with sem:
        try:
            h = {"User-Agent": UA, "Range": "bytes=0-4096"}
            async with sess.get(url, headers=h, ssl=False,
                                timeout=aiohttp.ClientTimeout(total=10),
                                allow_redirects=True) as r:
                if r.status not in (200, 206):
                    return False
                ct = (r.headers.get("Content-Type") or "").lower()
                b = await r.content.read(4096)
                if not b or len(b) < 40:
                    return False
                if "image" in ct or "svg" in ct:
                    return True
                return any(b.startswith(m) or m in b[:200] for m in MAGIC)
        except Exception:
            return False


async def main():
    dry = "--dry" in sys.argv
    data = json.load(open(LOGOS, encoding="utf-8"))
    by_id, by_name = data["by_id"], data["by_name"]

    lines = open(PLAYLIST, encoding="utf-8").read().split("\n")
    todo = []          # (line index, extinf, name, [candidate urls])
    for i, line in enumerate(lines):
        if not line.startswith("#EXTINF"):
            continue
        m = re.search(r'tvg-logo="([^"]*)"', line)
        if m and m.group(1).strip():
            continue                        # already has a logo
        name = line.rsplit(",", 1)[-1].strip()
        cands = []
        keys = [norm(name)]
        if loose(name) and loose(name) != norm(name):
            keys.append(loose(name))
        for u in by_id.get(tid(line), []) + [u for k in keys
                                             for u in by_name.get(k, [])]:
            if u not in cands:
                cands.append(u)
        # last resort: another spelling that contains our words
        if not cands and loose(name):
            for k, v in by_name.items():
                if k and (k in loose(name) or loose(name) in k) and len(k) > 3:
                    cands.extend(v)
                    break
        if cands:
            todo.append((i, line, name, cands[:TRIES]))

    print(f"{len([l for l in lines if l.startswith('#EXTINF')])} channels, "
          f"{len(todo)} have no logo but candidates exist")

    conn = aiohttp.TCPConnector(limit=WORKERS * 2, ssl=False, force_close=True)
    sem = asyncio.Semaphore(WORKERS)
    filled, missing = [], []
    async with aiohttp.ClientSession(connector=conn) as sess:
        for i, line, name, cands in todo:
            hit = None
            for u in cands:
                if await ok(sess, sem, u):
                    hit = u
                    break
            if not hit:
                missing.append(name)
                continue
            if 'tvg-logo=""' in line:
                new = line.replace('tvg-logo=""', f'tvg-logo="{hit}"', 1)
            elif "tvg-logo=" not in line:
                new = line.replace('group-title=', f'tvg-logo="{hit}" group-title=', 1)
            else:
                new = re.sub(r'tvg-logo="[^"]*"', f'tvg-logo="{hit}"', line, count=1)
            lines[i] = new
            filled.append((name, hit))
            print(f"   ✅ {name[:38]:40} {hit[:64]}")

    print(f"\nfilled {len(filled)} / no working logo found {len(missing)}")
    for n in missing:
        print("   ❌", n)
    if not dry:
        open(PLAYLIST, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print(f"{PLAYLIST}: written")
    json.dump({"filled": [{"name": n, "logo": u} for n, u in filled],
               "missing": missing},
              open("logo_report.json", "w", encoding="utf-8"),
              indent=2, ensure_ascii=False)


if __name__ == "__main__":
    asyncio.run(main())
