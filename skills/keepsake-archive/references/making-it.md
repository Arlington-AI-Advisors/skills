# Making it: layout, checks and production

## Contents
- Choose the output first
- Building pages with HTML
- Problems worth knowing about
- Checking
- Printers and files
- One worked example
- Handing over

## Choose the output first

Before layout, get the current spec from the printer or for the paper you'll use: trim size, bleed, safe area, page count limits and multiples, color, file format, whether covers are separate, turnaround, returns. Specs, prices and sales change, so look them up instead of trusting any number in this file. Use any tool that fits: HTML and Chrome, InDesign, Typst, LaTeX, Affinity, Figma, or a printer's own editor for a simple photo book.

## Building pages with HTML

HTML and CSS printed by headless Chrome suits long, data-driven pieces: real text, full control, and rebuildable after every edit.

```css
@page { size: 6in 9in; margin: .7in; }       /* add bleed to the size if the printer wants it included */
@page bleed { margin: 0; }                   /* then: .full { page: bleed; break-before: page; } */
html { print-color-adjust: exact; -webkit-print-color-adjust: exact; }
```

```bash
pdf.py print work/index.html out/book.pdf --size 6 9 --even
pdf.py sheet out/book.pdf out/sheets          # --single for cards and posters
```

Keep content (selections, captions) separate from layout code, so the maker's edits don't fight the design. Download fonts and use static files, not variable ones, and check that the license allows print.

**Layout that depends on page numbers** (a contents page, openers on right-hand pages, no stranded endings) can't be done in CSS alone. Build, measure and rebuild:

1. Hide a tiny transparent `§name§` at each point you care about.
2. Print, then run `pdf.py markers` to see which page each landed on, and `pdf.py check` for sparse pages.
3. Feed that back: add a quote or photo page to shift an opener, tighten or loosen a stretch slightly, fill in page numbers.
4. Repeat until nothing changes. Stop if it alternates between two states, and fix that spot by hand.

Adjust spacing and size before adding or cutting content. Extra items added to fill a page usually push a new gap somewhere else.

## Problems worth knowing about

- **Chrome fails to print** a big book: usually very large images, unusual color profiles, or thousands of color emoji. Use sRGB JPEGs no larger than needed, and turn emoji walls into images.
- **A label separates from its item** at a page break: put a tall unbreakable block with an equal negative bottom margin at the start of the item, so label and first lines move together.
- **Long blocks:** `break-inside: avoid` on something taller than a page leaves a large gap. Allow very long messages to split.
- **Overhanging details**, such as reaction badges at a bubble's corner, get cut off at the top of a page or attach to the wrong thing. Anchor them to the bubble instead of the row, and reserve padding for the overhang.
- **Photo grids:** choose rows so that heights match and widths fill the measure, using each photo's real proportions, instead of cropping to equal boxes.
- **Names and titles vary in length.** Test the longest.
- **Emoji** look different on each system. Fix the look by rendering on one machine.

## Checking

Run `pdf.py check` after every change, and look at every page before calling it done. Go through the contact sheets, then view anything with a face, a crop or small type at larger size. Look for:

- people cut out of crops, rotated photos, duplicates
- pages that look unfinished; items split awkwardly
- text near the trim, or lost in the binding
- the wrong voice on the wrong side or in the wrong color
- quotes, names, dates and page numbers that don't match

Then print a few pages at real size, even on a home printer. Have the maker page through all of it, and someone else too if it isn't a secret.

## Printers and files

- Photos want about 300 pixels per printed inch. 200 is usually acceptable, and small old photos look better printed small.
- Bright screen colors, blue especially, get duller in ink. Order a proof or one copy first if the budget and date allow.
- Many printers accept an ordinary PDF. Convert to PDF/X or CMYK only if asked: `pdfx.py in.pdf out.pdf --title "..." --bleed 0.125 --binding left`. Keep the RGB version.
- Spine width depends on the final page count and paper. Get it from the printer's calculator last, and again if the count changes.
- Online previews are often low resolution on purpose. Judge sharpness from your own file at 200%.
- Leave slack before the date. Printing plus shipping often takes two to three weeks, and more in December.
- Upload the file as private or unlisted, with no public store listing.

## One worked example

One finished project, for a sense of scale and because its production details took effort to find out. **It isn't a template.** The right size, look, structure and printer for another project will differ.

A partner's anniversary gift: about 140 artifacts in 160 pages, 12 × 12 in, cloth hardcover with a printed jacket, one copy, printed by Blurb in late 2026. It was organized by chapters of the relationship and labelled like a museum catalog, with texts drawn as chat bubbles. Several cover concepts were tried, and the pick was a grid with one dot per day, sized by messages sent.

What it took: one to two days of agent time and about ten rounds of feedback. The first draft was called plain. Reference images changed that. The biggest repairs were near-empty pages, about 100 rotated photos, and adding the reactions, which had been left out.

Blurb's requirements at the time, for a Large Square book made with its PDF uploader (check them again):

- pages 11.875 × 12.0 in with 0.125 in bleed on top, bottom and outer edge only; page 1 on the right; an even count
- jacket as one flat sheet, 33.0 × 12.25 in at 160 pages, with 3.792 in flaps and a 0.75 in spine
- separate PDF/X-3:2002 files for cover and pages
- cost about $185 to $190 before shipping and frequent 40 to 50% sales; reprints for printing defects, but not for problems in the file

## Handing over

Give the maker the final files, an editable or RGB version, and short instructions: what to choose when ordering, in what order to upload, what the preview will and won't show. Ordering and paying are theirs to do.

Once they have the finished thing and agree, delete raw exports, converted leftovers and any browser profile copy. Keep the final files and the source needed for a reprint, note that the source still holds private messages, and remind them to turn off any system access they granted.
