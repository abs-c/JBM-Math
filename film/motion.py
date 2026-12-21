from rhythm import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import *
from pathlib import Path
import subprocess as sp,sys,os
W,H=1920,1080
B='#233744';P='#fbf9f1';L='#bde5d6';U='#cdd9f8';G='#217567';R='#ffd3bb'
V='#515ea1';Y='#f5e6ac';A='#a34736';colors=[L,U,R,Y,P]
base=Path(__file__).resolve().parent
root=base.parent
os.chdir(base)
cn=os.environ.get('JBM_CJK_FONT','SourceHanSansSC-Bold.otf')
fonts=[str(root/'dist'/'JBMMath-Regular.ttf'),str(root/'dist'/'JBMMath-Bold.ttf'),str(cn)]
forms=['e^(i pi) + 1 = 0','cal(F) quad scr(F) quad frak(F) quad bb(F)','x','hat(f)(xi) = integral_(-infinity)^infinity f(x) e^(-2 pi i x xi) thin dif x','integral_(-infinity)^infinity e^(-x^2) thin dif x = sqrt(pi)','x_i^2 + y_i^2 = r_i^2','x_i^2 + y_i^2 = r_i^2','a_(n+1) = sqrt(1 + a_n)','sum_(k=0)^infinity x^k/k! = e^x','lim_(n -> infinity) lr( (1+1/n) )^n = e','e^(i x) = cos x + i sin x','cal(F)','scr(F)','frak(F)','bb(F)']
forms += ['sum_(n=1)^infinity 1/n^2 = pi^2/6','product_(k=1)^n k = n!', 'nabla times bold(E) = -(partial bold(B))/(partial t)', 'mat(cos theta, -sin theta; sin theta, cos theta)', 'det mat(a,b;c,d) = a d-b c', 'f(x) = cases(x^2 quad & x>=0, -x quad & x<0)', 'root(3,1+sqrt(1+x^2))', 'overbrace(x_1 + dots.h + x_n,n)', 'sum_(i=1)^n (x_i-overline(x))^2', 'integral.cont_(partial S) bold(F) dot dif bold(r) = integral.double_S (nabla times bold(F)) dot dif bold(S)', 'cal(Z) = sum_i e^(-beta E_i)', 'bb(E)[X^2] - bb(E)[X]^2','frak(g) = frak(s l)(2,bb(C))','x_(i_j)^(n^2) quad a_(k+1)^(m-1)', 'scr(L){f}(s) = integral_0^infinity e^(-s t) f(t) thin dif t','a^2+b^2=c^2','cal(A) quad cal(B) quad cal(C)','scr(A) quad scr(B) quad scr(C)','frak(A) quad frak(B) quad frak(C)','bb(A) quad bb(B) quad bb(C)']
forms += [f'{style}({ch})' for style in ('cal','scr','frak','bb') for ch in 'ABC']
def assets():
 s='#set page(width:auto,height:auto,margin:14pt,fill:none)\n#set text(font:"JBM Math",size:115pt,fallback:false)\n'
 s+='\n#pagebreak()\n'.join('#[\n#show math.equation: set text(font:"JBM Math",weight:"'+('bold' if i==6 else 'regular')+'")\n$ '+x+' $\n]' for i,x in enumerate(forms))
 Path('formula.typ').write_text(s,encoding='utf8')
 sp.run(['typst','compile','--font-path',str(root/'dist'),'formula.typ','eq-{p}.png','--ppi','190'],check=True)
@lru_cache(500)
def mask(s,size,face):
 f=ImageFont.truetype(fonts[face],size)
 x,y,u,v=f.getbbox(s,anchor='ls')
 m=Image.new('L',(u-x+8,v-y+8))
 ImageDraw.Draw(m).text((4-x,4-y),s,255,font=f,anchor='ls')
 return m.crop(m.getbbox()) if m.getbbox() else m
