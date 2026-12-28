#!/usr/bin/env python3
"""Make and check PDFs, whatever the design. Sizes are in inches.

  pdf.py print page.html out.pdf --size 8 10 [--even]   print HTML with headless Chrome at an exact page size
  pdf.py check out.pdf [--size 8 10] [--min-ppi 200] [--min-fill 0.4] [--top 0.9 --bottom 0.9]
                                                        page sizes, nearly empty pages, low-resolution images, fonts
  pdf.py markers out.pdf                                {"name": page} for every §name§ hidden in the HTML
  pdf.py sheet out.pdf OUT_DIR [--single] [--per 6] [--dpi 45]
                                                        contact sheets: facing pages, or single pages/cards
  pdf.py page out.pdf N OUT.jpg [--dpi 150]             one page, to look at closely"""
import argparse, json, os, platform, re, subprocess, sys, tempfile
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw
from common import find_chrome


def cmd_print(a):
    chrome = find_chrome()
    if not chrome:
        sys.exit("No Chrome or Chromium found. Install one, or set CHROME=/path/to/binary.")
    src, out = Path(a.html).resolve(), Path(a.pdf).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:         # a throwaway browser profile, never the user's own
        raw = Path(tmp, "raw.pdf")
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-pdf-header-footer", "--allow-file-access-from-files",
               f"--user-data-dir={tmp}/profile", "--virtual-time-budget=45000", f"--print-to-pdf={raw}", src.as_uri()]
        if platform.system() == "Linux" and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=900)
        if not raw.exists():
            sys.exit(f"Chrome could not print {src.name}. Usual causes: huge or non-sRGB images, or thousands of emoji; "
                     f"see references/making-it.md.\n{r.stderr[-1200:]}")
        d, final = pymupdf.open(raw), pymupdf.open()
        W, H = (x * 72 for x in a.size)
        if abs(d[0].rect.width - W) > 3 or abs(d[0].rect.height - H) > 3:
            sys.exit(f"Chrome printed {d[0].rect.width / 72:.3f} x {d[0].rect.height / 72:.3f} in, not {a.size}. "
                     f"Put @page {{ size: {a.size[0]}in {a.size[1]}in }} in the CSS.")
        for i in range(len(d)):                    # Chrome rounds page sizes; printers check them exactly
            pg = final.new_page(width=W, height=H)
            pg.show_pdf_page(pg.rect, d, i, keep_proportion=False)
        if a.even and len(final) % 2:
            final.new_page(width=W, height=H)
        final.save(out, garbage=3, deflate=True)
        print(f"{out}: {len(final)} pages, {a.size[0]} x {a.size[1]} in")


def fill(p, top, bottom):
    """How far down the content area the lowest thing on the page reaches, 0 to 1."""
    H = p.rect.height
    t, b = top * 72, H - bottom * 72
    ys = [x[3] for x in p.get_text("blocks") if x[1] < b and x[3] > t and not re.fullmatch(r"\s*(§[\w-]+§\s*)+", x[4])]
    ys += [im["bbox"][3] for im in p.get_image_info()]
    for d in p.get_drawings():
        f, r = d.get("fill"), d["rect"]
        white = f and min(f) > 0.985 and not d.get("color")
        if r.height > H * 0.9:
            if f and not white:
                return 1.0                         # a page of solid color is full on purpose
        elif not white:
            ys.append(r.y1)
    return max(0, (min(max(ys), b) - t) / (b - t)) if ys else 0.0


