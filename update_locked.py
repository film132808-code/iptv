#!/usr/bin/env python3
"""update_locked.py — the daily updater for the FROZEN playlist.

The playlist is the authority. This script
  * keeps every line exactly where the user put it (order, headers,
    sub-sections, groups, names, #EXTVLCOPT lines) — byte for byte
  * deep-tests each link (playlist -> variant -> a real video segment)
  * if a link is dead, looks for ANOTHER LINK FOR THE SAME CHANNEL in the
    pool (sources/pool.m3u, built from sources.json + iptv-org), tests it,
    and only then swaps that one URL line
  * if nothing works, the line is left untouched and written to
    not_playing.txt — nothing is ever deleted or added

    python3 update_locked.py                  # repair IPTV_PREMIUM.m3u
    python3 update_locked.py --dry            # test only, write nothing
    python3 update_locked.py --force          # repair even links that worked
                                              # recently (still deep-tested)
    python3 update_locked.py -f other.m3u
"""
import asyncio, json, os, re, sys
from collections import defaultdict

import aiohttp
from deep_check import check as deep

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
WORKERS = 90
TRIES = 12
STOP = {"tv", "live", "official", "hd", "sd", "the"}   # "channel" must stay!
PAY = re.compile(
    r"\b(star plus|star gold|star jalsha|star sports|star movies|star maa|star vijay|"
    r"star pravah|star bharat|jalsha movies|zee tv|zee cinema|zee bangla|zee action|"
    r"&pictures|&tv |&flix|sony entertainment|sony sab|sony max|sony pix|sony ten|"
    r"sony sports|sony yay|colors tv|colors bangla|colors infinity|colors cineplex|"
    r"hbo|cinemax|starz|sky sports|ten sports|willow|eurosport|discovery channel|"
    r"animal planet|nat geo|national geographic|history tv|axn|comedy central|"
    r"cartoon network|nickelodeon|disney|pogo|bein sports|espn|fox sports|"
    r"warner tv|movies now|asianet cinema|history asia|discovery world|"
    r"discovery kids|eurosport1|\btlc\b)\b", re.I)
FTA_OK = re.compile(r"sony wah|star utsav|zee anmol|goldmines|b4u|shemaroo|dangal|"
                    r"epic|big magic|manoranjan|enterr 10", re.I)
BDHOST = re.compile(r"jagobd|aynaott|gpcdn|ncare|logichost|porosh|shariarsuvo|"
                    r"bdix|pishow|toffeelive|gazi|mybdix|\.bd/|stream\.bd", re.I)


