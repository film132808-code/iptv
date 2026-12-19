#!/usr/bin/env python3
"""DEEP playability check - does the stream REALLY play, not just answer 200?

For every URL:
  1. download the playlist (master or media)
  2. if it is a master, resolve the best variant playlist
  3. confirm the media playlist has real #EXTINF segments and is NOT ended
  4. download the first ~48 KB of an actual segment
  5. measure how long that took

Result per URL -> live / dead + a machine reason + resolution + milliseconds.

Reasons:
    ok          plays, segment downloaded
    ended       #EXT-X-ENDLIST - the stream has stopped (VOD / dead channel)
    no_seg      playlist answered but holds no segments
    seg_fail    playlist fine but the segment itself 403/404/0 bytes
    http403     blocked / geo-fenced / needs a different header
    http404     gone
    timeout     no answer in time
    notplaylist answered but the body is not an HLS playlist at all

Usage:
    python3 deep_check.py IPTV_PREMIUM.m3u deep_premium.json [--workers 150]
"""
import asyncio, sys, json, re, time
from urllib.parse import urljoin
import aiohttp

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
TIMEOUT = 15
WORKERS = 90
SEG_BYTES = 48 * 1024

BAND = re.compile(r"#EXT-X-STREAM-INF:.*?BANDWIDTH=(\d+)", re.I)
RESO = re.compile(r"#EXT-X-STREAM-INF:.*?RESOLUTION=(\d+x\d+)", re.I)


# ------------------------------------------------------------------ parsing
def parse(path):
    out, pending, opts = [], None, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line.startswith("#EXTINF"):
                pending, opts = line, []
            elif line.startswith("#EXTVLCOPT"):
                opts.append(line.split("=", 1)[-1] if "=" in line else "")
            elif line and not line.startswith("#") and pending:
                out.append((pending, line, list(opts)))
                pending, opts = None, []
    return out


def hdrs(opts):
    h = {"User-Agent": UA, "Referer": ""}
    for o in opts or []:
        low = o.lower()
        if low.startswith("http-referrer="):
            h["Referer"] = o.split("=", 1)[1]
        elif low.startswith("http-user-agent="):
            h["User-Agent"] = o.split("=", 1)[1]
    return h


def pick_variant(body):
    """(best_url, resolution).  Prefers the highest bandwidth a normal player
    can decode - we skip variants advertised above 8 Mbps, those are the ones
    that stutter on a phone."""
    lines = body.splitlines()
    best, best_res, best_bw = None, "?", -1
    for i, ln in enumerate(lines):
        if ln.startswith("#EXT-X-STREAM-INF"):
            nxt = ""
            for j in range(i + 1, min(i + 3, len(lines))):
                if lines[j] and not lines[j].startswith("#"):
                    nxt = lines[j].strip()
                    break
            if not nxt:
                continue
            bw = int(BAND.match(ln).group(1)) if BAND.match(ln) else 0
            rs = RESO.search(ln)
            if bw <= 8_000_000 and bw > best_bw:
                best, best_bw = nxt, bw
                best_res = rs.group(1) if rs else "?"
    return best, best_res


