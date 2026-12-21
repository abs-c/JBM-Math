"""Shared geometry for text and display operators. Y coordinates relative to the math axis."""
import math
import pathops
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

SIGNS='⅀∑∏∐⋀⋁⋂⋃⨀⨁⨂⨃⨄⨅⨆⨇⨈⨉⨊⨋⨝⨞⨟⨠⨡⟕⟖⟗⟘⟙⧸⧹⫼⫿'
def make(a,big):
    w=1200 if big else 600
    u=w//2
    half=675 if big else 432
    if a in '⨀⨁⨂' and not big:half=322
    if a=='⨋':half=760 if big else 542
    l=82 if big else 38
    r=w-l
    t=96 if big else 80
    bar=t-6
    p=pathops.Path()
    def ink(d,stroke=0):
        q=pathops.Path();parse_path(d,q.getPen())
        if stroke:
            q.stroke(stroke,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,3)
        q.convertConicsToQuads(.35)
        q.simplify(clockwise=True)
        p.addPath(q)
    def rect(x,y,X,Y):
        ink(f'M{x} {y}H{X}V{Y}H{x}Z')
    def poly(*pts):
        ink('M'+' L'.join(f'{x} {y}' for x,y in pts)+'Z')
    def oval(x,y,rx,ry,thick=0):
        # Four pairs of quadratic arcs keep the cardinal tangents continuous.
        d=''
        for i in range(2 if thick else 1):
            d+=f'M{x+rx} {y}'
            for k in range(1,9):
                z=math.pi*k/4; b=z-math.pi/8
                d+=f' Q{x+rx*math.cos(b)/math.cos(math.pi/8)} {y+ry*math.sin(b)/math.cos(math.pi/8)} {x+rx*math.cos(z)} {y+ry*math.sin(z)}'
            d+=' Z ';rx-=thick;ry-=thick
        q=pathops.Path();parse_path(d,q.getPen())
        q.fillType=pathops.FillType.EVEN_ODD;q.simplify(clockwise=True)
        p.addPath(q)
    h=half
    if a=='⅀':
        # Double-struck sigma retains a light central channel on both slopes.
        step=76 if big else 59
        tip=u+(45 if big else 12)
        rect(l,-h,r,-h+step);rect(l,h-step,r,h)
        for x in (l,l+step*2.25):
            y=tip+x-l
            poly((x,h-step),(x+step,h-step),(y+step,0),(x+step,-h+step),(x,-h+step),(y,0))
    elif a in '∑⨊⨋':
        if a=='⨋':
            h=538 if big else 352
            bar=85 if big else 67
            t=90 if big else 72
        tip=u+(6 if big else 0) if a=='⨋' else (u+126 if big else u+74)
        if a=='⨊':tip=u+45 if big else u+24
        run=tip-l
        delta=round(t*math.hypot(run,h-bar)/(h-bar))
        poly((l,-h),(l,-h+bar),(tip-delta/2,0),(l,h-bar),(l,h),(r,h),(r,h-bar),
             (l+delta,h-bar),(tip+delta/2,0),(l+delta,-h+bar),(r,-h+bar),(r,-h))
        if a=='⨊':
            rad=240 if big else 164
            oval(tip,0,rad,rad,82 if big else 56)
        if a=='⨋':
            mid=u+(38 if big else 39);rad=184 if big else 132
            x=mid-rad;y=half-(46 if big else 39)
            ink(f'M{l+42} {-y} H{x} Q{mid} {-y} {mid} {-y+rad} V{y-rad} Q{mid} {y} {mid+rad} {y} H{r-14}',92 if big else 78)
    elif a in '∏∐':
        rect(l,h-bar,r,h)
        d=l+(116 if big else 61)
        rect(d,-h,d+t,h);rect(w-d-t,-h,w-d,h)
    elif a in '⋃⋂⨃⨄⨅⨆':
        if a in '⨅⨆':
            rect(l,-h,l+t,h);rect(r-t,-h,r,h);rect(l,-h,r,-h+bar)
        else:
            x=l+t/2;y=-h+t/2
            radius=u-x
            ink(f'M{x} {h} V{y+radius} Q{x} {y} {u} {y} Q{w-x} {y} {w-x} {y+radius} V{h}',t)
        if a=='⨃':
            d=112 if big else 68
            oval(u,-h*.21,d,d)
        if a=='⨄':
            y=-h*.21;d=230 if big else 131;b=44 if big else 33
            rect(u-b,y-d,u+b,y+d);rect(u-d,y-b,u+d,y+b)
    elif a in '⋀⋁⨇⨈':
        twin=a in '⨇⨈'
        if twin:t=88 if big else 66
        offset=(137 if big else 77) if twin else 0
        for k in ([-offset,offset] if twin else [0]):
            x=u+k;left=l+offset+k;right=w-l-offset+k
            dx=x-left-t/2
            b=round(t*math.hypot(1,dx/(2*h)))
            depth=round(h*b/dx)
            poly((left,-h),(x-b/2,h),(x+b/2,h),(right,-h),(right-b,-h),(x,h-depth),(left+b,-h))
    elif a in '⨀⨁⨂':
        t=90 if big else 70
        oval(u,0,u-l,h,t)
        if a=='⨀':oval(u,0,t,t)
        elif a=='⨁':
            b=43 if big else 34
            rect(u-b,-h+t/2,u+b,h-t/2);rect(l+t/2,-b,r-t/2,b)
        else:
            x=(u-l-t/2)*.68;y=(h-t/2)*.68
            ink(f'M{u-x} {-y}L{u+x} {y} M{u-x} {y}L{u+x} {-y}',86 if big else 62)
    elif a in '⨉⧸⧹':
        if a!='⨉':l=245 if big else 96;r=w-l
        b=round(t*math.hypot(1,(r-l-t)/(2*h)))
        if a!='⧹':poly((l,-h),(l+b,-h),(r,h),(r-b,h))
        if a!='⧸':poly((l,h),(l+b,h),(r,-h),(r-b,-h))
    elif a in '⨝⟕⟖⟗':
        t=92 if big else 70
        ext=152 if big else 82
        x=l+(ext if a in '⟕⟗' else 0);X=r-(ext if a in '⟖⟗' else 0)
        if x!=l:rect(l,h-t,x+t,h);rect(l,-h,x+t,-h+t)
        if X!=r:rect(X-t,h-t,r,h);rect(X-t,-h,r,-h+t)
        rect(x,-h,x+t,h);rect(X-t,-h,X,h)
        ink(f'M{x+t/2} {h-t/2}L{X-t/2} {-h+t/2} M{x+t/2} {-h+t/2}L{X-t/2} {h-t/2}',t)
    elif a=='⨞':
        poly((l,-t/2),(l,t/2),(r-t,h),(r,h),(r,-h),(r-t,-h))
        # Counter cut separately to keep three equal optical strokes.
        q=pathops.Path()
        slope=(h-t/2)/(r-t-l)
        x=l+(t*math.hypot(slope,1)-t/2)/slope
        y=h-t*math.hypot(slope,1)
        parse_path(f'M{x} 0L{r-t} {y}V{-y}Z',q.getPen())
        p=pathops.op(p,q,pathops.PathOp.DIFFERENCE,clockwise=True)
    elif a=='⨟':
        rad=285 if big else 179
        oval(u,h-rad,rad,rad,bar)
        y=h-3*rad-(118 if big else 78)
        oval(u,y,rad,rad,bar)
        ink(f'M{u+rad-bar/2} {y} Q{u+rad-bar/2} {-h+bar/2} {u-rad} {-h+bar/2}',bar)
    elif a=='⨠':
        b=round(t*1.16)
        for x in (l,r-b-(590 if big else 231)):
            d=590 if big else 231
            poly((x,-h),(x+b,-h),(x+b+d,0),(x+b,h),(x,h),(x+d,0))
    elif a=='⨡':
        x=u-(170 if big else 128)
        rect(x,-h,x+t,h)
        ink(f'M{x+t/2} {h-t*.5} l{2*(u-x)-t} {-2*(u-x)+t}',t)
    elif a in '⟘⟙':
        rect(l,-h,r,-h+bar);rect(u-t/2,-h,u+t/2,h)
    elif a=='⫼':
        pitch=315 if big else 189
        for x in (u-pitch,u,u+pitch):rect(x-t/2,-h,x+t/2,h)
    elif a=='⫿':
        d=272 if big else 168
        rect(u-d,-h,u-d+t,h);rect(u+d-t,-h,u+d,h)
        rect(u-d,-h,u+d,-h+bar);rect(u-d,h-bar,u+d,h)
    p.simplify(clockwise=True)
    flip=a in '∐⋂⨅⋁⨈⟙'
    pen=TTGlyphPen(None)
    p.transform(1,0,0,-1 if flip else 1,0,330).draw(pen)
    return pen,w

