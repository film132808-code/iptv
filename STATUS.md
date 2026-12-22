# 📊 অটো-আপডেট স্ট্যাটাস — ২২ ডিসেম্বর ২০২৬

## ১) বট চলছে (প্রমাণ)

| কখন (ঢাকা) | কীভাবে | ফল |
|---|---|---|
| 22-12 14:08 | schedule | ✅ success |
| 22-12 07:55 | schedule | ✅ success |
| 21-12 22:53 | আমার পুশ | ✅ success |
| 21-12 14:40 | schedule | ✅ success |
| 21-12 00:38 | schedule | ✅ success |
| 20-12 13:49 | schedule | ✅ success |

দিনে ৪ বার চলছে (নতুন cron কাজ করছে): **02:00 · 08:00 · 14:00 · 20:00 UTC**।
আজ সকাল ০৭:৫৫ আর দুপুর ১৪:০৮ — দুইবারই সফল।

## ২) প্লেলিস্টে লিঙ্ক বদলেছে কি?

| কখন (ঢাকা) | লিঙ্ক বদল | কী বদলেছে |
|---|---|---|
| 22-12 14:12 | ০ |
| 22-12 07:59 | ০ |
| 21-12 22:57 | ০ |
| 21-12 14:44 | ০ |
| 21-12 14:17 | ১ (Bangla Vision — তুমি হাতে আপলোড করেছ) |
| 21-12 01:09 | ০ |
| 20-12 14:00 | ৭ (ATN Bangla UK, Bangla Vision, Global TV, R Plus, News 24, A Sports) |
| 20-12 13:08 | ২ (ATN Bangla UK, R Plus) |
| 20-12 12:57 | ৬ (Sony Aath, The Movie Club, BBC News, CNN …) |

**শেষ ৫ রানে ০টা লিঙ্ক বদলেছে — কারণ কোনো নতুন লিঙ্ক মরে নাই যেটার বদলি পাওয়া গেছে।**
বট ফাইল তখনই লিখে যখন (ক) কোনো চ্যানেল মরে, আর (খ) তার বদলে যাচাই করা লিঙ্ক পাওয়া যায়।

## ৩) আমি নিজে এইমাত্র ৫৫১টা চ্যানেল লাইভ চেক করলাম

- ✅ **চলছে: ৪৭৪টা (৮৬%)**
- ❌ চলছে না: **70টা** (এর মধ্যে পেইড 14টা — ওগুলো আমি ছুঁই না)

### চলছে না এমন চ্যানেল