# ------------------------------------------------------------------ checking
async def fetch_text(session, url, h, limit=400_000):
    async with session.get(url, headers=h, ssl=False, allow_redirects=True,
                           timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
        if r.status != 200:
            return None, r.status
        raw = await r.content.read(limit)
        return raw.decode("utf-8", "replace"), r.status


async def check_dash(session, url, h, t0):
    """MPEG-DASH (.mpd) - VLC, Kodi and most IPTV players play these."""
    try:
        body, st = await fetch_text(session, url, h, 600_000)
    except Exception:
        return {"live": False, "why": "timeout", "res": "?", "ms": None}
    if body is None:
        return {"live": False, "why": f"http{st}", "res": "?", "ms": None}
    if "<MPD" not in body or "<Period" not in body:
        return {"live": False, "why": "notplaylist", "res": "?", "ms": None}
    rs = re.search(r'(?:width|maxWidth)="(\d+)"[^>]*?(?:height|maxHeight)="(\d+)"', body)
    res = f"{rs.group(1)}x{rs.group(2)}" if rs else "?"
    # an init segment must exist and load, that proves the stream is served
    init = re.search(r'initialization="([^"]+)"', body)
    tpl = re.search(r'media="([^"]+)"', body)
    if not (init or tpl):
        return {"live": False, "why": "no_seg", "res": res, "ms": None}
    probe = None
    if init:
        probe = re.sub(r"\$RepresentationID\$", "0", init.group(1))
        probe = re.sub(r"\$Bandwidth\$", "1", probe)
        try:
            async with session.get(urljoin(url, probe),
                                   headers={**h, "Range": f"bytes=0-{SEG_BYTES-1}"},
                                   ssl=False, allow_redirects=True,
                                   timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
                data = await r.content.read(2048)
                if r.status in (200, 206) and len(data) > 100:
                    return {"live": True, "why": "dash", "res": res,
                            "ms": int((time.time()-t0)*1000)}
        except Exception:
            pass
    return {"live": False, "why": "seg_fail", "res": res, "ms": None}


async def check(session, sem, url, opts=None):
    h = hdrs(opts)
    async with sem:
        t0 = time.time()
        if ".mpd" in url.lower().split("?")[0]:
            return url, await check_dash(session, url, h, t0)
        try:
            body, st = await fetch_text(session, url, h)
        except asyncio.TimeoutError:
            return url, {"live": False, "why": "timeout", "res": "?", "ms": None}
        except Exception:
            await asyncio.sleep(0.8)
            try:
                body, st = await fetch_text(session, url, h)
            except Exception:
                return url, {"live": False, "why": "timeout", "res": "?", "ms": None}

        if st == 403:
            return url, {"live": False, "why": "http403", "res": "?", "ms": None}
        if st == 404:
            return url, {"live": False, "why": "http404", "res": "?", "ms": None}
        if body is None:
            return url, {"live": False, "why": f"http{st}", "res": "?", "ms": None}
        if "#EXTM3U" not in body and "#EXTINF" not in body:
            return url, {"live": False, "why": "notplaylist", "res": "?", "ms": None}

        res, base = "?", url
        if "#EXT-X-STREAM-INF" in body:               # master -> variant
            variant, res = pick_variant(body)
            if not variant:
                return url, {"live": False, "why": "no_seg", "res": res, "ms": None}
            base = urljoin(url, variant)
            try:
                body, st = await fetch_text(session, base, h)
            except Exception:
                return url, {"live": False, "why": "timeout", "res": res, "ms": None}
            if body is None:
                return url, {"live": False, "why": f"http{st}", "res": res, "ms": None}

        if "#EXT-X-ENDLIST" in body:
            return url, {"live": False, "why": "ended", "res": res, "ms": None}

        seg, dur = None, 0
        for ln in body.splitlines():
            ln = ln.strip()
            if ln.startswith("#EXTINF:"):
                try:
                    dur = float(ln.split(":", 1)[1].split(",")[0])
                except ValueError:
                    dur = 0
            elif ln and not ln.startswith("#") and ("EXTINF" and dur >= 0):
                seg = ln
                break
        if not seg:
            return url, {"live": False, "why": "no_seg", "res": res, "ms": None}

        seg_url = urljoin(base, seg)
        try:
            async with session.get(seg_url, headers={**h, "Range": f"bytes=0-{SEG_BYTES-1}"},
                                   ssl=False, allow_redirects=True,
                                   timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as r:
                data = await r.content.read(4096)
                if r.status not in (200, 206) or len(data) < 200:
                    return url, {"live": False, "why": "seg_fail", "res": res, "ms": None}
        except Exception:
            return url, {"live": False, "why": "seg_fail", "res": res, "ms": None}

        ms = int((time.time() - t0) * 1000)
        return url, {"live": True, "why": "ok", "res": res, "ms": ms}


async def main(path, out_json):
    entries = parse(path)
    print(f"deep-testing {len(entries)} streams ...", flush=True)
    sem = asyncio.Semaphore(WORKERS)
    conn = aiohttp.TCPConnector(limit=WORKERS * 2, ssl=False, force_close=True)
    t0, done, res = time.time(), 0, {}
    async with aiohttp.ClientSession(connector=conn) as s:
        tasks = [asyncio.create_task(check(s, sem, e[1], e[2])) for e in entries]
        for coro in asyncio.as_completed(tasks):
            url, info = await coro
            res[url] = info
            done += 1
            if done % 250 == 0:
                live = sum(1 for v in res.values() if v["live"])
                print(f"  {done}/{len(entries)}  plays={live}  {time.time()-t0:.0f}s", flush=True)
    live = [u for u, v in res.items() if v["live"]]
    why = {}
    for v in res.values():
        if not v["live"]:
            why[v["why"]] = why.get(v["why"], 0) + 1
    print(f"DONE {len(live)}/{len(entries)} PLAY "
          f"({len(live)/max(1,len(entries))*100:.0f}%) in {time.time()-t0:.0f}s")
    if why:
        print("   dead:", ", ".join(f"{k} {v}" for k, v in
                                    sorted(why.items(), key=lambda x: -x[1])))
    json.dump(res, open(out_json, "w"), indent=0)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--workers"):
            WORKERS = int(a.split("=")[1]) if "=" in a else WORKERS
    asyncio.run(main(args[0], args[1]))
