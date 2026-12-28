---
name: keepsake-archive
description: Turn the real artifacts of a relationship (texts, group chats, emails, letters, photos, songs, voice notes, journals, documents) into a designed keepsake such as a printed book, zine, card box, poster, newspaper, calendar or private web page. Works for a partner, friend, parent, child, family, group chat, team, or someone who has died. Use whenever someone wants to make a scrapbook, photo book, memory book, "book of our texts", anniversary, wedding, birthday, farewell or memorial gift, or anything built from their own messages and photos, even if they only say "I want to make something for..." and have not picked a format.
compatibility: Needs an agent that can run shell commands and read local files, with Python 3.9+. Chrome is used for HTML to PDF. iMessage export needs a Mac with Full Disk Access, or an iPhone backup. Other sources work on any system.
---

# Keepsake archive

Help someone turn what they already have (messages, photos, songs, notes) into an object worth keeping.

The core idea: **an archive, not a memoir.** The real artifacts do the talking. The maker chooses, orders, labels and designs. You don't write their feelings for them, because a real "home by 6, do we need lemons" is more moving than any paragraph about love.

Everything else is open: who it's for, what form it takes, how it's organized, how it looks. **Two people using this skill should end up with things that look nothing alike.** If a choice would suit any couple, family or group equally well, it isn't finished. Go back to the material and find what is particular to these people.

## How to work

The order matters more than the details. Show something at each step and let the person react, because they know things the data doesn't.

1. **Find out what this is.** Ask only what you can't work out: who it's for and who will see it, the occasion and deadline, where the material lives, and anything to leave out. Ask what they'd love to find in it. If the form is undecided, suggest two or three that suit the material, the budget and the date. → `references/shapes.md`
2. **Agree on privacy.** See below. Do this before you open anything.
3. **Gather, then look.** Pull everything into simple local files, and read a good amount of it before deciding anything. The structure and the look should come out of what you find. → `references/gathering.md`
4. **Curate.** Most of the value is made here. → `references/curating.md`
5. **Find a design direction.** Offer two or three that are truly different, each based on something in the material, as quick samples of the same real content. Let the person pick or mix. → `references/design.md`
6. **Make a small real piece first**: a few pages, one card, a corner of the poster. Fix the direction while it's cheap, then build the rest.
7. **Check it by eye**, every page or piece, then produce the final files for that printer or medium. → `references/making-it.md`
8. **Hand over and clean up.** Explain how to order, print or share it. When they have the finished thing and say yes, delete the raw exports.

A long project is a few rounds of feedback, not one big delivery. Expect the first full draft to be too plain, too full, or both.

## Privacy

This is among the most private material a person has, and much of it was written by someone who doesn't know this is happening.

- Keep it on their machine. Don't send messages, photos or names to web services. Search the web only for generic things, such as printer specs. If looking up song titles or using a cloud service would send something out, say what, and ask.
- Read sources without changing them. Work on copies.
- If you, the agent, run on a hosted model, whatever you read is sent to that provider. Tell the person plainly, so they can choose what you open.
- Leave out by default: addresses, codes, health and money details, intimate content, other people's secrets, and arguments. List what you held back in general terms so they can overrule you.
- A surprise gift should stay a surprise. Mind shared albums, shared computers, order emails and the name on the parcel.
- If several people's words appear and more than one person will get a copy, ask whether the others should have a say.

## What makes these work

Learned from making one and seeing what landed. Treat these as strong defaults and break them when you have a reason.

- **Quote exactly.** Typos, punctuation and emoji are the voice. Pull text from the source by ID instead of retyping it, and check every large quotation against the original.
- **Give each artifact its context.** One neutral line about what was going on. Without it, a text is only a text. State facts and don't explain why it's sweet.
- **Mix the scales.** Tiny daily exchanges beside the big moments. The errands, running jokes and private words are what nobody else's version could contain.
- **Keep the small signals.** Reactions, timestamps, a photo sent mid-conversation, the reply a song got. Leaving out reactions made whole threads feel flat.
- **Less, better.** Cut anything the recipient would skim. Leave room around what stays.
- **Design early, from something specific.** Plain-but-correct reads as low effort. A strong direction should come from these people, not from a template or from "elegant scrapbook".
- **Look with your eyes.** Crops that cut people out, sideways photos and near-empty pages all passed automatic checks.

## What tends to go wrong

- Narrating the relationship, or labels that gush.
- Everything in date order because dates are easy. Time is one possible structure among many.
- Using only the milestones, which makes it anyone's story.
- Copying the example in `references/making-it.md` as if it were the assignment. It records one project's production details.
- Picking a printer after the design is done. Size, bleed, page count and file type shape the layout, so get the spec first.
- Fixing one page and shipping without checking the pages after it.

## Tools

`scripts/` handles technical chores that are easy to get subtly wrong. The tools have no opinion about design. Use the ones that help, or write your own. Run any of them with `--help`.

```bash
python3 -m venv .venv && .venv/bin/pip install -r <skill>/scripts/requirements.txt
.venv/bin/python <skill>/scripts/doctor.py      # what this machine can do
```

| Script | What it does |
|---|---|
| `export_imessage.py` | Lists chats; exports one person or a group to JSON, with reactions attached to their messages |
| `images.py` | Makes photos upright, sRGB and print-safe; converts files sent in a thread; draws contact sheets |
| `songs.py` | Finds music links in the messages and looks up titles and covers (uses the network) |
| `pdf.py` | HTML to PDF at an exact size; finds sparse pages, low-resolution images and missing fonts; contact sheets |
| `pdfx.py` | RGB PDF to PDF/X-3 CMYK, for printers that require it |

Keep the work in a private folder outside any synced or public repository: `raw/` for exports, `work/` for selections and layout, `out/` for finished files.