@lru_cache(50)
def eq(i):
 m=Image.open('eq-%d.png'%(i+1)).getchannel('A')
 return m.crop(m.getbbox())
def sat(t):return min(1,max(0,t))
def e(t):
 t=sat(t);return t*t*(3-2*t)
def pop(t):
 t=sat(t)-1;return 1+2.3*t**3+1.3*t*t
def put(m,x,y,c,w=None,clip=None,angle=0):
 if w is not None:
  if w<2:return
  m=m.resize((round(w),max(1,round(w*m.height/m.width))),Image.Resampling.BILINEAR)
 if angle:m=m.rotate(angle,expand=True,resample=Image.Resampling.BILINEAR)
 x,y=round(x-m.width/2),round(y-m.height/2)
 if clip:
  a,b,d,f=clip;l=max(0,round(a-x));r=min(m.width,round(d-x));u=max(0,round(b-y));v=min(m.height,round(f-y))
  if l>=r or u>=v:return
  m=m.crop((l,u,r,v));x+=l;y+=u
 im.paste(c,(x,y,x+m.width,y+m.height),m)
def word(s,x,y,size,c,face=0,**kw):put(mask(s,size,face),x,y,c,**kw)
def box(x,y,a,b,c):
 if a>x and b>y:draw.rectangle((x,y,a,b),fill=c)
def dot(x,y,r,c):
 if r>0:draw.ellipse((x-r,y-r,x+r,y+r),fill=c)
def line(pts,c,w=3):draw.line(pts,fill=c,width=w,joint='curve')
def ring(x,y,r,c,w=3):
 if r>0:draw.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)
def bg(c):box(0,0,W,H,c)
def typeset(s,t,step,y,size,c,accent,face=1):
 pitch=.6*size;left=(W-len(s)*pitch)/2
 for j,ch in enumerate(s):
  q=(t-j*step)/.13
  if q>0 and ch!=' ':word(ch,left+(j+.5)*pitch,y+26*(1-pop(q))+(size*.084 if ch.islower() and ch not in 'bdfhklt' else 0),size,c if j<3 else G,face)
 x=left+min(len(s),max(0,int(t/step)+1))*pitch
 if t<len(s)*step or int(t*4)%2==0:box(x+8,y-.43*size,x+size*.085,y+.43*size,accent)
def fit(i,x,y,w,h,c,scale=1):
 m=eq(i);put(m,x,y,c,min(w,h*m.width/m.height)*scale)
def glyph(ch,x,y,w,h,c,scale=1,ang=0,face=0):
 if scale<=0:return
 m=mask(ch,240,face)
 put(m,x,y,c,min(w,h*m.width/m.height)*scale,angle=ang)
