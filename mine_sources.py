#!/usr/bin/env python3
"""mine_sources.py — build the LINK POOL for the daily repair.

Sources
  1. sources.json      — the user's own list (158 repos/paths)
  2. iptv-org          — the open public playlist database (bd, in, pk, us, uk, ca ...)

For every channel name / tvg-id it finds, all the links published for it are
collected. Nothing is added to the playlist here: this file is only the
ammunition `update_locked.py` uses when a channel's own link dies.

    python3 mine_sources.py              # refresh sources/pool.m3u
    python3 mine_sources.py --no-org     # user sources only
"""
import json, os, re, sys, urllib.error, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
OUT = "sources/pool.m3u"
REPORT = "sources/pool_report.json"

IPTV_ORG = ["bd", "in", "pk", "np", "lk", "us", "gb", "ca", "ae", "sa"]

# "only": "bangla" filter - keep the Bangla-language channels of a mixed list
BANGLA = re.compile(
    r"bangla|bengali|somoy|jamuna|ekattor|deepto|maasranga|gazi|t\s*sports|"
    r"\bbtv\b|sangsad|desh\s*tv|duronto|mohona|nexus|ekushey|boishakhi|"
    r"global\s*tv|channel\s*24|news\s*24(?![\d/])|dbc|bijoy|nagorik|asian\s*tv|"
    r"\bsa\s*tv|\bsrk\b|rupasi|khushboo|jalsha|zee\s*bangla|colors\s*bangla|"
    r"sony\s*aath|abp\s*ananda|kolkata|aakash|enterr\s*10\s*bangla|"
    r"sangeet\s*bangla|dhoom|dd\s*bangla|movie\s*bangla|hilsa|channel\s*9|"
    r"channel\s*s\b|probashi|atn|iqra|madani|islamic\s*tv|my\s*tv|green\s*tv|"
    r"independent\s*tv|ekhon|jago|ananda\s*tv|bangla\s*tv|sristy|deshi|"
    r"rajdhani|thikana|bangla\s*vision|nagorik|\bntv\b(?!\s*telugu)|"
    r"\brtv\b|channel\s*i\b|ekusher|srk\s*music|music\s*bangla|tube\s*bangla", re.I)

# subscription brands - never used as a repair link
PAY = re.compile(
    r"\b(star plus|star gold|star jalsha|star sports|star movies|star maa|star vijay|"
    r"star pravah|star bharat|jalsha movies|zee tv|zee cinema|zee bangla|zee action|"
    r"&pictures|&tv |&flix|sony entertainment|sony sab|sony max|sony pix|sony ten|"
    r"sony sports|sony yay|colors tv|colors bangla|colors infinity|colors cineplex|"
    r"hbo|hbo2|hbo hits|hbo signature|cinemax|starz|sky sports|ten sports|"
    r"willow|eurosport|discovery channel|animal planet|nat geo|national geographic|"
    r"history tv|axn|comedy central|cartoon network|nickelodeon|disney|pogo|"
    r"bein sports|espn|fox sports|nba tv|golf channel|tennis channel|warner tv|"
    r"movies now|mn\+|star movies select|sony max 2|romedy now)\b", re.I)
FTA_OK = re.compile(r"sony wah|star utsav|zee anmol|goldmines|b4u|shemaroo|dangal|"
                    r"epic|big magic|manoranjan|enterr 10", re.I)
BAD = re.compile(r"youtube\.com|youtu\.be|\.mpd$|/live\.php|/get\.php|"
                 r"freem3u|premiumtvs\.space|ftpbdlive|rgkkw\.live", re.I)


def get(url, tries=2):
    last = None
    for _ in range(tries):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=45) as x:
                return x.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
    raise last


def rows_of(txt):
    """(extinf, opts, url) triples out of any m3u text"""
    out, pend, opts = [], None, []
    for line in txt.replace("\r", "").split("\n"):
        s = line.strip()
        if s.startswith("#EXTINF"):
            pend, opts = s, []
        elif s.startswith("#EXTVLCOPT") or s.startswith("#KODIPROP"):
            opts.append(s)
        elif s and not s.startswith("#"):
            if pend and s.startswith("http"):
                out.append((pend, opts, s))
            pend, opts = None, []
    return out


