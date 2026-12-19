# 📘 GitHub ম্যানুয়াল গাইড

দুইটা কাজ: **(ক)** পুরনো সব ফাইল মুছে শুধু নতুনগুলো রাখা, **(খ)** ৭৪টা পেইড চ্যানেল নিজে হাতে আপডেট করা।

---

# পার্ট ১ — পুরনো সব ফাইল মুছে নতুন ফাইল বসানো

## ✅ উপায় A — নতুন রিপো বানানো (সবচেয়ে সহজ, ১০ মিনিট)

পুরনো রিপোতে ৩০+ ফাইল জমেছে। এক এক করে ডিলিট করার চেয়ে নতুন রিপো বানানো সহজ ও নিরাপদ —
পুরনোটা ডিলিট না করে **Private** করে রাখো, দরকার হলে ফিরে দেখতে পারবে।

**১. নতুন রিপো তৈরি**
- [github.com/new](https://github.com/new) → Repository name: `iptv` → **Public** → ✅ Add a README file → **Create repository**

**২. জিপটা নামাও ও আনজিপ করো**
- এই চ্যাট থেকে `iptv-repo.zip` নামাও → আনজিপ করো (ধরো `C:\Users\tomar-naam\Downloads\iptv-repo`)
- ভেতরে দেখবে: `IPTV_PREMIUM.m3u`, `update_locked.py`, `mine_sources.py`, `deep_check.py`,
  `check_one.py`, `my_links.txt`, `PAID-CHANNELS.md`, `README.md`, `SOURCES.md`, `.github` ফোল্ডার
- ⚠️ `.github` ফোল্ডারটা **অবশ্যই থাকতে হবে** — এটাই ডেইলি অটো-আপডেট চালায়। Windows Explorer-এ
  শুরুতে ডট (`.`) থাকা ফোল্ডার দেখা না গেলে: Explorer → View → ✅ Hidden items চালু করো।

**৩. Git Bash খুলে পুশ করো**
```bash
cd /c/Users/tomar-naam/Downloads/iptv-repo
git init
git add -A
git commit -m "locked playlist + daily updater"
git branch -M main
git remote add origin https://github.com/TOMAR-USERNAME/iptv.git
git push -u origin main
```
(`TOMAR-USERNAME` নিজের ইউজারনেম বসাও। পাসওয়ার্ড চাইলে GitHub-এর **Personal Access Token** দাও —
Settings → Developer settings → Tokens (classic) → Generate new token → scope: `repo`।)

**৪. Actions চালু করো**
- রিপোর **Actions** ট্যাব → "I understand my workflows, go ahead and enable them" ক্লিক করো
- বাঁ দিকে **Update locked IPTV playlist** → ডানে **Run workflow** → **Run workflow**
- ~৫ মিনিট পর ✅ সবুজ টিক দেখলে বুঝবে ডেইলি আপডেট চালু হয়ে গেছে

**৫. প্লেয়ারের জন্য তোমার স्थाয়ী লিঙ্ক**
```
https://raw.githubusercontent.com/TOMAR-USERNAME/iptv/main/IPTV_PREMIUM.m3u
```

## উপায় B — পুরনো রিপোতেই সব মুছে ফেলা (Git Bash)

আগে ব্যাকআপ, তারপর মোছা:
```bash
# ১) ব্যাকআপ
cd /c/Users/tomar-naam/Downloads
git clone https://github.com/TOMAR-USERNAME/iptv.git iptv-backup

# ২) মূল রিপোতে ঢুকো
cd iptv

# ৩) পুরনো প্লেলিস্ট + স্ক্রিপ্ট + ফোল্ডার মোছা
rm -rf IPTV_MASTER.m3u IPTV_POPULAR.m3u IPTV_World_*.m3u IPTV_By_Category.m3u \
       IPTV_BIG6.m3u IPTV_Bangla_Bollywood.m3u IPTV_FAST_*.m3u IPTV_Index_Extra*.m3u \
       IPTV_Other_Sources*.m3u IPTV_PlutoTV*.m3u IPTV_South_Asia*.m3u \
       IPTV_YouTube_Live.m3u extra_lists categories custom \
       build_*.py refresh*.sh repair_premium.sh boost_bd.py bot_update.py \
       sync_repos.py apply_custom.py capture_changes.py check_streams.py \
       scrub_pay.py finalize_premium.py swap_dead.py retry_dead.py make_*.py \
       *.json *.log CUSTOM.md EDIT-GUIDE.md LINKS.md PUBLISH.md PUSH.md

# ৪) নতুন ফাইলগুলো কপি করো (আনজিপ করা ফোল্ডার থেকে)
cp -r /c/Users/tomar-naam/Downloads/iptv-repo/. .

# ৫) কমিট + পুশ
git add -A
git commit -m "clean repo: only the locked playlist + updater"
git push
```
শেষে রিপোতে থাকবে শুধু: `IPTV_PREMIUM.m3u`, `my_links.txt`, `PAID-CHANNELS.md`,
`README.md`, `SOURCES.md`, `GIT-PUSH.md`, `check_one.py`, `deep_check.py`,
`mine_sources.py`, `update_locked.py`, `.github/workflows/update.yml`।

## উপায় C — শুধু ওয়েবসাইট থেকে এক-একটা ডিলিট
১. রিপো → ফাইলটায় ক্লিক → উপরে ডান দিকে **⋯** (তিন ডট) → **Delete file** → নিচে **Commit changes**
২. প্রতিটা পুরনো ফাইলের জন্য এটা করতে হবে (৩০+ বার) — তাই উপায় A বা B ভালো।

---

# পার্ট ২ — ৭৪টা পেইড চ্যানেল নিজে আপডেট করা (ওয়েবসাইট থেকে, কোনো কোড ছাড়া)

মূল ধারণা: **তুমি শুধু `my_links.txt` বদলাবে** — বট নিজে ওটা প্লেলিস্টে বসিয়ে দেবে।

**ধাপ ১ — আগে লিঙ্কটা যাচাই করো**
- লিঙ্কটা VLC-তে খুলে দেখো (Media → Open Network Stream → পেস্ট → Play) — ১০ সেকেন্ড চলে গেলেই ঠিক
- অথবা কম্পিউটারে: `python3 check_one.py "https://তোমার-লিঙ্ক/index.m3u8"` → `✅ live` এলে রাখো

**ধাপ ২ — GitHub-এ `my_links.txt` খোলো**
- রিপো → `my_links.txt` → উপরে ডান দিকে **✏️ (Edit this file)**

**ধাপ ৩ — লাইনটা খুঁজে বের করো**
- এডিটরের ভেতরে **Ctrl+F** চেপে চ্যানেলের নাম লেখো, যেমন `STAR JALSHA`
- লাইনটা এমন দেখাবে:
  ```
  STAR JALSHA = https://da86m1sqpm3o0.cloudfront.net/28072023/smil:starjalsha.smil/chunklist_b1928000.m3u8
  ```

**ধাপ ৪ — শুধু `=`-এর ডানের অংশটা বদলাও**
```
STAR JALSHA = https://তোমার-নতুন-লিঙ্ক/index.m3u8
```
- নাম (`STAR JALSHA`) **হুবহু** যেমন আছে তেমনই থাকতে হবে, নাহলে বট চিনবে না
- নতুন লাইন যোগ কোরো না, চ্যানেলের নাম বদলানোও না

**ধাপ ৫ — সেভ (Commit)**
- নিচে **Commit changes...** → ছোট বক্সে লেখো `update star jalsha` →
  ✅ **Commit directly to the `main` branch** → **Commit changes**

**ধাপ ৬ — এখনই প্লেলিস্টে বসাতে চাইলে**
- **Actions** ট্যাব → বাঁ দিকে **Update locked IPTV playlist** → **Run workflow** →
  branch: `main` → সবুজ **Run workflow** বাটন
- ৩-৫ মিনিট পর ✅ এলে `IPTV_PREMIUM.m3u` খুলে দেখো — ওই চ্যানেলের নিচের লাইনে তোমার নতুন লিঙ্ক বসে গেছে
- না চালালেও সমস্যা নেই — রাত ৮টার (ঢাকা) নিজের রানে বসে যাবে

**ধাপ ৭ — ভুল হয়ে গেলে**
- ফাইল → **History** → পুরনো ভার্সনে ক্লিক → **⋯** → **Revert** / বা নিজে আবার এডিট করে ঠিক করো

> 💡 **একাধিক চ্যানেল** একসাথে করতে চাইলে একই `my_links.txt` এডিটে সব লাইন বদলে একবারেই Commit করো।
> লিঙ্ক কাজ না করলে বট ওটা নষ্ট করে না, শুধু `not_playing.txt`-এ "your own link — not touched" লিখে রাখে।

---

# পার্ট ৩ — চাইলে সরাসরি প্লেলিস্টের ভেতরেই লিঙ্ক বদলানো

`my_links.txt` ব্যবহার না করে সোজা প্লেলিস্টে লিখতে চাইলে:
১. রিপো → `IPTV_PREMIUM.m3u` → **✏️**
২. **Ctrl+F** → চ্যানেলের নাম (যেমন `HBO 2`)
৩. তার **পরের লাইনটাই** লিঙ্ক — শুধু ওই লাইনটা বদলাও (উপরের `#EXTINF` লাইনটা ছোঁবে না)
৪. **Commit changes**

পার্থক্য: এভাবে করলে বট পরে ওই লিঙ্ক নিজে বদলাবে না (পেইড চ্যানেল), কিন্তু
ভবিষ্যতে কোনো ভুল হলে খুঁজে বের করা কঠিন। তাই `my_links.txt` পথটাই সুপারিশ করছি।

---

# পার্ট ৪ — সব ঠিক চলছে কি না বুঝবে কীভাবে

| দেখো | মানে |
|---|---|
| **Actions** ট্যাবে প্রতিদিন একটা ✅ সবুজ রান | ডেইলি আপডেট চলছে |
| **Commits**-এ "Update dead links 2026-…" | ওই দিন কতগুলো লিঙ্ক বদলেছে |
| `repair_report.json` → `repaired` / `untouched` | কোন চ্যানেল ঠিক হলো, কোনটা হয়নি |
| `not_playing.txt` | আজ যেসব লিঙ্ক খোলেনি (চ্যানেল তবু লিস্টে আছে) |
| Actions-এ ❌ লাল | লগে ক্লিক করে কারণ দেখো; সাধারণত `aiohttp` ইনস্টল স্টেপ ফেল করলে এমন হয় |

**সময়সূচি:** প্রতিদিন **02:00 UTC = সকাল ৮টা (ঢাকা)**। GitHub মাঝে মাঝে ৫-২০ মিনিট দেরি করে।

---

# পার্ট ৫ — দ্রুত রেফারেন্স

```bash
# লোকালি টেস্ট + আপডেট
python3 check_one.py "https://লিঙ্ক"          # এক লিঙ্ক যাচাই
python3 check_one.py --file my_links.txt      # সব ম্যানুয়াল লিঙ্ক একসাথে
python3 mine_sources.py                       # ১৫৮ রিপো + iptv-org → পুল
python3 update_locked.py                      # my_links বসানো + বাকি মেরামত
```

```
তোমার প্লেলিস্টের লিঙ্ক (প্লেয়ারে দেবে):
https://raw.githubusercontent.com/TOMAR-USERNAME/iptv/main/IPTV_PREMIUM.m3u

ম্যানুয়াল লিঙ্কের ফাইল:
https://github.com/TOMAR-USERNAME/iptv/edit/main/my_links.txt

Actions (হাতে চালাতে):
https://github.com/TOMAR-USERNAME/iptv/actions
```

---

# পার্ট ৬ — সমস্যা ও সমাধান (Troubleshooting)

## ❌ `FileNotFoundError: 'sources.json'` (Action লাল হয়ে গেলে)
**কারণ:** রিপোর রুটে `sources.json` নেই (শুধু `uploads/` ফোল্ডারে আছে), আর স্ক্রিপ্ট রুটে খোঁজে।

**সমাধান (১ মিনিট):**
1. `sources.json` ফাইলটা নামাও — নিজের রিপো থেকেই পাওয়া যাবে:
   `https://github.com/TOMAR-USERNAME/iptv/raw/main/uploads/sources.json`
2. ব্রাউজারে খোলো: `https://github.com/TOMAR-USERNAME/iptv/upload/main`
3. ফাইলটা ড্র্যাগ করে ছাড়ো → নিচে **Commit changes**
4. **Actions** → **Update locked IPTV playlist** → **Run workflow**

নতুন `mine_sources.py` + `update.yml` বসালে এই সমস্যা আর আসবে না — স্ক্রিপ্ট `uploads/`
থেকেও খুঁজে নেয়, আর workflow নিজেই রুটে কপি করে নেয়।

## ❌ `No such file or directory: 'my_links.txt'` / `IPTV_PREMIUM.m3u`
লিস্টের ফাইল দুটো রিপোর রুটে (ফোল্ডারের ভেতরে নয়) থাকতে হবে।

## ❌ `Permission denied` / `git push` ফেল
Settings → Actions → General → **Workflow permissions** → ✅ **Read and write permissions** → Save।

## ⚠️ Action সফল কিন্তু কোনো লিঙ্ক বদলায়নি
স্বাভাবিক — সেই দিন কোনো লিঙ্ক মরে যায়নি। `repair_report.json`-এ `"changed_lines": 0` দেখবে।

## ⏰ নির্ধারিত সময়ে রান হয় না
- রিপো ৬০ দিন নিষ্ক্রিয় থাকলে GitHub schedule বন্ধ করে দেয় → Actions → Run workflow একবার চালালেই আবার চালু হয়।
- Fork করা রিপোতে schedule সাধারণত বন্ধ থাকে; নিজের রিপোতে ঠিকঠাক চলে।
