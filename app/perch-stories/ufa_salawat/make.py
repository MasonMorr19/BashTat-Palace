"""Builds the level from level.json: narrator + Bashkort clips + made sound -> audio/<narrator>/*.mp3 and story.js
Run: python make.py [room ...]   (needs edge-tts, numpy and ffmpeg). Lines already spoken are kept in voices/en."""
import asyncio,hashlib,json,os,subprocess,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
SR=44100;VOICES={'andrew':('Andrew','en-US-AndrewNeural'),'ava':('Ava','en-US-AvaNeural'),'christopher':('Christopher','en-US-ChristopherNeural')};os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('audio',exist_ok=True)
BA=json.load(open('voices/ba/words.json',encoding='utf-8'))
MEAN=dict(qala='city',yilga='river',haykal='monument',maydan='square',halyq='people',basqys='steps',huqmaq='path',agas='tree',eskamya='bench',at='horse',batyr='hero',irkenlek='freedom',tash='stone',qylys='sword',yugan='bridle',yel='wind',yyr='song',qosh='bird',kuk='sky',il='country',tynyslyq='peace',
 s_eagle='This is the Salawat Yulayev monument.',s_gate='There are people here.',s_path='Here are a tree, a bench and a path.',s_heart='There is freedom here.',s_close='Here are a sword, a bridle and a stone.',s_listen='Here are wind, a bird and a song.',s_lookout='Here are a country, the sky and peace.')
LEVEL=json.load(open('level.json',encoding='utf-8'))
rng=np.random.default_rng(8)
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').astype(float)
def voice(y,db):
    q=np.where(abs(y)>.01)[0];y=y[max(0,q[0]-900):q[-1]+3500].copy();y*=10**(db/20)/np.sqrt((y[abs(y)>.015]**2).mean());y=np.tanh(y*1.02);n=1800;y[-n:]*=np.linspace(1,0,n);return y
T=lambda s:np.arange(int(s*SR))/SR
def noise(s,lo,hi):
    n=int(s*SR);f=np.fft.rfftfreq(n,1/SR);X=np.fft.rfft(rng.standard_normal(n))*((f>lo)&(f<hi))/np.maximum(f,60)**.5;y=np.fft.irfft(X,n);return y/abs(y).max()
def flute(f,s,a=.16):
    t=T(s);e=np.minimum(1,t/.07)*np.minimum(1,(s-t)/.12);ph=2*np.pi*f*(t+.0009*np.sin(2*np.pi*5*t)*np.minimum(1,t/.3)/5);return a*e*(np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+.05*noise(s,900,5000))
def fx(n):
    if n=='eagle':t=T(1.1);return .1*np.sin(2*np.pi*(2300*t-420*t*t))*np.exp(-2.4*t)*(1+.5*np.sin(2*np.pi*26*t))*np.minimum(1,t/.03)
    if n=='dive':t=T(1.7);return .3*noise(1.7,200,2600)*np.sin(np.pi*t/1.7)**2
    if n=='wind':t=T(3.2);return .34*noise(3.2,120,1100)*np.sin(np.pi*t/3.2)*(1+.4*np.sin(2*np.pi*.9*t))
    if n=='hooves':
        y=np.zeros(int(1.7*SR))
        for k,a in zip((0,.17,.42,.59,.9,1.07),(1,.8,1,.8,.7,.5)):
            t=T(.14);h=.34*a*np.exp(-38*t)*(np.sin(2*np.pi*170*t)+.5*noise(.14,300,1800));i=int(k*SR);y[i:i+len(h)]+=h
        return y
    if n=='ring':t=T(1.6);return .1*np.exp(-2.8*t)*sum(np.sin(2*np.pi*f*t)/(i+1) for i,f in enumerate((1480,2230,3710)))
    if n=='quray':return np.concatenate([flute(f,s) for f,s in((440,.5),(523.3,.35),(587.3,.7),(523.3,.3),(440,.35),(392,.4),(440,1.1))])
    if n=='steps':
        y=np.zeros(int(2.3*SR))
        for k in range(4):h=.2*noise(.12,500,2600)*np.exp(-30*T(.12));i=int((.1+k*.52)*SR);y[i:i+len(h)]+=h
        return y
    if n=='land':t=T(1.1);return .4*noise(1.1,250,2200)*(.5+.5*np.sin(2*np.pi*7*t))**2*np.exp(-2.2*t)*np.minimum(1,t/.05)
    if n=='snort':t=T(.9);return .34*noise(.9,160,1500)*(.55+.45*np.sin(2*np.pi*31*t))*np.minimum(1,t/.05)*np.exp(-4*t)
    if n=='page':t=T(.5);return .2*noise(.5,1800,7000)*np.sin(np.pi*t/.5)**2
    if n=='bell':t=T(3);return .1*np.exp(-1.5*t)*(np.sin(2*np.pi*587.3*t)+.4*np.sin(2*np.pi*1174.6*t)+.2*np.sin(2*np.pi*1768*t))*np.minimum(1,t/.006)
    if n=='wings':t=T(1.6);return .5*noise(1.6,350,3200)*(.5+.5*np.sin(2*np.pi*11*t))**3*np.exp(-1.6*t)*np.minimum(1,t/.04)
