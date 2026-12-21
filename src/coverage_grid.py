"""Rebuild the atlas and export the character-level origin and coverage inventory."""
from operators import SMALL, SIGNS, HARPOONS
from supplement import required,classes,blocks
from fontTools.ttLib import TTFont
from pathlib import Path
from collections import Counter
import unicodedata as ud, csv
f=TTFont('JBMMath-Regular.ttf');cm=f.getBestCmap()
hands=set()
for cp,n in cm.items():
    if n.startswith(('hand','script')) and ('FRAKTUR' in ud.name(chr(cp),'') or 'SCRIPT' in ud.name(chr(cp),'') or 'BLACK-LETTER' in ud.name(chr(cp),'')):
        hands.add(cp)
assert len(hands)==208,len(hands)
assert len({cm[k] for k in hands})==208
assert len(classes)==2437 and required<=cm.keys()
for lo,hi in blocks:
    s={k for k in range(lo,hi) if ud.name(chr(k),'')}
    print('U+%04X..%04X'%(lo,hi),len(s&cm.keys()),'/',len(s))
for k in hands:
    n=cm[k];g=f['glyf'][n]
    assert f['hmtx'][n][0]==600 and g.xMin>=0 and g.xMax<=600
assert all(f['hmtx'][n][0]==600 for cp,n in cm.items() if 0x1d400<=cp<0x1d800)
print('All 208 Script / Fraktur entries have unique glyphs and single-cell ink bounds.')
print('TeX Live unicode-math',len(classes.keys() & cm.keys()),'/',len(classes))
with open('Review.csv',encoding='utf-8-sig') as reviewed:
    replacements={int(row['Unicode'][2:],16) for row in csv.DictReader(reviewed) if row['Action']=='Redrawn'}
def origin(k):
    if k in replacements:return 'JBM Math geometry'
    n=cm[k]
    if chr(k) in SMALL+SIGNS+HARPOONS+"↑↓↕⇑⇓⇕":return "JBM Math geometry"
    if chr(k) in '←→↔⇐⇒⇔↤↦⟵⟶⟷⟸⟹⟺⟻⟼⟽⟾⤌⤍⤎⤏⤐⤑⤔⤕⤖⤗⤘⟿⇠⇢⇤⇥↞↠↣↢⏜⏝':return 'JBM Math geometry'
    if k in hands:return 'JBM Math hand'
    if n.startswith('ad') and n=='ad%X'%k:return 'Noto Sans Math adaptation'
    return 'JetBrains Mono / JBM Math'
keys=sorted(required|hands|{k for k in cm if cm[k].startswith('ad') and cm[k]=='ad%X'%k or 0x20d0<=k<=0x20f0})
print('Atlas',len(keys),Counter(origin(k) for k in keys))
with open('Coverage.csv','w',encoding='utf-8-sig',newline='') as csvfile:
    out=csv.writer(csvfile)
    out.writerow(['Unicode','Name','unicode-math class','Source','Glyph','Advance','Atlas page'])
    for i,k in enumerate(keys):
        n=cm[k]
        out.writerow(['U+%04X'%k,ud.name(chr(k)),classes.get(k,''),origin(k),n,f['hmtx'][n][0],1+i//120])
header='''#let ink=rgb("#142B35")
#let sea=rgb("#006E64")
#set page(width:600pt,height:790pt,margin:0pt,fill:rgb("#fcfbf6"))
#set text(font:"JBM Math",fill:ink,fallback:false,ligatures:false)
#let at(x,y,s)=place(top+left,dx:x*1pt,dy:y*1pt,s)
#let label(x,y,s,col:ink,sz:9)=at(x,y,text(size:sz*1pt,fill:col,s))
#let sheet(num,total,first,last,items)={
 label(28,24,"JBM MATH    /    0.261",col:sea)
 label(418,24,first+"    -    "+last)
 for i in range(13) {at(28,49+i*58,line(length:544pt,stroke:0.45pt+rgb("#C6D6D1")))}
 for (i,entry) in items.enumerate(){
   let (k,code,accent,cells)=entry
   let x=28+calc.rem(i,10)*54.4
   let y=49+calc.floor(i/10)*58
   let s=(if accent {"◌"} else {""})+str.from-unicode(k)
   at(x,y+11,block(width:54.4pt)[#align(center,text(size:if cells>2 {18pt}else{23pt},s))])
   at(x,y+43,block(width:54.4pt)[#align(center,text(size:8pt,fill:if cells>1 {sea}else{rgb("#647780")},code))])
 }
 label(28,759,"HEX CODE   /   TEAL = MULTI-CELL    /    DOTTED CIRCLE = MARK",sz:8)
 label(518,759,num+" / "+total,col:sea)
}
'''
with open('Atlas.typ','w',encoding='utf8') as out:
    out.write(header)
    for i in range(0,len(keys),120):
        if i:out.write('#pagebreak()\n')
        group=keys[i:i+120]
        out.write('#sheet("%02d","%02d","U+%04X","U+%04X",(\n'%(i//120+1,(len(keys)+119)//120,group[0],group[-1]))
        for k in group:
            out.write('(%d,"%04X",%s,%d),\n'%(k,k,str(ud.category(chr(k)).startswith('M')).lower(),f['hmtx'][cm[k]][0]//600))
        out.write('))\n')