def cmd_check(a):
    d, bad = pymupdf.open(a.pdf), 0
    sizes = {(round(p.rect.width / 72, 3), round(p.rect.height / 72, 3)) for p in d}
    print(f"{len(d)} pages, sizes in inches: {sorted(sizes)}")
    if a.size and any(abs(w - a.size[0]) > .008 or abs(h - a.size[1]) > .008 for w, h in sizes):
        print(f"FAIL  not every page is {a.size[0]} x {a.size[1]}"); bad += 1
    loose = set()
    for i, p in enumerate(d, 1):
        f = fill(p, a.top, a.bottom)
        if f < a.min_fill:
            print(f"LOOK  page {i} is {f:.0%} full")
        for im in p.get_image_info():
            w = (im["bbox"][2] - im["bbox"][0]) / 72
            if w > 1 and im["width"] / w < a.min_ppi:
                print(f"LOOK  page {i}: an image {w:.1f} in wide prints at {im['width'] / w:.0f} ppi")
        loose |= {x[3] for x in p.get_fonts(full=True) if x[1] == "n/a" and x[2] != "Type3"}
    for x in sorted(loose):
        print(f"FAIL  font not embedded: {x}"); bad += 1
    print("Checked. These numbers cannot see a bad crop or an odd page: look at the contact sheets too.")
    sys.exit(1 if bad else 0)


def cmd_markers(a):
    out = {}
    for i, p in enumerate(pymupdf.open(a.pdf), 1):
        for k in re.findall(r"§([\w-]+)§", p.get_text()):
            out.setdefault(k, i)
    print(json.dumps(out, indent=1))


def pic(p, dpi):
    x = p.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (x.width, x.height), x.samples)


def cmd_sheet(a):
    d, out = pymupdf.open(a.pdf), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pages = list(range(len(d))) if a.single else [None, *range(len(d))]       # page 1 of a book is a right-hand page
    n = 1 if a.single else 2
    groups = [pages[i:i + n] for i in range(0, len(pages), n)]
    ims = [pic(p, a.dpi) for p in d]
    w, h = max(i.width for i in ims), max(i.height for i in ims)
    cols = min(3 * (2 if a.single else 1), a.per)
    for s in range(0, len(groups), a.per):
        chunk = groups[s:s + a.per]
        sheet = Image.new("RGB", (cols * (n * w + 16), -(-len(chunk) // cols) * (h + 28)), "#777")
        dr = ImageDraw.Draw(sheet)
        for k, g in enumerate(chunk):
            x, y = (k % cols) * (n * w + 16) + 8, (k // cols) * (h + 28) + 20
            for j, i in enumerate(g):
                if i is not None:
                    sheet.paste(ims[i], (x + j * w, y))
                    dr.text((x + j * w + 4, y - 14), f"p. {i + 1}", fill="white")
        name = out / f"sheet_{s // a.per + 1:03d}.jpg"
        sheet.save(name, quality=82)
        print(name)


def cmd_page(a):
    d = pymupdf.open(a.pdf)
    if not 1 <= a.n <= len(d):
        sys.exit(f"The PDF has {len(d)} pages.")
    pic(d[a.n - 1], a.dpi).save(a.out, quality=88)
    print(a.out)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
q = sub.add_parser("print"); q.add_argument("html"); q.add_argument("pdf"); q.add_argument("--size", type=float, nargs=2, required=True); q.add_argument("--even", action="store_true")
q = sub.add_parser("check"); q.add_argument("pdf"); q.add_argument("--size", type=float, nargs=2); q.add_argument("--min-ppi", type=float, default=200)
q.add_argument("--min-fill", type=float, default=0.4); q.add_argument("--top", type=float, default=0.9); q.add_argument("--bottom", type=float, default=0.9)
q = sub.add_parser("markers"); q.add_argument("pdf")
q = sub.add_parser("sheet"); q.add_argument("pdf"); q.add_argument("out"); q.add_argument("--single", action="store_true"); q.add_argument("--per", type=int, default=6); q.add_argument("--dpi", type=int, default=45)
q = sub.add_parser("page"); q.add_argument("pdf"); q.add_argument("n", type=int); q.add_argument("out"); q.add_argument("--dpi", type=int, default=150)
a = p.parse_args()
globals()["cmd_" + a.cmd](a)
