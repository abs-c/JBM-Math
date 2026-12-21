from rhythm import *
import numpy as np, wave
from scipy.signal import butter,sosfilt
S=48000
rng=np.random.default_rng(240)
a=np.zeros((46*S,2))
def mix(start,x,pan=0):
 i=int(S*start)
 if i<0 or i>=len(a):return
 x=x[:len(a)-i]
 a[i:i+len(x),:]+=x[:,None]*np.sqrt([1-pan,1+pan])
def time(d):return np.arange(round(S*d))/S
def noise(t,hz=5000,kind='low'):
 return sosfilt(butter(2,hz,fs=S,btype=kind,output='sos'),rng.normal(size=len(t)))
def pitch(n):return 440*2**((n-69)/12)
tau=2*np.pi
def hit(s,n,g=.13,d=1.5,pan=0,mode='key'):
 t=time(d);p=tau*pitch(n)*t
 if mode=='key':
  y=np.sin(p+1.25*np.sin(2*p)*np.exp(-20*t))+.28*np.sin(p*2.003)+.13*np.sin(p*3.998)*np.exp(-10*t)
  env=(1-np.exp(-550*t))*np.exp(-5*t/d)
 elif mode=='bass':
  y=np.sin(p)+.27*np.sin(2*p)+.15*np.sin(3*p)*np.exp(-8*t)
  env=(1-np.exp(-100*t))*np.exp(-2*t/d)
 else:
  y=(np.sin(p)+np.sin(p*1.003))*.5+.18*np.sin(2*p)
  env=np.sin(np.pi*t/d)**1.8
 y=y*g*env*np.minimum(1,(d-t)*50)
 mix(s,y,pan)
 if mode=='key':
  mix(s+.375,y*.18,-pan);mix(s+.75,y*.08,pan)
def click(s,p=.0,g=.21):
 t=time(.105);v=rng.uniform(.84,1.18)
 z=noise(t,4900)*np.exp(-170*t)+.55*np.sin(tau*730*v*t)*np.exp(-95*t)+.45*np.sin(tau*280*v*t)*np.exp(-52*t)
 mix(s,g*z,p);mix(s+.047,g*.35*z[::-1]*0+g*.32*z,-p)
def sweep(s,d):
 t=time(d);y=noise(t,1800)*np.sin(np.pi*t/d)**3
 mix(s,y*.13,-.55);mix(s+.018,y*.11,.55)
for f in [240,480,720,1020,1275,1560,2100,2280,2520]:sweep(f/FPS-.29,.58)
for f in keytimes():click(f/FPS,.48*np.sin(f*.057),.19)
for i in range(13):
 pan=(i-6)*.11
 click(land(i,6)/FPS,pan,.19)
 for j in [4,2,0]:click(land(i,j)/FPS,pan,.052)
 hit(pulse(i,3)/FPS,[74,78,81,85,86,85,81,78,74,71,69,66,62][i],.05,.63,pan)
 click(exit_at(i,6)/FPS,pan,.066)
for i in range(1,4):
 for j in [0,1]:
  s=flip(i,j)/FPS-6
  click(s,(-1)**j*.32,.16)
  if not j:sweep(s-.145,.39)
chords=[(38,[54,57,61,64]),(33,[52,56,59,61]),(35,[50,54,57,61]),(31,[50,54,57,59]),(38,[52,54,57,61]),(37,[52,56,59,64]),(35,[50,54,57,62]),(31,[50,54,57,61])]
for bar in range(22):
 s=bar*2
 if bar>=6:bar+=3
 root,notes=chords[bar%8] if bar<24 else chords[0]
 quiet=bar in [14,15,22,23,24]
 for j,n in enumerate(notes):
  hit(s+.012*j,n,.039,3.2,(j-1.5)*.42,'pad')
  hit(s+.012*j,n,.058 if quiet else .042,2,(j-1.5)*.32)
 if bar>=0:hit(s,root,.215,1.85,0,'bass')
 if not quiet:
  hit(s+1.24,root+12,.14,.49,0,'bass')
  for i in [0,1] if bar<6 else [0,1,1.75] if bar%2 else [0,.75,1.25]:
   t=time(.38);mix(s+i,.46*np.sin(tau*(49*t+2.9*(1-np.exp(-38*t))))*np.exp(-13*t))
  for k in [.5,1.5]:
   t=time(.19);mix(s+k,.126*(noise(t,7800)+np.sin(tau*194*t)*np.exp(-18*t))*np.exp(-24*t),.06)
  for k in range(8):
   t=time(.1);mix(s+k*.25+.014*(k%2),noise(t,8400,'high')*(.059 if k%2 else .022)*np.exp(-53*t),(-1)**k*.35)
 if bar<24:
  seq=([2,1,0,3],[1,3,2,0],[0,2,3,1],[3,1,2,0])[bar%4]
  for j,i in enumerate(seq):
   if bar<6:continue
   if (quiet and j in (1,3)) or (bar%4==3 and j==3):continue
   hit(s+[0,.375,.875,1.5][j],notes[i]+12,.097,1.34,(j-1.5)*.23)
for j,n in enumerate([62,69,76,78,81,86]):hit(42+j*11/60,n,.089,2.65,j*.18-.5)
for j,start in enumerate([2,8,21.25,42]):
 for k,n in enumerate([81,88,93]):
  hit(start+.056*k,n,.062,1.05,(k-1)*.4)
for j in range(8):
 hit(j*.25,[62,66,69,73,74,73,69,66][j],.13,.94,0)
for j in range(4):
 hit(8+j*.5,[64,66,69,73][j],.14,1.5,.22*j-.3)
 hit(10+j*.25,[76,73,69,66][j],.115,.9,.22*j-.3)
 click(10+j*.25,.25*j-.4,.13)
for j in range(4):hit(4.5+.5*j,[62,66,69,74][j],.125,1.1)
sweep(36.14,.72)
for s in [36.5,38,41.75]:click(s,.02,.19)
for start,chord in [(13.5,[74,78,81,85]),(18.5,[74,78,81,86]),(23.0,[76,81,85,88])]:
 t=time(1.19)
 env=np.sin(np.pi*t/1.19)**2
 z=(noise(t,3900)*.096+.027*np.sin(tau*(310*t+370*t*t)))*env
 mix(start-.07,z*(1-t/1.19),-.94);mix(start-.07,z*t/1.19,.94)
 for j,n in enumerate(chord):
  hit(start+.5+j*.1666667,n,.078,1.04,-.75+.5*j)
  click(start+.5+j*.1666667,-.75+.5*j,.082)
a=np.tanh(a*1.46)
a[-S:]*=np.linspace(1,0,S)[:,None]
with wave.open('MixFinal.wav','wb') as w:
 w.setparams((2,2,S,0,'NONE',''));w.writeframes((a*30000).astype('<i2').tobytes())
