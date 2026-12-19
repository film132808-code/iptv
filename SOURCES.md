# 🔗 সোর্স তালিকা (sources.json) — প্রতিদিন এইগুলো থেকেই লিঙ্ক আসে

তোমার দেওয়া `sources.json`-এ **১৫৮টা এন্ট্রি** আছে (repo + path, কয়েকটায় `"only": "bangla"`)।
আজকের পুল-বিল্ডে **১৯,৭৮০টা লিঙ্ক / ৭,৫১২ চ্যানেল-নাম / ৭,৩৭৬ tvg-id** জমেছে।

## সাথে iptv-org

```
https://iptv-org.github.io/iptv/countries/{bd,in,pk,np,lk,us,gb,ca,ae,sa}.m3u
```
(iptv-org-এর BD লিস্টের বেশিরভাগই YouTube-হোস্টেড, তাই পুলে কম ঢোকে — BD-র আসল লিঙ্ক
তোমার নিজের ১৫৮টা রিপো থেকেই আসে।)

## সবচেয়ে বেশি লিঙ্ক দিচ্ছে যে ৬টা

| রিপো | লিঙ্ক |
|---|---|
| Zaman-Topu/Ip-tv-Collection (`FINAL_IPTV_GEO.m3u`) | ৬,১৪৯ |
| saeidrahmanbd/BDIX-IPTV (`IPTV-Playlist.m3u`) | ১,৭৭২ |
| iptv-org/us | ১,১৪৪ |
| SC-MX02/IPTV-BD (`all_tv_playlist.m3u`) | ৮৩৭ |
| time2shine/Rokon-IPTV | ৭৮৯ |
| Network-pirate/BD-IPTV | ৭১৭ |

## যে ২৯টা এন্ট্রি আজ কিছু দেয়নি

রিপো/ফাইল মুছে গেছে বা path বদলেছে (যেমন `abusaeeidx/T-Sports-Playlist-Auto-Update`,
`tunnabri-ops/iptv-bangladesh`, `ishtee/bangla-iptv`, কয়েকটা `freedish2024/...`)।
পুলে বাকি ১২৯টা সোর্স থাকায় মেরামতে সমস্যা হয়নি। চাইলে `sources/pool_report.json`
দেখে ওই এন্ট্রিগুলো `sources.json` থেকে বাদ দিতে পারো।

## পুল কোথায় থাকে

`sources/pool.m3u` — প্রতিদিন নতুন করে বানানো হয়, git-এ কমিট হয় না (`.gitignore`)।
এটা কোনো প্লেলিস্ট নয়, শুধু "কোন চ্যানেলের কোন কোন লিঙ্ক পাওয়া যায়" — এর খোঁজ।
