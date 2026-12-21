from fontTools.ttLib import TTFont
import freetype,numpy as np
from scipy.ndimage import label,minimum_filter,maximum_filter
import pathops,unicodedata as u
for style in ['Regular','Bold']:
 t=TTFont('JBMMath-'+style+'.ttf')
 face=freetype.Face("JBMMath-"+style+".ttf");face.set_pixel_sizes(0,500)
 gly=t['glyf']
 bb=[n for cp,n in t.getBestCmap().items() if 'DOUBLE-STRUCK' in u.name(chr(cp),'') and ('DOUBLE-STRUCK CAPITAL' in u.name(chr(cp)) or 'DOUBLE-STRUCK SMALL' in u.name(chr(cp)) or 'DOUBLE-STRUCK DIGIT' in u.name(chr(cp))) and cp not in (0x213c,0x213d,0x213e,0x213f)]
 print(style,len(bb))
 for x in ('','.ssty1','.ssty2'):
  bad=[]
  for n in bb:
   a=pathops.Path();gly[n+x].draw(a.getPen(),gly)
   face.load_glyph(t.getGlyphID(n+x),freetype.FT_LOAD_RENDER|freetype.FT_LOAD_NO_HINTING)
   bm=face.glyph.bitmap
   ink=np.pad(np.array(bm.buffer).reshape(bm.rows,-1)>127,12)
   def topology(im):return label(im,np.ones((3,3)))[1], int((np.bincount(label(~im)[0].ravel())[1:]>12).sum())
   if topology(ink)!=topology(maximum_filter(ink,11)):bad.append(n)
  print(x,bad); assert not bad

import regression as r
from tempfile import TemporaryDirectory
from pathlib import Path
r.tt=t;r.cm=t.getBestCmap();r.fontpath=Path('JBMMath-Bold.ttf')
r.head=r.head.replace('font:"JBM Math"', 'font:"JBM Math",weight:"bold"')
r.ft_test()
with TemporaryDirectory() as d:r.script_test(Path(d))
reg=TTFont('JBMMath-Regular.ttf')
assert reg.getBestCmap()==r.cm
assert all(reg['hmtx'][n][0]==t['hmtx'][n][0] for n in t.getGlyphOrder())
print('Changed encoded outlines',sum(gly[n].compile(gly)!=reg['glyf'][n].compile(reg['glyf']) for n in r.cm.values()))
