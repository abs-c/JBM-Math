"""Rebuild the 46-second promo from the released font files in ../dist."""
import os
import subprocess as sp
import sys
from pathlib import Path

film = Path(__file__).resolve().parent
root = film.parent
if not Path(os.environ.get('JBM_CJK_FONT', '')).is_file():
    raise SystemExit('Set JBM_CJK_FONT to SourceHanSansSC-Bold.otf')

def run(*args, cwd=film):
    sp.run(args, cwd=cwd, check=True)

run('lualatex','-halt-on-error','-interaction=nonstopmode','-output-directory=film','film/gaussian.tex',cwd=root)
run('pdftocairo','-png','-singlefile','-transp','-r','420','gaussian.pdf','gaussian')
for script in ['cuts.py','score.py']:
    run(sys.executable,script)
run('ffmpeg','-y','-loglevel','error','-i','MixFinal.wav','-af','volume=-7.7dB','-c:a','pcm_s24le','Final.wav')
run(sys.executable,'motion.py')
run(sys.executable,'cover.py')
run('ffmpeg','-loglevel','error','-y','-i','Final.mp4','-i','MixFinal.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','volume=-7.7dB','-c:a','aac','-b:a','256k','-movflags','+faststart','JBM-Math.mp4')
