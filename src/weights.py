"""Optical stroke estimates, in design units. Use for comparisons, not as exact widths."""
from fontTools.ttLib import TTFont
from supplement import classes
import numpy as np, freetype, csv, sys
from scipy.ndimage import distance_transform_edt,maximum_filter
src=sys.argv[1] if len(sys.argv)>1 else 'JBMMath-Regular.ttf'
tt=TTFont(src);c=tt.getBestCmap()
face=freetype.Face(src);face.set_pixel_sizes(0,200)
v=tt['MATH'].table.MathVariants
V=dict(zip(v.VertGlyphCoverage.glyphs,v.VertGlyphConstruction))
def weight(n):
    face.load_glyph(tt.getGlyphID(n),freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_RENDER)
    b=face.glyph.bitmap
    img=np.pad(np.array(b.buffer,dtype='uint8').reshape(b.rows,b.pitch)>127,1)
    dist=distance_transform_edt(img)
    peaks=dist[(dist==maximum_filter(dist,size=3)) & (dist>1.5)]
    if not peaks.size:return 0
    return round(10*np.median(peaks)-5)
with open(sys.argv[2] if len(sys.argv)>2 else 'Weight.csv','w',newline='',encoding='utf-8-sig') as fout:
    writer=csv.writer(fout);writer.writerow(['Code','Character','Class','Size','Glyph','Stroke'])
    for k,n in sorted(c.items()):
        if not (0x2190<=k<0x2300 or 0x25a0<=k<0x2600 or 0x27c0<=k<0x2800 or 0x2900<=k<0x2c00 or k==0x2140):continue
        kind=classes.get(k,'other')
        ns=[n]
        if kind=='op' and n in V:ns.extend(r.VariantGlyph for r in V[n].MathGlyphVariantRecord[1:])
        for j,q in enumerate(ns):writer.writerow([f'U+{k:04X}',chr(k),kind,j,q,weight(q)])
print('Weight estimates recorded')
