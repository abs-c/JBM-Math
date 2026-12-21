from fontTools.ttLib import TTFont
import uharfbuzz as hb
from pathlib import Path
from collections import Counter
import pathops
t=TTFont("JBMMath-Regular.ttf")
gly=t['glyf']
font=hb.Font(hb.Face(Path('JBMMath-Regular.ttf').read_bytes()))
def area(n):
 p=pathops.Path()
 t.getGlyphSet()[n].draw(p.getPen(glyphSet=t.getGlyphSet()))
 return abs(p.area)
alts=next(l.SubTable[0].alternates for l in t['GSUB'].table.LookupList.Lookup if l.LookupType==3)
bad=[]; equal=[]
for n,ab in alts.items():
 a,b=ab
 assert all(t['hmtx'][x][0]==600 for x in (n,a,b))
 x,y,z=map(area,[n,a,b])
 if min(y/x,z/y)<.997 or z/x>1.35:bad.append((n,round(y/x,2),round(z/y,2)))
 if y==x or z==x:equal.append(n)
print('outliers',len(bad),bad[:28],'unchanged',len(equal),equal[:20])
for i in (1,2):
 for k,n in t.getBestCmap().items():
  if n not in alts:continue
  buf=hb.Buffer();buf.add_str(chr(k));buf.script='math';buf.direction='ltr'
  hb.shape(font,buf,{'ssty':i})
  assert t.getGlyphName(buf.glyph_infos[0].codepoint)==alts[n][i-1],(hex(k),n)
print('HB OK')
assert not bad
for suffix,target in zip(('', '.ssty1','.ssty2'),(90,97,104)):
 pts=gly['H'+suffix].coordinates
 assert pts[2][0]-pts[1][0]==target
from tempfile import TemporaryDirectory
import subprocess as sp,xml.etree.ElementTree as ET
with TemporaryDirectory() as d:
 p=Path(d)/'test.typ'
 p.write_text('#set text(font:"JBM Math",size:40pt)\n#show math.equation: set text(font:"JBM Math")\n$ upright(H)_(upright(H)_(upright(H))) x_i^2 f_i^2 T_i^2 A_i^2 $')
 sp.run(['typst','compile','--font-path','.',str(p),str(p.with_suffix('.svg'))],check=True)
 svg=ET.parse(p.with_suffix('.svg'))
 paths=[e.get('d') for e in svg.findall('.//{*}symbol/{*}path')]
 assert all(any('h '+s+'v' in a for a in paths) for s in ['3.6','2.716','2.2464'])
 xs=[float(g.get('transform').split()[-2]) for g in svg.findall('.//{*}g') if g.findall('{*}use')]
 for i in range(3,15,3):
  assert abs(xs[i+1]-xs[i]-26.24)<.001 and abs(xs[i+2]-xs[i]-22.72)<.001
print('Typst SVG: both grades and italic offsets verified')
