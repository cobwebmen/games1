# -*- coding: utf-8 -*-
"""En son new_games_*.csv dosyasından kısa bir özet yazıp LinkedIn'de, panelin linkiyle paylaşır.

Ortam değişkenleri:
  LINKEDIN_TOKEN    3-legged OAuth erişim token'ı (kapsamlar: openid, profile, w_member_social)
                    Yoksa paylaşım atlanır, metin sadece ekrana yazılır.
  LINKEDIN_AUTHOR   (isteğe bağlı) "urn:li:person:XXXX" ya da şirket sayfası için
                    "urn:li:organization:12345" (sayfa için token'da w_organization_social olmalı).
                    Boşsa token sahibinin kişisel profili kullanılır.
  LINKEDIN_VERSION  (isteğe bağlı) "YYYYMM" biçiminde API sürümü. Boşsa otomatik seçilir.
  DRY_RUN=1         Token olsa bile paylaşmaz, sadece metni gösterir.
"""
import csv, glob, os, sys
from datetime import datetime, timezone

import requests

# ============================== AYARLAR ==============================
SITE_URL  = "https://cobwebmen.github.io/games1/"   # build_site.py'deki SITE_URL ile aynı
TOP_N     = 5                                       # paylaşımda adı geçecek oyun sayısı
HASHTAGS  = ["MobileGames", "GameDev", "AppStore", "GooglePlay", "NewGames"]
# =====================================================================

API = "https://api.linkedin.com"


def load_rows():
    csvs = sorted(glob.glob("new_games_*.csv"))
    if not csvs:
        sys.exit("CSV bulunamadı, LinkedIn paylaşımı yapılmadı")
    path = csvs[-1]
    with open(path, encoding="utf-8-sig") as f:
        return path[len("new_games_"):-4], list(csv.DictReader(f))


def esc(s):
    """LinkedIn 'little text' biçiminde özel anlamı olan karakterleri kaçırır
    (kaçırılmazsa metin o karakterde kesilebilir ya da paylaşım reddedilir)."""
    out = []
    for ch in str(s):
        if ch in "\\|{}@[]()<>#*_~":
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def num(s):
    try:
        return int(float(s or 0))
    except ValueError:
        return 0


def build_text(day, rows):
    ios = sum(r["platform"] == "iOS" for r in rows)
    android = len(rows) - ios
    live = [r for r in rows if r.get("status") == "live"] or rows
    live.sort(key=lambda r: num(r.get("ratings")), reverse=True)

    # aynı oyun iki mağazada da varsa bir kez yaz
    seen, top = set(), []
    for r in live:
        key = r["title"].strip().lower()
        if key in seen:
            continue
        seen.add(key)
        top.append(r)
        if len(top) >= TOP_N:
            break

    lines = [
        esc(f"🎮 New mobile games — {day}"),
        "",
        esc(f"{len(rows)} new games spotted on the stores in the last few days "
            f"({ios} on the App Store, {android} on Google Play)."),
    ]
    if top:
        lines += ["", esc("Some of the early movers:")]
        for r in top:
            store = "iOS" if r["platform"] == "iOS" else "Android"
            dev = f" by {r['developer']}" if r.get("developer") else ""
            lines.append(esc(f"▪️ {r['title']}{dev} ({store})"))
    lines += [
        "",
        esc("Full list with filters by genre, store and publisher:"),
        esc(SITE_URL),
        "",
        " ".join("{hashtag|\\#|%s}" % t for t in HASHTAGS),
    ]
    return "\n".join(lines), len(rows)


def api_versions():
    """LinkedIn yalnızca son ~12 ayın sürümlerini kabul eder; yeniden eskiye birkaç aday dener."""
    if os.environ.get("LINKEDIN_VERSION"):
        return [os.environ["LINKEDIN_VERSION"]]
    now = datetime.now(timezone.utc)
    out = []
    y, m = now.year, now.month
    for _ in range(6):
        m -= 1
        if m == 0:
            y, m = y - 1, 12
        out.append(f"{y}{m:02d}")
    return out


def get_author(token):
    if os.environ.get("LINKEDIN_AUTHOR"):
        return os.environ["LINKEDIN_AUTHOR"]
    r = requests.get(f"{API}/v2/userinfo", headers={"Authorization": f"Bearer {token}"}, timeout=30)
    if r.status_code != 200:
        sys.exit(f"Profil bilgisi alınamadı ({r.status_code}): {r.text[:300]}\n"
                 "Token'da 'openid profile' kapsamları yoksa LINKEDIN_AUTHOR'ı elle verin.")
    return f"urn:li:person:{r.json()['sub']}"


def post(token, author, text, day, count):
    body = {
        "author": author,
        "commentary": text,
        "visibility": "PUBLIC",
        "distribution": {"feedDistribution": "MAIN_FEED",
                         "targetEntities": [], "thirdPartyDistributionChannels": []},
        "content": {"article": {
            "source": SITE_URL,
            "title": f"New mobile games — {day}",
            "description": f"{count} new games on the App Store and Google Play",
        }},
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    last = None
    for ver in api_versions():
        r = requests.post(f"{API}/rest/posts", json=body, timeout=30, headers={
            "Authorization": f"Bearer {token}",
            "LinkedIn-Version": ver,
            "X-Restli-Protocol-Version": "2.0.0",
            "Content-Type": "application/json",
        })
        if r.status_code in (200, 201):
            return r.headers.get("x-restli-id") or r.headers.get("x-linkedin-id") or "?"
        last = r
        # sürüm kabul edilmediyse bir eskisini dene, başka hatada dur
        if r.status_code == 426 or "version" in r.text.lower():
            continue
        break
    sys.exit(f"LinkedIn paylaşımı başarısız ({last.status_code}): {last.text[:500]}")


def main():
    day, rows = load_rows()
    if not rows:
        print("CSV boş, paylaşılacak bir şey yok")
        return
    text, count = build_text(day, rows)
    token = os.environ.get("LINKEDIN_TOKEN", "").strip()

    if not token or os.environ.get("DRY_RUN") == "1":
        print("LINKEDIN_TOKEN yok ya da DRY_RUN=1 — paylaşım yapılmadı. Metin:\n")
        print(text)
        return

    author = get_author(token)
    post_id = post(token, author, text, day, count)
    print(f"LinkedIn'de paylaşıldı: {post_id}")


if __name__ == "__main__":
    main()
