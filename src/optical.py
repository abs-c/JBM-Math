"""Two optical grades. Keep advances and MATH attachments from the base."""
from copy import deepcopy
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
import pathops

def optical(f, source, cmap, put, kerns, ic, acc, calmap):
    gly=f['glyf']
    faces=[TTFont(source/f'JetBrainsMono-{s}.ttf') for s in
           ('Medium','MediumItalic','Bold','BoldItalic','ExtraBold','ExtraBoldItalic')]
    maps=[face.getBestCmap() for face in faces]
    names={n for cp,n in cmap.items() if (33<=cp<=126 or 0x391<=cp<=0x3ff or
           0x1d400<=cp<=0x1d7ff or 0x2100<=cp<=0x214f or
           chr(cp) in '−±∓×÷⋅∘∗′″∂∇∞∈∉⊂⊆≤≥≠≈∅∪∩∧∨¬→←↦⊕⊗ℏıȷ') and f['hmtx'][n][0]==600}
    names.update(calmap.values())
    names.update(n for n in f.getGlyphOrder() if n.endswith('.dtls'))
    names.update(('zero.plain','zero.zero','planckBar.flat','dotlessi','uni0237'))
    reverse={n:k for k,n in cmap.items() if k<1024}
    rules=[]
    counts=[0,0]
    for n in sorted(names):
        g=gly[n]
        if not g.numberOfContours:continue
        coords,ends,flags=g.getCoordinates(gly)
        style=0
        cp=reverse.get(n)
        if n.startswith(('m1_','m2_','m3_')):
            style=int(n[1])
            cp=int(n[3:],16)
        alts=[]
        previous=None
        for i in (1,2):
            j=(4+style%2 if style>=2 else style+2*(i-1))
            ref=maps[j].get(cp)
            out=None
            if ref and not g.isComposite():
                target=faces[j]['glyf'][ref]
                xy,e,fl=target.getCoordinates(faces[j]['glyf'])
                if e==ends and list(flags)==list(fl) and max(abs(a-b) for p,q in zip(coords,xy) for a,b in zip(p,q))<110:
                    ratio=(.30,.54)[i-1] if style>=2 else (.85,.40)[i-1]
                    out=deepcopy(g)
                    for k,((x,y),(u,v)) in enumerate(zip(coords,xy)):
                        out.coordinates[k]=(round(x+ratio*(u-x)),round(y+ratio*(v-y)))
                    counts[i-1]+=1
            if out is None:
                a=pathops.Path()
                flat=deepcopy(g)
                flat.numberOfContours=len(ends)
                flat.coordinates,flat.endPtsOfContours,flat.flags=coords,ends,flags
                flat.draw(a.getPen(),gly)
                width=(6,10)[i-1] if style>=2 or n.startswith(('cal','hand','script')) else (7,12)[i-1]
                if n.startswith("double"):width=(3,5)[i-1]
                # Preserve small counters at tight junctions.
                for factor in (1,.75,.5,.3):
                    border=pathops.Path()
                    border.addPath(a)
                    border.stroke(width*factor,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,3)
                    border.convertConicsToQuads(.4)
                    b=pathops.op(a,border,pathops.PathOp.UNION,clockwise=True)
                    if len(list(b.contours))==len(list(a.contours)):break
                else:b=a
                if i==1:previous=b
                elif previous is not None and abs(b.area)<abs(previous.area):b=previous
                pen=TTGlyphPen(None)
                b.draw(pen)
                out=pen.glyph()
            dst=put(n+'.ssty'+str(i),out,600)
            for info in (kerns,ic,acc):
                if n in info:info[dst]=info[n]
            alts.append(dst)
        rules.append('sub '+n+' from ['+' '.join(alts)+'];')
    print('ssty bases',len(rules),'JBM interpolations',counts)
    return 'feature ssty {\n'+'\n'.join(rules)+'\n} ssty;'

