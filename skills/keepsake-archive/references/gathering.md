# Gathering the material

Aim for simple local files (one JSON or folder per source), so later steps never touch the originals. Get permission for each source, take the easiest reliable route, and check coverage before you curate: a missing year changes the story.

A useful common shape for messages from anywhere:

```json
{"id": 1201, "ts": "2024-05-05T23:42:00-05:00", "from": "me", "text": "exactly as sent",
 "attachments": [{"file": "...", "mime": "image/heic", "name": "IMG_1.HEIC"}],
 "reactions": [{"from": "+1555...", "kind": "love"}], "reply_to": 1198}
```

Stable ids matter most. Selections should point at ids, so the text is always pulled from the source and never retyped.

## Messages

**iMessage on a Mac.** The app the agent runs in needs Full Disk Access (System Settings → Privacy & Security), and must be quit and reopened afterwards. Turn on Messages in iCloud on the phone and the Mac, and let it finish syncing.

```bash
export_imessage.py list --match "name, number or group name"
export_imessage.py export 12 48 --tz America/Chicago --out raw/messages.json
```

One person often has several chats (number, email). Export them together. Groups work the same way: each message carries the sender's handle, so make a small handle-to-name map. Check the first date it prints.

If you write your own reader: recent macOS keeps text in `attributedBody` and leaves `text` empty; reactions are separate rows pointing at a message, with later rows that *remove* them; and dates are nanoseconds since 2001.

**iPhone without a Mac.** An encrypted local backup contains the same database (`sms.db`), readable with `imessage-exporter` or similar. Pass it with `--db`.

**Others.** WhatsApp has "Export chat" per chat. Android's "SMS Backup & Restore" writes XML. Telegram Desktop exports JSON. Instagram, Messenger, Discord and Slack offer data downloads, some of which take days, so request them first. Date formats vary by phone language, so check a few by hand.

## Photos

Prefer an export that keeps originals and dates: Google Takeout, `osxphotos` for Apple Photos, or a plain folder. **Ask about shared albums**, where the best pictures of the people making them usually are, and ask friends and family for theirs.

```bash
images.py photos ~/Downloads/album work/photos
images.py attachments raw/messages.json work/sent --ids work/chosen_ids.json
images.py sheet out/contact.jpg work/photos/*.jpg      # then look at it
```

Phones store many photos sideways with a tag saying which way is up. Common converters drop that tag, which on one project left about 100 photos rotated. `images.py` applies it. Still look at the sheet: old scans and screenshots have no tag to read.

If the only route is a signed-in browser, ask first, use a copy of the profile, never save cookies, and expect it to be fragile.

## Everything else

- **Email:** search both directions and old addresses. Notes from family and friends around big days are often the best finds.
- **Songs:** `songs.py` finds music links. Keep the messages around each one, because the reply is usually better than the song.
- **Voice notes and voicemail:** save originals first. Transcribe with a local tool if you can, mark uncertain words, and have a person check it.
- **Paper:** scan flat at 300 dpi or more, or 600 for small things. Keep edges, folds and stains. A ticket stub shown as an object beats its transcription.
- **Journals and notes:** the maker's own words are theirs to offer. Show them each excerpt you'd like to use.
- **Numbers:** counts, gaps, busiest days and first uses of a word can suggest structure or become a piece of their own. Verify any number you print.
