#!/usr/bin/env python3
"""mine_logos.py — collect channel logos from the same places the links come from.

  1. every playlist in sources.json   (tvg-id / tvg-name -> tvg-logo)
  2. iptv-org's public database       (channels.json -> logo)

Output: sources/logos.json
    {"by_id": {"atnbangla.bd": [url, ...]}, "by_name": {"atn bangla": [url, ...]}}

Nothing is written into the playlist here — add_logos.py does that.
"""
import json, os, re, sys, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
OUT = "sources/logos.json"
STOP = {"tv", "live", "official", "hd", "sd", "the"}


def get(url):
    r = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(r, timeout=45) as x:
        return x.read().decode("utf-8", "replace")


def norm(s):
    s = re.sub(r"[\U0001F1E6-\U0001F1FF]{2}", "", s or "")
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"\b(hd|sd|fhd|uhd|4k|1080p|720p|576p|480p|360p)\b", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def tid(extinf):
    m = re.search(r'tvg-id="([^"]*)"', extinf)
    return re.sub(r"@.*$", "", (m.group(1) if m else "").strip().lower())


def add(by_id, by_name, extinf, logo):
    logo = logo.strip()
    if not logo.startswith("http"):
        return False
    t = tid(extinf)
    name = extinf.rsplit(",", 1)[-1].strip()
    if t:
        by_id.setdefault(t, [])
        if logo not in by_id[t]:
            by_id[t].append(logo)
    k = norm(name)
    if k:
        by_name.setdefault(k, [])
        if logo not in by_name[k]:
            by_name[k].append(logo)
    return True


def main():
    cfg = json.load(open("sources.json", encoding="utf-8"))
    srcs = cfg["sources"] if isinstance(cfg, dict) else cfg
    by_id, by_name = {}, {}
    n = 0
    for i, s in enumerate(srcs, 1):
        if "repo" not in s:
            continue
        path = s["path"].lstrip("/")
        txt = None
        for br in ("main", "master"):
            try:
                txt = get(f"https://raw.githubusercontent.com/{s['repo']}/{br}/{path}")
                break
            except Exception:
                continue
        if not txt:
            continue
        pend = None
        for line in txt.replace("\r", "").split("\n"):
            line = line.strip()
            if line.startswith("#EXTINF"):
                pend = line
                m = re.search(r'tvg-logo="([^"]*)"', line)
                if m and add(by_id, by_name, line, m.group(1)):
                    n += 1
        if i % 40 == 0:
            print(f"  {i}/{len(srcs)} … {n} logos")

    # iptv-org public logo database  (channels -> {channel, url})
    try:
        logos = json.loads(get("https://iptv-org.github.io/api/logos.json"))
        got = 0
        for L in logos:
            cid, url = (L.get("channel") or "").lower(), L.get("url") or ""
            if not cid or not url.startswith("http"):
                continue
            by_id.setdefault(cid, [])
            if url not in by_id[cid]:
                by_id[cid].append(url)
                got += 1
        print(f"  iptv-org: {got} logos")
    except Exception as e:
        print("  iptv-org failed:", str(e)[:60])

    os.makedirs("sources", exist_ok=True)
    json.dump({"by_id": by_id, "by_name": by_name},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{OUT}: {len(by_id)} ids, {len(by_name)} names")


if __name__ == "__main__":
    main()
