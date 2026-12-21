from pathlib import Path
import subprocess as sp,xml.etree.ElementTree as ET,json
from PIL import Image
from fontTools.svgLib.path import parse_path
import pathops,math
root=Path(__file__).resolve().parent.parent
for order,src in enumerate(['$ x_i^2 + y_i^2 = r_i^2 $','$ e^(i pi) + 1 = 0 $']):
 p=Path('compose'+str(order))
 p.with_suffix('.typ').write_text('#set page(width:auto,height:auto,margin:10pt,fill:none)\n#set text(font:"JBM Math",size:100pt)\n#show math.equation: set text(font:"JBM Math")\n'+src)
 for ext in ['svg','png']:
  sp.run(['typst','compile','--font-path',str(root/'dist'),str(p)+'.typ',str(p)+'.'+ext]+(['--ppi','288'] if ext=='png' else []),check=True)
 svg=ET.parse(str(p)+'.svg')
 pic=Image.open(str(p)+'.png').getchannel('A')
 layers={}
 for node in svg.findall('.//{*}symbol'):
  a=pathops.Path()
  for child in node.findall('{*}path'):parse_path(child.get('d'),a.getPen())
  layers['#'+node.get('id')]=a.bounds
 out=[]
 for group in svg.findall('.//{*}g'):
  for u in group.findall('{*}use'):
   x,y=map(float,group.get('transform').strip('matrix()').split()[-2:])
   x+=float(u.get('x'));y-=float(u.get('y'))
   l,d,r,h=layers[u.get('{http://www.w3.org/1999/xlink}href')]
   rect=(math.floor(4*(x+l)),math.floor(4*(y-h)),math.ceil(4*(x+r)),math.ceil(4*(y-d)))
   im=pic.crop(rect);im.save(f'{p}-{len(out)}.png')
   out.append([(rect[0]+rect[2]-pic.width)/2,(rect[1]+rect[3]-pic.height)/2])
 print(p,out)
 Path(str(p)+'.json').write_text(json.dumps(out))