def panel(x,y,w,h,c):box(x-w/2,y-h/2,x+w/2,y+h/2,c)
def old(t):
 global im,draw
 im=Image.new('RGB',(W,H),P);draw=ImageDraw.Draw(im)
 k=int(t/4);u=t%4
 if k in (0,14):
  start=k==0
  if not start:bg(L)
  for j,row in enumerate(['∫ℝ𝒜∆𝟠ℭ∂⇌𝜋ℵ𝔤','≜𝒻Ω𝟞ℂ∑⊕𝜆∞ℏ∇']):
   for i,ch in enumerate(row):
    q=e((u-.04*(10-i if j else i))/.52) if not start else 1
    y=[160,920][j]+sin(3*u+i*.56+j)*22
    x=150+i*162
    if start and u>3:
     q*=1-e((u-3.5-.025*i)/.25)
    panel(x,y,151*q,181*q,colors[(i+j)%4] if start else P)
    glyph(ch,x,y,99,119,[G,V,A,B][(i+j)%4],q)
  if start:
   typeset('JBM Math',u+.00001,15/60,486,314,B,G)
   q=e((u-2.0)/.27)
   word('一款等宽风味的数学字体',960,722,74,G,2,w=803*q)
  else:
   for j,ch in enumerate('JBM Math'):
    if ch==' ':continue
    z=pop((u-11*j/60)/.45)
    old='∫ℬ𝕄 𝔐α†ℎ'[j]
    if z<.5:glyph(old,221+j*210,540,144,229,V,1-2*z)
    else:
     m=mask(ch,350,1);put(m,221+j*210,540+(33 if ch=='a' else 0),B,m.width*(2*z-1))
   if u>1.5 and (int(u*3)%2 or u>3.25):box(1807,394,1829,683,G)
 elif k==11:
  split=960+1020*cos(pi*e((u-1.32)/1.32))
  bg(U);box(0,0,split,H,P)
  for j in range(3):
   y=226+315*j
   for face,(fg,clip) in enumerate([(B,(0,0,split,H)),(V,(split,0,W,H))]):
    if j==1:put(eq(5+face),960,y,fg,1300,clip)
    else:word('Aa Bb Cc' if j==0 else '0123456789',960+(1 if j==0 else -1)*120*sin(u*1.57),y,176,fg,face,clip=clip)
  panel(split,540,9,1080,V)
 elif k==13:
  for j in range(3):
   r=(159+142*j)*(1+.048*sin(pi*u+j))
   ring(960,540,r,colors[j],3)
   count=10+10*j
   row=['𝒜ℬ𝒞𝒟ℰℱ𝒢ℋℐ𝒥','⊗⊕⋆≔⊞⇌ℵπ∑∮∂∇∞∏⊙∅ℤℝℕℂ','αβγδεζηθικλμνξοπρστυφχψωϑϕϱϵϖς'][j]
   for i in range(count):
    a=i*2*pi/count+(-1)**j*(.55*u+e(u/1.2)*.73)
    glyph(row[i%len(row)],960+r*cos(a),540+r*sin(a),60,67,[A,G,V][j],1-e((u-3.05-.17*j)/.5))
  glyph('∞',960,540,144,92,G,1+.1*sin(u*2*pi))
  for side in (-1,1):
   for j in range(4):
    glyph('→↦⇒⇢'[j] if side==-1 else '←↤⇐⇠'[j],960+side*(724+57*cos(3*u+j)),275+j*180,169,99,V)
  dot(960,540,1120*e((u-3.54)/.46),L)
 return im
import json
pine='#167663';iris='#6354a0';rust='#a44930';slate='#788183';ink='#283f4a'
codes=['$ x_i^2 + y_i^2 = r_i^2 $','$ e^(i pi) + 1 = 0 $']
sourcefont=str(root/'src'/'JBM'/'JetBrainsMono-Regular.ttf')
@lru_cache(250)
def codechar(ch,size):
 f=ImageFont.truetype(sourcefont,size)
 l,d,r,h=f.getbbox(ch,anchor='ls')
 a=Image.new('L',(r-l+6,h-d+6))
 ImageDraw.Draw(a).text((3-l,3-d),ch,255,font=f,anchor='ls')
 b=a.getbbox()
 return a.crop(b),(b[0]+b[2])/2+l-3,(b[1]+b[3])/2+d-3
def token(c):
 return slate if c in '$(){} ' else rust if c.isdigit() else iris if c in '^_+=-' else pine if c in 'ixyr' else ink
def textline(src,clrs,size,base,count,caret=True,x=None):
 step=size*.6
 if x==None:x=960-step*len(src)/2
 for i,ch in enumerate(src[:count]):
  if ch==' ':continue
  m,l,h=codechar(ch,size)
  put(m,x+i*step+l,base+h,clrs[i])
 if caret:box(x+count*step,base-size*.86,x+count*step+8,base+size*.2,pine)
def label2(s,x,y):
 word(s,x,y,52,slate,0)
@lru_cache(2)
def parsed(n):
 items=json.loads(Path(f'compose{n}.json').read_text())
 return [(Image.open(f'compose{n}-{i}.png').copy(),x,y) for i,(x,y) in enumerate(items)]