def tid(extinf):
    m = re.search(r'tvg-id="([^"]*)"', extinf)
    return re.sub(r"@.*$", "", (m.group(1) if m else "").strip().lower())


def main():
    use_org = "--no-org" not in sys.argv

    # where the source list may live (root, uploads/, or anything named sources*.json)
    found = None
    for cand in ["sources.json", "uploads/sources.json", "Sources.json",
                 "sources/sources.json"] + sorted(
                     f for f in os.listdir(".") if f.lower().endswith(".json")
                     and "source" in f.lower()):
        if os.path.exists(cand):
            found = cand
            break
    if not found:
        print("!! sources.json not found in this repository.")
        print("   Upload your 158-repo source list as 'sources.json' to the repo root,")
        print("   then run this workflow again (Actions -> Run workflow).")
        sys.exit(1)
    if found != "sources.json":
        print(f"sources: using {found}")
    cfg = json.load(open(found, encoding="utf-8"))
    srcs = cfg["sources"] if isinstance(cfg, dict) else cfg
    print(f"sources: {len(srcs)} entries in {found}")

    pairs, seen = [], set()
    stats = {}

    def add(name, url, opts, extinf):
        if BAD.search(url):
            return False
        if PAY.search(name) and not FTA_OK.search(name):
            return False
        if PAY.search(url):
            return False
        key = (url,)
        if key in seen or not name:
            return False
        seen.add(key)
        pairs.append((name, url, opts, tid(extinf)))
        return True

    for i, s in enumerate(srcs, 1):
        if "repo" in s:
            path = s["path"].lstrip("/")
            ok = 0
            for br in ("main", "master"):
                url = f"https://raw.githubusercontent.com/{s['repo']}/{br}/{path}"
                try:
                    txt = get(url)
                except Exception:
                    continue
                for e, o, u in rows_of(txt):
                    nm = e.rsplit(",", 1)[-1].strip()
                    if s.get("only") == "bangla" and not BANGLA.search(nm + " " + e):
                        continue
                    ok += add(nm, u, o, e)
                break
            stats[f"{s['repo']}/{path}"] = ok
        elif "url" in s:
            try:
                txt = get(s["url"])
            except Exception:
                stats[s["url"]] = 0
                continue
            ok = 0
            for e, o, u in rows_of(txt):
                nm = e.rsplit(",", 1)[-1].strip()
                if s.get("only") == "bangla" and not BANGLA.search(nm + " " + e):
                    continue
                ok += add(nm, u, o, e)
            stats[s["url"]] = ok
        if i % 20 == 0:
            print(f"  {i}/{len(srcs)} … {len(pairs)} links")

    if use_org:
        for cc in IPTV_ORG:
            try:
                txt = get(f"https://iptv-org.github.io/iptv/countries/{cc}.m3u")
            except Exception:
                stats[f"iptv-org/{cc}"] = 0
                continue
            ok = 0
            for e, o, u in rows_of(txt):
                ok += add(e.rsplit(",", 1)[-1].strip(), u, o, e)
            stats[f"iptv-org/{cc}"] = ok

        # the raw per-country files hold extra links the index has not picked up
        for cc in IPTV_ORG:
            try:
                txt = get(f"https://raw.githubusercontent.com/iptv-org/iptv/"
                          f"master/streams/{cc}.m3u")
            except Exception:
                stats[f"iptv-org/streams/{cc}"] = 0
                continue
            ok = 0
            for e, o, u in rows_of(txt):
                ok += add(e.rsplit(",", 1)[-1].strip(), u, o, e)
            stats[f"iptv-org/streams/{cc}"] = ok

    os.makedirs("sources", exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("#EXTM3U\n")
        f.write(f"# link pool — {len(pairs)} links, nothing here is added to the playlist\n")
        for name, url, opts, t in pairs:
            f.write(f'#EXTINF:-1 tvg-id="{t}",{name}\n')
            for o in opts:
                f.write(o + "\n")
            f.write(url + "\n")
    json.dump(stats, open(REPORT, "w"), indent=2, ensure_ascii=False)
    dead = [k for k, v in stats.items() if v == 0]
    print(f"{OUT}: {len(pairs)} links from {len(stats)} sources"
          f" ({len(dead)} returned nothing)")


if __name__ == "__main__":
    main()