def norm(s):
    s = re.sub(r"[\U0001F1E6-\U0001F1FF]{2}", "", s or "")
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)
    s = re.sub(r"\b(hd|sd|fhd|uhd|4k|1080p|720p|576p|480p|360p|1080i|576i|"
               r"h265|hevc|not 24/7|geo-blocked)\b", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def toks(s):
    return frozenset(t for t in norm(s).split() if t not in STOP)


COUNTRY_WORDS = {"bangladesh", "bd", "india", "in", "pakistan", "pk", "nepal",
                 "srilanka", "us", "usa", "uk", "gb", "europe", "eu", "asia",
                 "russia", "ru", "poland", "pl", "arabia", "arabic", "africa",
                 "latin", "america", "international", "hindi", "bangla", "tamil",
                 "telugu", "punjabi", "marathi", "malayalam", "kannada", "urdu",
                 "canada", "australia", "germany", "italy", "spain", "france",
                 "turkey", "english", "world", "global"}


def brand(name):
    """channel identity with the country/feed word taken out"""
    return frozenset(t for t in toks(name) if t not in COUNTRY_WORDS)


def brand_key(key):
    return frozenset(t for t in key if t not in COUNTRY_WORDS)


def tid(extinf):
    m = re.search(r'tvg-id="([^"]*)"', extinf)
    return re.sub(r"@.*$", "", (m.group(1) if m else "").strip().lower())


def is_pay(name):
    return bool(PAY.search(name)) and not FTA_OK.search(name)


# ------------------------------------------------------------------ pool
def load_pool(path="sources/pool.m3u"):
    by_tid, by_tok = defaultdict(list), defaultdict(list)
    if not os.path.exists(path):
        return by_tid, by_tok
    pend, opts = None, []
    for line in open(path, encoding="utf-8", errors="replace"):
        s = line.rstrip("\n")
        if s.startswith("#EXTINF"):
            pend, opts = s, []
        elif s.startswith("#EXTVLCOPT"):
            opts.append(s)
        elif s.startswith("http") and pend:
            nm = pend.rsplit(",", 1)[-1].strip()
            t = tid(pend)
            if t:
                by_tid[t].append((s, nm, opts))
            by_tok[toks(nm)].append((s, nm, opts))
            pend, opts = None, []
    return by_tid, by_tok


def look(by_tid, by_tok, extinf, name):
    out, seen = [], set()

    def push(lst):
        for url, nm, opts in lst:
            if url not in seen:
                seen.add(url)
                out.append((url, nm, opts))

    t = tid(extinf)
    if t:
        push(by_tid.get(t, []))
    k = toks(name)
    push(by_tok.get(k, []))
    # slightly longer names ('Channel 24' <- 'Channel 24 HD Bangla')
    if k:
        for key, lst in by_tok.items():
            if len(key) <= len(k) + 2 and k <= key and key != k:
                push(lst)
    # same brand, different country feed ('RTV' <- 'RTV Bangladesh')
    b = brand(name)
    if b:
        for key, lst in by_tok.items():
            if brand_key(key) == b:
                push(lst)
    return out


# ------------------------------------------------------- link memory
MEMORY = "link_memory.json"
KEEP_DAYS = 7          # a link that worked here in the last 7 days is kept
                       # even if today's test fails (BDIX links are often
                       # reachable only from a Bangladeshi network)
FAIL_DAYS = 2          # ...but a link that failed on this many separate days
                       # is no longer protected: we look for a replacement


def load_memory():
    try:
        return json.load(open(MEMORY, encoding="utf-8"))
    except Exception:
        return {}


def days_since(stamp):
    try:
        from datetime import date
        return (date.today() - date.fromisoformat(stamp)).days
    except Exception:
        return 999


# --------------------------------------------------- manual links (user)
MANUAL = "my_links.txt"


def load_manual():
    """'Channel Name = https://...' lines from my_links.txt.
    Returns ([(name_or_id, url)], {lowered names that must never be
    auto-repaired})."""
    lst, hands_off = [], set()
    if not os.path.exists(MANUAL):
        return lst, hands_off
    for line in open(MANUAL, encoding="utf-8"):
        line = line.split("#", 1)[0].strip() if not line.strip().startswith("#") else ""
        if "=" not in line:
            continue
        name, url = line.split("=", 1)
        name, url = name.strip(), url.strip()
        if not name or not url.startswith("http"):
            continue
        lst.append((name, url))
        hands_off.add(name.lower())
        hands_off.add(norm(name))
    return lst, hands_off


def apply_manual(lines, bl):
    """put the user's own links into the playlist (same channel, new URL)"""
    manual, hands_off = load_manual()
    if not manual:
        return 0, []
    done, missing = 0, []
    for name, url in manual:
        hit = None
        for i, extinf, nm, cur, _o in bl:
            if nm.lower() == name.lower() or tid(extinf) == name.lower():
                hit = i
                break
        if hit is None:
            for i, extinf, nm, cur, _o in bl:
                if norm(nm) == norm(name):
                    hit = i
                    break
        if hit is None:
            missing.append(name)
            continue
        if lines[hit] != url:
            lines[hit] = url
            done += 1
    return done, missing


# ------------------------------------------------------------------ main
def blocks(lines):
    """[(url_line_index, extinf, name, url, opts)] — the only lines we touch"""
    out, extinf, name, opts = [], None, None, []
    for i, line in enumerate(lines):
        if line.startswith("#EXTINF"):
            extinf, opts = line, []
            name = line.rsplit(",", 1)[-1].strip()
        elif line.startswith("#EXTVLCOPT") or line.startswith("#KODIPROP"):
            opts.append(line)
        elif line.startswith("http"):
            out.append((i, extinf or "", name or "", line, opts))
            extinf, name, opts = None, None, []
    return out


async def main():
    path = "IPTV_PREMIUM.m3u"
    if "-f" in sys.argv:
        path = sys.argv[sys.argv.index("-f") + 1]
    dry = "--dry" in sys.argv
    force = "--force" in sys.argv    # ignore the 7-day protection, repair now

    raw = open(path, encoding="utf-8").read()
    lines = raw.split("\n")
    bl = blocks(lines)

    if "--list-pay" in sys.argv:
        write_pay_list(bl)
        return

    n_man, missing = apply_manual(lines, bl)
    hands_off = load_manual()[1]
    if n_man or missing:
        print(f"my_links.txt: {n_man} link(s) put in from your file"
              + (f", {len(missing)} name(s) not found: {missing[:5]}" if missing else ""))
        bl = blocks(lines)
    print(f"{path}: {len(bl)} channels (frozen — the list itself is the authority)")

    by_tid, by_tok = load_pool()
    print(f"pool: {sum(len(v) for v in by_tok.values())} links, "
          f"{len(by_tok)} names, {len(by_tid)} tvg-ids")

    conn = aiohttp.TCPConnector(limit=WORKERS * 2, ssl=False, force_close=True)
    sem = asyncio.Semaphore(WORKERS)
    mem = load_memory()
    today = __import__("datetime").date.today().isoformat()
    dead_urls = set()
    if os.path.exists("dead_urls.txt"):
        dead_urls = {l.strip() for l in open("dead_urls.txt", encoding="utf-8") if l.strip()}

    async with aiohttp.ClientSession(connector=conn) as sess:
        print("testing every link …")
        res = await asyncio.gather(
            *[deep(sess, sem, u, o) for _i, _e, _n, u, o in bl])
        dead = [b for b, (_u, info) in zip(bl, res) if not info["live"]]
        # BDIX links drop out for a second and come back: give a failure a
        # second chance before it counts as dead
        if dead:
            await asyncio.sleep(2)
            again = await asyncio.gather(
                *[deep(sess, sem, u, o) for _i, _e, _n, u, o in dead])
            still = []
            for b, (_u, info) in zip(dead, again):
                if info["live"]:
                    res[bl.index(b)] = (_u, info)
                else:
                    still.append(b)
            dead = still
        print(f"  {len(bl) - len(dead)} play, {len(dead)} dead")

        fixed, gone = [], []
        for i, extinf, name, url, _opts in dead:
            if name.lower() in hands_off or norm(name) in hands_off:
                gone.append((name, "your own link (my_links.txt) — not touched"))
                continue
            if is_pay(name):          # never repair a subscription restream
                gone.append((name, "pay channel — not repaired"))
                continue
            recent = mem.get(url, {}).get("ok")
            fails = mem.get(url, {}).get("fail", 0)
            protected = (recent and days_since(recent) <= KEEP_DAYS
                         and fails < FAIL_DAYS and not force)
            cands = [(u, nm, op) for u, nm, op in look(by_tid, by_tok, extinf, name)
                     if u != url and u not in dead_urls and not is_pay(nm)]
            # a BD-only link that works for the user must not be replaced by a
            # foreign link that only works from GitHub's servers
            if BDHOST.search(url):
                cands = [c for c in cands if BDHOST.search(c[0])]
            if protected and not cands:
                gone.append((name, f"kept - worked {days_since(recent)}d ago"))
                continue
            if "🇧🇩" in extinf or (tid(extinf).endswith(".bd")):
                bd = [c for c in cands if BDHOST.search(c[0])]
                if bd:
                    cands = bd + [c for c in cands if not BDHOST.search(c[0])]
            if not cands:
                gone.append((name, "no other link in the pool"))
                continue
            hit = None
            for u, nm, op in cands[:TRIES]:
                _u, info = await deep(sess, sem, u, op)
                if info["live"]:
                    hit = (u, nm, info)
                    break
            if hit:
                lines[i] = hit[0]
                fixed.append({"name": name, "old": url, "new": hit[0],
                              "from": hit[1], "res": hit[2].get("res")})
                dead_urls.add(url)
            else:
                if protected:
                    gone.append((name, f"kept - worked {days_since(recent)}d ago"
                                       f" ({fails + 1}. failed day)"))
                else:
                    gone.append((name, "every alternate link failed"))

    print(f"\nrepaired {len(fixed)} · left untouched {len(gone)}")
    for x in fixed[:20]:
        print(f"   fixed  {x['name'][:38]:40} {x['new'][:58]}")
    for n, w in gone[:12]:
        print(f"   as-is  {n[:38]:40} {w}")

    if not dry:
        new = "\n".join(lines)
        changed = sum(1 for a, b in zip(raw.split("\n"), new.split("\n")) if a != b)
        open(path, "w", encoding="utf-8", newline="\n").write(new)
        with open("not_playing.txt", "w", encoding="utf-8") as f:
            f.write("# link did not answer today — the channel stays in the list\n")
            for n, w in sorted(gone):
                f.write(f"{n}\t{w}\n")
        with open("dead_urls.txt", "a", encoding="utf-8") as f:
            for d in fixed:
                f.write(d["old"] + "\n")
        json.dump({"checked": len(bl), "changed_lines": changed,
                   "repaired": fixed,
                   "untouched": [{"name": n, "reason": w} for n, w in gone]},
                  open("repair_report.json", "w"), indent=2, ensure_ascii=False)
        # ---- link memory: remember every link that answered today ----
        alive_now = {u for (_i, _e, _n, u, _o), (_uu, info) in zip(bl, res)
                     if info["live"]}
        for u in alive_now:
            mem[u] = {"ok": today, "fail": 0}
        in_list = {lines[i] for i, _e, _n, _u, _o in bl}
        for u in in_list - alive_now:          # dead but kept in the list
            rec = mem.setdefault(u, {})
            rec["fail"] = rec.get("fail", 0) + 1
            rec["last_fail"] = today
        keep = {u: v for u, v in mem.items() if u in in_list or u in alive_now}
        json.dump(keep, open(MEMORY, "w", encoding="utf-8"), indent=0)
        print(f"{MEMORY}: {len(keep)} links remembered")
        print(f"\n{path}: {len(bl)} channels, {changed} lines changed, "
              f"nothing added, nothing removed")


def write_pay_list(bl):
    """PAID-CHANNELS.md  +  my_links.txt (pre-filled with today's links)"""
    rows = [(e, n, u) for _i, e, n, u, _o in bl if is_pay(n)]
    grp = lambda e: (re.search(r'group-title="([^"]*)"', e) or [None, ""])[1]
    with open("PAID-CHANNELS.md", "w", encoding="utf-8") as f:
        f.write("# 🔒 যে চ্যানেলগুলো অটো-আপডেট হয় না\n\n")
        f.write(f"মোট **{len(rows)}**টা এন্ট্রি। এগুলো সবই সাবস্ক্রিপশন/পেইড চ্যানেল, তাই\n")
        f.write("আমি এগুলোর নতুন লিঙ্ক খুঁজি না বা কোনো সোর্স থেকে আনি না।\n")
        f.write("লিঙ্ক মরে গেলে তোমার নিজের লিঙ্ক বসাতে হবে — নিয়ম `README.md`-তে।\n\n")
        f.write("| # | চ্যানেল | গ্রুপ | tvg-id | এখনকার লিঙ্ক |\n|---|---|---|---|---|\n")
        for i, (e, n, u) in enumerate(rows, 1):
            f.write(f"| {i} | {n} | {grp(e)} | `{tid(e)}` | `{u[:90]}` |\n")
    with open(MANUAL, "w", encoding="utf-8") as f:
        f.write("# ============================================================\n")
        f.write("#  my_links.txt — নিজের লিঙ্ক বসানোর ফাইল\n")
        f.write("#  নিয়ম:  <চ্যানেলের নাম> = <লিঙ্ক>\n")
        f.write("#  এখানে যে চ্যানেল থাকবে, বট সেটার লিঙ্ক কখনো নিজে বদলাবে না,\n")
        f.write("#  শুধু তুমি যা লিখেছ সেটাই বসাবে। নাম বদলাবে না, নতুন চ্যানেলও যোগ হবে না।\n")
        f.write("#\n")
        f.write("#  উদাহরণ:\n")
        f.write("#  STAR JALSHA = https://example.com/starjalsha/index.m3u8\n")
        f.write("# ============================================================\n\n")
        for e, n, u in rows:
            f.write(f"{n} = {u}\n")
    print(f"PAID-CHANNELS.md: {len(rows)} entries")
    print(f"{MANUAL}: {len(rows)} lines pre-filled (edit only the URL part)")


if __name__ == "__main__":
    asyncio.run(main())