import numpy as np
from scipy.ndimage import label,find_objects
latex=r'\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}'
@lru_cache(1)
def maths():
 a=Image.open('gaussian.png');a=a.crop(a.getbbox())
 alpha=np.asarray(a.getchannel('A'))
 labs,n=label(alpha>90)
 ids=[j for j,(y,x) in enumerate(find_objects(labs),1) if x.stop-x.start>5]
 groups=[[2],[13],[12],[0],[7],[6],[3],[1],[5],[8],[10,11],[4],[9]]
 out=[]
 for l in groups:
  m=Image.fromarray(np.where(np.isin(labs,[ids[i] for i in l]),alpha,0).astype('uint8'))
  x,y,r,b=m.getbbox();out.append((m.crop((x,y,r,b)),(x+r-a.width)/2,(y+b-a.height)/2))
 return out
def blend(a,b,p):
 return tuple(round(int(a[i:i+2],16)*(1-p)+int(b[i:i+2],16)*p) for i in (1,3,5))
def place3(m,x,y,w,h,col,ang):
 if min(w,h)<1:return
 m=m.resize((round(w),round(h)),Image.Resampling.BILINEAR)
 put(m,x,y,col,angle=ang)
def sparkle(x,y,r,c):
 if r>1:draw.polygon([(x,y-r),(x+.2*r,y-.22*r),(x+r*.75,y),(x+.2*r,y+.22*r),(x,y+r),(x-.2*r,y+.22*r),(x-.75*r,y),(x-.2*r,y-.22*r)],fill=c)
