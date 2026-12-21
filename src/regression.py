"""Cross-engine and rendering checks for JBM Math 0.260. Run after build.py."""
import subprocess as sp, xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
import string, itertools, re, math
import numpy as np, pathops, freetype
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.svgLib.path import parse_path
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
fontpath=Path('JBMMath-Regular.ttf')
tt=TTFont(fontpath);cm=tt.getBestCmap()
def run(*args):sp.run(list(map(str,args)),check=True)
def positioned(svg):
    root=ET.parse(svg).getroot()
    symbols={}
    for elem in root.findall('.//{*}symbol'):
        p=pathops.Path()
        for d in elem.findall('{*}path'):
            parse_path(d.get('d'),p.getPen())
        symbols['#'+elem.get('id')]=p
    for group in root.findall('{*}g'):
        if not group.findall("{*}use"):continue
        x,y=map(float,group.get('transform').strip('matrix()').split()[-2:])
        for u in group.findall('{*}use'):
            yield symbols[u.get('{http://www.w3.org/1999/xlink}href')].transform(
                1,0,0,-1,x+float(u.get('x')),y-float(u.get('y')))
def compile_typ(src,d,stem,ext):
    file=d/(stem+'.typ');file.write_text(src,encoding='utf8')
    out=file.with_suffix('.'+ext)
    run('typst','compile','--font-path','.',file,out)
    return out
head='''#set text(font:"JBM Math",size:18pt,fallback:false)
#show math.equation: set text(font:"JBM Math",fallback:false)
'''
def script_test(d):
    base=string.ascii_letters+'αβγδεϵζηθικλμνξοπρστυφϕχψωΓΔΘΛΞΠΣΥΦΨΩ'
    cases=list(itertools.product(base,'ijfxaAgpTW0127νρσ'))
    cases += [(f'bold({a})',f'bold({b})') for a,b in itertools.product(base,'ijfwTW')]
    cases += [(chr(k), sub) for k,n in cm.items() if n.startswith(('hand','script')) for sub in 'iWj2']
    cases += [(f'cal({a})',sub) for a in string.ascii_letters for sub in 'iWj2']
    cases += [(f'bold(cal({a}))',sub) for a in string.ascii_letters for sub in 'iWj2']
    text=head+'#set page(width:650pt,height:auto,margin:5pt)\n'
    for i in range(0,len(cases),10):
        text+='$ '+' quad '.join(f'{a}_({b})^({b})' for a,b in cases[i:i+10])+' $\n'
    gl=list(positioned(compile_typ(text,d,'scripts','svg')))
    assert len(gl)==len(cases)*3,(len(gl),len(cases))
    collisions=[]
    for i,pair in enumerate(cases):
        a,b,c=gl[i*3:i*3+3]
        for label,x,y in [('sup',a,b),('sub',a,c),('both',b,c)]:
            if x.bounds[2]<=y.bounds[0] or y.bounds[1]>=x.bounds[3] or y.bounds[3]<=x.bounds[1]:continue
            if abs(pathops.op(x,y,pathops.PathOp.INTERSECTION).area)>.0001:
                collisions.append((pair,label))
    print('Script placements',len(cases),'collisions',len(collisions),collisions[:20])
    assert not collisions
def ft_test():
    face=freetype.Face(str(fontpath))
    for idx,n in enumerate(tt.getGlyphOrder()):
        face.load_glyph(idx,freetype.FT_LOAD_NO_SCALE | freetype.FT_LOAD_NO_HINTING)
        if tt['glyf'][n].numberOfContours:assert face.glyph.outline.n_points,n
    print('FreeType outlines OK:',face.num_glyphs)
if __name__=='__main__':
    ft_test()
    with TemporaryDirectory() as temp:script_test(Path(temp))

