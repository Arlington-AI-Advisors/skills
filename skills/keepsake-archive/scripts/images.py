#!/usr/bin/env python3
"""Convert photos so they print correctly: upright (EXIF rotation applied), sRGB, plain JPEG. Then LOOK at contact sheets.

  images.py photos SRC_DIR OUT_DIR [--max 3600]            a folder of photos, searched recursively -> OUT_DIR/index.json
  images.py attachments messages.json OUT_DIR [--ids ids.json] [--max 1600]
                                                           files sent in a thread; ids.json is a list of message ids
  images.py sheet OUT.jpg FILE [FILE ...]                  labelled contact sheet(s)

Originals are never changed. Videos are listed as skipped; PDFs become a picture of their first page."""
import argparse, hashlib, io, json, math, os, re, sys
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageCms, ImageDraw, ImageOps
from common import load, save
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    print("warning: pillow-heif is missing, so HEIC photos will fail", file=sys.stderr)

PHOTO = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff", ".gif", ".avif"}


def convert(src, dst, limit, quality):
    raw = Image.open(src)
    exif = raw.getexif()
    icc = raw.info.get("icc_profile")
    im = ImageOps.exif_transpose(raw)              # without this, iPhone photos print sideways
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(bg, im).convert("RGB")
    elif icc and im.mode in ("RGB", "CMYK", "L"):
        try:                                       # Display P3 etc. -> sRGB
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                           ImageCms.createProfile("sRGB"), outputMode="RGB")
        except ImageCms.PyCMSError:
            pass
    im = im.convert("RGB")
    im.thumbnail((limit, limit), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=quality)          # baseline, no EXIF: nothing left to rotate it again
    return im.size, exif


def taken(exif, src):
    ifd = exif.get_ifd(0x8769)
    s, off = ifd.get(0x9003) or exif.get(0x0132), ifd.get(0x9011) or ""
    try:
        t = datetime.strptime(str(s).strip("\x00 "), "%Y:%m:%d %H:%M:%S").isoformat()
        return t + (off if re.fullmatch(r"[+-]\d\d:\d\d", str(off)) else ""), True
    except ValueError:
        pass
    for side in (Path(f"{src}.json"), Path(f"{src}.supplemental-metadata.json")):     # Google Takeout sidecars
        if side.exists():
            stamp = json.loads(side.read_text(encoding="utf-8")).get("photoTakenTime", {}).get("timestamp")
            if stamp:
                return datetime.fromtimestamp(int(stamp), tz=timezone.utc).isoformat(), True
    return datetime.fromtimestamp(os.path.getmtime(src)).isoformat(timespec="seconds"), False


def cmd_attachments(a):
    want = set(load(a.ids)) if a.ids else None
    rows, missing = [], []
    for m in load(a.messages):
        if want is not None and m["id"] not in want:
            continue
        for n, at in enumerate(m.get("attachments", [])):
            name, mime = at.get("name") or "file", at.get("mime") or ""
            src = Path(os.path.expanduser(at.get("file") or ""))
            ext = (src.suffix or Path(name).suffix).lower()
            row = {"msg": m["id"], "name": name, "source": str(src)}
            dst = Path(a.out, f"{m['id']}_{n}.jpg")
            if mime.startswith("video") or ext in (".mov", ".mp4", ".m4v"):
                row["kind"] = "video"
            elif mime.startswith("audio") or ext in (".caf", ".m4a", ".amr"):
                row["kind"] = "audio"
            elif not src.is_file():
                missing.append(f"message {m['id']}: {name}")
                continue
            elif ext in PHOTO or ext == ".pdf":
                try:
                    if ext == ".pdf":
                        import pymupdf
                        pix = pymupdf.open(src)[0].get_pixmap(dpi=200)
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(dst, quality=88)
                    else:
                        convert(src, dst, a.max or 1600, 86)
                except Exception as e:
                    missing.append(f"message {m['id']}: {name} ({e})")
                    continue
                row.update(kind="pdf" if ext == ".pdf" else "image", img=str(dst))
            else:
                row["kind"] = "file"
            rows.append(row)
    save(Path(a.out, "index.json"), rows)
    print(f"{sum('img' in r for r in rows)} converted, {sum(r['kind'] == 'video' for r in rows)} videos skipped, {len(missing)} missing -> {a.out}/index.json")
    for m in missing[:40]:
        print("  missing:", m)
    if missing:
        print("Missing files are usually still in iCloud: open that part of the thread in Messages to download them, then rerun.")


def cmd_photos(a):
    rows, guessed = [], 0
    for src in sorted(Path(a.src).expanduser().rglob("*")):
        if src.suffix.lower() not in PHOTO or not src.is_file():
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", src.stem.lower()).strip("-")[:40] or "photo"
        dst = Path(a.out, f"{slug}-{hashlib.md5(str(src.resolve()).encode()).hexdigest()[:5]}.jpg")
        try:
            (w, h), exif = convert(src, dst, a.max or 3600, 92)
        except Exception as e:
            print("  skipped", src.name, e)
            continue
        ts, sure = taken(exif, src)
        guessed += not sure
        rows.append({"img": str(dst), "ts": ts, "ts_is_guess": not sure, "w": w, "h": h, "album": src.parent.name, "source": str(src)})
    rows.sort(key=lambda r: r["ts"])
    save(Path(a.out, "index.json"), rows)
    print(f"{len(rows)} photos -> {a.out}/index.json")
    if guessed:
        print(f"{guessed} have no capture date; ts is only the file's date (ts_is_guess). Do not print those dates without checking.")


def cmd_sheet(a):
    files, cell, cols, per = a.files, 230, 8, 64
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    for s in range(0, len(files), per):
        chunk = files[s:s + per]
        sheet = Image.new("RGB", (cols * cell, math.ceil(len(chunk) / cols) * (cell + 18)), "#444")
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(chunk):
            im = Image.open(f).convert("RGB"); im.thumbnail((cell - 8, cell - 8))
            x, y = (i % cols) * cell, (i // cols) * (cell + 18)
            sheet.paste(im, (x + (cell - im.width) // 2, y + (cell - im.height) // 2))
            d.text((x + 5, y + cell), Path(f).stem[-34:], fill="white")
        name = out if len(files) <= per else out.with_name(f"{out.stem}_{s // per + 1:02d}{out.suffix}")
        sheet.save(name, quality=82)
        print(name)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
q = sub.add_parser("photos"); q.add_argument("src"); q.add_argument("out"); q.add_argument("--max", type=int)
q = sub.add_parser("attachments"); q.add_argument("messages"); q.add_argument("out"); q.add_argument("--ids"); q.add_argument("--max", type=int)
q = sub.add_parser("sheet"); q.add_argument("out"); q.add_argument("files", nargs="+")
a = p.parse_args()
{"attachments": cmd_attachments, "photos": cmd_photos, "sheet": cmd_sheet}[a.cmd](a)
