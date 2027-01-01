"""Loops of the music from the earlier films: The Letter Home and Four Birds. Same chords and melody, made in code, no recording.
Each loop wraps around on itself, so it can play for ever. Run: python make_music.py"""
import numpy as np,subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__)));R=44100;g=np.random.default_rng(5);hz=lambda m:440*2**((m-69)/12)
CH={'letter-home':([[38,45,54,57],[43,50,55,59],[45,52,57,61],[47,50,54,62],[43,50,55,62],[45,52,57,61]],[[62,66,69,74,69,66],[67,71,74,71,67,74],[69,73,76,73,69,76],[66,71,74,78,74,71],[67,74,71,79,74,71],[69,76,73,81,76,73]]),
'four-birds':([[38,45,50,57],[39,46,51,58],[43,50,55,58],[38,45,54,57]],[[62,63,66,69,66,63],[63,67,70,75,70,67],[62,67,70,74,70,67],[62,66,69,74,72,69]])}
def low(x,f):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(X/(1+(q/f)**4)**.5,len(x))
def make(name):
    pads,mel=CH[name];bar=6.32;N=int(bar*len(pads)*R);out=np.zeros((N,2))
    def put(x,t,v,pan):
        i=(int(t*R)+np.arange(len(x)))%N;np.add.at(out,i,np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*v*1.41)
    def pluck(m):
        p=int(R/hz(m));b=low(g.uniform(-1,1,p),1900);o=np.empty(int(2*R))
        for i in range(0,len(o),p):e=min(p,len(o)-i);o[i:i+e]=b[:e];b=.997*(.5*b+.5*np.roll(b,1))
        return o*np.linspace(1,0,len(o))
    for k,c in enumerate(pads):
        d=bar+1.6;x=np.arange(int(d*R))/R;e=np.minimum(1,np.minimum(x,d-x)/1.6)**1.5
        for j,m in enumerate(c):put(low(sum(np.sin(2*np.pi*hz(m)*h*(1+u)*x+g.random()*6)/h**1.7 for h in range(1,6) for u in(-.0015,.0018))*e,950),k*bar,.1,-.5+j/3)
        for b in range(6):
            p=pluck(mel[k][b])
            for echo,v in((0,.15),(.42,.05),(.84,.02)):put(p,k*bar+.25+b*1.052+echo,v,(-1)**b*.4)
    out*=.5/abs(out).max();subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(R),'-ac','2','-i','-','-b:a','128k',f'music/{name}.mp3'],input=out.astype('<f4').tobytes(),check=True);print(name,round(N/R,1),'s')
for n in CH:make(n)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','music/palace-src.ogg','-b:a','128k','music/palace.mp3'],check=True)