CITY=None
def bed(kind,n):
    """The air of the room, under everything."""
    global CITY;s=n/SR+.02;t=np.arange(n)/SR;w=lambda lo,hi:noise(s,lo,hi)[:n];slow=lambda f,d:1-d+d*np.sin(2*np.pi*f*t+1)
    if kind=='wind':y=.03*w(110,800)*slow(.13,.5)
    elif kind=='storm':y=.045*w(90,900)*slow(.19,.55)+.012*w(900,2600)*slow(.31,.7)
    elif kind=='river':y=.018*w(300,2200)*slow(.23,.35)+.016*w(80,300)
    elif kind=='stone':y=.016*w(70,380)*slow(.1,.4)
    elif kind=='city':
        if CITY is None:CITY=load('music/city-src.ogg')
        c=CITY[20*SR:20*SR+n];y=.03*c/np.sqrt((c**2).mean()+1e-9)*.55+.008*w(90,600)
    else:y=.007*w(90,500)
    return y*np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/SR/1.2)
def en(s,v):
    h=hashlib.sha256((VOICES[v][1]+s).encode()).hexdigest()[:14];return f'voices/en/{h}.mp3'
mean=lambda k:MEAN[k][0].upper()+MEAN[k][1:].rstrip('.')+'.'
def spoken(r):return [x['say'] for x in r['lines'] if 'say' in x]+[mean(x['word']) for x in r['lines'] if 'word' in x]+[r['ask']]
async def narrate(rooms):
    """Ask the free voice service only for lines we do not have, one at a time, with polite waits."""
    import edge_tts
    need=[(s,v) for v in VOICES for s in dict.fromkeys(x for r in rooms for x in spoken(r)) if not (os.path.exists(en(s,v)) and os.path.getsize(en(s,v))>1000)]
    for s,v in need:
        p=en(s,v)
        for wait in (4,8,16,None):
            try:await edge_tts.Communicate(s,VOICES[v][1],rate='-8%').save(p+'.part');os.replace(p+'.part',p);break
            except Exception:
                if wait is None:raise RuntimeError('The free voice service did not answer. Nothing was changed. Try again in a few minutes.')
                await asyncio.sleep(wait)
        await asyncio.sleep(.5)
    return len(need)
