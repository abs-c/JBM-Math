"""Generate and validate paired proofs of all formerly borrowed symbols."""
from pathlib import Path
import csv, subprocess as sp, unicodedata as ud
from tempfile import TemporaryDirectory
import numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from collections import Counter
old=TTFont('sources/Comparison-0.220.ttf')
font=TTFont('JBMMath-Regular.ttf')
cm=font.getBestCmap()
rows=list(csv.DictReader(open('Review.csv',encoding='utf-8-sig')))
ids=[int(r['Unicode'][2:],16) for r in rows]
assert len(ids)==len(set(ids))==945
def outline(f,k):return f['glyf'][f.getBestCmap()[k]].compile(f['glyf'])
template='''#let paper=rgb("#fcfbf6")
#let ink=rgb("#102634")
#let sea=rgb("#006d62")
#let gray=rgb("#687b81")
#set page(width:640pt,height:810pt,margin:0pt,fill:paper)
#set text(font:"JBM Math",fill:ink,fallback:false)
#let at(x,y,b)=place(top+left,dx:x*1pt,dy:y*1pt,b)
#let label(x,y,s,c:ink,n:9)=at(x,y,text(size:n*1pt,fill:c,s))
#let proof(i,entries)={
 label(24,21,"JBM MATH    /    SYMBOL REVIEW",c:sea,n:11)
 label(471,21,"0.220     /     0.260",n:11)
 label(24,44,"LEFT   PREVIOUS      RIGHT   CURRENT      TEAL CODE   REWORKED      GRAY CODE   RETAINED",c:gray,n:9)
 for j in range(11){at(24,67+j*69,line(length:592pt,stroke:.5pt+rgb("#bed0cd")))}
 for (j,entry) in entries.enumerate(){
    let (k,code,mark,changed,wide)=entry
    let x=24+calc.rem(j,8)*74
    let y=67+calc.floor(j/8)*69
    let s=(if mark {"◌"} else {""})+str.from-unicode(k)
    for (side,face) in ("Gridline Proof 220","JBM Math").enumerate(){
      at(x+side*36+1,y+(if mark {11} else {8}),block(width:36pt,height:40pt)[#align(center+horizon,text(font:face,size:if wide or mark {24pt}else{29pt},fill:if side==0 {gray}else{ink},s))])
    }
    at(x,y+51,block(width:74pt)[#align(center,text(size:9pt,fill:if changed {sea}else{gray},code))])
 }
 label(24,776,"945 CHARACTERS   /   DOTTED CIRCLE FOR COMBINING MARKS",c:gray)
 label(567,776,i+" / 12",c:sea)
}
'''
lines=[]
for i,(k,r) in enumerate(zip(ids,rows)):
    same=outline(font,k)==outline(old,k)
    assert same==(r['Action']=='Retained'),hex(k)
    assert int(r['Page'])==1+i//80
    if not i%80:
        if i:lines.append('))\n#pagebreak()')
        lines.append(f'#proof("{1+i//80:02}",(')
    wide=any(t['hmtx'][t.getBestCmap()[k]][0]>600 for t in (font,old))
    lines.append(f'({k},"{k:04X}",{str(ud.category(chr(k)).startswith("M")).lower()},{str(not same).lower()},{str(wide).lower()}),')
Path('Review.typ').write_text(template+'\n'.join(lines)+'\n))\n',encoding='utf-8')
sp.run(['typst','compile','--font-path','.','Review.typ','Review.pdf'],check=True)
fonts=sp.check_output(['pdffonts','Review.pdf']).decode()
assert 'GridlineProof220-Regular' in fonts and 'JBMMath-Regular' in fonts
with TemporaryDirectory() as tmp:
    sp.run(['pdftoppm','-png','-r','108','Review.pdf',tmp+'/r'],check=True)
    for page,file in enumerate(sorted(Path(tmp).glob('r-*.png'))):
        a=np.asarray(Image.open(file).convert('L'))
        for j,k in enumerate(ids[page*80:page*80+80]):
            for side in range(2):
                x=round((25+j%8*74+36*side)*1.5)
                y=round((67+j//8*69)*1.5)
                assert (a[y+4:y+74,x:x+54]<175).sum()>3,(page,hex(k),side)
    assert page==11
print('945 pairs verified against 0.220 outlines / 1890 rendered samples /',Counter(r['Action'] for r in rows))
print('Advance changes:',[hex(k) for k in ids if old['hmtx'][old.getBestCmap()[k]][0]!=font['hmtx'][cm[k]][0]])