def compose(n,u):
 paper='#f8f8f3';bg(paper)
 src=(codes+[latex])[n]
 size=[104,117,58][n];pitch=.6*size;left=960-len(src)*pitch/2
 base=540+.31*size
 cols=[token(c) for c in src]
 if n==0:
  pairs=[(i,1) for i in (2,6,4,8,10,14,12,16,18,22,20)]
  arcs=[25,-180,135,-33,50,-170,155,-40,50,-167,146]
 elif n==1:
  cols[7:9]=[iris,iris]
  pairs=[(i,2 if i==7 else 1) for i in (2,5,7,11,13,15,17)]
  arcs=[64,-224,-200,125,164,75,-90]
 else:
  cols=[slate if c in '_^{}\\,' else ink for c in src]
  pairs=[(0,4),(6,1),(7,6),(16,6),(24,1),(27,1),(28,1),(30,1),(34,1),(35,1),(37,1),(39,5),(45,3)]
  for (idx,num),col in zip(pairs,[pine,rust,pine,pine,ink,rust,ink,rust,ink,ink,iris,pine,iris]):cols[idx:idx+num]=[col]*num
  arcs=[0,110,158,-170,99,-113,-93,-150,74,74,40,-78,68]
 shapes=maths() if n==2 else parsed(n)

 typetime=[72,63,93][n]/60
 switch=[1.5,1.5,1.75][n]
 count=sum(round(u*60)>=tick(0,round(typetime*60),i,len(src)) for i in range(len(src)))
 # A compressed pass of the caret rolls the source in place.
 v=(u-switch)/.65
 live=set()
 for j,((i,length),(m,dx,dy)) in enumerate(zip(pairs,shapes)):
  live.update(range(i,i+length))
  delay=(34 if n==2 and j==9 else i)/len(src)*.65
  z=sat((u-switch-delay)/.91)
  a=e(z)
  if count<=i:continue
  text=src[i:i+length]
  if z==0:
   textline(text,cols[i:i+length],size,base,min(length,count-i),False,left+i*pitch)
   continue
  sx=left+(i+length/2)*pitch;sy=540
  srcm=mask(text,size,0)
  if length==1:
   srcm,l,h=codechar(src[i],size);sx=left+i*pitch+l;sy=base+h
  scale=[.686,.78,.815][n]*(1+.025*e((u-switch-1.45)/.52))
  ex=960+scale*dx;ey=540+scale*dy
  def loc(p):
   return sx+(ex-sx)*p,sy+(ey-sy)*p+arcs[j]*sin(pi*p)
  x,y=loc(a)
  col=cols[i]
  if .02<a<.995:
   # Tapered comet strokes behind the moving letters.
   trail=min(a,.32)*(1-e((a-.74)/.26))
   for b in range(12):
    p0=loc(a-trail*(12-b)/12);p1=loc(a-trail*(11-b)/12)
    line([p0,p1],blend(paper,col,(b+1)*.048),3+b//2)
   for side in [-1,1]:
    px,py=loc(max(0,a-.15))
    dot(px+side*19,py+side*30*sin(pi*a),4*sin(pi*a),col)
  # Page-turn silhouette: glyph collapses edge-on at the substitution.
  turn=e((z-.075)/.77)
  angle=(1 if j%2 else -1)*sin(pi*turn)*13
  if n==2 and j in (8,9):angle=0
  if .09<turn<.91:
   spread=sin(pi*turn)
   for b in (-1,1):
    sparkle(x+b*44*spread,y+b*52*spread,11*spread,blend(paper,col,.67))
  if turn<.5:
   place3(srcm,x,y,srcm.width*cos(pi*turn),srcm.height*(1+.18*sin(pi*turn)),col,angle)
  else:
   f=-cos(pi*turn)
   if n==2 and j==11:
    w=max(1,round(m.width*f));put(m.crop((0,0,w,m.height)),x-scale*(m.width-w)/2,y,col,w*scale)
   else:place3(m,x,y,m.width*scale*f,m.height*scale*(1+.12*sin(2*pi*(1-turn))),col,angle)
  if .32<turn<.68:sparkle(x,y,24*(1-abs(turn-.5)/.18),col)
 for i,ch in enumerate(src[:count]):
  if i in live or ch==' ':continue
  m,l,h=codechar(ch,size)
  a=e((u-switch-i/len(src)*.65+.04)/.36)
  if a<1:put(m,left+i*pitch+l,base+h+(-1 if ch in '^({' else 1)*a*150,blend(cols[i],paper,a),m.width*(1-a),angle=a*80)
 if u<switch-.15:
  x=left+count*pitch;panel(x+3,540,7,size*1.08,pine)
 elif v<1.12:
  x=left+sat(1-(u-switch+.15)/.16)*len(src)*pitch if v<0 else left+v*len(src)*pitch
  if v>=0:
   q=sin(pi*v/1.12)
   panel(x,540,4,298*q,'#a4caba')
   sparkle(x,540-149*q,18*q,pine);sparkle(x,540+149*q,18*q,pine)
def sampleA(u):
 bg('#f8f8f3')
 for j,name in enumerate(['cal','scr','frak','bb']):
  x=313+431*j
  a=pop((u-j*.5+.02)/.31)
  if a<=0:continue
  z=e((u-1.84-j*.25)/.32)
  src=name+('(F)' if z<.5 else '(A B C)')
  col=[pine,iris,rust,ink][j]
  size=76 if z<.5 else 60
  textline(src,[col]*len(name)+[slate]+[ink]*(len(src)-len(name)-2)+[slate],size,252,len(src),False,x-len(src)*size*.3)
  panel(x,620,410,540*min(a,1),[L,U,R,Y][j])
  z=e((u-1.84-j*.25)/.32)
  if z<.5:fit(11+j,x,620,286,348,col,a*(1-2*z))
  else:
   for r in range(3):fit(35+j*3+r,x,625+(r-1)*161,195,133,col,2*z-1)
rows=['∈∉∋⊂⊆⊇⊄⋃⋂∅∧∨∃','↔⇄⇋⇈⇊⇔↣↤↦⤖⇝⇆⇢','⨁⊖⊗⊞⊠⊙⨀⊛⊟⊚⊘⊡⊔','∏∐∮∯∰⨋∝√∠∴∵∄∀','≈≅≡≔≕≠≝≌∼≍⊥⊨⊢','≤≥≪≫≺≻≼≽⩽⩾≲≳≮','◊⋄□△▽∡∟⊿⟨⟩⌊⌋⌈']
assert len(set(''.join(rows)+'∫ℝ𝒜∆𝟠ℭ∂⇌𝜋ℵ𝔤≜𝒻Ω𝟞ℂ∑⊕𝜆∞ℏ∇'))==113
def waterfall(f):
 for i in range(13):
  for j,row in enumerate(rows):
   arrive=land(i,j)
   q=e((f-arrive+34)/34)
   leave=e((f-exit_at(i,j))/22)
   if not q or leave>=1:continue
   x=960+133*(i-6)
   y=540+132*(j-3)-620*(1-q)+515*leave
   if y<64 or y>1016:continue
   vis=min(e((y-64)/76),e((1016-y)/76),q,1-leave)
   k=(i+2*j)%4
   c=[G,V,A,B][k]
   v=sin(pi*sat((f-pulse(i,j)+14)/28))**2
   panel(x,y,124*vis,124*vis,blend(colors[k],c,e((v-.35)/.29)))
   glyph(row[i],x,y,84,78,P if v>.49 else c,vis*(1+.13*v))
def gallery(f):
 bg('#f8f8f3')
 pairs=[(18,19),(20,21),(8,15),(29,24)]
 panel(960,540,1450*e((f-1920)/21),3,'#c0cfc8')
 for j in range(2):
  y=297+486*j
  for i,pair in enumerate(pairs):
   start=flip(i,j)-(12 if i==0 else 0)
   a=e((f-start+12)/24)
   b=e((f-flip(i+1,j)+12)/24)
   if a==0 or b==1:continue
   m=eq(pair[j])
   z=min(1450/m.width,334/m.height)
   # Synchronized roll through the optical center, alternating the hinge.
   rot=(1-a+b)*pi
   factor=cos(rot)
   if factor<0:continue
   place3(m,960,y+(-1 if j else 1)*(1-factor)*39,m.width*z,m.height*z*factor,[iris,pine][j],0)
def frame(t):
 global im,draw
 im=Image.new('RGB',(W,H),P);draw=ImageDraw.Draw(im)
 f=round(t*60)
 if t<4:return old(t)
 if t>=12:t+=6;f+=360
 if t<8:waterfall(f)
 elif t<12:sampleA(t-8)
 elif t<23:compose(0,t-18)
 elif t<27.25:compose(1,t-23)
 elif t<32:compose(2,t-27.25)
 elif t<41:gallery(f)
 elif t<44:return old(44+(t-41)*1.32)
 else:return old(t+8)
 # Rewind the finished equation into a single caret before the next line.
 if 18<=t<27.25:
  r=e((t-(22.69 if t<23 else 26.94))/.31)
  if r>0:
   at=round(960+(-786 if t<23 else -854)*r)
   w=max(1,round(W*(1-r)))
   page=im.crop((0,226,1920,960)).resize((w,734),Image.Resampling.BILINEAR)
   box(0,226,W,960,'#f8f8f3')
   im.paste(page,(at-w//2,226))
   if r>.91:panel(at,540,8,100,pine)
 return im

def proof():
 sheet=Image.new('RGB',(4*410,5*235),'#555')
 for i,t in enumerate([1,2.6,4.5,5,5.5,6,7,8.5,9.75,11.7,13,15,18,24.5,27,31,34,36,40,45]):
  sheet.paste(frame(t).resize((400,225)),(410*(i%4),235*(i//4)))
 sheet.save('sheet.jpg',quality=91)
if __name__=='__main__':
 if 'preview' in sys.argv:assets();proof()
 else:
  assets()
  p=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-i','Final.wav','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','Final.mp4'],stdin=sp.PIPE)
  for i in range(2760):
   if i%120==0:Path('progress.txt').write_text(str(i))
   p.stdin.write(frame(i/60).tobytes())
  p.stdin.close();assert p.wait()==0
