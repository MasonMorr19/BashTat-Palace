"""Builds net-data.js and copies the voices. Every link the journey teaches is checked against the real net.
usage: python build_data.py <net.json> <BashTat repo> <film voice lines folder> <jeepney wav folder> <jeepney script json>"""
import json,hashlib,os,sys,collections,shutil,subprocess
sys.stdout.reconfigure(encoding='utf-8')
NET,REPO,FILM,JEEP=sys.argv[1:5];OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(NET,encoding='utf-8'));N={x['id']:x for x in d['nodes']}
A={'ba':'bashkir/app/audio_bak','tt':'tatar/audio_tat','tr':'turkish/audio_tr','ru':'russian/audio_rus'};A={k:f'{REPO}/palaces/{v}/' for k,v in A.items()}
have={l:set(os.listdir(p)) for l,p in A.items()};md=lambda w:hashlib.md5(w.encode()).hexdigest()+'.mp3'
def clip(i):
    x=N.get(i)
    if x and x['kind']=='word' and x['lang'] in A:
        for v in(x['text'],x['text'].lower()):
            if md(v) in have[x['lang']]:return A[x['lang']]+md(v)
RANK=['cognate','root','twin','translation','rel','perch','theme']
G=collections.defaultdict(dict)
for e in d['edges']:
    if e['a'] in N and e['b'] in N and e['kind'] in RANK:
        for a,b in((e['a'],e['b']),(e['b'],e['a'])):
            if b not in G[a] or RANK.index(e['kind'])<RANK.index(G[a][b]):G[a][b]=e['kind']
def need(a,b,*k):assert G[a].get(b) in k,(a,b,G[a].get(b))
# ---- the journey: every claimed link is asserted ----
for a,b in(('ba:һыу','tt:су'),('ba:йондоҙ','tt:йолдыз'),('ba:икмәк','tt:икмәк'),('ba:икмәк','tr:ekmek'),('ba:йондоҙ','tr:yıldız'),('tt:су','tr:su'),('ba:һүҙ','tt:сүз'),('tt:сүз','tr:söz'),('ba:һорау','tt:сорау')):need(a,b,'cognate','twin')
need('ba:икмәк','ba:тормош','rel');need('ba:йондоҙ','ba:өмөт','rel');need('ba:тыныслыҡ','tt:тынычлык','twin');need('tt:тынычлык','tr:barış','twin')
CAVE='perch:bashkir:shulgan_cave';need('ba:йондоҙ',CAVE,'perch');need('ba:тыныслыҡ',CAVE,'perch');assert 'ba:тыныслыҡ' not in G['ba:йондоҙ']
SLM=['ba:сәләм','tt:сәлам','tr:selam','tl:salamat']
for w in SLM:need(w,'root:s-l-m','root')
wrongplace=[p for p in('perch:turkish:istanbul_ebru','perch:tatar:kazan_kremlin','perch:turkish:sinop_harbour','perch:tatar:sviyazhsk') if p in N and 'ba:йондоҙ' not in G[p]][:2];assert len(wrongplace)==2
FF=[x for v in d['falseFriends'].values() if isinstance(v,list) for x in v];FF={(x[1],x[4]):x for x in FF}
core=['ba:һыу','ba:йондоҙ','ba:икмәк','tt:су','tt:йолдыз','tt:икмәк','tr:su','tr:yıldız','tr:ekmek','ba:һүҙ','tt:сүз','tr:söz','ba:һорау','tt:сорау','ba:тормош','ba:өмөт','tt:өмет','ba:тыныслыҡ','tt:тынычлык','tr:barış','ba:сәләм','tt:сәлам','tr:selam','ba:балыҡ','tt:балык','tr:balık','ba:йөрәк','tt:йөрәк','ba:китап','tt:китап','ba:дуҫлыҡ','tt:дуслык','ba:тау','tt:тау','ba:ҡош','tt:кош','ba:туй','tr:kitap','tr:kuş']
core=[w for w in core if w in N];friends=[('ейән','yeğen'),('эйе','iyi'),('арба','araba'),('яҙ','yaz')]
for b,t in friends:assert (b,t) in FF;core+=[i for i in('ba:'+b,'tr:'+t) if i in N]
missing=[w for w in core if not clip(w)];print('core',len(core),'without a recording:',missing)
# ---- free flight: a neighbourhood around the journey ----
hub=lambda i:N[i]['kind'] in('perch','ocm','root');ok=lambda i:(N[i]['kind']=='word' and N[i].get('gloss') and clip(i)) or hub(i) or i in SLM
keep=dict.fromkeys(core+SLM+['root:s-l-m',CAVE]+wrongplace);q=collections.deque(keep);words=sum(not hub(i) for i in keep)
def near(i,n):
    c=[j for j in G[i] if ok(j)];c.sort(key=lambda j:(RANK.index(G[i][j]),len(G[j]),j));out=[];by=collections.Counter()
    for j in c:
        k=G[i][j]
        if by[k]<(4 if hub(i) else 3):out.append(j);by[k]+=1
    if hub(i):
        langs=collections.defaultdict(list);[langs[N[j].get('lang','')].append(j) for j in c];out=[];
        while len(out)<n and any(langs.values()):
            for l in list(langs):
                if langs[l]:out.append(langs[l].pop(0))
    return out[:n]
