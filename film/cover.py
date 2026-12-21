import motion as m
from PIL import Image,ImageDraw
m.im=Image.new('RGB',(1920,1080),m.P)
m.draw=ImageDraw.Draw(m.im)
for i,ch in enumerate('∫ℝ𝒜∆𝟠ℭ∂⇌𝜋'):
 x=185+194*i
 m.panel(x,183,186,225,m.colors[i%4])
 m.glyph(ch,x,183,137,158,[m.G,m.V,m.A,m.B][i%4])
for i,ch in enumerate("JBM Math"):
 if ch!=' ':m.word(ch,209+i*209,537+(32 if ch=='a' else 0),343,m.B if i<3 else m.pine,1)
m.box(1794,401,1819,673,m.pine)
m.panel(960,876,1737,242,'#e9eee9')
src=m.codes[1]
cols=[m.token(c) for c in src];cols[7:9]=[m.iris,m.iris]
m.textline(src,cols,77,903,len(src),False,157)
m.glyph('⟶',1200,878,114,60,m.slate)
for j,(a,x,y) in enumerate(m.parsed(1)):
 m.put(a,1530+x*.202,878+y*.202,cols[[2,5,7,11,13,15,17][j]],a.width*.202)
m.im.save('Cover.png')
m.im.resize((800,450)).save('mini.png')
# Extend the 16:9 cover by 180 px of matching paper at the top and bottom.
cover4x3=Image.new('RGB',(1920,1440),m.P)
cover4x3.paste(m.im,(0,180))
cover4x3.save('Cover-4x3.png')