def install(put,c,gly,V):
    for a in SIGNS:
        for big in (0,1):
            pen,w=make(a,big)
            n=f'intsum{big}' if a=='⨋' else f'op{ord(a):X}_{big}'
            put(n,pen,w,None if big else a)
            base=c[ord(a)]
            if not big:V[base]=[]
            g=gly[n]
            assert g.yMax+g.yMin==660 and g.xMin>=0 and g.xMax<=w,(a,n,g.yMin,g.yMax)
            V[base].append((n,g.yMax-g.yMin))

# Keep the small operators visually related to the large forms while
# preserving room in counters for the internal signs.
SMALL='⊕⊖⊗⊘⊙⊚⊛⊜⊝⊞⊟⊠⊡⊎⋈⋉⋊⋋⋌'
def small_sign(a):
    p=pathops.Path()
    def add(d,t=0):
        q=pathops.Path();parse_path(d,q.getPen())
        if t:
            q.stroke(t,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,3)
            q.convertConicsToQuads(.4)
        q.simplify(clockwise=True)
        p.addPath(q)
    def ring(r,t=0):
        q=pathops.Path()
        for i in range(2 if t else 1):
            d=f'M{300+r} 330'
            for k in range(1,9):
                z=k*math.pi/4;b=z-math.pi/8
                d+=f' Q{300+r*math.cos(b)/math.cos(math.pi/8)} {330+r*math.sin(b)/math.cos(math.pi/8)} {300+r*math.cos(z)} {330+r*math.sin(z)}'
            parse_path(d+'Z',q.getPen());r-=t
        q.fillType=pathops.FillType.EVEN_ODD;q.simplify(clockwise=True)
        p.addPath(q)
    if a=='⊎':
        add('M83 730V245Q83 40 300 40Q517 40 517 245V730',80)
        add('M168 321H432 M300 189V453',66)
    elif a in '⋈⋉⋊⋋⋌':
        if a in '⋈⋉':add('M76 50V610',68)
        if a in '⋈⋊':add('M524 50V610',68)
        if a in '⋈⋉⋊':add('M69 587L531 73 M69 73L531 587',68)
        if a=='⋋':add('M58 585L535 68 M283 341L532 583',74)
        if a=='⋌':add('M542 585L65 68 M317 341L68 583',74)
    else:
        if a in '⊞⊟⊠⊡':add('M57 87H543V573H57Z',62)
        else:ring(274,60)
        if a in '⊕⊞':add('M63 330H537 M300 93V567',62)
        if a in '⊖⊟':add('M155 330H445',66)
        if a=='⊝':add('M66 330H534',62)
        if a=='⊜':add('M84 249H516 M84 411H516',56)
        if a in '⊙⊡':ring(62)
        if a=='⊚':ring(112,55)
        if a in '⊗⊠':
            r=163 if a=='⊗' else 228
            add(f'M{300-r} {330-r}L{300+r} {330+r} M{300-r} {330+r}L{300+r} {330-r}',61)
        if a=='⊘':add('M162 143L438 517',62)
        if a=='⊛':
            for i in range(5):
                x=300+156*math.sin(i*math.tau/5);y=330+156*math.cos(i*math.tau/5)
                add(f'M300 330L{x} {y}',58)
    p.simplify(clockwise=True)
    pen=TTGlyphPen(None);p.draw(pen)
    return pen

