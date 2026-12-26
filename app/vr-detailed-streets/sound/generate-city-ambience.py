"""Original, non-musical, five-minute simulated city ambience; no samples or speech."""
import numpy as np
from scipy.signal import butter,sosfilt
import wave,sys,math
from pathlib import Path
out=Path(sys.argv[1]);rate=32000;total=300*rate;rng=np.random.default_rng(24122026)
def layer(lo,hi):
 return butter(2,[lo,hi],btype='bandpass',fs=rate,output='sos')
filters={'wind':layer(45,320),'traffic':layer(33,560),'crowd':layer(240,1800),'hiss':layer(1100,6500),'leaf':layer(500,3000)}
states={k:[np.zeros((v.shape[0],2)) for i in range(2)] for k,v in filters.items()}
events=[(float(t)+float(rng.uniform(-2,2)),float(rng.uniform(4,10)),1 if i%2==0 else -1,float(rng.uniform(.75,1.18))) for i,t in enumerate([9,25,44,61,82,107,125,143,164,184,202,226,246,269,289])]
bird=[]
t=1.5
while t<298:
 for i in range(int(rng.integers(1,4))):
  bird.append((t+i*.17,float(rng.uniform(1850,3400)),float(rng.uniform(-.85,.85)),float(rng.uniform(.065,.13))))
 t+=float(rng.uniform(5,15))
def filtered(name,n,channel):
 y,states[name][channel]=sosfilt(filters[name],rng.normal(0,1,n),zi=states[name][channel]);return y
with wave.open(str(out),'wb') as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate)
 for i in range(0,total,rate):
  n=min(rate,total-i);t=(np.arange(n)+i)/rate
  gust=.8+.20*np.sin(t*.37)+.13*np.sin(t*.091)+.08*np.sin(t*1.25)
  murmur=.75+.14*np.sin(t*1.71)+.11*np.sin(t*2.51)+.10*np.sin(t*.31)
  z=[]
  for c in range(2):
   wind=filtered('wind',n,c)*.08*gust
   road=filtered('traffic',n,c)*.12*(.9+.17*np.sin(t*.27+c))
   people=filtered('crowd',n,c)*.033*murmur
   leaves=filtered('leaf',n,c)*.017*(.7+.3*np.sin(t*.67+c))
   hiss=filtered('hiss',n,c)
   z.append(wind+road+people+leaves)
   # Bus/vehicle passes: changing level and panning, non-tonal engine rumble.
   for center,width,direction,scale in events:
    if t[-1]<center-width*2 or t[0]>center+width*2:continue
    progress=(t-center)/width;env=np.exp(-progress**2*2.8);pan=np.tanh(progress*1.3)*direction
    ch=np.sqrt((1-pan)*.5 if c==0 else (1+pan)*.5)
    phase=2*np.pi*(47*(t-center)-.45*(t-center)**2)
    engine=(np.sin(phase)*.019+np.sin(phase*2+.4)*.006+filtered('traffic',n,c)*.22)*env*ch*scale
    brake=hiss*.021*np.exp(-((t-center-width*.24)/.65)**2)*ch
    z[c]+=engine+brake
   for start,f,pan,duration in bird:
    if t[-1]<start or t[0]>start+duration:continue
    q=(t-start)/duration;valid=(q>=0)&(q<1)
    if not valid.any():continue
    env=np.sin(np.pi*np.clip(q,0,1))**2*valid
    phase=2*np.pi*(f*(t-start)+.33*f*(t-start)**2/duration)
    ch=np.sqrt((1-pan)*.5 if c==0 else (1+pan)*.5)
    z[c]+=np.sin(phase)*env*.028*ch
  fade=np.minimum(np.minimum(t/.18,(300-t)/.18),1).clip(0,1)
  s=np.stack(z,axis=1)*fade[:,None]
  s=np.tanh(s*1.65)*.86
  w.writeframes((s*32767).astype('<i2').tobytes())
print('Rendered 300s stereo environmental ambience.')
