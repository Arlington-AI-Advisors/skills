#!/usr/bin/env python3
"""Convert an RGB PDF to PDF/X-3:2002 in CMYK, for printers that ask for it. Needs Ghostscript.

  pdfx.py in.pdf out.pdf --title "Our book" --bleed 0.125 --binding left    book pages: page 1 is a right-hand page,
                                                                           and there is no bleed at the binding
  pdfx.py cover.pdf out.pdf --title "Our book" --bleed 0.125               bleed on all four sides (covers, cards, posters)

Many printers want a plain RGB or CMYK PDF instead: check first. Pages with transparency are flattened to images
of about 720 ppi, so a long photo book takes several minutes and can reach hundreds of megabytes. Keep the RGB file."""
import argparse, os, re, subprocess, sys, tempfile
from pathlib import Path
import pymupdf
from common import find_gs

DEF = """%!
% Marks the output as PDF/X-3:2002 and attaches the CMYK output intent.
[ /GTS_PDFXVersion (PDF/X-3:2002) /Title TITLE /Trapped /False /DOCINFO pdfmark
[ /_objdef {icc} /type /stream /OBJ pdfmark
[ {icc} << /N 4 >> /PUT pdfmark
[ {icc} (ICCPATH) (r) file /PUT pdfmark
[ /_objdef {intent} /type /dict /OBJ pdfmark
[ {intent} << /Type /OutputIntent /S /GTS_PDFX /OutputCondition (U.S. Web Coated SWOP) /Info (none)
  /OutputConditionIdentifier (CGATS TR001) /RegistryName (http://www.color.org) /DestOutputProfile {icc} >> /PUT pdfmark
[ {Catalog} << /OutputIntents [ {intent} ] >> /PUT pdfmark
"""

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("src"); p.add_argument("out")
p.add_argument("--title", default="Untitled")
p.add_argument("--bleed", type=float, required=True, help="inches included in the page size on each bleeding edge; 0 for none")
p.add_argument("--binding", choices=["none", "left"], default="none")
p.add_argument("--icc", help="the printer's CMYK profile, if they supply one")
a = p.parse_args()
icc = Path(a.icc).expanduser().resolve() if a.icc else None
gs = find_gs()
if not gs:
    sys.exit("Ghostscript not found. macOS: brew install ghostscript. Or set GS=/path/to/gs.")
if not icc:                                        # look where Ghostscript itself looks
    help_text = subprocess.run([gs, "-h"], capture_output=True, text=True, errors="replace").stdout
    bases = [Path(x) for x in re.findall(r"[^\s:;]+ghostscript[^\s:;]*", help_text) if not x.startswith("%rom%")]
    real = Path(os.path.realpath(gs)).parent.parent
    hits = [f for b in bases for f in (b / "default_cmyk.icc", b.parent / "iccprofiles/default_cmyk.icc") if f.is_file()]
    hits += list(real.glob("share/ghostscript/**/default_cmyk.icc")) + list(real.glob("iccprofiles/default_cmyk.icc"))
    icc = hits[0].resolve() if hits else "%rom%iccprofiles/default_cmyk.icc"
hexed = "<" + ("\ufeff" + a.title).encode("utf-16-be").hex() + ">"
B, book, out = a.bleed * 72, a.binding == "left", Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    ps = Path(tmp, "pdfx.ps")
    ps.write_text(DEF.replace("TITLE", hexed).replace("ICCPATH", str(icc).replace("\\", "/")), encoding="latin-1")
    d = pymupdf.open(a.src)
    n = len(d)
    for i, pg in enumerate(d):
        r = pg.rect
        left, right = (0 if book and i % 2 == 0 else B), (0 if book and i % 2 else B)
        pg.set_bleedbox(r)
        pg.set_trimbox(pymupdf.Rect(left, B, r.x1 - right, r.y1 - B))
    boxed = Path(tmp, "boxed.pdf")
    d.save(boxed, garbage=1)
    print(f"Converting {n} page(s)...", flush=True)
    r = subprocess.run([gs, "-q", "-dPDFX=3", "-dBATCH", "-dNOPAUSE", f"--permit-file-read={icc}", "-sDEVICE=pdfwrite",
                        "-dCompatibilityLevel=1.3", "-sColorConversionStrategy=CMYK", "-sProcessColorModel=DeviceCMYK",
                        "-dPDFSETTINGS=/prepress", "-dDownsampleColorImages=false", "-dAutoFilterColorImages=false",
                        "-dColorImageFilter=/DCTEncode", "-dJPEGQ=95", f"-sOutputFile={out}", str(ps), str(boxed)],
                       capture_output=True, text=True, errors="replace")
    if r.returncode or not out.exists():
        sys.exit(f"Ghostscript failed:\n{(r.stdout + r.stderr)[-2000:]}")
x = pymupdf.open(out)
info = x.xref_get_key(-1, "Info")
meta = x.xref_object(int(info[1].split()[0])) if info[0] == "xref" else ""
tests = {"page count": len(x) == n, "PDF 1.3": x.metadata["format"] == "PDF 1.3", "PDF/X-3 label": "PDF/X-3:2002" in meta,
         "output intent": "OutputIntents" in x.xref_object(x.pdf_catalog()), "trim box": B == 0 or all(q.trimbox != q.mediabox for q in x)}
print(f"{out}: {len(x)} page(s), {out.stat().st_size / 1e6:.0f} MB")
for t, good in tests.items():
    print("ok   " if good else "FAIL ", t)
sys.exit(0 if all(tests.values()) else 1)
