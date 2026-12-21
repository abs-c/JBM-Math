"""Build CFF-flavoured OpenType (.otf) versions from the finished JBM Math TTFs.

Run from src/ after build.py and bold.py:

    python build_otf.py

The two files keep the same glyph set, metrics, cmap, OpenType features and
MATH table as their TrueType siblings. Only the outline format changes from
TrueType quadratics to CFF cubics. Install either the TTF or the OTF pair.
"""
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont, newTable


def convert(source, target):
    font = TTFont(source, recalcTimestamp=False)
    glyph_order = font.getGlyphOrder()
    glyph_set = font.getGlyphSet()
    name = font['name']
    head = font['head']
    post = font['post']
    os2 = font['OS/2']

    char_strings = {}
    for glyph_name in glyph_order:
        width = font['hmtx'][glyph_name][0]
        pen = T2CharStringPen(width, glyph_set)
        glyph_set[glyph_name].draw(pen)
        char_strings[glyph_name] = pen.getCharString()

    builder = FontBuilder(unitsPerEm=head.unitsPerEm, isTTF=False)
    builder.setupGlyphOrder(glyph_order)
    builder.setupCFF(
        name.getDebugName(6),
        {
            'version': (name.getDebugName(5) or '').removeprefix('Version '),
            'FullName': name.getDebugName(4),
            'FamilyName': name.getDebugName(1),
            'Weight': name.getDebugName(2),
            'Copyright': name.getDebugName(0) or '',
            'FontBBox': [head.xMin, head.yMin, head.xMax, head.yMax],
            'ItalicAngle': post.italicAngle,
            'UnderlinePosition': post.underlinePosition,
            'UnderlineThickness': post.underlineThickness,
            'isFixedPitch': bool(post.isFixedPitch),
            'CapHeight': os2.sCapHeight,
            'XHeight': os2.sxHeight,
        },
        char_strings,
        {},
    )
    cff = builder.font['CFF ']

    for tag in ('glyf', 'loca', 'fpgm', 'prep', 'cvt ', 'gasp', 'DSIG'):
        if tag in font:
            del font[tag]
    font['CFF '] = cff
    font.sfntVersion = 'OTTO'

    maxp = newTable('maxp')
    maxp.tableVersion = 0x00005000
    maxp.numGlyphs = len(glyph_order)
    font['maxp'] = maxp

    post.formatType = 3.0
    post.extraNames = []
    post.mapping = {}

    font.save(target)
    font.close()
    print(f'{target}: {len(glyph_order)} glyphs, {target.stat().st_size:,} bytes')


for style in ('Regular', 'Bold'):
    stem = f'JBMMath-{style}'
    convert(Path(f'{stem}.ttf'), Path(f'{stem}.otf'))
