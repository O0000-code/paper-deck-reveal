# -*- coding: utf-8 -*-
"""
insert_notes.py — insert a markdown speaker script into a deck's speaker notes,
one slide at a time.

Only the spoken body goes into the notes: '### PNN · title' heading lines are
dropped, 〔...〕 stage directions are stripped, and **bold** markers become real
bold runs. A hard assertion (segments == slides) blocks a misaligned script
BEFORE saving, so you never silently shift every page's notes by one.

WHY this exists: the speaker reads the notes aloud. Headings and stage cues are
scaffolding — leaving them in turns the notes into noise. CJK fonts are written
via the same a:latin/a:ea/a:cs trick as deck_kit, or Chinese notes fall back to
the wrong font.

Usage:
    python3 insert_notes.py \
        --md   speech.md \
        --src  deck_v2.1.pptx \
        --out  deck_v2.1_with_notes.pptx \
        [--font "Noto Sans SC"] [--size 13]

The script writes to --out and never touches --src (non-destructive: the user's
working file stays intact). The markdown is split on lines that are exactly '---';
each chunk that contains a '### ' heading becomes one slide's notes, in order.
"""
import re
import argparse
from pptx import Presentation
from pptx.util import Pt
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml


def parse_args():
    ap = argparse.ArgumentParser(description="Insert a markdown script into deck speaker notes.")
    ap.add_argument("--md", required=True, help="markdown speaker script (--- splits pages)")
    ap.add_argument("--src", required=True, help="source .pptx (left untouched)")
    ap.add_argument("--out", required=True, help="output .pptx with notes")
    ap.add_argument("--font", default="Noto Sans SC", help="notes font (default: Noto Sans SC)")
    ap.add_argument("--size", type=int, default=13, help="notes font size pt (default: 13)")
    return ap.parse_args()


def load_sections(md_path):
    """Split the script on standalone '---' lines; keep only chunks with a '###'
    heading; strip the heading line and all 〔...〕 directions. Returns a list of
    spoken-body strings, one per slide.
    """
    raw = open(md_path, encoding="utf-8").read()
    chunks = re.split(r'\n---\n', raw)
    sections = []
    for ch in chunks:
        lines = ch.strip().split("\n")
        # A chunk without a '### ' heading is the preface / front-matter — skip it.
        if not any(l.lstrip().startswith("### ") for l in lines):
            continue
        body_lines = [l for l in lines if not l.lstrip().startswith("### ")]
        body = "\n".join(body_lines).strip()
        body = re.sub(r'〔[^〕]*〕', '', body)        # drop all 〔...〕 stage directions
        body = re.sub(r'[ \t]+\n', '\n', body).strip()
        if body:
            sections.append(body)
    return sections


def set_ea(run, name):
    """Write a:latin / a:ea / a:cs typefaces (CJK fix — identical to deck_kit)."""
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(
                '<a:%s xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'
                % tag.split(":")[1]
            )
            rPr.append(el)
        el.set("typeface", name)


def main():
    args = parse_args()
    sections = load_sections(args.md)
    print("Parsed script segments:", len(sections))

    prs = Presentation(args.src)
    nslides = len(prs.slides._sldIdLst)
    print("Slides in deck:", nslides)
    # Hard gate: a mismatch means the script and deck have diverged. Stop now,
    # before saving, rather than shift every page's notes silently.
    assert len(sections) == nslides, \
        "Segment count != slide count — stopping (would misalign notes)."

    for i, (slide, body) in enumerate(zip(prs.slides, sections), 1):
        notes = slide.notes_slide
        tf = notes.notes_text_frame
        tf.clear()
        # Split the spoken body into paragraphs on blank lines (\n\n) so multiple
        # spoken passages don't run together as one soft-wrapped block. Each
        # paragraph then gets its **bold** runs. The first paragraph reuses the
        # frame's empty paragraph; the rest are appended.
        paragraphs = [seg.strip() for seg in re.split(r'\n\s*\n', body) if seg.strip()]
        for pi, para_text in enumerate(paragraphs):
            p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
            # Split on **bold** -> alternating plain/bold segments (odd index = bold).
            parts = re.split(r'\*\*(.+?)\*\*', para_text)
            for idx, seg in enumerate(parts):
                if seg == "":
                    continue
                r = p.add_run()
                r.text = seg
                r.font.size = Pt(args.size)
                r.font.bold = (idx % 2 == 1)
                r.font.name = args.font
                set_ea(r, args.font)

    prs.save(args.out)
    print("Saved:", args.out)

    # Spot-check a few pages' notes.
    chk = Presentation(args.out)
    slides = list(chk.slides)
    for n in (1, max(1, nslides // 2), nslides):
        text = slides[n - 1].notes_slide.notes_text_frame.text
        print("---- notes P%d ----" % n, text[:90])


if __name__ == "__main__":
    main()
