# Time in integer video frames. Audio at 48 kHz has 800 samples per frame.
FPS=60
def tick(start,span,i,n):
 return start+round(span*i/n)
def land(i,j):
 return 270+5*i+5*(6-j)
def pulse(i,j):
 return 360+5*i+3*(j-3)
def exit_at(i,j):
 return 432+2*i+2*(6-j)
def flip(i,j):
 return (1920,2040,2160,2310,2460)[i]+6*j
def keytimes():
 for i in (0,1,2,4,5,6,7):yield 15*i
 for i in range(4):yield 480+30*i
 for f,d,n in [(1110,72,25),(1380,63,20),(1635,93,49)]:
  for i in range(n):yield tick(f-360,d,i,n)
 for i in (0,1,2,4,5,6,7):yield 2520+11*i

