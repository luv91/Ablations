"""Make TrueType copies of an installed Inter for the figure scripts.

Inter (https://github.com/rsms/inter, SIL Open Font License 1.1) ships as .otf with CFF outlines.
matplotlib embeds TrueType outlines cleanly in PDF (pdf.fonttype 42), so the figures use a converted
copy kept in fonts/. The fonts themselves are not part of this bundle; run this once to create them:

    python3 scripts/make_fonts.py [folder with Inter-Regular.otf, Inter-Medium.otf, ...]

Without them, scripts/style.py falls back to an installed Inter, then to DejaVu Sans.
"""
import os
import sys

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable

SRC = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/fonts/opentype/inter"
DST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FAMILY = "Inter TT"
WEIGHTS = ["Regular", "Medium", "SemiBold", "Bold"]


def to_truetype(font, max_err=1.0):
    """Replace the CFF outlines of an OpenType font with quadratic (TrueType) outlines."""
    order = font.getGlyphOrder()
    glyph_set = font.getGlyphSet()
    glyphs = {}
    for name in order:
        pen = TTGlyphPen(glyph_set)
        glyph_set[name].draw(Cu2QuPen(pen, max_err, reverse_direction=True))
        glyphs[name] = pen.glyph()
    font["loca"] = newTable("loca")
    font["glyf"] = glyf = newTable("glyf")
    glyf.glyphOrder = order
    glyf.glyphs = glyphs
    del font["CFF "]
    if "VORG" in font:
        del font["VORG"]
    glyf.compile(font)
    hmtx = font["hmtx"]
    for name, g in glyf.glyphs.items():            # left side bearings follow the new outlines
        if getattr(g, "numberOfContours", 0) != 0 and hasattr(g, "xMin"):
            hmtx[name] = (hmtx[name][0], g.xMin)
    font["maxp"] = maxp = newTable("maxp")
    maxp.tableVersion = 0x00010000
    maxp.maxZones = 1
    maxp.maxTwilightPoints = maxp.maxStorage = maxp.maxFunctionDefs = maxp.maxInstructionDefs = 0
    maxp.maxStackElements = maxp.maxSizeOfInstructions = 0
    maxp.maxComponentElements = max(
        (len(g.components) for g in glyf.glyphs.values() if hasattr(g, "components")), default=0)
    maxp.compile(font)
    post = font["post"]
    post.formatType = 2.0
    post.extraNames = []
    post.mapping = {}
    post.glyphOrder = order
    font.sfntVersion = "\000\001\000\000"


def rename(font, weight):
    """Give the copy its own family name so it never shadows the installed Inter."""
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 2, 4, 16, 17):
            name.removeNames(nameID=rec.nameID)
    for pid, eid, lid in ((3, 1, 0x409), (1, 0, 0)):
        name.setName(FAMILY, 1, pid, eid, lid)
        name.setName(weight, 2, pid, eid, lid)
        name.setName(f"{FAMILY} {weight}", 4, pid, eid, lid)
        if weight in ("Medium", "SemiBold"):
            name.setName(FAMILY, 16, pid, eid, lid)
            name.setName(weight, 17, pid, eid, lid)


def main():
    os.makedirs(DST, exist_ok=True)
    for w in WEIGHTS:
        src = os.path.join(SRC, f"Inter-{w}.otf")
        if not os.path.exists(src):
            sys.exit(f"missing {src}: pass the folder that holds the Inter .otf files")
        font = TTFont(src)
        to_truetype(font)
        rename(font, w)
        out = os.path.join(DST, f"InterTT-{w}.ttf")
        font.save(out)
        print("wrote", out)


if __name__ == "__main__":
    main()
