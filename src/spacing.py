"""Evaluate same-row whitespace across ordered pairs at 250 px/em."""
from fontTools.ttLib import TTFont
import freetype, numpy as np, string, csv, unicodedata as ud
from functools import lru_cache
from pathlib import Path
import sys
filename=sys.argv[1] if len(sys.argv)>1 else 'JBMMath-Regular.ttf'
tt=TTFont(filename); cm=tt.getBestCmap()
face=freetype.Face(filename); face.set_pixel_sizes(0,250)
@lru_cache(None)
def profile(n):
    face.load_glyph(tt.getGlyphID(n),freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_RENDER)
    g=face.glyph;b=g.bitmap
    a=np.array(b.buffer,dtype=np.uint8).reshape(b.rows,b.pitch)>100
    left=np.full(300,999);right=left.copy()
    rows=a.any(axis=1)
    idx=225-g.bitmap_top+np.flatnonzero(rows)
    left[idx]=(g.bitmap_left+a.argmax(axis=1)[rows])*4
    right[idx]=600-(g.bitmap_left+b.width-a[:,::-1].argmax(axis=1)[rows])*4
    return left,right
def groups():
    for tag in ('cal0','cal1','scr','bfscr','frak','bffrak','bb','italic','bfitalic','upright','bold'):
        if tag.startswith('cal'):ns=[tag+'_%02d'%i for i in range(52)]
        elif tag in ('upright','bold','italic','bfitalic'):
            style=['upright','italic','bold','bfitalic'].index(tag)
            ns=[cm[ord(a)] if not style else f'm{style}_{ord(a):04X}' for a in string.ascii_letters.swapcase()]
        else:
            prefix={'scr':('script','hand0_'),'bfscr':('hand1_',),'frak':('hand2_',),'bffrak':('hand3_',),'bb':()}[tag]
            mapping={ud.normalize('NFKC',chr(k)):n for k,n in cm.items() if n.startswith(prefix) or tag=='bb' and 'DOUBLE-STRUCK' in ud.name(chr(k),'') and k<=0x1d56b}
            ns=[mapping[a] for a in string.ascii_letters.swapcase()]
        yield tag,ns,string.ascii_letters.swapcase()
    for tag,start in [('Greek-bold',0x1d6a8),('Greek-italic',0x1d6e2),('Greek-bolditalic',0x1d71c)]:
        yield tag,[cm[start+i] for i in range(58)],''.join(chr(start+i) for i in range(58))
def report():
    out=[]
    for tag,ns,chars in groups():
        left,right=np.array([profile(n) for n in ns]).transpose(1,0,2)
        gaps=right[:,None,:]+left[None,:,:]
        order=np.sort(gaps,axis=2)
        size=(gaps<900).sum(axis=-1)
        assert size.min()>8
        typical=np.take_along_axis(order,(size//5)[:,:,None],axis=2)[:,:,0]

        ordered=sorted((typical[i,j],chars[i]+chars[j],order[i,j,0]) for i in range(len(ns)) for j in range(len(ns)))
        out.extend((tag,pair,int(m),int(t)) for t,pair,m in ordered)
        print(tag,'min',order.min(),'p20 range',ordered[0],round(np.median(typical)),ordered[-1],'mean sides',*[','.join('%s%d'%(chars[i],v[i]) for i in v.argsort()[-5:]) for v in (typical.mean(0),typical.mean(1))])
    assert len(out)==39836 and all(m>0 for _,_,m,_ in out)
    print(len(out),'ordered pairs')
    with open(sys.argv[2] if len(sys.argv)>2 else 'Spacing.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['Style','Pair','Minimum','P20']);w.writerows(out)
if __name__=='__main__':report()
