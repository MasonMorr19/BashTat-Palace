"""Generate the original illustrative material pack; no source images or external downloads."""
from pathlib import Path
from PIL import Image,ImageDraw
import random, math
P=Path(__file__).resolve().parent
rng=random.Random(32026)
N=384
def tex(name,base,style):
 im=Image.new('RGB',(N,N)); pix=im.load()
 for y in range(N):
  for x in range(N):
   n=rng.uniform(-12,12)
   if style=='wood':n+=12*math.sin(x*.31+3*math.sin(y*.025))+7*math.sin(x*.073+y*.011)
   if style=='grass':n+=8*math.sin(x*.21)*math.cos(y*.19)+5*rng.uniform(-1,1)
   if style=='fabric':n+=8*((x%4==0)+(y%4==0))-5
   if style=='metal':n+=4*math.sin(y*2)
   if style=='paving':n+=((x//64+y//48)%4-1.5)*4
   pix[x,y]=tuple(max(0,min(255,int(q+n))) for q in base)
 if style=='paving':
  d=ImageDraw.Draw(im)
  for y in range(0,N,48):
   d.line((0,y,N,y),fill=(118,111,99),width=2)
   for x in range(-32,N+64,64):d.line((x+(y//48%2)*32,y,x+(y//48%2)*32,y+48),fill=(122,116,104),width=2)
 im.save(P/(name+'.jpg'),quality=82)
tex('grass_color',(94,130,72),'grass');tex('paving_color',(179,170,148),'paving');tex('oak',(173,127,83),'wood');tex('walnut',(109,72,52),'wood');tex('fabric',(160,149,133),'fabric');tex('plaster',(213,204,185),'stone');tex('metal',(145,158,163),'metal')
def landscape(name,city):
 W,H=768,440;im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
 for y in range(H):
  t=min(1,y/240);d.line((0,y,W,y),fill=(int(114+94*t),int(159+47*t),int(190+18*t)))
 d.polygon([(0,250),(115,165),(270,245),(400,140),(570,230),(768,145),(768,440),(0,440)],fill='#7d9b83')
 d.polygon([(0,301),(140,242),(350,292),(498,222),(768,285),(768,440),(0,440)],fill='#4e786a')
 d.polygon([(0,440),(0,355),(200,316),(520,339),(768,300),(768,440)],fill='#7fa8b2')
 for i in range(15):
  x=36+i*48;h=rng.randrange(24,83);y=293-rng.randrange(3,20);color=['#e9d4ad','#ad8069','#d4c9ae'][i%3]
  d.rectangle((x,y-h,x+38,y),fill=color);d.polygon([(x-3,y-h),(x+19,y-h-14),(x+41,y-h)],fill='#52676b')
  for k in range(3):d.rectangle((x+4+k*11,y-h+10,x+10+k*11,y-h+22),fill='#4d6e77')
 if city=='Kazan':
  for x in [318,440]:
   d.rectangle((x,114,x+11,245),fill='#e4dbc0');d.polygon([(x-4,114),(x+5,92),(x+15,114)],fill='#3f8294')
  d.ellipse((333,135,439,217),fill='#407f94');d.rectangle((343,179,428,245),fill='#e4dbc0')
 else:
  d.rectangle((303,205,482,274),fill='#e6d4ad');d.polygon([(291,205),(392,159),(492,205)],fill='#8b5c50')
 d.rectangle((22,390,746,431),fill='#233f49');d.text((32,404),city+' - original illustrative study landscape',fill='#f4dfbd')
 im.save(P/(name+'.jpg'),quality=85)
landscape('ufa-landscape','Ufa');landscape('kazan-landscape','Kazan')
im=Image.new('RGB',(768,440),'#183348');d=ImageDraw.Draw(im);d.ellipse((192,28,576,412),fill='#4c91b6',outline='#c6d8d7',width=3)
for poly in [[(240,112),(284,74),(353,109),(347,181),(304,217),(272,176)],[(339,230),(373,262),(350,353),(324,302)],[(404,81),(508,101),(532,169),(468,207),(444,180),(414,206),(383,147)],[(432,211),(486,215),(470,312),(428,287)],[(493,301),(535,275),(550,318),(518,342)]]:d.polygon(poly,fill='#84a06c')
d.text((215,420),'Illustrative globe - not satellite imagery',fill='#e4d9bd');im.save(P/'earth.jpg',quality=84)