while q and words<640:
    i=q.popleft()
    for j in near(i,8):
        if j not in keep:keep[j]=None;q.append(j);words+=not hub(j)
E={i:[[j,G[i][j]] for j in near(i,24) if j in keep][:8] for i in keep}
for a in(CAVE,'root:s-l-m'):
    must=['ba:йондоҙ','ba:тыныслыҡ'] if a==CAVE else SLM
    E[a]=[[m,G[a][m]] for m in must]+[x for x in E[a] if x[0] not in must][:8-len(must)]
for a,b in(('ba:йондоҙ',CAVE),('ba:йондоҙ','ba:өмөт'),('ba:тыныслыҡ',CAVE),('ba:икмәк','ba:тормош')):
    if b not in [x[0] for x in E[a]]:E[a]=[[b,G[a][b]]]+E[a][:7]
while True:   # no dead ends: a star with no links out is left out of free flight
    dead={i for i in E if not E[i] and i not in core}
    if not dead:break
    for i in dead:E.pop(i);keep.pop(i)
    E={i:[x for x in v if x[0] not in dead] for i,v in E.items()}
# the jeepney casts: every voice matches its character (Tagalog and English by the same person)
CASTS=[{'passenger':['Bea','woman'],'driver':['Paolo','man'],'seatmate':['Aling Loleng','woman']},{'passenger':['Mond','man'],'driver':['Janice','woman'],'seatmate':['Ramon','man']}]
# ---- voices ----
V=f'{OUT}/voices';
for l in('ba','tt','tr','ru','tl','jeepney'):os.makedirs(f'{V}/{l}',exist_ok=True)
voice={}
for i in keep:
    c=clip(i)
    if c:f=f"{N[i]['lang']}/{os.path.basename(c)}";shutil.copyfile(c,f'{V}/{f}');voice[i]=f
def enc(src,dst):subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ac','1','-ar','44100','-b:a','80k',dst],check=True)
for w,s in(('tl:kapayapaan','tl4'),('ru:мир','ru1')):enc(f'{FILM}/{s}.wav',f'{V}/{w[:2]}/{s}.mp3');voice[w]=f'{w[:2]}/{s}.mp3'
for f in sorted(os.listdir(JEEP)):enc(f'{JEEP}/{f}',f'{V}/jeepney/{f[:-4]}.mp3')
voice['tl:salamat']='jeepney/BA001-L04.mp3'
L={'ba':'b','tt':'t','tr':'u','ru':'r'};sky=''.join({'perch':'p','locus':'p','station':'p','ocm':'o','root':'o'}.get(x['kind']) or L.get(x['lang'],'a') for x in d['nodes']);ix={x['id']:k for k,x in enumerate(d['nodes'])}
def node(i):
    x=N[i];g=x.get('gloss') or {'perch':'a place','ocm':'a theme','root':x.get('gloss','')}.get(x['kind'],'');t=x['text']
    if x['kind']=='ocm':t=t.split(' ',1)[1]
    return {'t':t,'g':g,'l':x.get('lang') or x['kind'],'s':ix[i],**({'v':voice[i]} if i in voice else {})}
nodes={i:node(i) for i in keep};nodes['tl:salamat'].update(g='thank you',l='tl');nodes['tr:toy' if 'tr:toy' in nodes else 'ba:туй']['g']='wedding'
for i,t,g in(('tl:kapayapaan','kapayapaan','peace'),('ru:мир','мир','peace; world')):nodes[i]={'t':t,'g':g,'l':i[:2],'s':ix['ba:тыныслыҡ'],'v':voice[i]}
bank=json.load(open(sys.argv[5],encoding='utf-8'));jeep=[{'id':l['id'],'who':l.get('speaker') or l.get('role'),'t':l['tl'],'g':l['en'],'v':f"jeepney/{l['id']}.mp3",'w':[{'tl':f"jeepney/{l['id']}.mp3",'en':f"jeepney/cast1-en/{l['id']}.mp3"},{'tl':f"jeepney/cast2-tl/{l['id']}.mp3",'en':f"jeepney/cast2-en/{l['id']}.mp3"}]} for s in bank['scenes'] for l in s['lines'] if l['id'].startswith('BA001-')]
ff=[{'a':'ba:'+b,'t':t,'ba':FF[(b,t)][2],'tr':FF[(b,t)][5],'note':FF[(b,t)][6]} for b,t in friends]
open(f'{OUT}/net-data.js','w',encoding='utf-8').write('globalThis.NET='+json.dumps({'nodes':nodes,'edges':E,'sky':sky,'total':[len(d['nodes']),len(d['edges'])],'slm':SLM,'cave':CAVE,'wrong':wrongplace,'ff':ff,'jeep':jeep,'casts':CASTS},ensure_ascii=False,separators=(',',':'))+';')
print('words',words,'hubs',len(keep)-words,'voices',len(voice),'jeepney',len(jeep),'size MB',round(sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(OUT) for f in fs)/1e6,1));print([nodes[w] for w in wrongplace+[CAVE]],[nodes[w]['g'] for w in core])
