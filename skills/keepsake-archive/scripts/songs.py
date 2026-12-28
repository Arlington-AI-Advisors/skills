#!/usr/bin/env python3
"""Find the music links in an exported message file and look up title, artist and cover art.

  songs.py messages.json songs.json --art DIR     covers are saved as DIR/<message id>.jpg
  songs.py messages.json songs.json --offline     only lists the links; no network

What leaves this machine: one request per link to Spotify, Apple or YouTube, containing only that link.
Rows already in songs.json keep your edits, so it is safe to run again."""
import argparse, io, json, re, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image
from common import load, save

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
LINK = re.compile(r"https?://(?:open\.spotify\.com|spotify\.link|music\.apple\.com|(?:www\.|m\.|music\.)?youtube\.com|youtu\.be)/\S+")


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
        return r.read(), r.geturl()


def spotify(url):
    if "spotify.link" in url:
        page, final = get(url)
        hit = re.search(r"open\.spotify\.com/(?:intl-\w+/)?(track|album|playlist)/(\w+)", final + page.decode("utf-8", "ignore"))
    else:
        hit = re.search(r"/(track|album|playlist)/(\w+)", url)
    if not hit:
        return None
    kind, sid = hit.groups()
    page, _ = get(f"https://open.spotify.com/embed/{kind}/{sid}")
    data = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page.decode("utf-8"), re.S)
    ent = json.loads(data.group(1))["props"]["pageProps"]["state"]["data"]["entity"]
    pics = (ent.get("visualIdentity") or {}).get("image") or (ent.get("coverArt") or {}).get("sources") or []
    pics = sorted(pics, key=lambda i: i.get("maxWidth") or i.get("width") or 0)
    artist = ", ".join(x["name"] for x in ent.get("artists") or []) or (ent.get("subtitle") or "")
    return dict(service="Spotify", kind=kind, title=ent.get("title") or ent.get("name"), artist=artist,
                cover=pics[-1]["url"] if pics else None)


def apple(url):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    path = urllib.parse.urlparse(url).path
    sid = (q.get("i") or re.findall(r"/(\d+)$", path) or [None])[0]
    if not sid:
        return None                               # playlists have no public lookup
    country = (re.match(r"/([a-z]{2})/", path) or [None, "us"])[1]
    res = json.loads(get(f"https://itunes.apple.com/lookup?id={sid}&country={country}")[0])["results"]
    if not res:
        return None
    r = res[0]
    return dict(service="Apple Music", kind="track" if r.get("trackName") else "album",
                title=r.get("trackName") or r.get("collectionName"), artist=r.get("artistName"),
                cover=(r.get("artworkUrl100") or "").replace("100x100", "640x640") or None)


def youtube(url):
    r = json.loads(get("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe=""))[0])
    return dict(service="YouTube", kind="video", title=r["title"], artist=r["author_name"], cover=r["thumbnail_url"])


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("messages"); p.add_argument("out"); p.add_argument("--art", default="art")
p.add_argument("--offline", action="store_true")
a = p.parse_args()
old = {s["msg"]: s for s in load(a.out, [])}
rows, failed = [], []
for m in load(a.messages):
    hit = LINK.search(m.get("text") or "")
    if not hit:
        continue
    url = hit.group(0).rstrip(").,")
    s = old.get(m["id"]) or {"msg": m["id"], "ts": m["ts"], "from": m["from"], "url": url, "title": "", "artist": "",
                             "kind": "", "service": "", "art": ""}
    rows.append(s)
    if s["title"] or a.offline:
        continue
    try:
        info = (spotify if "spotify" in url else apple if "apple" in url else youtube)(url)
        if not info:
            raise ValueError("no public metadata")
        cover = info.pop("cover")
        s.update({k: v or "" for k, v in info.items()})
        if cover:
            im = Image.open(io.BytesIO(get(cover)[0])).convert("RGB")
            im.thumbnail((640, 640))
            art = Path(a.art, f"{m['id']}.jpg")
            art.parent.mkdir(parents=True, exist_ok=True)
            im.save(art, quality=90)
            s["art"] = str(art)
    except Exception as e:
        failed.append(f"message {m['id']} {url}: {e}")
save(a.out, rows)
print(f"{len(rows)} music links, {sum(bool(s['title']) for s in rows)} with titles")
for f in failed:
    print("  failed:", f)
if failed:
    print("Fill those in by hand; private and deleted items have no public title.")
