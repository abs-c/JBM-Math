"""Check that the CFF/OTF builds match their TrueType siblings.

Run from src/ after build_otf.py:

    python check_otf.py
"""
from pathlib import Path

import freetype
import uharfbuzz as hb
from fontTools.ttLib import TTFont

samples = (
    'x_i^2 + y_i^2 = r_i^2',
    'e^(i pi) + 1 = 0',
    'cal(F) quad scr(F) quad frak(F) quad bb(F)',
    'sum_(k=0)^infinity x^k/k! = e^x',
    'integral_(-infinity)^infinity e^(-x^2) thin dif x = sqrt(pi)',
    '0123456789',
)


def shape(font, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [
        (info.codepoint, pos.x_advance, pos.y_advance, pos.x_offset, pos.y_offset)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
    ]


for style in ('Regular', 'Bold'):
    ttf_path = f'JBMMath-{style}.ttf'
    otf_path = f'JBMMath-{style}.otf'
    ttf = TTFont(ttf_path)
    otf = TTFont(otf_path, checkChecksums=2)
    assert otf.sfntVersion == 'OTTO' and 'CFF ' in otf
    assert 'glyf' not in otf and 'loca' not in otf
    assert otf['maxp'].tableVersion == 0x00005000
    assert otf['post'].formatType == 3.0
    assert otf.getGlyphOrder() == ttf.getGlyphOrder()
    for tag in ('GSUB', 'MATH', 'OS/2', 'hhea', 'hmtx', 'cmap', 'name'):
        assert otf.getTableData(tag) == ttf.getTableData(tag), (style, tag)

    cmap = ttf.getBestCmap()
    assert otf.getBestCmap() == cmap
    hb_ttf = hb.Font(hb.Face(Path(ttf_path).read_bytes()))
    hb_otf = hb.Font(hb.Face(Path(otf_path).read_bytes()))
    cases = [(s, None) for s in samples]
    cases += [(chr(cp), None) for cp in cmap]
    cases += [(s, {'ss01': True}) for s in ('0', '0123456789')]
    cases += [(s, {'ss02': True}) for s in ('A', 'cal(F)')]
    cases += [(s, {'ss03': True}) for s in ('ℏ', 'x_i^2')]
    cases += [(s, {'ssty': 1}) for s in ('H', 'x_i^2', 'f_i^2')]
    cases += [(s, {'ssty': 2}) for s in ('H', 'x_i^2', 'f_i^2')]
    for text, features in cases:
        assert shape(hb_ttf, text, features) == shape(hb_otf, text, features), (style, text, features)

    face = freetype.Face(otf_path)
    face.set_pixel_sizes(0, 64)
    for gid in range(face.num_glyphs):
        face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    print(style, 'OTF OK:', len(cmap), 'codepoints,', face.num_glyphs, 'glyphs, tables and shaping match TTF')
