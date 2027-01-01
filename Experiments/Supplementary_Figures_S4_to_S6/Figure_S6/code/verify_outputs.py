"""Compare what this folder just regenerated with what it originally shipped.

reference/ holds figures/ and outputs/ exactly as they were shipped. After
run_all.sh regenerates figures/ and outputs/, this script checks every file:

  PNG        pixel-identical (decoded RGBA arrays equal)
  CSV, JSON  byte-identical
  PDF        byte-identical, or else identical object by object after decompressing
             the streams, where the only tolerated differences are (a) /CreationDate
             and (b) the 'head' table timestamp and checksum of the embedded font
             subsets. (b) arises because the HelveticaNeue faces are extracted from the
             macOS system collection into .font_cache/ on first use, and fontTools stamps
             the extraction time into the font; nothing drawn depends on it.
  SVG        identical after removing the <dc:date> stamp and renaming matplotlib's
             per-run random element ids in order of appearance

It exits non-zero on any other difference and lists every file it compared.

Usage: python3 verify_outputs.py [package_dir]
"""
import io
import re
import sys
import zlib
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from matplotlib import image as mpimg

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
REF = HERE / "reference"
# Derived caches written by --all; not part of the shipped results.
IGNORE = {"control_universe_counts.npz", "control_universe_cells.npy"}
OBJ_RE = re.compile(rb"(\d+) 0 obj\s*(.*?)endobj", re.S)
STREAM_RE = re.compile(rb"^(.*?)stream\r?\n(.*)\r?\nendstream\s*$", re.S)


def pdf_objects(b):
    objs = {}
    for num, body in OBJ_RE.findall(b):
        m = STREAM_RE.match(body)
        if m:
            head, data = m.group(1), m.group(2)
            if b"/FlateDecode" in head:
                data = zlib.decompress(data)
            head = re.sub(rb"/Length \d+", b"", head)
            objs[int(num)] = (head.strip(), data)
        else:
            objs[int(num)] = (re.sub(rb"/CreationDate \([^)]*\)", b"", body).strip(), None)
    return objs


def same_font(a, b):
    """Two TrueType subsets equal except for head.modified / head.checkSumAdjustment."""
    try:
        fa, fb = TTFont(io.BytesIO(a)), TTFont(io.BytesIO(b))
    except Exception:
        return False
    if sorted(fa.keys()) != sorted(fb.keys()):
        return False
    for tag in fa.keys():
        if tag == "head":
            for f in ("modified", "checkSumAdjustment"):
                setattr(fa["head"], f, 0)
                setattr(fb["head"], f, 0)
            if fa["head"].__dict__ != fb["head"].__dict__:
                return False
        elif tag != "GlyphOrder" and fa.getTableData(tag) != fb.getTableData(tag):
            return False
    return True


def compare_pdf(rb, nb):
    ra, na = pdf_objects(rb), pdf_objects(nb)
    if ra.keys() != na.keys():
        return "DIFFERENT (object list)"
    font_only = 0
    for k in ra:
        (h1, d1), (h2, d2) = ra[k], na[k]
        if h1 != h2:
            return f"DIFFERENT (object {k} dictionary)"
        if d1 != d2:
            if b"/Length1" in h1 and same_font(d1, d2):
                font_only += 1
                continue
            return f"DIFFERENT (object {k} stream)"
    if font_only:
        return f"content-identical (differs only in /CreationDate and the timestamp of {font_only} embedded font subset(s))"
    return "identical except /CreationDate"


def norm_svg(b):
    s = b.decode("utf-8")
    s = re.sub(r"<dc:date>[^<]*</dc:date>", "", s)
    seen = []
    for i in re.findall(r'id="([^"]+)"', s):
        if i not in seen:
            seen.append(i)
    for n, old in enumerate(seen):
        s = re.sub(r'(?<=["#])' + re.escape(old) + r'(?=["\)])', f"ID{n}", s)
    return s


def compare(ref, new):
    if not new.exists():
        return "MISSING (not regenerated)"
    ext = ref.suffix.lower()
    if ext == ".png":
        a, b = mpimg.imread(ref), mpimg.imread(new)
        if a.shape != b.shape:
            return f"DIFFERENT shape {a.shape} vs {b.shape}"
        n = int(np.sum(np.any(a != b, axis=-1)))
        return "pixel-identical" if n == 0 else f"DIFFERENT ({n} pixels)"
    rb, nb = ref.read_bytes(), new.read_bytes()
    if rb == nb:
        return "byte-identical"
    if ext == ".pdf":
        return compare_pdf(rb, nb)
    if ext == ".svg" and norm_svg(rb) == norm_svg(nb):
        return "identical except date stamp and random ids"
    return "DIFFERENT"


def main():
    bad = 0
    rows = []
    for sub in ("figures", "outputs"):
        for ref in sorted((REF / sub).iterdir()):
            if ref.name in IGNORE or ref.name.startswith("."):
                continue
            verdict = compare(ref, HERE / sub / ref.name)
            ok = not (verdict.startswith("DIFFERENT") or verdict.startswith("MISSING"))
            bad += not ok
            rows.append(f"  {'OK  ' if ok else 'FAIL'}  {sub}/{ref.name:42s} {verdict}")
    print("\n".join(rows))
    print(f"{len(rows) - bad}/{len(rows)} files match the shipped reference")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
