"""Check glyph cells in the rendered atlas and compare all reference mappings."""
from pathlib import Path
from tempfile import TemporaryDirectory
from fontTools.ttLib import TTFont
from PIL import Image
from supplement import classes
import numpy as np, csv, subprocess as sp
import uharfbuzz as hb
font=TTFont('JBMMath-Regular.ttf');cm=font.getBestCmap()
face=hb.Font(hb.Face(Path('JBMMath-Regular.ttf').read_bytes()))
codes=list(csv.DictReader(open('Coverage.csv',encoding='utf-8-sig')))
assert len(set(r['Unicode'] for r in codes))==len(codes)
for row in codes:
    k=int(row['Unicode'][2:],16)
    assert face.get_nominal_glyph(k)==font.getGlyphID(cm[k])>0
    assert row['Glyph']==cm[k]
with TemporaryDirectory() as d:
    sp.run(['pdftoppm','-r','108','-png','Atlas.pdf',d+'/grid'],check=True)
    files=sorted(Path(d).glob('grid-*.png'))
    assert len(files)==(len(codes)+119)//120
    missing=[]
    for p,file in enumerate(files):
        a=np.asarray(Image.open(file).convert('L'))
        for j,item in enumerate(codes[p*120:p*120+120]):
            x=(28+j%10*54.4)*1.5
            y=(49+j//10*58)*1.5
            cell=a[int(y+3):int(y+61),int(x+1):int(x+80)]
            if (cell<180).sum()<4:missing.append(item['Unicode'])
    print('Atlas raster /',len(files),'pages /',len(codes),'mapped cells / empty:',missing)
    assert not missing

