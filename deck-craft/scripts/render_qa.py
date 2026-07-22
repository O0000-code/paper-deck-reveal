#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_qa.py — the QA render loop: pptx -> pdf -> per-page png -> one overview grid.

python-pptx is invisible; the deck's real quality (alignment, optical weight,
overflow, CJK fallback, line-breaks) only shows up when rendered. This script
renders a deck and stitches an overview so you can eyeball every page on one
screen, then iterate. ALWAYS look at the rendered output before drawing
conclusions — never iterate on an imagined result.

Two macOS / zsh pitfalls this script is built to avoid:
  1. macOS has no `timeout`. We call soffice directly (no `timeout 120 ...`).
     If you want a timeout, `brew install coreutils` and use `gtimeout`.
  2. zsh aborts a whole `&&` chain on an empty glob ("no matches found: *.png").
     We therefore (a) run render and montage as SEPARATE Python steps, and
     (b) build PNG filenames explicitly with range(), never a bare `*` glob.

Usage:
    python3 render_qa.py deck.pptx [--outdir /tmp/qa] [--dpi 88] [--cols 4]
                                   [--montage] [--pages 9 11 16]

Steps run in order:
  - convert pptx -> pdf via LibreOffice headless (soffice)
  - convert pdf -> per-page PNG via pdftoppm (named s-01.png, s-02.png, ...)
  - build /tmp/qa/overview.png (grid of all pages)  unless --no-overview
  - optionally build a tall montage of selected --pages for detail review

Requires: soffice (LibreOffice), pdftoppm (poppler), Pillow.
"""
import argparse
import os
import shutil
import subprocess
import sys


def sh(cmd):
    """Run a command, return (rc, stdout, stderr). No timeout (macOS-safe)."""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode("utf-8", "ignore"), p.stderr.decode("utf-8", "ignore")


def find_soffice():
    for c in ("soffice", "libreoffice",
              "/Applications/LibreOffice.app/Contents/MacOS/soffice"):
        if shutil.which(c) or os.path.exists(c):
            return c
    return None


def render_pdf(pptx, outdir):
    """pptx -> pdf in outdir; returns the pdf path or None."""
    soffice = find_soffice()
    if not soffice:
        print("ERROR: soffice/LibreOffice not found. Install LibreOffice.", file=sys.stderr)
        return None
    rc, out, err = sh([soffice, "--headless", "--convert-to", "pdf",
                       "--outdir", outdir, pptx])
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(pptx))[0] + ".pdf")
    if rc != 0 or not os.path.exists(pdf):
        print("ERROR: pdf conversion failed.\n", out, err, file=sys.stderr)
        return None
    return pdf


def pdf_to_pngs(pdf, outdir, dpi):
    """pdf -> s-01.png, s-02.png, ... Returns the explicit list of png paths that
    actually exist (built via range(), never a glob)."""
    if not shutil.which("pdftoppm"):
        print("ERROR: pdftoppm not found. Install poppler (brew install poppler).",
              file=sys.stderr)
        return []
    prefix = os.path.join(outdir, "s")
    rc, out, err = sh(["pdftoppm", "-png", "-r", str(dpi), pdf, prefix])
    if rc != 0:
        print("ERROR: pdftoppm failed.\n", out, err, file=sys.stderr)
        return []
    # pdftoppm zero-pads to the page count's width; probe both 2- and N-digit names.
    pages = []
    for n in range(1, 1000):
        cand = None
        for pad in (2, 3, 1, 4):
            p = "%s-%0*d.png" % (prefix, pad, n)
            if os.path.exists(p):
                cand = p
                break
        if cand is None:
            if n == 1:
                continue
            break
        pages.append(cand)
    return pages


def overview(pngs, dest, cols):
    """Grid of all pages on one image."""
    from PIL import Image
    if not pngs:
        return
    ims = [Image.open(p) for p in pngs]
    cw = 300
    ch = int(300 * ims[0].height / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    grid = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        grid.paste(im.resize((cw, ch)), (c * cw, r * ch))
    grid.save(dest)
    print("OVERVIEW:", dest, "(%d pages)" % len(ims))


def montage(pngs, page_nums, dest):
    """Tall vertical montage of selected 1-based page numbers (detail review)."""
    from PIL import Image
    sel = [pngs[n - 1] for n in page_nums if 1 <= n <= len(pngs)]
    if not sel:
        return
    ims = [Image.open(p) for p in sel]
    w = max(i.width for i in ims)
    sc = [i.resize((w, int(i.height * w / i.width))) for i in ims]
    m = Image.new("RGB", (w, sum(i.height for i in sc)), (255, 255, 255))
    y = 0
    for i in sc:
        m.paste(i, (0, y))
        y += i.height
    m.save(dest)
    print("MONTAGE:", dest, page_nums)


def main():
    ap = argparse.ArgumentParser(description="Render a deck and build a QA overview.")
    ap.add_argument("pptx")
    ap.add_argument("--outdir", default="/tmp/qa")
    ap.add_argument("--dpi", type=int, default=88)
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--no-overview", action="store_true")
    ap.add_argument("--montage", action="store_true", help="build a detail montage of --pages")
    ap.add_argument("--pages", type=int, nargs="*", default=[], help="1-based pages for --montage")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    pdf = render_pdf(args.pptx, args.outdir)
    if not pdf:
        sys.exit(1)
    pngs = pdf_to_pngs(pdf, args.outdir, args.dpi)
    if not pngs:
        sys.exit(1)
    print("PNGs:", len(pngs), "->", args.outdir)

    if not args.no_overview:
        overview(pngs, os.path.join(args.outdir, "overview.png"), args.cols)
    if args.montage and args.pages:
        montage(pngs, args.pages, os.path.join(args.outdir, "montage.png"))


if __name__ == "__main__":
    main()
