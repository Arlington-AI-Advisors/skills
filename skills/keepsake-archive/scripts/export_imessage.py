#!/usr/bin/env python3
"""Export iMessage/SMS threads from a Mac to one JSON file. Read-only on the Messages database.

  export_imessage.py list [--match TEXT]              chats with message counts, busiest first
  export_imessage.py export CHAT_ID [CHAT_ID ...] --out messages.json --tz America/Chicago [--start 2023-01-01] [--end 2026-03-10]

The same person often has several chats (phone number, email address). Pass all their ids;
messages are merged and de-duplicated. Group chats work the same way.
Reactions are attached to the message they answer, with later removals already applied. --db reads another copy, e.g. sms.db from an iPhone backup."""
import argparse, os, re, sqlite3, sys
from collections import Counter
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from common import save

APPLE_EPOCH = 978307200
KIND = {0: "love", 1: "like", 2: "dislike", 3: "laugh", 4: "emphasize", 5: "question", 6: "emoji"}


def connect(path):
    try:
        db = sqlite3.connect(f"file:{os.path.expanduser(path)}?mode=ro", uri=True)
        db.execute("select 1 from message limit 1")
        return db
    except sqlite3.Error as e:
        sys.exit(f"Cannot read {path}: {e}\nGrant Full Disk Access to the app this agent runs in, then restart that app.")


def body(blob):
    """Recent macOS versions keep the text in a typedstream blob and leave message.text empty."""
    if not blob:
        return ""
    i = blob.find(b"NSString")
    j = blob.find(b"\x2b", i)
    if i < 0 or j < 0 or j + 2 > len(blob):
        return ""
    n = blob[j + 1]
    if n == 0x81:
        size, s = int.from_bytes(blob[j + 2:j + 4], "little"), j + 4
    elif n == 0x82:
        size, s = int.from_bytes(blob[j + 2:j + 6], "little"), j + 6
    else:
        size, s = n, j + 2
    return blob[s:s + size].decode("utf-8", "replace")


def to_time(d, tz):
    secs = d / 1e9 if d > 1e11 else d          # nanoseconds since High Sierra, seconds before
    return datetime.fromtimestamp(secs + APPLE_EPOCH, tz=timezone.utc).astimezone(tz)


def cmd_list(db, a):
    rows = db.execute("""
        select c.ROWID, coalesce(nullif(c.display_name,''), c.chat_identifier), count(*), min(m.date), max(m.date),
               (select group_concat(h.id, ', ') from chat_handle_join chj join handle h on h.ROWID = chj.handle_id
                where chj.chat_id = c.ROWID)
        from chat c join chat_message_join j on j.chat_id = c.ROWID join message m on m.ROWID = j.message_id
        group by c.ROWID order by count(*) desc""").fetchall()
    shown = 0
    for cid, name, n, lo, hi, who in rows:
        if a.match and a.match.lower() not in f"{name} {who}".lower():
            continue
        lo, hi = (to_time(x, timezone.utc).date() for x in (lo, hi))
        print(f"{cid:>6}  {n:>7,} msgs  {lo} to {hi}  {name}  [{who}]")
        shown += 1
        if shown >= a.limit:
            break


def cmd_export(db, a):
    tz = ZoneInfo(a.tz)
    cols = {r[1] for r in db.execute("pragma table_info(message)")}
    emo = "m.associated_message_emoji" if "associated_message_emoji" in cols else "null"
    marks = ",".join("?" * len(a.chats))
    rows = db.execute(f"""
        select m.ROWID, m.guid, m.date, m.is_from_me, m.text, m.attributedBody, m.associated_message_type,
               m.associated_message_guid, {emo}, m.balloon_bundle_id, m.thread_originator_guid, h.id
        from message m join chat_message_join j on j.message_id = m.ROWID left join handle h on h.ROWID = m.handle_id
        where j.chat_id in ({marks}) and m.item_type = 0 order by m.date, m.ROWID""", a.chats).fetchall()
    att = {}
    for mid, fn, mime, name in db.execute(f"""
            select maj.message_id, a.filename, a.mime_type, a.transfer_name from message_attachment_join maj
            join attachment a on a.ROWID = maj.attachment_id
            where maj.message_id in (select message_id from chat_message_join where chat_id in ({marks}))""", a.chats):
        if name and name.endswith(".pluginPayloadAttachment"):
            continue                               # link-preview junk
        att.setdefault(mid, []).append({"file": fn, "mime": mime, "name": name})
    out, by_guid, live = [], {}, {}
    for rid, guid, d, me, text, ab, rtype, rguid, remoji, app, reply, handle in rows:
        who = "me" if me else handle or "unknown"
        txt = (text or body(ab) or "").replace("\ufffc", "").replace("\ufffd", "").strip()
        if rtype and 2000 <= rtype < 4000:         # a reaction: 200x adds, 300x takes the same one back
            key = (re.split(r"[/:]", rguid or "")[-1], who)
            if rtype >= 3000:
                live.pop(key, None)
            elif rtype % 1000 in KIND:
                emoji = remoji or (re.match(r"Reacted (.+?) to ", txt) or [None, None])[1]
                live[key] = {"from": who, "kind": KIND[rtype % 1000], **({"emoji": emoji} if rtype == 2006 and emoji else {})}
            continue
        if guid in by_guid:
            continue
        t = to_time(d, tz).isoformat(timespec="seconds")
        if (a.start and t[:10] < a.start) or (a.end and t[:10] > a.end):
            continue
        m = {"id": rid, "ts": t, "from": who, "text": txt, "attachments": att.get(rid, []), "reactions": []}
        if reply:
            m["_reply"] = reply
        if app:
            m["app"] = app
        by_guid[guid] = m
        out.append(m)
    for (guid, _), r in live.items():
        if guid in by_guid:
            by_guid[guid]["reactions"].append(r)
    for m in out:
        parent = by_guid.get(m.pop("_reply", None))
        if parent:
            m["reply_to"] = parent["id"]
    if not out:
        sys.exit("No messages matched. Check the chat ids and dates.")
    save(a.out, out)
    print(f"{len(out):,} messages, {sum(len(m['reactions']) for m in out):,} reactions, {out[0]['ts'][:10]} to {out[-1]['ts'][:10]} -> {a.out}")
    for who, n in Counter(m["from"] for m in out).most_common():
        print(f"  {n:>7,}  {who}")
    print("Check the FIRST date. If it is later than expected, Messages in iCloud has not finished syncing.")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--db", default="~/Library/Messages/chat.db")
sub = p.add_subparsers(dest="cmd", required=True)
q = sub.add_parser("list"); q.add_argument("--match"); q.add_argument("--limit", type=int, default=25)
q = sub.add_parser("export"); q.add_argument("chats", type=int, nargs="+"); q.add_argument("--out", default="messages.json")
q.add_argument("--tz", required=True); q.add_argument("--start"); q.add_argument("--end")
a = p.parse_args()
(cmd_list if a.cmd == "list" else cmd_export)(connect(a.db), a)