def enc(v,p):subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','volume=6.5dB,alimiter=limit=0.84:level=false','-b:a','112k','-f','mp3',p+'.part'],input=v.astype('<f4').tobytes(),check=True);os.replace(p+'.part',p)
def room(r,v):
    """Three files that line up exactly: the whole mix, the narrator alone, and the world alone (Bashkort words and sounds).
    The VR version plays the last two together and moves the world layer to whatever is speaking."""
    n,w=[np.zeros(int(.6*SR))],[np.zeros(int(.6*SR))];cues=[];cap=[];moves=[];pos=lambda:sum(map(len,n))/SR
    def put(a,gap,world):
        a=np.concatenate([a,np.zeros(int(gap*SR))]);z=np.zeros(len(a));n.append(z if world else a);w.append(a if world else z)
    for x in r['lines']:
        t=pos()
        if 'say' in x:put(voice(load(en(x['say'],v)),-20),.45,0);cap.append([round(t,2),round(pos(),2),x['say'],''])
        elif 'sound' in x:put(fx(x['sound']),.15,1);moves.append([round(t,2),round(pos(),2),x['sound']])
        else:
            k=x['word'];put(voice(load(f'voices/ba/{k}.mp3'),-18.5),.35,1);moves.append([round(t,2),round(pos(),2),k]);put(voice(load(en(mean(k),v)),-21),.6,0);cap.append([round(t,2),round(pos(),2),BA[k],MEAN[k]]);cues.append([k,round(t,2),round(pos(),2)])
    t=pos();put(voice(load(en(r['ask'],v)),-20),4.3,0);cap.append([round(t,2),round(pos(),2),r['ask'],'your turn'])
    N,W=np.concatenate(n),np.concatenate(w);d=f"audio/{v}/";os.makedirs(d,exist_ok=True)
    enc(np.clip(N+W+bed(r['bed'],len(N)),-.97,.97),d+r['id']+'.mp3');enc(N,d+r['id']+'-narrator.mp3');enc(W,d+r['id']+'-world.mp3');return dict(dur=round(len(N)/SR,2),caps=cap,cues=cues,moves=moves)
def beds():
    """A 24 second loop of air for each kind of room, for VR."""
    os.makedirs('audio/beds',exist_ok=True)
    for k in dict.fromkeys(r['bed'] for r in LEVEL['rooms']):
        if os.path.exists(f'audio/beds/{k}.mp3'):continue
        n=24*SR;x=bed(k,n+2*SR);f=np.linspace(0,1,2*SR);y=x[SR:SR+n].copy();enc(y*np.minimum(1,np.minimum(np.arange(n),n-np.arange(n))/SR/.4)*1.5,f'audio/beds/{k}.mp3')
def build(only=None):
    L=json.load(open('level.json',encoding='utf-8'));old={}
    if os.path.exists('takes.json'):old=json.load(open('takes.json',encoding='utf-8'))
    todo=[r for r in L['rooms'] if not only or r['id'] in only];new=asyncio.run(narrate(todo))
    takes={r['id']:dict(old.get(r['id'],{})) for r in L['rooms']}
    for r in todo:
        for v in VOICES:takes[r['id']][v]=room(r,v)
    json.dump(takes,open('takes.json','w',encoding='utf-8'),ensure_ascii=False)
    beds()
    def walk(v):
        open(f'audio/{v}/list.txt','w').write(''.join(f"file '{r['id']}.mp3'\n" for r in L['rooms']));p=f'audio/{v}/the-whole-walk.mp3'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'audio/{v}/list.txt','-c','copy','-f','mp3',p+'.part'],check=True);os.replace(p+'.part',p);os.remove(f'audio/{v}/list.txt')
    for v in VOICES:walk(v)
    rooms=[dict(id=r['id'],name=r['name'],ba=r['ba'],bed=r['bed'],ask=r['ask'],takes=takes[r['id']],words=list(dict.fromkeys(x['word'] for x in r['lines'] if 'word' in x and not x['word'].startswith('s_')))[:3]) for r in L['rooms']]
    S=dict(title=L['title'],place=L['place'],placeBa=L['placeBa'],narrator=L['narrator'],music=L['music'],narrators={k:a for k,(a,_) in VOICES.items()},rooms=rooms,words={k:dict(ba=BA[k],en=MEAN[k]) for r in rooms for k in r['words']})
    open('story.js.part','w',encoding='utf-8').write('window.STORY='+json.dumps(S,ensure_ascii=False,indent=1)+';\n');os.replace('story.js.part','story.js')
    return dict(rooms=[r['id'] for r in todo],new_lines=new)
if __name__=='__main__':print(build(sys.argv[1:] or None))