def dimensions(d):
    vals=sorted(set([.96,1,1.25,2,2.3,3.1,4.5,6,7.1,8.2,9.4,9.6,9.8,10,12.5,16,20,26,32]+[i*.6 for i in range(1,17)]))
    for ax in ['v','h']:
        targets=[v for v in vals if ax=='h' or v>=.94]
        text=head+'#set page(width:900pt,height:auto,margin:5pt)\n'
        for v in targets:
            term=f'lr([#box(height:{v/2+.33}em,baseline:0em,width:0pt)])' if ax=='v' else f'arrow(#box(width:{v}em,height:1pt))'
            text+='$ '+term+' $\n'
        path=compile_typ(text,d,ax,'svg')
        root=ET.parse(path).getroot()
        groups=[g for g in root.findall('{*}g') if g.findall('{*}use')]
        glyphs=iter(positioned(path))
        sizes=[]
        for i,g in enumerate(groups):
            parts=[next(glyphs) for u in g.findall('{*}use')]
            if ax=='v' and i%2:continue
            a=int(ax=='v')
            sizes.append((max(p.bounds[2+a] for p in parts)-min(p.bounds[a] for p in parts))/18)
        assert len(targets)==len(sizes)
        assert all(x<=y+.0001 for x,y in zip(sizes,sizes[1:]))
        for target,actual in zip(targets,sizes):
            if ax=='v':assert abs(target-actual)<.101,(target,actual)
            elif abs(target/.6-round(target/.6))<.00001:assert abs(target-actual)<.001,(target,actual)
            else:assert abs(target-actual)<.501,(target,actual)
        print(ax,len(targets),'target sizes / maximum error (em)',round(max(abs(a-b) for a,b in zip(targets,sizes)),4))
if __name__=='__main__':
    with TemporaryDirectory() as temp:dimensions(Path(temp))

def raster_test(d):
    # Vertical stems at many heights, including heights beyond the prebuilt set.
    text=head+'''#set text(size:10pt)
#set page(width:772pt,height:378pt,margin:10pt)
#for i in range(1,31) {
  place(top+left,dx:(i - 1)*25pt,dy:25pt,[$lr([#box(height:i*10pt,width:1pt)])$])
}
'''
    pdf=compile_typ(text,d,'stems','pdf')
    for app in ('pdftoppm','pdftocairo'):
        for dpi in (96,110,180,288):
            run(app,'-r',dpi,'-png',pdf,d/'stems')
            img=1-np.asarray(Image.open(d/'stems-1.png').convert('L'),dtype=float)/255.
            spreads=[]
            scale=dpi/72.
            for i in range(1,17):
                center=round((10+i*25+2.5)*scale)
                data=img[round(38*scale):round((30+i*20)*scale),center-round(1.6*scale):center+round(1.6*scale)].sum(axis=1)
                assert data.size and data.min()>.2,(app,dpi,i,data.min())
                spreads.append(float(data.std()/data.mean()))
            print(app,dpi,'DPI / 16 full stems / max coefficient of variation %.3f'%max(spreads))
            assert max(spreads)<.16
def math_checks():
    import uharfbuzz as hb
    f=hb.Font(hb.Face(fontpath.read_bytes()))
    for seq in ('ij','𝑖𝑗','𝐢𝐣','𝒊𝒋','𝒾𝒿','𝓲𝓳','𝔦𝔧','𝖎𝖏'):
        b=hb.Buffer();b.add_str(seq);b.guess_segment_properties();hb.shape(f,b,{'dtls':True})
        assert len(b.glyph_infos)==2
        for info in b.glyph_infos:
            g=tt['glyf'][tt.getGlyphName(info.codepoint)]
            assert g.yMax<600,seq
    print('dtls / regular, italic, bold and bold italic, Script & Fraktur OK')
    for cp,n in cm.items():
        import unicodedata as ud
        if ud.category(chr(cp))[0] not in 'CZ':assert tt['glyf'][n].numberOfContours,(cp,n)
    print('No blank printable mappings')
if __name__=='__main__':
    math_checks()
    with TemporaryDirectory() as temp:raster_test(Path(temp))

