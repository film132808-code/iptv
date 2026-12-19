# 🚀 Git Bash দিয়ে GitHub-এ পুশ করার সম্পূর্ণ গাইড

ফোল্ডার ওয়েবসাইটে আপলোড হচ্ছে না — সমস্যা নেই। নিচের কমান্ডগুলো **হুবহু কপি-পেস্ট** করলেই কাজ হবে।

---

## ধাপ ০ — Git ইনস্টল

[git-scm.com/download/win](https://git-scm.com/download/win) থেকে ডাউনলোড করে ইনস্টল করো।
ইনস্টলের সময় **"Git Bash Here"** অপশনটা চালু থাকুক (ডিফল্টেই থাকে)।

চেক করতে — Git Bash খুলে লেখো:
```bash
git --version
```
`git version 2.x.x` দেখালে ঠিক আছে।

---

## ধাপ ১ — জিপ ফাইলটা আনজিপ করো

`iptv-repo.zip` ডাউনলোড করে আনজিপ করো। ধরো ফোল্ডারটা এখানে:
```
C:\Users\tomar-naam\Downloads\iptv-repo
```

**যাচাই করো** — ওই ফোল্ডারে ঢুকে ফাইলগুলো দেখা:
```bash
cd /c/Users/tomar-naam/Downloads/iptv-repo
ls
```
`IPTV_PREMIUM.m3u  update_locked.py  mine_sources.py  sources.json` — এগুলো দেখা গেলে ঠিক আছে।

> ⚠️ `tomar-naam` জায়গায় তোমার আসল Windows ইউজারনেম বসাও।

---

## ধাপ ২ — GitHub-এ খালি রিপো বানাও

1. [github.com/new](https://github.com/new) এ যাও
2. **Repository name:** `iptv`
3. **Public** সিলেক্ট করো (Private হলে raw লিংক কাজ করবে না)
4. **⚠️ "Add a README file", "Add .gitignore", "Choose a license" — তিনটাই আনচেকড রাখো**
5. **Create repository**

পেজটা খোলা রাখো — উপরে `git remote add origin ...` কমান্ড দেখাবে।

---

## ধাপ ৩ — একবারের সেটআপ

Git Bash-এ এই চারটা কমান্ড একবার চালাও (নাম-ইমেইল নিজের বসাও):

```bash
git config --global user.name "Tomar Naam"
git config --global user.email "tomar@email.com"
git config --global core.autocrlf false
git config --global init.defaultBranch main
```

---

## ধাপ ৪ — পুশ করো

```bash
cd /c/Users/tomar-naam/Downloads/iptv-repo
git init
git add -A
git commit -m "World IPTV playlists - initial upload"
git remote add origin https://github.com/TOMAR-USERNAME/iptv.git
git branch -M main
git push -u origin main
```

**`TOMAR-USERNAME`** জায়গায় তোমার GitHub ইউজারনেম বসাও।

### 🔑 পাসওয়ার্ড চাইলে কী দেবে?

`git push` চালালে হয় **ব্রাউজার খুলে লগইন করতে বলবে** (Git Credential Manager) — সেটাই সবচেয়ে সহজ, শুধু অ্যাকাউন্টে লগইন করো।

আর যদি টার্মিনালে `Username` আর `Password` চায়:

| ঘরে | কী দেবে |
|---|---|
| `Username` | তোমার GitHub ইউজারনেম |
| `Password` | ⚠️ **তোমার GitHub পাসওয়ার্ড না** — একটা **Personal Access Token** |

**টোকেন বানানো:** GitHub → **Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token (classic)** → Note: `iptv push` → Expiration: `7 days` → Scope: শুধু **`repo`** টিক দাও → **Generate token** → কপি করো (একবারই দেখা যায়)।

টোকেনটা পাসওয়ার্ডের ঘরে পেস্ট করো। (টার্মিনালে টাইপ করলে কিছু দেখা যাবে না — এটা স্বাভাবিক, পেস্ট করে Enter চাপো।)

---

## ধাপ ৫ — যাচাই করো

ব্রাউজারে খুলে দেখো:
```
https://github.com/TOMAR-USERNAME/iptv
```
ফাইলগুলো দেখা গেলে সফল! 🎉

**তোমার প্লেলিস্ট লিংক:**
```
https://raw.githubusercontent.com/TOMAR-USERNAME/iptv/main/IPTV_PREMIUM.m3u
```

ব্রাউজারে এই লিংক খুললে ফাইল ডাউনলোড শুরু হবে — মানে এটা এখন যেকোনো প্লেয়ারে কাজ করবে।

---

## ধাপ ৬ — অটো-আপডেট চালু করো (গুরুত্বপূর্ণ)

1. রিপো → **Settings → Actions → General**
2. নিচে **Workflow permissions** → **Read and write permissions** সিলেক্ট করো → **Save**
3. **Actions** ট্যাব → বাঁয়ে "Update IPTV playlists" → **Run workflow** → সবুজ টিক আসা পর্যন্ত অপেক্ষা করো

এটা না করলে অটো-আপডেট ফাইল কমিট করতে পারবে না।

---

## 🔧 পরে আবার পুশ করতে

ফাইল বদলালে:
```bash
cd /c/Users/tomar-naam/Downloads/iptv-repo
git add -A
git commit -m "update playlists"
git push
```

---

## 🆘 সমস্যা ও সমাধান

| এরর | সমাধান |
|---|---|
| `remote origin already exists` | `git remote set-url origin https://github.com/USER/iptv.git` |
| `Authentication failed` | টোকেন ভুল/মেয়াদ শেষ। নতুন টোকেন বানাও, `repo` স্কোপ দিয়ে |
| `failed to push some refs` | রিপোতে আগেই ফাইল আছে। `git push -u origin main --force` (নিজের রিপো হলে নিরাপদ) |
| `src refspec main does not match any` | `git branch -M main` চালাও, তারপর আবার push |
| `fatal: not a git repository` | ভুল ফোল্ডারে আছো। `cd` দিয়ে সঠিক ফোল্ডারে যাও |
| ফাইল বড় বলে আটকাচ্ছে | এখানে মোট মাত্র ~১১ MB, GitHub-এর সীমা ১০০ MB — কোন সমস্যা হবে না |

---

## ✅ এক নজরে কমান্ডগুলো

```bash
cd /c/Users/TOMAR-NAAM/Downloads/iptv-repo
git init
git add -A
git commit -m "World IPTV playlists"
git remote add origin https://github.com/TOMAR-USERNAME/iptv.git
git branch -M main
git push -u origin main
```
