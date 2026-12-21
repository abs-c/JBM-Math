"""Shared primitives for mathematical families. Origin at the cell's axis center."""
from math import sin,cos,pi,atan2,hypot
from pathlib import Path
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
import pathops as po
import csv,unicodedata as ud
def path(d,t=0):
    q=po.Path();parse_path(d,q.getPen())
    if t:
        q.stroke(t,po.LineCap.BUTT_CAP,po.LineJoin.MITER_JOIN,3)
        q.convertConicsToQuads(.3)
    q.simplify(clockwise=True)
    return q
def poly(*pts,t=0):
    return path('M'+'L'.join(f'{x} {y}' for x,y in pts)+'Z',t)
def rect(x,y,w,h):
    return poly((x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2))
def frame(x,y,w,h,b):
    return rect(x,y,w,h) if not b else minus(rect(x,y,w,h),rect(x,y,w-2*b,h-2*b))
def minus(a,b):return po.op(a,b,po.PathOp.DIFFERENCE,clockwise=True)
def join(*items):
    p=po.Path()
    for q in items:
        q.simplify(clockwise=True)
        p.addPath(q)
    p.simplify(clockwise=True)
    return p
def circ(x=0,y=0,r=270,b=0):
    d=f'M{x+r} {y}'
    for i in range(1,9):
        z=i*pi/4;v=z-pi/8
        d+=f'Q{x+r*cos(v)/cos(pi/8)} {y+r*sin(v)/cos(pi/8)} {x+r*cos(z)} {y+r*sin(z)}'
    p=path(d+'Z')
    return minus(p,circ(x,y,r-b)) if b else p
def line(x,y,X,Y,b=72):return path(f'M{x} {y}L{X} {Y}',b)
def h(y=0,l=-238,r=238,b=72):return rect((l+r)/2,y,r-l,b)
def vert(x=0,y=0,d=740,b=76):return rect(x,y,b,d)
def move(p,x=0,y=0,s=1,v=1):return p.transform(s,0,0,v,x,y)
def flip(p):return move(p,s=-1)
def rev(p):return move(p,v=-1)
def rot(p):return p.transform(0,1,-1,0,0,0)
def plus(x=0,y=0,r=232,b=76):return join(rect(x,y,b,r*2),rect(x,y,r*2,b))
def cross(x=0,y=0,r=192,b=72):return join(line(x-r,y-r,x+r,y+r,b),line(x-r,y+r,x+r,y-r,b))
def wave(y=0,x=0,r=234,d=90,b=68):
    return move(path(f'M{-r} {-d/2}Q{-r/2} {d} 0 0T{r} {d/2}',b),x,y)
def vee(x,y,d=184,e=226,b=96):
    return poly((x,y),(x-d,y+e),(x-d-b,y+e),(x-b,y),(x-d-b,y-e),(x-d,y-e))
def arrow(y=0,l=-274,r=274,small=False,both=False):
    t=(145,178,96) if small else (184,226,96)
    p=join(h(y,l+(80 if both else 0),r-80,74),vee(r,y,*t))
    return join(p,flip(vee(-l,y,*t))) if both else p
def barb(l=-274,r=274,y=0,d=153,b=72):
    return move(poly((l,-b/2),(r,-b/2),(r,10),(r-d,d+45),(r-d-95,d+45),(r-117,b/2),(l,b/2)),y=y)
def double(r=274,l=-274,both=False):
    p=join(h(97,l+(131 if both else 0),r-131,74),h(-97,l+(131 if both else 0),r-131,74),vee(r,0))
    return join(p,flip(vee(-l,0))) if both else p