HARPOONS='↾↿⇃⇂↼↽⇀⇁⇋⇌'
def arrows(put,c,head):
    for a in HARPOONS+'↑↓↕⇑⇓⇕':
        p=pathops.Path()
        def poly(points):
            q=pathops.Path();parse_path('M'+' L'.join(f'{x} {y}' for x,y in points)+'Z',q.getPen())
            q.simplify(clockwise=True);p.addPath(q)
        def rectangle(x,y,X,Y):poly([(x,y),(x,Y),(X,Y),(X,y)])
        if a in '↼↽⇀⇁⇋⇌':
            paired=a in '⇋⇌'
            for sign in ([1,-1] if paired else [1 if a in '↼⇀' else -1]):
                y=330+(sign*118 if paired else 0)
                left=(a in '↼↽' or a=='⇋' and sign==1 or a=='⇌' and sign==-1)
                points=[(26,-37),(574,-37),(574,10),(421,198),(326,198),(457,37),(26,37)]
                poly([(600-x if left else x,y+sign*z) for x,z in points])
        elif a in '↾↿⇃⇂':
            sign=1 if a in '↾⇂' else -1
            up=1 if a in '↾↿' else -1
            poly([(300+sign*x,330+up*y) for x,y in [(-37,-425),(-37,425),(10,425),(229,246),(229,151),(37,308),(37,-425)]])
        else:
            double=a in '⇑⇓⇕'
            up=a in '↑↕⇑⇕';down=a in '↓↕⇓⇕'
            cut=156 if double else 79
            for x in ([203,397] if double else [300]):
                rectangle(x-37,-96+(cut if down else 26),x+37,756-(cut if up else 26))
            for sign in [1,-1]:
                if up and sign==1 or down and sign==-1:
                    poly([(y-30,330+sign*x) for x,y in head(426,1)])
        p.simplify(clockwise=True)
        pen=TTGlyphPen(None);p.draw(pen);put(c[ord(a)],pen)