| চ্যানেল | কারণ | পেইড? |
|---|---|---|
| 7X Music (1080p) | `seg_fail` | ফ্রি |
| 9X Jalwa (1080p) 🇮🇳 | `http502` | ফ্রি |
| 9X Jhakaas (1080p) 🇮🇳 | `http502` | ফ্রি |
| 9X Tashan (1080p) 🇮🇳 | `http502` | ফ্রি |
| 9XM (1080p) 🇮🇳 | `http502` | ফ্রি |
| A Sports | `http404` | ফ্রি |
| ATN News 🇧🇩 | `http404` | ফ্রি |
| AXN Black (Germany) 🇩🇪 | `http404` | 🔒 হ্যাঁ |
| AXN White (Poland) (576i) 🇵🇱 | `timeout` | 🔒 হ্যাঁ |
| Asianet Cinema (576p) 🇮🇳 | `http401` | ফ্রি |
| B4U Bhojpuri (1080p) 🇮🇳 | `seg_fail` | ফ্রি |
| B4U Kadak (1080p) 🇮🇳 | `seg_fail` | ফ্রি |
| BTV National 🇧🇩 | `seg_fail` | ফ্রি |
| Bangla Vision (720p) 🇧🇩 | `http404` | ফ্রি |
| COLORS BANGLA | `notplaylist` | 🔒 হ্যাঁ |
| Channel 16 | `http404` | ফ্রি |
| Channel 5 (Russia) (576p) 🇷🇺 | `http404` | ফ্রি |
| Channel 9 🇧🇩 | `seg_fail` | ফ্রি |
| Deepto TV 🇧🇩 | `seg_fail` | ফ্রি |
| Discovery World (1080p) 🇺🇸 | `seg_fail` | ফ্রি |
| Disney Channel HD Hindi | `http404` | 🔒 হ্যাঁ |
| Domashniy (576p) 🇷🇺 | `timeout` | ফ্রি |
| ESPN | `timeout` | 🔒 হ্যাঁ |
| Eska TV (1080p) 🇵🇱 | `timeout` | ফ্রি |
| Eska TV Extra (1080p) 🇵🇱 | `timeout` | ফ্রি |
| EuroSport1 🇭🇺 | `timeout` | ফ্রি |
| FOX Central (1080p) 🇲🇽 | `seg_fail` | ফ্রি |
| Global TV 🇧🇩 | `seg_fail` | ফ্রি |
| Green Entertainment 🇵🇰 | `http404` | ফ্রি |
| HBO Hits | `notplaylist` | 🔒 হ্যাঁ |
| HBO Signature | `notplaylist` | 🔒 হ্যাঁ |
| History Asia (720p) 🇺🇸 | `http502` | ফ্রি |
| KN Music TV 🇬🇧 | `http403` | ফ্রি |
| KTV Sport (1080p) 🇰🇼 | `http403` | ফ্রি |
| KTV Sport Plus (1080p) 🇰🇼 | `http403` | ফ্রি |
| MAX Anime (1080p) 🇻🇪 | `http418` | ফ্রি |
| Maasranga HD BD | `seg_fail` | ফ্রি |
| Mei Alai TV (576p) 🇮🇳 | `seg_fail` | ফ্রি |
| Mi Musica Popular (1080p) 🇺🇸 | `seg_fail` | ফ্রি |
| Mix Hollywood (1080p) 🇪🇬 | `http404` | ফ্রি |
| My TV (Bangladesh) (480p) 🇧🇩 | `seg_fail` | ফ্রি |
| NTV Europe 🇧🇩 | `seg_fail` | ফ্রি |
| NTV-Hit (576p) 🇷🇺 | `seg_fail` | ফ্রি |
| Nagorik HD 🇮🇳 | `http404` | ফ্রি |
| Nagorik TV 🇧🇩 | `http404` | ফ্রি |
| Nat Geo TV | `notplaylist` | 🔒 হ্যাঁ |
| News 24 🇧🇩 | `http404` | ফ্রি |
| People are Awesome 🇮🇳 | `http404` | ফ্রি |
| Prima Sport PPV 1 🇷🇴 | `no_seg` | ফ্রি |
| Prima Sport PPV 2 🇷🇴 | `no_seg` | ফ্রি |
| R Plus (1080p) 🇮🇳 | `seg_fail` | ফ্রি |
| RTV (720p) 🇧🇩 | `seg_fail` | ফ্রি |
| Rajdhani TV SD (1080p) 🇧🇩 | `timeout` | ফ্রি |
| Rossiya 1 Vainah (576i) 🇷🇺 | `timeout` | ফ্রি |
| SA TV | `seg_fail` | ফ্রি |
| SONGTV Russia 🇷🇺 | `timeout` | ফ্রি |
| STAR MOVIES HD | `notplaylist` | 🔒 হ্যাঁ |
| Sony Sports Ten 3 | `http404` | 🔒 হ্যাঁ |
| Stryk TV (1080p) 🇺🇸 | `timeout` | ফ্রি |
| Sun Surya | `http403` | ফ্রি |
| T Sports 🇧🇩 | `notplaylist` | ফ্রি |
| TLC (India) | `http404` | ফ্রি |
| TRT Muzik (720p) 🇹🇷 | `no_seg` | ফ্রি |
| Ten Sports | `http404` | 🔒 হ্যাঁ |
| Travel XP Bangla | `notplaylist` | ফ্রি |
| VOX Music TV (1080p) 🇵🇱 | `timeout` | ফ্রি |
| XITE Hits UK (1080p) 🇬🇧 | `http403` | ফ্রি |
| Zee Cinema | `seg_fail` | 🔒 হ্যাঁ |
| beIN SPORTS 2 | `seg_fail` | 🔒 হ্যাঁ |
| beIN SPORTS 3 | `seg_fail` | 🔒 হ্যাঁ |

## ৪) বট কেন ওগুলো নিজে ঠিক করছে না

| কারণ | সংখ্যা |
|---|---|
| `seg_fail` | 21 |
| `http404` | 16 |
| `timeout` | 11 |
| `notplaylist` | 7 |
| `http403` | 5 |
| `http502` | 5 |
| `no_seg` | 3 |
| `http401` | 1 |
| `http418` | 1 |

- `seg_fail` / `http404` / `timeout` — স্ট্রিম নিজেই বন্ধ বা ব্লকড
- বট ৩ স্তরে পুল (~১৯,৭০০ লিঙ্ক) ঘেঁটে **একই চ্যানেলের** বিকল্প খোঁজে; না পেলে চ্যানেলটা রেখে `not_playing.txt`-এ লিখে দেয় (নিয়ম অনুযায়ী)
- পেইড ৬০টা কখনো নিজে বদলায় না — ওগুলো `my_links.txt` থেকে আসে

## ৫) তুমি কী করতে পারো

1. **বদলি লিঙ্ক নিজে দাও** — `my_links.txt`-এ `চ্যানেলের নাম = https://লিঙ্ক` লিখে পুশ করো, বট ওই চ্যানেলের জায়গাতেই বসাবে।
2. **জোর করে চেক** — Actions → *Update locked IPTV playlist* → **Run workflow**।
3. **পুল বাড়াও** — `sources.json`-এ আরও রিপো যোগ করলে বিকল্প লিঙ্ক বেশি পাওয়া যাবে।