def install(f,c,gly,put,H,V,acc):
    ids=[int(s,16) for s in Path('sources/review220.tsv').read_text().split()]
    assert len(set(ids))==945
    records={}
    def save(a,p,what=None,width=None,alt=None):
        cp=ord(a);n=alt or c[cp]
        if not alt and n=='circle':
            n='gridCircle'
            c[cp]=n
            width=600
        w=width if width is not None else f['hmtx'][n][0]
        x=w/2 if w else -300
        p.simplify(clockwise=True)
        # Suppress sub-pixel pockets formed by intersecting strokes.
        if a in '⊀⊁⋭⟲⟳⦓⦔⦕⦖':
            clean=po.Path()
            for piece in p.contours:
                if abs(piece.area)>=1000:clean.addPath(piece)
            p=clean
        pen=TTGlyphPen(None)
        move(p,x,330).draw(pen)
        put(n,pen,w)
        g=gly[n]
        if w:assert 0<=g.xMin<g.xMax<=w,(a,n,g.xMin,g.xMax)
        if not alt:
            if n in V:
                assert V[n][0][0]==n
                V[n][0]=(n,g.yMax-g.yMin)
            if cp in ids:records[cp]=(what or group,'Redrawn')
    def pair(ab,p,axis=flip,width=None):
        save(ab[0],p,width=width);save(ab[1],axis(p),width=width)
    def native(a):
        q=po.Path();n=c[ord(a)];gly[n].draw(q.getPen(glyphSet=f.getGlyphSet()),gly)
        return move(q,-f['hmtx'][n][0]/2,-330)
    group='Harpoons'
    for i,a in enumerate('⥊⥋⥌⥍⥎⥏⥐⥑'):
        vertical=i in (2,3,5,7)
        r=400 if vertical else 274
        p=barb(-r+80,r)
        top,bot=[(-1,1),(1,-1),(-1,1),(1,-1),(1,1),(-1,-1),(-1,-1),(1,1)][i]
        q=join(move(p,v=top),move(p,s=-1,v=bot))
        save(a,rot(q) if vertical else q)
    for i,a in enumerate('⥒⥓⥔⥕⥖⥗⥘⥙⥚⥛⥜⥝⥞⥟⥠⥡'):
        vertical=i%4>1;to=i<8
        r=410 if vertical else 274
        p=join(barb(-r,r-(56 if to else 0)),vert((r-36)*(1 if to else -1),0,505,72))
        if i%4 in (0,3):p=flip(p)
        if (i//4)%2!=vertical:p=rev(p)
        save(a,rot(p) if vertical else p)
    for i,a in enumerate('⥢⥤⥦⥧⥨⥩⥪⥫⥬⥭'):
        upper,lower=[(-1,-1),(1,1),(-1,1),(-1,1),(1,-1),(1,-1),(-1,0),(0,-1),(1,0),(0,1)][i]
        q=[]
        for d,y in [(upper,122),(lower,-122)]:
            side=1 if i in (2,4) else -1 if i in (3,5) else (1 if y>0 else -1)
            q.append(move(barb(),y=y,s=d,v=side) if d else h(y,-274,274))
        save(a,join(*q))
    for a,L,R in [('⥣',1,1),('⥥',-1,-1),('⥮',1,-1),('⥯',-1,1)]:
        q=rot(barb(-400,400,d=107))
        save(a,join(move(q,-110,v=L),move(q,110,s=-1,v=R)))
    group='Shafts and terminals'
    for a,p in [('⟿','⬳'),('⤐','⬷'),('⤑','⬸'),('⤔','⬹'),('⤕','⬺'),('⤖','⬻'),('⤗','⬼'),('⤘','⬽')]:
        save(p,flip(native(a)),width=f['hmtx'][c[ord(a)]][0])
    for ab,p in [('↟↡',join(arrow(l=-400,r=400),vee(202,0))),('⇡⇣',join(vee(400,0),*(h(0,x,x+139) for x in [-400,-204,-8,188]))),
                 ('⤉⤈',join(arrow(l=-400,r=400),vert(-65,0,432))),('⤒⤓',join(arrow(l=-400,r=306),vert(370,0,486))),
                 ('⤊⤋',join(vee(400,0),h(0,-400,320),h(156,-400,207),h(-156,-400,207))),
                 ('⟰⟱',join(vee(400,0),h(70,-400,265),h(-70,-400,265),h(205,-400,188),h(-205,-400,188)))]:
        pair(ab,rot(p),rev)
    save('↨',rot(join(arrow(l=-289,r=400,both=True),vert(-364,0,502))))
    save('⥉',rot(join(arrow(l=-154,r=400),vee(205,0),circ(-247,0,166,67))))
    for bars,signs in [(1,'⇷⇸⇹⤀⬴'),(2,'⇺⇻⇼⤁⬵')]:
        for i,a in enumerate(signs):
            X=0 if i==2 else -168 if i>2 else -68
            p=arrow(small=True) if i<2 else arrow(l=-550,r=550,both=True) if i==2 else join(arrow(l=-550,r=550),vee(355,0))
            p=join(p,*[vert(X+x,0,455,70) for x in ([0] if bars==1 else [-78,78])])
            save(a,flip(p) if i in (0,4) else p,width=600 if i<2 else 1200)
    pair('⤃⤂',join(double(),vert(-141,0,550,72)))
    save('⤄',join(double(550,-550,True),vert(0,0,550,72)))
    pair('⤇⤆',join(double(),vert(-238,0,536,72)))
    pair('⤅⬶',join(arrow(small=True),vee(110,0,145,178),vert(-238,0,435,72)))

    for ab,bar in [('⤞⤝',False),('⤠⤟',True)]:
        p=join(arrow(l=-550,r=111),poly((173,0),(345,225),(550,0),(345,-225)))
        pair(ab,join(p,vert(-515,0,456,70)) if bar else p)
    for ab,x in [('⇾⇽',False),('⇿',True)]:
        d=558 if x else 274
        q=poly((d,0),(d-254,196),(d-254,-196))
        q=minus(q,poly((d-103,0),(d-191,69),(d-191,-69)))
        p=join(q,h(0,-d+(219 if x else 0),d-219))
        if x:save(ab,join(p,flip(q)))
        else:pair(ab,p)
    for ab in ['⇄⇆','⇇']:
        p=join(arrow(y=210,small=True),move(arrow(y=-210,small=True),s=-1))
        if ab=='⇇':save(ab,join(flip(arrow(y=210,small=True)),flip(arrow(y=-210,small=True))))
        else:pair(ab,p)
    for a,L,R in [('⇅',1,-1),('⇵',-1,1),('⇈',1,1),('⇊',-1,-1)]:
        p=rot(join(h(0,-408,351,68),vee(408,0,118,136,85)))
        save(a,join(move(p,-145,v=L),move(p,145,v=R)))
    pair('⇶⬱',join(*(join(h(y,-267,226,65),vee(271,y,115,139,84)) for y in (-282,0,282))))
    pair('⇝⇜',join(vee(274,0,145,178),path('M-256 0Q-202 157 -148 0T-40 0T68 0T176 0',67)))
    pair('⥇⬾',join(arrow(small=True),cross(-121,0,114,62)))
    pair('⥅⥆',join(arrow(y=158,small=True),plus(-74,-156,121,64)))
    for ab,circle in [('⟴⬲',True),('⇴⬰',False)]:
        q=join(arrow(l=-550,r=550),circ(-108,0,228,68),vert(-108,0,420)) if circle else join(arrow(small=True),circ(-114,0,130,54))
        pair(ab,q,width=1200 if circle else 600)
    for a,left in [('⥷',True),('⭃',False),('⥺',True),('⭄',False)]:
        p=path('M-85 221 L215 0 L-85 -221' if a in '⥷⭃' else 'M-150 220H10Q228 220 228 0Q228 -220 10 -220H-150',70)
        q=join(arrow(l=-554,r=554),p)
        save(a,flip(q) if left else q,width=1200)
    save('⥈',join(arrow(l=-554,r=554,both=True),circ(0,0,210,70)))
    for a in '⥱⭀⥲⭇⭁⭉⥳⥴⥵⭂⭈⭊⭋⭌⥶⥸⥹⥻':
        left=a in '⭀⭁⭉⥳⭂⭊⭋⥶⥻'
        under=a in '⥳⥴⥵⭂⭈⭊⭋⭌'
        twice=a in '⥵⭂⭈⭊'
        q=move(arrow(small=True),y=190 if twice else 145 if under else -175,s=-1 if left else 1)
        y=-193 if under else 198
        z=wave(0,r=192,d=88,b=60)
        if a in '⭇⭁⭂⭈⭋⭌':z=flip(z)
        if twice:z=join(move(z,y=70),move(z,y=-70))
        if a in '⥱⭀':z=join(h(68,-187,187,62),h(-68,-187,187,62))
        if a in '⥶⥸':z=move(path('M147 117L-141 0L147 -117',64),s=1 if left else -1)
        if a in '⥹⥻':z=move(path('M170 120H-28Q-162 120 -162 0Q-162 -120 -28 -120H170',65),s=-1 if left else 1)
        save(a,join(q,move(z,y=y)))

    # The tail marks belong at the opposite end from a normal head.
    for ab,twin in [('⤚⤙',False),('⤜⤛',True)]:
        q=join(h(0,-356,552),vee(-274,0))
        if twin:q=join(q,vee(-79,0))
        pair(ab,q)
    for a in '⥂⥃⥄':
        p=join(arrow(y=179,small=True),flip(arrow(y=-179,l=-108,small=True)))
        save(a,p if a=='⥂' else flip(p) if a=='⥃' else rev(flip(p)))
    pair('⭆⭅',join(vee(270,0,222,272,96),*[h(y,-268,190-round(abs(y)*.81),65) for y in [-201,-67,67,201]]))

    # Parallel diagonals meet at a horizontal and vertical cap.
    for ab,y in [('⇗⇖',1),('⇘⇙',-1)]:
        q=join(line(-253,-144,114,286,66),line(-133,-264,232,165,66),path('M-102 284H232V-72',70))
        pair(ab,move(q,v=y))
    for ab,upper in [('↱↰',True),('↳↲',False)]:
        p=join(vert(-184,-97,604,74),arrow(y=204,l=-221,r=264,small=True))
        pair(ab,p if upper else rev(p))
    for ab,up in [('⬏⬑',True),('⬎⬐',False)]:
        q=join(h(-205,-263,131),rot(arrow(l=-242,r=325,small=True)).transform(1,0,0,1,94,0))
        pair(ab,q if up else rev(q))
    save('↴',join(h(209,-252,129),move(rot(arrow(l=-246,r=329,small=True)),92,v=-1)))
    save('↵',join(vert(208,102,582,74),flip(arrow(y=-189,l=-245,small=True))))
    pair('⤴⤵',join(vee(0,0,135,164,88).transform(0,1,-1,0,95,330),path('M-261 -245H-73Q95 -245 95 -77V263',74)),rev)
    pair('⤷⤶',join(vee(268,-130,142,173,94),path('M-207 345V48Q-207 -130 -29 -130H196',74)))
    # Geometric symbols use a common square and a true circular radius.
    group='Squares and sectors'
    sq=frame(0,0,548,548,60);o=circ(b=60,r=274)
    for a in '◻◼◽◾⬛⬜⬝⬞▪▫□■':
        size=660 if a in '⬛⬜' else 532 if a in '◻◼' else 384 if a in '◽◾▪▫' else 194 if a in '⬝⬞' else 548
        # A large square still fits a single cell.
        size=min(570,size)
        save(a,frame(0,0,size,size,min(60,round(size*.255)) if a in '◻◽⬜⬞▫□' else 0))
    save('▣',join(sq,rect(0,0,276,276)))
    save('▢',path('M-127 243H127Q243 243 243 127V-127Q243 -243 127 -243H-127Q-243 -243 -243 -127V127Q-243 243 -127 243Z',62))
    for a in '▤▥▦▧▨▩':
        parts=[sq]
        if a in '▤▥▦':
            grid=join(*[h(y,-227,227,45 if a=='▦' else 52) for y in [-117,0,117]])
            if a!='▥':parts.append(grid)
            if a!='▤':parts.append(rot(grid))
        else:
            grid=join(*[line(-500,-500+y,500,500+y,43 if a=='▩' else 49) for y in [-296,-98,98,296]])
            grid=po.op(grid,rect(0,0,460,460),po.PathOp.INTERSECTION,clockwise=True)
            if a!='▧':parts.append(grid)
            if a!='▨':parts.append(flip(grid))
        save(a,join(*parts))
    for a in '▬▭▮▯':
        q=frame(0,0,544,309,58 if a in '▭▯' else 0)
        save(a,rot(q) if a in '▮▯' else q)
    for a in '▰▱':save(a,poly((-235,-128),(108,-128),(235,128),(-108,128),t=53) if a=='▱' else poly((-277,-154),(126,-154),(277,154),(-126,154)))
    for i,a in enumerate('◰◱◲◳'):
        q=join(sq,frame(-119,119,248,248,54))
        for _ in range(i):q=rot(q)
        save(a,q)
    for i,a in enumerate('◴◵◶◷'):
        q=join(o,h(0,-238,27,54),vert(0,109,265,54))
        for _ in range(i):q=rot(q)
        save(a,q)
    for a in '◐◑◒◓':
        q=join(o,minus(circ(r=249),rect(250,0,500,500)))
        save(a,{'◐':q,'◑':flip(q),'◒':rot(q),'◓':rev(rot(q))}[a])
    save('◍',join(o,vert(-78,0,453,56),vert(78,0,453,56)))
    pair('◖◗',minus(circ(r=274),rect(294,0,588,588)))
    save('◘',minus(rect(0,0,548,548),circ(r=108)))
    save('◙',minus(rect(0,0,548,548),circ(r=207)))
    pair('◚◛',minus(rect(0,0,548,304),circ(0,-151,213)),rev)
    for a in '◜◝◞◟◠◡':
        q=po.op(o,rect(0 if a in '◠◡' else -150,150,600 if a in '◠◡' else 300,300),po.PathOp.INTERSECTION,clockwise=True)
        save(a,move(q,s=-1 if a in '◝◞' else 1,v=-1 if a in '◞◟◡' else 1))
    for i,a in enumerate('◤◣◢◥'):
        q=poly((-270,270),(-270,-270),(270,270))
        for _ in range(i):q=rot(q)
        save(a,q)
    for i,a in enumerate('◸◺◿◹'):
        q=poly((-242,242),(-242,-199),(199,242),t=56)
        for _ in range(i):q=rot(q)
        save(a,q)
    for i,a in enumerate('⬒⬓⬔⬕'):
        q=rect(0,120,480,240) if i<2 else poly((-240,240),(240,240),(240,-240))
        save(a,join(sq,q if i%2==0 else rev(flip(q))))
    diamond=poly((0,260),(228,0),(0,-260),(-228,0),t=58)
    for i,a in enumerate('⬖⬗⬘⬙'):
        q=poly((0,260),(227,0),(0,-260)) if i<2 else poly((-228,0),(228,0),(0,-260))
        save(a,join(diamond,q if i%2 else rev(flip(q))))
    for a in '⚪⚫⚬⬤○●◯☉⦾⦿⚆⚇⚈⚉':
        radius=168 if a=='⚬' else 284 if a in '⬤◯' else 270
        p=circ(r=radius,b=0 if a in '⚫⬤●⚈⚉' else 56)
        if a in '⚆⚇⚈⚉':
            spots=circ(112,0,57)
            if a in '⚇⚉':spots=join(spots,flip(spots))
            p=minus(p,spots) if a in '⚈⚉' else join(p,spots)
        if a in '☉⦾⦿':p=join(p,circ(r=62 if a=='☉' else 131,b=55 if a=='⦾' else 0))
        save(a,p)
    for a in '★☆⭐⭑⭒⬟⬠⬡⬢⬣⭓⭔':
        count=5 if a in '⬟⬠⭓⭔' else 6 if a in '⬡⬢⬣' else 10
        off=0 if a in '⬣⭓⭔' else pi/2
        radius=191 if a in '⭑⭒' else 286 if count!=6 else 274
        def regular(r):
            return poly(*[(r*cos(off+2*pi*i/count)*(.46 if count==10 and i%2 else 1),
                           r*sin(off+2*pi*i/count)*(.46 if count==10 and i%2 else 1)) for i in range(count)])
        p=regular(radius)
        if a in '☆⭐⭒⬠⬡⭔':p=minus(p,regular(radius-(104 if count==10 else 68)))
        save(a,p)
    for i,a in enumerate('⚀⚁⚂⚃⚄⚅'):
        dots=[(0,0)] if i%2==0 else []
        if i>0:dots.extend([(-123,123),(123,-123)])
        if i>2:dots.extend([(-123,-123),(123,123)])
        if i==5:dots.extend([(-123,0),(123,0)])
        save(a,join(sq,*[circ(x,y,51) for x,y in dots]))
    for a in '⬥⬦⬧⬨⬩⬪⬫':
        x,y=(139,139) if a=='⬩' else (88,164) if a in '⬪⬫' else (152,312) if a in '⬧⬨' else (232,232)
        save(a,poly((x,0),(0,y),(-x,0),(0,-y),t=(43 if a=='⬫' else 59) if a in '⬦⬨⬫' else 0))
    group='Enclosed signs'
    for a,d in [('⦵',h(0,-290,290,63)),('⦶',vert(0,0,483,62)),('⦷',join(vert(-69,0,266,54),vert(69,0,266,54))),
                ('⦸',line(-154,173,154,-173,62)),('⦹',join(h(-104,-122,122,57),vert(0,26,277,59))),
                ('⦺',join(h(0,-238,238,61),vert(0,118,240,62))),('⦻',cross(r=247,b=61)),
                ('⦼',join(line(-105,-105,105,105,54),circ(-84,84,40),circ(84,-84,40))),
                ('⦽',rot(arrow(l=-400,r=440,small=True))),('⧀',path('M94 105L-112 0L94 -105',55)),('⧁',path('M-94 105L112 0L-94 -105',55))]:
        save(a,join(o,d))
    save('⧂',join(circ(-84,0,189,47),circ(192,0,76,40)))
    save('⧃',join(circ(-70,0,200,60),h(61,80,256,55),h(-61,80,256,55)))
    pair('⧄⧅',join(sq,line(-227,-227,227,227,64)))
    save('⧆',join(sq,*[line(0,0,154*sin(i*pi*.4),154*cos(i*pi*.4),58) for i in range(5)]))
    save('⧇',join(sq,circ(r=121,b=57)))
    save('⧈',join(sq,frame(0,0,245,245,57)))
    save('⧉',join(frame(-80,80,380,380,59),frame(80,-80,380,380,59)))
    for a in '⧑⧒⧓⧔⧕⧖⧗':
        q=join(line(-233,238,233,-238,68),line(233,238,-233,-238,68))
        if a not in '⧔⧕':q=join(q,vert(-233,0,526,65),vert(233,0,526,65))
        half=poly((-247,249),(0,0),(-247,-249))
        if a in '⧑⧓⧔⧗':q=join(q,half)
        if a in '⧒⧓⧕⧗':q=join(q,flip(half))
        save(a,rot(q) if a in '⧖⧗' else q)
    for a in '⧬⧭⧮⧯⧰⧱⧲⧳':
        black=a in '⧭⧯⧱⧳'
        if a in '⧬⧭⧲⧳':p=circ(r=235,b=0 if black else 63)
        elif a in '⧮⧯':p=frame(0,0,457,457,0 if black else 61)
        else:p=poly((0,214),(215,0),(0,-214),(-215,0),t=56)
        if a=='⧱':p=join(p,poly((0,215),(216,0),(0,-215),(-216,0)))
        if a in '⧬⧭':p=join(p,vert(0,-310,222,60),vee(0,0,116,129,80).transform(0,-1,1,0,0,-469))
        else:
            end=join(h(359,-156,156,63),vert(0,262,182,67))
            p=join(p,end,rev(end))
        save(a,p)
    for a,d in [('⨶',cross(r=110,b=61)),('⨷',join(circ(r=168,b=44),cross(r=66,b=40))),('⨸',join(h(0,-149,149,55),circ(0,119,41),circ(0,-119,41)))]:
        save(a,join(o,d))

    group='Inequalities'
    def eq(y=0,t=74):return h(y,-215,215,t)
    def sl(y=0,d=165):return line(-d/2,y-d/1.1,d/2,y+d/1.1,65)
    def lt(y=0,a=205,t=78,x=215):
        return move(poly((-x,t*.6),(x,a),(x,a-t),(-x+108,0),(x,t-a),(x,-a),(-x,-t*.6)),y=y)
    def prec(y=0,a=202,t=76):
        return move(path(f'M-226 42Q50 44 146 {a}H227Q167 60 -73 0Q167 -60 227 {-a}H146Q50 -44 -226 -42Z'),y=y)
    def tilde(y=0,scale=.70):return move(native('∼'),y=y,v=scale)
    def group2(ab,p):
        save(ab[0],p)
        save(ab[1],flip(p))
    def neq(y):return join(eq(y),sl(y,117))
    for ab,ys in [('≦≧',(164,-143,-300)),('≨≩',(205,-104,-263))]:
        p=join(lt(ys[0],196),eq(ys[1]),eq(ys[2]))
        if ab[0]=='≨':
            for i,a in enumerate(ab):save(a,join(flip(p) if i else p,sl(-183,223)))
        else:pair(ab,p)
    for ab,p in [('≶≷',join(lt(196,170,70),flip(lt(-196,170,70)))),('≸≹',join(lt(196,170,70),flip(lt(-196,170,70)),sl(0,437))),
                 ('≴≵',join(lt(133,230),tilde(-240),sl(0,459))),('≾≿',join(prec(130,224),tilde(-246))),
                 ('⊀⊁',join(native('≺'),sl(0,342))),('⋖⋗',join(native('<'),circ(82,0,59))),
                 ('⋚⋛',join(lt(245,165,69),eq(0),flip(lt(-245,165,69)))),
                 ('⋜⋝',join(lt(-107,234),eq(245))),('⋞⋟',join(prec(-119,225),eq(242))),
                 ('⋠⋡',join(prec(106,245),eq(-253),sl(0,462))),
                 ('⋦⋧',join(lt(169,205),tilde(-167),sl(-190,176))),
                 ('⋨⋩',join(prec(169),tilde(-167),sl(-190,176))),
                 ('⩹⩺',join(native('<'),circ(89,0,92,46))),
                 ('⪅⪆',join(lt(190,207),tilde(-134,.61),tilde(-318,.61))),
                 ('⪇⪈',join(lt(171,215),neq(-194))),
                 ('⪉⪊',join(lt(226,192),tilde(-94,.61),tilde(-271,.61),sl(-190,242))),
                 ('⪋⪌',join(lt(298,141,62),eq(74,66),eq(-74,66),flip(lt(-298,141,62)))),
                 ('⪍⪎',join(lt(201,197),tilde(-124,.61),eq(-313))),
                 ('⪏⪐',join(lt(262,155,65),tilde(0,.58),flip(lt(-262,155,65)))),
                 ('⪑⪒',join(lt(295,151,65),flip(lt(-42,151,65)),eq(-268,66),eq(-411,66))),
                 ('⪙⪚',join(eq(331),eq(165),lt(-157,202))),
                 ('⪝⪞',join(tilde(242),lt(-124,223))),
                 ('⪟⪠',join(tilde(292,.66),lt(-40,186),eq(-333))),
                 ('⪯⪰',join(prec(119,235),eq(-236))),('⪱⪲',join(prec(160,215),neq(-176))),
                 ('⪳⪴',join(prec(164),eq(-144),eq(-308))),('⪵⪶',join(prec(205,186),eq(-100),eq(-266),sl(-183,227))),
                 ('⪷⪸',join(prec(190),tilde(-134,.61),tilde(-318,.61))),
                 ('⪹⪺',join(prec(223,180),tilde(-94,.61),tilde(-271,.61),sl(-190,242)))]:
        group2(ab,p)
    def slope(y,dy=144,t=73):
        return poly((-215,y+dy/2+t/2),(215,y-dy/2+t/2),(215,y-dy/2-t/2),(-215,y+dy/2-t/2))
    lean=join(lt(88,202),slope(-205,160))
    pair('⩽⩾',lean)
    pair('⩿⪀',join(lean,circ(105,88,48)))
    for ab,x in [('⪁⪂',-94),('⪃⪄',147)]:
        pair(ab,join(move(lean,y=-53),circ(x,260 if x<0 else 325,51)))
    pair('⪕⪖',rev(lean))
    pair('⪗⪘',join(rev(lean),circ(105,-88,48)))
    pair('⫹⫺',join(lt(170,191),slope(-106,146),slope(-258,146)))
    pair('⪛⪜',rev(join(lt(170,191),slope(-106,146),slope(-258,146))))
    pair('⪓⪔',join(move(lean,y=224,v=.72),move(lean,y=-224,s=-1,v=.72)))
    for ab,t in [('⪪⪫',lt(a=231)),('⪬⪭',lt(102,231))]:
        p=join(t,h(0 if ab[0]=='⪪' else 102,-125,215,65))
        pair(ab,p if ab[0]=='⪪' else join(p,eq(-247)))
    for ab,b in [('⪡⪢',0),('⪣',1),('⫷⫸',2)]:
        q=join(*[move(lt(a=205,t=69,x=138),x=-116+i*116) for i in ([0,1,2] if b==2 else [0,2])])
        if b==2:
            q=join(*[move(lt(a=213,t=54,x=119),x=x) for x in (-146,0,146)])
        if b==1:save(ab,join(move(q,y=95),eq(-219)))
        else:pair(ab,q)
    group='Subset and membership'
    def sub(y=0,a=191,t=72,closed=False):
        x=-246+t/2
        z=path(f'M239 {a}H{x+a}Q{x} {a} {x} 0Q{x} {-a} {x+a} {-a}H239',t)
        if closed:z=join(z,vert(210,0,2*a+t,t))
        return move(z,y=y)
    for ab,p in [('⪽⪾',join(sub(a=215,t=80),circ(46,0,70))),
                 ('⪿⫀',join(sub(169,162),plus(0,-233,129,64))),
                 ('⫁⫂',join(sub(158,163),cross(0,-224,104,64))),
                 ('⫃⫄',join(circ(0,355,51),sub(43,162),h(-286))),
                 ('⫅⫆',join(sub(169,165),h(-143),h(-307))),
                 ('⫇⫈',join(sub(132,187),tilde(-224))),
                 ('⫉⫊',join(sub(186,158),tilde(-131,.63),tilde(-319,.63))),
                 ('⫋⫌',join(sub(219,148),h(-103),h(-263),sl(-181,180))),
                 ('⫏⫐',sub(a=218,t=78,closed=True)),
                 ('⫑⫒',join(sub(107,186,closed=True),h(-239))),
                 ('⫓⫔',join(sub(207,142,68),flip(sub(-207,142,68)))),
                 ('⫕⫖',join(sub(207,142,68),sub(-207,142,68))),
                 ('⫍⫎',path('M10 -199H-214V199H235',77)),
                 ('⟃⟄',join(sub(a=220),circ(98,0,112,60)))]:
        pair(ab,p)
    for a in '⫗⫘':
        q=join(move(flip(sub(a=206,t=77)),-304),move(sub(a=206,t=77),304))
        save(a,q if a=='⫗' else join(q,h(0,-229,229)))
    for ab in ['⋢⋣','⋤⋥']:
        q=join(path('M214 302H-208V-105H214',75),eq(-263))
        pair(ab,join(q,sl(0,434) if ab[0]=='⋢' else sl(-263,93)))
    for ab,slash,under in [('⊲⊳',0,0),('⊴⊵',0,1),('⋪⋫',1,0),('⋬⋭',1,1)]:
        p=poly((-190,0),(192,169),(192,-169),t=65)
        if under:p=join(move(p,y=99),eq(-212))
        if slash:p=join(p,sl(0,357))
        pair(ab,p)
    for ab,sz,mods in [('⋲⋺',192,'long'),('⋳⋻',205,'end'),('⋴⋼',134,'end'),('⋶⋽',200,'over'),('⋷⋾',142,'over')]:
        r=237 if sz>160 else 176
        q=join(sub(a=sz,t=72) if sz>160 else move(sub(a=sz,t=68),s=.76),h(0,-200 if mods!='long' else -287,r,67))
        if mods=='end':q=join(q,vert(r-27,0,sz+2,60))
        if mods=='over':q=join(move(q,y=-75),h(sz+66,-r,r,69))
        pair(ab,q)
    save('⋵',join(move(native('∈'),y=-92),circ(0,327,55)))
    save('⋸',join(move(native('∈'),y=66),h(-310)))
    save('⋹',join(sub(a=217),h(-65,-197,235,62),h(65,-197,235,62)))
    save('⋿',join(path('M237 222H-211V-222H237',75),eq()))
    group='Arithmetical operators'
    for a,top in [('⨢',circ(0,0,107,53)),('⨣',path('M-151 -55L0 77L151 -55',68)),('⨤',tilde(0,.64)),('⨥',circ(0,0,54)),('⨦',tilde(0,.64))]:
        sign=1 if a in '⨢⨣⨤' else -1
        save(a,join(plus(y=-78*sign,r=225),move(top,y=289*sign)))
    for a in '⨪⨫⨬':
        q=join(eq(),circ(0,-160,57)) if a=='⨪' else join(eq(),circ(139,160,55),circ(-139,-160,55))
        save(a,flip(q) if a=='⨬' else q)
    for ab,p in [('⨭⨮',plus(r=175,b=69)),('⨴⨵',cross(r=142,b=69))]:
        pair(ab,join(move(p,x=70),path('M-4 243Q-226 193 -226 0Q-226 -193 -4 -243',65)))
    save('⨰',join(cross(y=-56,r=177,b=76),circ(0,247,55)))
    save('⨱',join(cross(y=91,r=176,b=76),eq(-242)))
    save('⨲',join(cross(r=184,b=76),eq(-204)))
    save('⨳',join(cross(y=115,r=137,b=63),cross(y=-115,r=137,b=63),cross(x=115,r=137,b=63),cross(x=-115,r=137,b=63)))
    save('⩴',join(h(105,29,255),h(-105,29,255),*[circ(x,y,49) for x in (-214,-78) for y in (-105,105)]))
    for a,count in [('⩵',2),('⩶',3)]:
        gap=284 if count==2 else 382
        save(a,join(*[rect((i-(count-1)/2)*gap,y,gap-78,74) for i in range(count) for y in (-106,106)]))
    save('⩷',join(native('='),*[circ(x,y,50) for x in (-104,104) for y in (-287,287)]))
    save('⩸',join(move(native('≡'),y=-81),*[circ(x,303,43) for x in (-192,-64,64,192)]))
    for a,parts in [('⩱',join(eq(310),eq(155),plus(y=-148,r=205))),('⩳',join(eq(237),eq(69),tilde(-176,.78))),('⩰',join(tilde(247),tilde(43),eq(-130),eq(-287))),('⩭',join(tilde(102,.67),eq(-90),eq(-259),circ(0,302,55)))]:
        save(a,parts)
    save('⩲',rev(native('⩱')))

    # The underlying relation reverses, the accents retain their direction.
    for a,p in [('≹',join(flip(lt(196,170,70)),lt(-196,170,70),sl(0,437))),
                ('≵',join(flip(lt(133,230)),tilde(-240),sl(0,459))),('≿',join(flip(prec(130,224)),tilde(-246))),
                ('⊁',join(flip(native('≺')),sl(0,342))),
                ('⋡',join(flip(prec(106,245)),eq(-253),sl(0,462))),
                ('⋧',join(flip(lt(169,205)),tilde(-167),sl(-190,176))),
                ('⋩',join(flip(prec(169)),tilde(-167),sl(-190,176))),
                ('⪆',join(flip(lt(190,207)),tilde(-134,.61),tilde(-318,.61))),
                ('⪈',join(flip(lt(171,215)),neq(-194))),
                ('⪊',join(flip(lt(226,192)),tilde(-94,.61),tilde(-271,.61),sl(-190,242))),
                ('⪎',join(flip(lt(201,197)),tilde(-124,.61),eq(-313))),
                ('⪐',join(flip(lt(262,155,65)),tilde(0,.58),lt(-262,155,65))),
                ('⪞',join(tilde(242),flip(lt(-124,223)))),
                ('⪠',join(tilde(292,.66),flip(lt(-40,186)),eq(-333))),
                ('⪲',join(flip(prec(160,215)),neq(-176))),
                ('⪶',join(flip(prec(205,186)),eq(-100),eq(-266),sl(-183,227))),
                ('⪸',join(flip(prec(190)),tilde(-134,.61),tilde(-318,.61))),
                ('⪺',join(flip(prec(223,180)),tilde(-94,.61),tilde(-271,.61),sl(-190,242))),
                ('⫈',join(flip(sub(132,187)),tilde(-224))),
                ('⫊',join(flip(sub(186,158)),tilde(-131,.63),tilde(-319,.63))),
                ('⫌',join(flip(sub(219,148)),h(-103),h(-263),sl(-181,180)))]:
        save(a,p,'Inequalities' if ord(a)<0x2abd else 'Subset and membership')
    for a in '⋣⋥⋫⋭':
        q=flip(native('⊑' if a in '⋣⋥' else '⊴' if a=='⋭' else '⊲'))
        if a in '⋣⋥':q=flip(join(path('M214 302H-208V-105H214',75),eq(-263)))
        save(a,join(q,sl(0,396) if a!='⋥' else sl(-263,93)),'Subset and membership')
    group='Equivalence and proportion'
    for a,p in [('∺',join(eq(),*[circ(x,y,60) for x in (-142,142) for y in (-184,184)])),
                ('∻',join(tilde(0,.87),circ(0,226,58),circ(0,-226,58))),
                ('∽',flip(native('∼'))),('≀',rot(native('∼'))),
                ('≂',join(eq(147),tilde(-95,.85))),('⋍',flip(native('≃'))),
                ('≆',join(tilde(231),eq(10),eq(-169),sl(-81,224))),
                ('≊',join(tilde(221),tilde(-5),eq(-215))),
                ('≌',join(flip(tilde(212)),eq(0),eq(-195))),
                ('≑',join(native('='),circ(0,276,56),circ(0,-276,56))),
                ('≒',join(native('='),circ(-156,276,56),circ(156,-276,56))),
                ('≖',join(h(125),h(-125),circ(0,0,122,58))),
                ('⩦',join(native('='),circ(0,-276,56))),
                ('⩧',join(move(native('≡'),y=-45),circ(0,334,52))),
                ('⩪',join(native('∼'),circ(0,225,58))),
                ('⩫',join(native('∼'),circ(143,196,55),circ(-143,-196,55))),
                ('⩬',join(tilde(207),eq(0),tilde(-207))),
                ('⩯',join(tilde(47),tilde(-171),path('M-163 222L0 351L163 222',70)))]:
        save(a,p)
    save('≓',flip(native('≒')))
    for a,decoration in [('≘',path('M-172 -55Q0 152 172 -55',69)),('≙',path('M-147 -76L0 87L147 -76',71)),
                         ('≚',path('M-147 76L0 -87L147 76',71)),('≛',move(native('★'),s=.59,v=.59)),
                         ('≜',poly((-152,-106),(0,125),(152,-106),t=58)),
                         ('⩮',join(*[line(0,0,147*sin(z*pi*.4),147*cos(z*pi*.4),58) for z in range(5)]))]:
        save(a,join(eq(-64),eq(-266),move(decoration,y=222)))
    for a,n in [('⩨',2),('⩩',3)]:
        save(a,join(*[eq(y,60) for y in (-138,0,138)],*[vert((i-(n-1)/2)*155,0,528,60) for i in range(n)]))
    group='Set and logic operators'
    def cup(top=333,bottom=-333,w=216,t=82):
        radius=min(w,round(.64*(top-bottom)))
        return path(f'M{-w} {top}V{bottom+radius}Q{-w} {bottom} {-w+radius} {bottom}H{w-radius} Q{w} {bottom} {w} {bottom+radius}V{top}',t)
    save('⊍',join(cup(),circ(0,-21,71)))
    save('⊌',join(cup(),flip(move(arrow(small=True),y=-40,s=.51,v=.57))))
    save('⩀',rev(native('⊍')))
    save('⩁',join(cup(),h(-13,-121,121)))
    save('⩂',join(cup(192,-307),h(316,-256,256)))
    save('⩃',join(rev(cup(341,-140)),h(311,-256,256)))
    pair('⩅⩄',join(cup(),path('M-106 315L0 37L106 315',59)),rev)
    pair('⩊⩋',join(*[move(cup(146,-145,116,68),x) for x in (-116,116)]),rev)
    pair('⩌⩍',join(cup(262,-269,188),h(262,-273,273,78)),rev)
    pair('⩏⩎',join(path('M-224 317V-302H224V317',68),path('M-88 317V-159H88V317',65)),rev)
    pair('⋓⋒',join(cup(300,-289,219,69),cup(300,-145,80,65)),rev)
    for ab,b in [('⩆⩇',0),('⩈⩉',1)]:
        p=cup(361,146 if b else 72,197,69)
        q=join(p,rev(p))
        save(ab[0],join(q,eq()) if b else q)
        q=join(move(rev(cup(144,-132,197,69)),y=257 if b else 202),move(cup(144,-132,197,69),y=-257 if b else -202))
        save(ab[1],join(q,eq()) if b else q)
    def wedge(y=0,w=232,z=240,t=83):
        return move(poly((-w,-z),(-t/2,z),(t/2,z),(w,-z),(w-t,-z),(0,z-2*z*t/(2*w-t)),(-w+t,-z)),y=y)
    for ab,p in [('⩑⩒',join(wedge(-57),circ(0,310,57))),
                 ('⩓⩔',join(wedge(41,272,249,71),wedge(-146,156,133,72))),
                 ('⩕⩖',join(move(wedge(w=177,t=68),-91),move(wedge(w=177,t=68),91))),
                 ('⩚⩛',join(wedge(),vert(0,0,480,75))),
                 ('⩜⩝',join(wedge(),h(-87,-265,265))),
                 ('⩞⩣',join(wedge(-139,z=208),eq(190),eq(347))),
                 ('⩠⩢',join(wedge(139,z=208),eq(-190),eq(-347)))]:
        pair(ab,p,rev)
    save('⩟',join(wedge(105),eq(-256)))
    save('⩡',join(rev(wedge(-105,163,156,73)),eq(-170)))

    pair('⩤⩥',join(native('⊲'),eq()))
    group='Tacks and parallel bars'
    def tack(m=1,n=1):
        return join(*[vert(-232+i*143,0,600,76) for i in range(m)],*[h((i-(n-1)/2)*155,-234+(m-1)*143,257,74) for i in range(n)])
    for a,m,n in [('⊦',1,1),('⊧',1,2),('⊪',3,1),('⊫',2,2),('⊮',1,2),('⊯',2,2),('⫢',1,3),('⫣',2,1),('⫤',1,2),('⫥',2,2)]:
        p=tack(m,n)
        if a in '⊮⊯':p=join(p,move(sl(0,335),x=92))
        if a in '⫣⫤⫥':p=flip(p)
        if a in '⊦⊧':p=move(p,s=.88,v=.85)
        save(a,p)
    save('⫦',join(vert(-166,0,610),vert(-21,0,610),eq()))
    pair('⫧⫨',join(eq(222),eq(68),vert(0,-74,331)),rev)
    save('⫩',join(eq(88),eq(-88),vert(0,213,266),vert(0,-213,266)))
    pair('⫪⫫',join(h(291,-264,264,79),vert(-107,-21,619),vert(107,-21,619)),rev)
    pair('⫬⫭',join(eq(83),eq(-79),vert(177,-48,337)),flip)
    save('⫮',join(vert(),line(-173,182,173,-182)))
    pair('⫯⫰',join(vert(0,-117,474),circ(0,187,146,68)),rev)
    save('⫱',join(eq(307),vert(0,126,362),circ(0,-176,168,72)))
    save('⫲',join(vert(-101),vert(101),h()))
    save('⫳',join(vert(-101),vert(101),tilde()))
    save('⫴',join(*[vert(i,0,744,74) for i in (-183,0,183)]))
    save('⫵',join(move(native('⫴'),v=.81),h(0,-271,271)))
    save('⫶',join(*[circ(0,y,62) for y in (-239,0,239)]))
    save('⫾',frame(0,0,303,741,68))
    for a,n in [('⫻',3),('⫽',2)]:
        save(a,join(*[line(x-98,-362,x+98,362,69) for x in ([-151,0,151] if n==3 else [-92,92])]))

    group='Fences and extenders'
    pair('⎸⎹',vert(-210,0,1320,83))
    save('⎯',h(0,-300,300,72))
    save('⎮',vert(0,0,1320,90))
    pair('⌠⌡',path('M0 -660V478Q0 620 140 620H265',84),lambda p:rev(flip(p)))
    save('⎷',poly((-273,-50),(-273,26),(-137,26),(-28,-400),(182,660),(264,660),(5,-660),(-66,-660),(-198,-50)))
    def fence(a,m):
        if a=='⦀':return join(*[vert(x,0,m*2,73) for x in (-179,0,179)])
        if a=='⟮':
            return path(f'M179 {m-39}Q-109 {m-39} -109 {m-301}V{301-m}Q-109 {39-m} 179 {39-m}',78)
        if a in '⦋⦍⦏':
            bot=-m+(186 if a=='⦋' else 39)
            q=path(f'M205 {m-39}H-96V{bot}H205',78)
            if a=='⦋':return join(q,h(34-m,-135,205,68))
            tick=line(-95,m-40,105,m-248,61)
            return join(q,tick if a=='⦍' else rev(tick))
        if a=='⦉':
            return poly((-220,0),(38,m),(133,m),(133,-m),(38,-m))
        if a=='⦑':
            return join(poly((-210,-30),(74,-m),(162,-m),(-130,0),(162,m),(74,m),(-210,30)),circ(111,0,62))
        if a=='⦅':
            return join(*[path(f'M{x+181} {m-34}Q{x-60} {m-234} {x-60} 0Q{x-60} {234-m} {x+181} {34-m}',68) for x in (-124,14)])
        if a in '⟬⦗❲':
            t=151 if a=='⦗' else 84
            if a=='⟬':
                return poly((-125,m-202),(78,m),(157,m),(157,-m),(78,-m),(-125,202-m),t=0)
            return poly((-106,m-221),(81,m),(81+t,m),(-106+t,m-221),(-106+t,221-m),(81+t,-m),(81,-m),(-106,221-m))
        if a=='⦃':
            return join(path(f'M114 {m-35}Q-83 {m-35} -83 {m-213}V166Q-83 0 -232 0Q-83 0 -83 -166V{213-m}Q-83 {35-m} 114 {35-m}',70),vert(169,0,2*m,70))
        if a=='⧼':
            return path(f'M135 {m-27}Q127 {m*.34} -136 0Q127 {-m*.34} 135 {27-m}',78)
        if a in '⦚⧘⧚':
            count=2*max(3,round(m/146))
            x=67 if a=='⧚' else 96
            d='M'+'L'.join(f'{(-1)**i*x} {m-39-i*(2*m-78)/count}' for i in range(count+1))
            q=path(d,63 if a=='⧚' else 76)
            return join(move(q,-106),move(q,106)) if a=='⧚' else q
    for pairname in ('⦀','⟮⟯','⦋⦌','⦍⦎','⦏⦐','⦑⦒','⦅⦆','⦃⦄','⦗⦘','❲❳','⧼⧽','⦚','⧘⧙','⧚⧛','⦉⦊','⟬⟭'):
        for side,a in enumerate(pairname):
            base=c[ord(a)]
            for i,(n,extent) in enumerate(V[base]):
                m=round(extent/2)
                p=fence(pairname[0],m)
                if a in '⦉⦊':
                    p=minus(p,poly((-134,0),(63,m-134),(63,134-m)))
                if a in '⟬⟭':
                    p=minus(p,poly((-61,m-234),(93,m-82),(93,82-m),(-61,234-m)))
                if side:p=flip(p)
                if a in '⦎⦐':p=rev(p)
                p=move(p,y=-(p.bounds[3]+p.bounds[1])/2)
                p=move(p,v=(2*m)/(p.bounds[3]-p.bounds[1]))
                save(a,p,alt=n if i else None)
                V[base][i]=(n,gly[n].yMax-gly[n].yMin)
    group='Horizontal accents'
    for a in '⎴⎵⏠⏡̲̳͍⃬⃭⃮⃯̿⃐⃑':
        base=c[ord(a)]
        for j,(n,w) in enumerate([(base,600)]+H[base]):
            r=w//2-16
            if a in '⎴⎵':
                p=path(f'M{33-r} 0V140H{r-33}V0',66)
            elif a in '⏠⏡':
                p=poly((-r,0),(-r+99,169),(r-99,169),(r,0),(r-75,0),(r-136,104),(136-r,104),(75-r,0))
            elif a in '̲̳̿':
                p=h(0,-r,r,64)
                if a!='̲':p=join(p,h(153,-r,r,64))
            elif a in '⃬⃭⃐⃑':
                p=barb(-r,r,d=116,b=65)
                if a in '⃭⃐':p=flip(p)
            elif a in '⃮⃯͍':
                tip=vee(r,0,116,134,85)
                p=join(h(0,64-r if a=='͍' else -r,r-66,64),tip)
                if a=='͍':p=join(p,flip(tip))
                if a=='⃮':p=flip(p)
            if a in '⎵⏡̲̳͍⃬⃭⃮⃯':
                p=rev(p)
                p=move(p,y=-420-p.bounds[3])
            else:p=move(p,y=320-p.bounds[1])
            save(a,p,alt=n if j else None)
            if j:acc[n]=w//2
    group='Letterlike forms'
    for a,b in [('Ω','Ω'),('Å','Å')]:
        save(a,native(b))
    for a,b in zip('ⅅⅆⅇⅈⅉ','𝔻𝕕𝕖𝕚𝕛'):
        p=native(b).transform(1,0,.158,1,0,0)
        l,_,r,_=p.controlPointBounds
        save(a,move(move(p,-(l+r)/2),s=min(1,536/(r-l))))
    save('Ⅎ',move(native('F'),y=70,s=-1,v=-1))
    save('Ƶ',join(native('Z'),h(36,-191,191,74)))
    for a,b in [('Ϝ',83),('𝟊',122),('ϝ',83),('𝟋',122)]:
        small=a in 'ϝ𝟋'
        y=220 if small else 400;bottom=-510 if small else -330
        save(a,join(rect(-196+b/5,(bottom+y)/2,b,y-bottom),h(y-b/2,-188,242,b),h(y-328,-190,144,b),vert(144,y-392,128,b)))
    group='Arrow cuts'
    # Identical slash direction in positive and reverse directions.
    for a,b in [('↚','←'),('↛','→'),('↮','↔'),('⇍','⇐'),('⇏','⇒'),('⇎','⇔')]:
        save(a,join(native(b),sl(0,424)))
    pair('⇚⇛',join(flip(vee(274,0)),*[h(y,-196+abs(y)*.81,268,65) for y in (-152,0,152)]))
    pair('↜↝',flip(join(vee(274,0,133,163,88),path('M-245 0Q-143 234 -61 33Q-7 -68 68 -32L205 0',68))))
    white=poly((-266,-103),(6,-103),(6,-236),(264,0),(6,236),(6,103),(-266,103))
    white=minus(white,poly((-211,-50),(61,-50),(61,-113),(186,0),(61,113),(61,50),(-211,50)))
    pair('⇨⇦',white)
    pair('⇧⇩',rot(white),rev)
    save('⇰',join(move(white,x=59,s=.81),vert(-223,0,526,61)))
    ends=path('M-87 0V130H-188L0 336L188 130H87V0',49)
    save('⇳',join(ends,rev(ends)))
    save('⬄',move(rot(native('⇳')),s=.74))
    for a in '⇫⇬⇭⇮⇯':
        top=path('M-94 -178V61H-194L0 267L194 61H94V-178',48)
        if a in '⇮⇯':top=join(top,path('M-142 228L0 379L142 228',55))
        if a!='⇮':top=join(top,path('M-94 -163V-215H-173V-304H173V-215H94V-163',48))
        else:top=join(top,h(-161,-94,94,48))
        if a=='⇬':top=join(top,h(-76,-109,109,48))
        if a=='⇭':top=join(top,vert(0,-99,393,44))
        save(a,top)
    pair('↬↫',join(arrow(small=True,l=-91),path('M-83 -223V124Q-83 233 -155 233Q-230 233 -230 124Q-230 0 -78 0',63)))
    save('↸',join(h(359,-250,250),line(-163,156,222,-294,71),path('M-184 -56V188H58',69)))
    q=join(arrow(y=193,l=-267,r=163,small=True),vert(232,193,371,61))
    save('↹',join(flip(q),rev(q)))
    for a,x,y in [('⬀',1,1),('⬁',-1,1),('⬂',1,-1),('⬃',-1,-1)]:
        save(a,move(white.transform(.79,.79,-.79,.79,0,0),s=x,v=y))
    pair('⇱⇲',join(path('M-228 -342V342H222',70),path('M243 -307L-93 195M-113 -25V216H94',65)),lambda p:rev(flip(p)))
    group='Technical signs'
    for ab,p in [('⌢⌣',path('M-249 -79Q0 182 249 -79',74)),('⌒⌓',path('M-246 -80Q-233 142 0 142Q233 142 246 -80',73))]:
        save(ab[0],p)
        save(ab[1],rev(p) if ab[0]=='⌢' else join(p,eq(-64)))
    pair('⟋⟍',line(-222,-324,222,324,77))
    save('⧵',line(-122,379,122,-379,73))
    save('⧶',join(flip(native('⧵')),eq(477)))
    save('⧷',join(native('⧵'),eq()))
    save('⧺',join(vert(-76,0,411,70),vert(76,0,411,70),h()))
    save('⧻',join(*[vert(x,0,411,65) for x in (-152,0,152)],h(0,-267,267)))
    pair('⊶⊷',join(circ(-157,0,116,54),circ(157,0,116),h(0,-69,69,62)))
    save('⧟',join(circ(-157,0,116,54),circ(157,0,116,54),h(0,-69,69,62)))
    save('⦙',join(*[circ(0,y,58) for y in (-318,-106,106,318)]))
    save('⦁',circ(r=141))
    save('⦂',join(circ(0,161,128,59),circ(0,-161,128,59)))
    save('∘',circ(r=155,b=63))
    for a,p in [('⦰',flip(native('∅'))),('⦱',eq()),('⦲',circ(r=82,b=46)),('⦳',arrow(small=True)),('⦴',flip(arrow(small=True)))]:
        if a=='⦰':save(a,p)
        else:save(a,join(move(native('∅'),y=-125,s=.87,v=.87),move(p,y=327,s=.81,v=.60 if a in '⦳⦴' else .91)))
    save('⌀',join(circ(r=211,b=65),line(-239,-239,239,239,65)))
    save('⟇',join(rev(wedge(-22)),circ(0,150,62)))
    save('⟐',join(diamond,circ(r=59)))
    save('⟑',join(wedge(),circ(0,-150,55)))
    for ab,p in [('⟢⟣',join(move(diamond,x=56,s=.76),h(0,-276,-100,64))),('⟤⟥',join(frame(61,0,393,393,60),h(0,-276,-105,64)))]:
        pair(ab,p)
    pair('⟝⟞',join(vert(-208,0,433,72),h(0,-200,244)))
    save('⟟',join(vert(0,-86,471),circ(0,251,120,62),h(-302,-182,182)))
    save('⟠',join(diamond,eq()))
    save('⟡',path('M0 249Q-91 63 -219 0Q-91 -63 0 -249Q91 -63 219 0Q91 63 0 249Z',52))
    save('⧠',poly((-216,-216),(-216,216),(98,216),(216,123),(216,-216),(-98,-216),t=66))
    save('⧴',join(move(arrow(small=True),x=72,s=.72),circ(-197,114,52),circ(-197,-114,52)))

    group='Diagonal and circular arrows'
    def diag(ends,weight=69):
        p=line(-203,-258,203,258,weight)
        tip=poly((247,307),(75,292),(33,219),(156,230),(130,103),(212,140))
        if 1 in ends:p=join(p,tip)
        if -1 in ends:p=join(p,rev(flip(tip)))
        return p
    pair('⤢⤡',diag([1,-1]))
    for a,s,v in [('⤣',-1,1),('⤤',1,1),('⤥',1,-1),('⤦',-1,-1)]:
        p=join(path('M49 -214L-34 -282Q-108 -339 -170 -269Q-210 -213 -147 -132L191 265',68),
               poly((247,307),(75,292),(33,219),(156,230),(130,103),(212,140)))
        save(a,move(p,s=s,v=v))
    for a in '⤧⤨⤩⤪⤫⤬⤭⤮⤯⤰⤱⤲':
        rise=diag([1] if a in '⤧⤨⤭⤮⤯⤱⤲' else [-1] if a in '⤩⤪' else [])
        fall=flip(diag([1] if a in '⤧⤪⤱⤲' else [-1] if a in '⤨⤩⤭⤮⤰' else []))
        if a in '⤫⤮⤰⤱':fall=minus(fall,line(-149,-190,149,190,184))
        if a in '⤬⤭⤯⤲':rise=minus(rise,line(-149,190,149,-190,184))
        save(a,join(rise,fall))
    pair('⤳⬿',join(path('M-527 -12Q-385 302 -206 82Q-124 -15 7 -15H495',74),vee(552,-15)),width=1200)
    for ab,sign in [('⥽⥼',1),('⥾⥿',0)]:
        p=join(h(0,-269,118),path('M67 -212Q223 -212 223 -107Q223 0 67 0Q223 0 223 107Q223 212 67 212',69))
        if not sign:p=rot(p)
        pair(ab,p,flip if sign else rev)
    pair('↷↶',join(path('M-239 -88Q-211 163 -4 163Q156 163 184 -72',68),
                  poly((180,-189),(18,-41),(22,40),(156,-70),(221,91),(277,43))))
    pair('↻↺',join(path('M221 36Q250 -210 6 -225Q-220 -225 -220 0Q-220 216 14 225',66),
                  poly((97,223),(-73,81),(-173,81),(-4,223),(-173,365),(-73,365))))
    for a in '⥀⥁':
        q=join(circ(0,0,265,62),move(vee(98,231,151,127,89)))
        save(a,q if a=='⥁' else flip(q))
    for a in '⟲⟳':
        p=join(path('M-349 12Q-325 352 0 352Q360 352 360 0Q360 -352 0 -352Q-224 -352 -316 -175',76),
               vee(0,0,165,202,96).transform(0,-1,1,0,-353,-97))
        save(a,p if a=='⟲' else flip(p))
    for a in '⤺⤻⤼⤽':
        p=join(path('M-433 -100Q-319 234 0 234Q316 234 441 -102',74),
               poly((466,-170),(230,-58),(196,30),(401,-56),(441,155),(499,95)))
        if a=='⤼':p=join(p,h(-86,-164,164))
        if a=='⤽':p=join(p,plus(0,-54,139,67))
        save(a,flip(p) if a in '⤺⤽' else rev(p) if a=='⤻' else p)
    group='Triangle and diamond operators'
    triangle=poly((-223,-195),(0,248),(223,-195),t=62)
    for a in '⨹⨺⨻◬◭◮⧊⧋⧍⧨⧩':
        p=triangle
        if a=='⨹':p=join(p,plus(0,-66,79,49))
        if a=='⨺':p=join(p,h(-64,-78,78,54))
        if a=='⨻':p=join(p,cross(0,-64,56,46))
        if a=='◬':p=join(p,circ(0,-53,57))
        if a in '◭◮⧨⧩':
            q=poly((-228,-204),(0,251),(0,-204))
            p=join(p,q if a in '◭⧨' else flip(q))
            if a in '⧨⧩':p=rev(p)
        if a=='⧊':p=join(move(p,y=-90),circ(0,330,56))
        if a=='⧋':p=join(move(p,y=32),h(-294))
        if a=='⧍':p=join(p,h(-195,-288,288,62))
        save(a,p)
    pair('⧏⧐',join(vert(219,0,425,69),poly((-174,0),(60,114),(60,-114),t=61)))
    save('⧫',poly((0,-352),(239,0),(0,352),(-239,0)))
    save('⧪',join(poly((-248,106),(0,372),(248,106),(0,-160)),vert(0,-177,257,68),vee(0,0,147,135,80).transform(0,-1,1,0,0,-359)))
    for a in '⧣⧤⧥':
        q=join(*[eq(y,69) for y in ([-151,0,151] if a=='⧥' else [-98,98])],
               line(-187,-280,41,280,62),line(-41,-280,187,280,62))
        save(a,join(move(q,y=-108),tilde(312,.68)) if a=='⧤' else q)
    save('⧢',join(h(-143),vert(0,4,356),vert(-193,4,356),vert(193,4,356)))
    save('⧦',join(vert(-195,0,491),vert(195,0,491),h(91,-192,192),h(-91,-192,192)))
    save('⧧',join(h(0),vert(0,-43,504),h(201,-152,152)))
    save('⨧',join(plus(-72,99,188,72),move(native('2'),x=160,y=-189,s=.44,v=.44)))
    save('⨨',join(plus(y=71),poly((-139,-271),(139,-271),(0,-98))))
    save('⨩',join(eq(-120),line(-57,25,22,259,78)))
    save('⨿',join(vert(-122),vert(122),h(-325)))
    pair('⨼⨽',join(h(-78),vert(199,15,255)),flip)
    save('⩗',poly((-192,-255),(-192,257),(-116,257),(-116,-79),(182,257),(277,257)))
    save('⩘',rev(flip(native('⩗'))))
    save('⩙',join(wedge(-52,w=231,z=235,t=70),rev(wedge(-52,w=231,z=235,t=70))))
    pair('⫚⫛',join(rev(cup(305,-142)),vert(0,35,680,71),eq(342)),lambda p:join(rev(cup(305,-142)),vert(0,35,680,71)))
    save('⫙',join(rev(cup(305,-219)),vert(0,-47,520)))
    save('⫝̸',join(native('∪'),vert(0,38,659),sl(0,453)))
    save('⫝',join(native('∪'),vert(0,38,659)))
    save('⫞',join(vert(192,0,627),eq()))
    pair('⫟⫠',join(eq(120),vert(0,-34,307)),rev)
    group='Accent and alphabet details'
    for a,b in [('≞','m'),('≝','def')]:
        pieces=[eq(-77),eq(-279)]
        for i,ch in enumerate(b):
            z=native(ch)
            left,bot,right,top=z.bounds
            factor=min(495/len(b)/(right-left),240/(top-bot))
            pieces.append(move(move(z,-(left+right)/2,-bot),x=(i-(len(b)-1)/2)*178,y=82,s=factor,v=factor))
        save(a,join(*pieces))
    for a,s in [('⩻',1),('⩼',-1)]:
        save(a,join(move(lt(-124,219),s=s),move(native('?'),y=281,s=.397,v=.397)))
    save('ℇ',native('Ɛ'))
    save('‥',join(circ(-126,-262,62),circ(126,-262,62)))
    save('⁇',join(*[move(native('?'),x=x,s=.53,v=.86) for x in (-139,139)]))
    save('―',h(0,-287,287,76))
    save('‗',join(h(-438),h(-578)))
    save('⏤',h(0,-254,254,74))
    save('⏥',poly((-491,-157),(236,-157),(491,157),(-236,157),t=76))
    save('⏢',poly((-222,-139),(222,-139),(72,139),(-222,139),t=66))
    save('⏣',join(poly(*[(238*sin(pi*i/3),238*cos(pi*i/3)) for i in range(6)],t=60),circ(r=137,b=49)))
    for a in '⎔⌬':
        p=poly(*[(245*cos(pi*i/3),245*sin(pi*i/3)) for i in range(6)],t=58)
        if a=='⌬':
            q=h(127,-68,68,36)
            p=join(p,*[q.transform(cos(t),sin(t),-sin(t),cos(t),0,0) for t in [0,2*pi/3,-2*pi/3]])
        save(a,p)
    save('⌗',join(vert(-150,0,532,69),vert(150,0,532,69),h(136),h(-136)))
    save('☼',join(circ(0,0,158,50),*[line(193*sin(i*pi/4),193*cos(i*pi/4),279*sin(i*pi/4),279*cos(i*pi/4),43) for i in range(8)]))
    save('♾',join(circ(r=274,b=53),move(native('∞'),s=.67,v=.67)))
    save('⃨',join(*[circ(i,-493,48) for i in (-149,0,149)]))
    save('⃩',path('M-216 323V478H216V323',61))
    save('⃪',flip(arrow(small=True)))
    save('⃥',line(-164,425,164,-425,69))
    save('⃦',join(vert(-90,0,888,61),vert(90,0,888,61)))
    save('⃰',move(native('∗'),y=518,s=.74,v=.74))
    save('⃝',circ(0,0,446,45))
    save('⃞',frame(0,0,711,919,46))
    save('⃟',poly((0,615),(490,0),(0,-615),(-490,0),t=48))
    save('⃤',poly((-569,-440),(0,618),(569,-440),t=47))

    group='Angles and corners'
    angle=poly((-249,-232),(-249,-151),(173,266),(228,210),(-146,-156),(248,-156),(248,-232))
    arc=path('M83 -275Q133 -28 -94 132',66)
    save('∡',join(angle,arc))
    save('⦛',flip(native('∡')))
    save('⦜',join(native('∟'),frame(-83,-107,226,212,57)))
    save('⦝',join(native('∟'),path('M-187 98Q69 98 69 -202',62),circ(-90,-112,43)))
    save('⦞',join(angle,move(native('s'),x=161,y=-24,s=.31,v=.32)))
    save('⦟',poly((-253,-177),(-253,-99),(229,153),(268,80),(-100,-104),(253,-104),(253,-177)))
    save('⦠',flip(native('∢')))
    pair('⦢⦣',rev(flip(angle)),rev)
    pair('⦤⦥',join(move(angle,y=64),h(-299)))
    pair('⦦⦧',path('M-239 114L-14 -114H239',77),lambda p:rev(flip(p)))
    for i,a in enumerate('⦨⦩⦪⦫⦬⦭⦮⦯'):
        tip=poly((259,274),(78,276),(12,208),(153,208),(153,67),(222,125))
        p=join(angle,arc,tip)
        if i>=4:p=p.transform(0,1,1,0,0,0)
        save(a,move(p,s=-1 if i%2 else 1,v=-1 if i%4>=2 else 1))
    save('⊾',join(native('∟'),path('M-172 91Q83 91 83 -191',65)))
    save('⊿',poly((-179,-206),(202,197),(202,-206),t=68))
    save('⟀',join(native('∟'),line(-169,-191,192,184,76)))
    save('⟊',join(vert(),h(0,-140,140)))
    pair('⟓⟔',join(vert(204,0,492),h(-207),circ(-39,21,59)),lambda p:rev(flip(p)))
    pair('⟎⟏',join(sq,wedge(w=207,z=226,t=66)),rev)
    save('⟒',join(cup(270,-251),vert(0,1,540)))
    for a,rows in [('⟚',2),('⟛',1)]:
        save(a,join(*[vert(x,0,563) for x in (-79,79)],*[h(y,-542,542) for y in ([-101,101] if rows==2 else [0])]))
    save('⧡',join(poly((-174,-49),(192,180),(192,-49),t=64),eq(-228)))
    save('⧌',join(triangle,move(native('s'),y=-39,s=.34,v=.36)))
    save('⫡',join(vert(),h(-331),move(native('s'),x=166,y=-123,s=.41,v=.43)))
    group='Tall and compact signs'
    save('⋇',join(cross(r=165),circ(0,207,53),circ(0,-207,53)))
    save('⋔',join(rev(cup()),vert(0,0,855,73)))
    save('⋕',join(vert(-103),vert(103),eq(-102),eq(102)))

    save('⊺',join(h(281),vert(0,-39,652)))
    save('∍',move(flip(native('∈')),s=.85,v=.82))
    save('϶',move(flip(native('ϵ')),y=0))
    save('∿',path('M-249 0Q-237 198 -129 198Q-32 198 0 0T129 -198Q237 -198 249 0',75))
    for a,under in [('≏',False),('≎',True)]:
        p=path('M-233 81H-121Q-121 234 0 234Q121 234 121 81H233',73)
        save(a,join(p,rev(p) if under else eq(-151)))
    save('⪮',join(move(native('≏'),y=-68),eq(322)))
    save('⌐',join(h(82),vert(-198,-32,301)))
    save('⌙',rev(native('⌐')))
    for a in '⋘⋙':
        p=join(*[move(lt(a=179,t=67,x=86),x=x) for x in (-178,0,178)])
        save(a,p if a=='⋘' else flip(p))

    save('‸',wedge(-415,w=202,z=173,t=74))
    save('⁃',h(0,-155,155,77))
    save('⁀',path('M-235 235Q0 532 235 235',59))
    for a,num in [('‶',2),('‷',3),('⁗',4)]:
        p=join(*[line(x-43,125,x+43,407,63 if num==4 else 72) for x in [(i-(num-1)/2)*(134 if num==4 else 165) for i in range(num)]])
        save(a,p if num==4 else flip(p))
    save('⃒',vert(0,0,934,67))
    save('⃓',vert(0,0,592,67))
    save('⃘',circ(0,13,193,58))
    save('⃫',join(line(-204,-358,25,358,63),line(-25,-358,204,358,63)))
    save('⅂',join(h(334,-168,201),vert(163,39,660)))
    save('⅃',rev(native('⅂')))
    save('⅄',join(vert(0,205,379),line(0,47,-195,-308,78),line(0,47,195,-308,78)))
    save('⅁',rev(flip(native('G'))))
    save('⯾',join(vert(207,0,570),h(-248)))
    group='Curved fences'
    for ab in ('⦓⦔','⦕⦖'):
        for side,a in enumerate(ab):
            base=c[ord(a)]
            for i,(n,extent) in enumerate(V[base]):
                m=extent//2
                parts=[]
                for x in ([-119,31] if ab=='⦕⦖' else [87]):
                    parts.append(path(f'M{x+100} {m-18} Q{x-144} 0 {x+100} {18-m}',62))
                parts.append(move(lt(a=210,t=70,x=245),s=-1 if ab=='⦕⦖' else 1))
                p=join(*parts)
                p=move(p,v=2*m/(p.bounds[3]-p.bounds[1]))
                save(a,flip(p) if side else p,alt=n if i else None)
                V[base][i]=(n,gly[n].yMax-gly[n].yMin)
    group='Set and logic operators'
    save('⩐',join(native('⩌'),move(native('⨳'),s=.45,v=.45)))
    group='Letterlike forms'
    save('℩',path('M-153 174H-60Q70 174 70 45V-330',87))
    save('ℾ',join(frame(-108,34,164,735,46),h(378,-173,224,46)))
    save('ℿ',join(frame(-150,34,152,735,43),frame(150,34,152,735,43),h(380,-220,220,43)))
    group='Technical signs'
    save('⧞',join(native('∞'),vert(0,0,673,60)))
    save('⧝',join(native('∞'),path('M-122 207Q0 478 122 207',62)))
    save('⨾',move(native('⨟'),s=.81,v=.84))
    # Selector for the review atlas, including retained forms.
    def family(k):
        if k<=0x20ff:return 'Combining marks and punctuation'
        if k<0x2190 or k>0xffff:return 'Letterlike and specialist forms'
        if k<0x2200 or 0x2900<=k<0x2980 or 0x2b00<=k<0x2b12:return 'Special arrow constructions'
        if k<0x2300:return 'Relations and roots'
        if k<0x2500:return 'Technical signs'
        if k<0x2700:return 'Pictographs and music'
        if k in (0x2993,0x2994,0x2995,0x2996):return 'Curved fences'
        if k>=0x2b00:return 'Other geometric signs'
        return 'Special operators'
    with open('Review.csv','w',newline='',encoding='utf-8-sig') as output:
        wr=csv.writer(output)
        wr.writerow(['Unicode','Name','Family','Action','Advance','Page'])
        for i,k in enumerate(ids):
            group,decision=records.get(k,(family(k),'Retained'))
            wr.writerow([f'U+{k:04X}',ud.name(chr(k)),group,decision,f['hmtx'][c[k]][0],i//80+1])
    print(len(records),'reworked /',len(ids)-len(records),'retained')

