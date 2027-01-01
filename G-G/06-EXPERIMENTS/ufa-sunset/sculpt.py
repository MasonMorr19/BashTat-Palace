"""Build an original, stylized river overlook. Run with Python 3.10+."""
from math import sin, cos, tau, pi, exp, radians
from pathlib import Path
from random import Random
from struct import pack
import json

rng = Random(408)
R = rng.uniform
vertices, indices, colors, table = [], [], [], {}
eye = 1.62


def mix(a, b, t):
    return tuple(round(x + (y - x)*max(0, min(1, t))) for x, y in zip(a, b))


def rgba(c):
    def linear(u):
        x = u/255
        return x/12.92 if x < 0.04045 else ((x+0.055)/1.055)**2.4
    return pack('<fff', *(linear(x) for x in c))


def point(p, c):
    key = (p, c)
    if key not in table:
        table[key] = len(vertices)
        vertices.append((p[0], p[2], -p[1]))
        colors.append(rgba(c))
    return table[key]


def face(c, *pts):
    ids = [point(p, c) for p in pts]
    for i in range(1, len(ids)-1):
        indices.extend([ids[0], ids[i], ids[i+1]])


def strip(a, b):
    for i in range(1, len(a)):
        indices.extend([a[i-1], b[i-1], b[i], b[i], a[i], a[i-1]])


def drum(x, y, z, radius, top, h, col, n=8, lean=0, aspect=1, shade=0.28):
    def loop(rad, delta, level):
        return [(x+delta+rad*cos(tau*i/n+pi/n), y+aspect*rad*sin(tau*i/n+pi/n), z+level)
                for i in range(n)]
    a, b = loop(radius, 0, 0), loop(top, lean, h)
    for i in range(n):
        lit = (1+cos(tau*i/n-2.1))/2
        face(mix(col, (255,175,86), shade*lit**4), a[i-1], a[i], b[i], b[i-1])
    if top:
        face(mix(col, (255,186,108), shade*.72), *b)


def box(x, y, z, w, d, h, c, light=.25):
    drum(x, y, z, w*.707107, w*.707107, h, c, 4, aspect=d/w, shade=light)


def arc(x, y, z, rad, thick, c, start=0, end=tau):
    def line(t, r):
        return x+r*cos(t), y, z+r*sin(t)
    n = 64
    for i in range(n):
        a, b = [start+(end-start)*k/n for k in [i,i+1]]
        face(c, line(a,rad),line(b,rad),line(b,rad+thick),line(a,rad+thick))


# A wraparound sky, with a band of apricot light at the western horizon.
sun_x = -.285
def sky():
    prev = []
    for z, col in [(-4,(54,40,85)),(-.1,(230,95,88)),(0,(255,157,95)),
                   (.085,(255,126,95)),(.18,(206,89,130)),(.34,(110,69,142)),
                   (.56,(42,42,101)),(1,(23,28,64)),(8,(14,17,48))]:
        curr = []
        for i in range(97):
            t = i*tau/96-pi
            c = mix(col,(255,234,148),exp(-((t+.28)/.46)**2-((z-.06)/.18)**2))
            curr.append(point((400*sin(t),400*cos(t),400*z+eye),c))
        if prev:
            strip(prev,curr)
        prev = curr
    face((14,17,48), *[vertices_to_world(vertices[i]) for i in prev])
    for _ in range(60):
        x, h, w = R(-1.4,1.4), R(.055,.41), R(.035,.24)
        c = mix((255,161,99),(86,55,125), (h-.05)*2.7)
        for j in range(4):
            cx, cy = x+R(-w,w)*.6, h+R(-.012,.012)
            wid, ht = w*R(.28,1.15), R(.001,.011)
            def at(dx,dz):
                return 212*(cx+wid*dx),212,eye+212*(cy+ht*dz)
            face(mix(c,(255,217,122),R(0,.2)),at(-1,0),at(.3,-.36),at(1,0),at(.12,1),at(-.42,.66))
    arc(195*sun_x,195,eye+195*.106,0,195*.041,(255,251,195))


def vertices_to_world(v):
    return v[0], -v[2], v[1]


sky()
# Atmospheric perspective, skyline and two spired fantasy towers.
for layer in range(4):
    y = 150-layer*18
    col = [(222,115,117),(185,89,114),(135,72,105),(76,57,92)][layer]
    prev = []
    for i in range(161):
        t = i*.03927-pi
        h = .027-layer*.034+.03*sin(7*t+layer)+.013*sin(19*t)+R(-.007,.007)
        def pos(v):
            return y*sin(t),y*cos(t),v
        curr = [point(pos(eye+y*h),mix(col,(245,144,115),.34*exp(-((t+.28)/.31)**2))),
                point(pos(-40),mix(col,(246,124,96),.31))]
        if prev:
            strip(prev, curr)
        prev = curr
for i in range(132):
    x, y = R(-100,100),R(89,94)
    top = R(-5,.55)+3.1*exp(-((x-25)/15)**2)
    w = R(.65,2.3)
    box(x,y,-9,w,1.5,top+9,(99,63,99),.22)
    for j in range(6):
        z = top-.32-j*.53
        if rng.random()<.42:
            box(x,y-.8,z,w*.45,.08,.10,(255,186,109),0)
for x in (14,19):
    drum(x,86,-6,.66,.43,12,(81,54,86))
    drum(x,86,5.9,.59,0,3.1,(93,53,81))
    drum(x,86,4.5,.87,.87,.27,(251,161,84))
# River and its broken light path.
prev = []
for y,col in [(1,(31,31,65)),(20,(74,52,102)),(48,(172,85,131)),(96,(255,171,112))]:
    curr = [point((x,y,-8),col) for x in (-112,112)]
    if prev:
        strip(prev,curr)
    prev = curr
for i in range(1900):
    y = R(15,92)
    x = y*(sun_x+R(-.11,.11)) if i<410 else y*R(-1,1)
    t = abs(x/y-sun_x)
    col = rng.choice([(255,232,139),(255,174,76),(255,250,185)]) if t<R(.005,.12) else rng.choice([(253,141,115),(123,76,131),(200,103,143)])
    w = R(.002,.039)*y
    face(col,(x-w,y,-7.974),(x,y-.12,-7.974),(x+w,y,-7.974),(x,y+.13,-7.974))


def pine(x,y,z,h,c):
    drum(x,y,z,h*.023,h*.008,h*.83,(39,25,57),4,shade=.07)
    for j in range(3):
        drum(x,y,z+h*(.18+j*.21),h*(.22-.035*j),0,h*.42,c,6,shade=.15)


for side in [-1,1]:
    prev = []
    for i in range(86):
        y = 5+i
        offset = -y*.2+sin(y*.101)*6
        x = offset + side*(y*.22+6+sin(.16*y)*3)
        z = -8+R(.35,1)
        curr = [point((x,y,-8.2),(53,39,76)), point((x+side*4,y,z),(75,45,82)),
                point((x+side*30,y,z+7),(44,37,75)),point((x+side*130,y,z+9),(42,33,64))]
        if prev:
            strip(prev,curr)
        prev = curr
        for j in range(2):
            dx = R(3,20)
            pine(x+side*dx,y,z+dx*.24-.51,R(1.4,4.3),mix((30,28,58),(102,59,99),y/110))
# A distant bridge.
box(-9,58,-6.33,55,.82,.31,(71,46,85))
for i in range(-5,4):
    x = i*5-6
    box(x,58,-8.1,.45,.86,1.95,(80,51,86))
    box(x,58,-6.1,.065,.065,.71,(66,45,72))
    box(x,58,-5.4,.16,.16,.135,(255,219,124))
# Warm rim lighting on a stone viewing terrace.
box(0,-.4,-5.65,10,9.5,5.5,(36,28,53),.1)
for j in range(-6,6):
    for i in range(-5,6):
        x = i*.92 + .46*(j%2)
        y = j*.78
        c = mix((53,40,65),(173,90,76),exp(-((x-1.7)**2+(y-3.4)**2)*.6))
        box(x,y,-.145,.91,.765,.145,mix(c,(103,72,98),R(0,.25)),.12)
for i in range(-3,4):
    x = i*1.55
    box(x,4.17,0,.24,.29,.7,(59,40,65))
    box(x,4.17,.68,.32,.34,.085,(133,81,69))
    if i<3:
        for k in (1,2,3,4):
            box(x+k*.31,4.17,0,.045,.05,.57,(42,23,54))
box(0,4.17,.55,9.5,.12,.08,(96,55,57))
for side in [-1,1]:
    for j in range(30):
        pine(side*R(6.2,10),R(-9,10),-4,R(3.4,7.3),(25,26,51))
    for i in range(120):
        x,y = side*R(2.24,4.0),R(2.65,4.15)
        h = R(.11,.63)
        face(rng.choice([(211,112,56),(254,175,70),(142,70,53)]),(x-.03,y,0),(x+.03,y,0),(x+side*.11,y,h))
# Invented orrery, with an amber crystal suspended between brass rings.
x,y = 1.72,3.64
bronze, gold, ember = (94,48,54),(246,159,61),(255,238,141)
for z,r,t,h,c in [(0,.48,.48,.14,bronze),(.14,.47,.31,.23,(69,46,75)),(.37,.33,.33,.04,gold),
                    (.41,.27,.19,.54,(67,39,58)),(.95,.2,.38,.20,bronze),(1.15,.4,.4,.065,gold),
                    (1.215,.37,.23,.105,bronze),(1.32,.21,.21,.025,ember)]:
    drum(x,y,z,r,t,h,c,10,shade=.65)
for i in range(10):
    a = tau*i/10
    drum(x+.212*cos(a),y+.212*sin(a),.42,.019,.019,.55,gold,5)
for r,w,c in [(.605,.059,bronze),(.61,.012,gold),(.48,.016,ember),(.702,.009,gold)]:
    arc(x,y,1.99,r,w,c)
for i in range(32):
    a = tau*i/32
    def tick(t,r):
        return (x+cos(t)*r,y-.01,1.99+sin(t)*r)
    face(ember,tick(a-.029,.64),tick(a+.029,.64),tick(a,.83 if i%8==0 else .691))
drum(x,y,1.61,0,.205,.38,(252,101,28),7,shade=.5)
drum(x,y,1.99,.205,0,.38,ember,7,shade=1)
for i in range(104):
    px,py,z = x+R(-1.45,1.38),y+R(-.5,.38),R(.45,3.06)
    w=R(.002,.012)
    face(ember,(px-w,py,z),(px+w,py,z),(px,py,z+w*R(2,6)))


# Tree-lined promenade and reflections beyond the bridge.
for i in range(80):
    x = i*2-80
    drum(x,83,-8.18,2.8,2.2,R(.51,1.12),(83,46,83),6,shade=.19)
    if i%2:
        box(x,80,-7.44,.21,.19,.18,ember)
        for j in range(4):
            box(x+R(-.28,.28),R(75,80),-7.982,R(.18,.65),.18,.003,(251,166,95),0)
# Shadow for the plinth, with a narrow strip of reflected sunlight.
face((42,31,60),(1.25,3.59,.002),(1.94,3.84,.002),(3.35,1.49,.002),(2.43,1.57,.002))
for j in range(6):
    t=R(-.15,.12)
    face((167,92,76),(-1.7+t,4,.004),(-1.63+t,4,.004),(-.6+t,1.2,.004))
# A small flock over the valley.
for j in range(11):
    a,b=R(-20,16), R(7,11)
    for sign in (-1,1):
        w=sign*R(.31,.64)
        face((71,41,69),(a,53,b),(a+w*.53,53,b+.22),(a+w,53,b+.14),(a+w*.55,53,b+.13))

def export():
    raw = bytearray()
    views = []
    def append(data):
        views.append(dict(buffer=0,byteOffset=len(raw),byteLength=len(data)))
        raw.extend(data)
        raw.extend(bytes(-len(raw)%4))
    append(b''.join(pack('<fff',*v) for v in vertices))
    append(b''.join(colors))
    append(pack('<%dH'%len(indices),*indices))
    desc = dict(asset={'version':'2.0'},scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],
                extensionsUsed=['KHR_materials_unlit'],materials=[dict(doubleSided=True,extensions={'KHR_materials_unlit':{}})],
                meshes=[dict(primitives=[dict(attributes={'POSITION':0,'COLOR_0':1},indices=2,material=0)])],
                buffers=[dict(byteLength=len(raw))],bufferViews=views,
                accessors=[dict(bufferView=0,componentType=5126,count=len(vertices),type='VEC3',
                                min=list(map(min,zip(*vertices))),max=list(map(max,zip(*vertices)))),
                           dict(bufferView=1,componentType=5126,count=len(vertices),type='VEC3'),
                           dict(bufferView=2,componentType=5123,count=len(indices),type='SCALAR')])
    doc = json.dumps(desc,separators=(',',':')).encode()
    doc += b' '*(-len(doc)%4)
    payload = pack('<4sIII4s',b'glTF',2,len(doc)+len(raw)+28,len(doc),b'JSON')+doc+pack('<I4s',len(raw),b'BIN\0')+raw
    Path(__file__).with_name('overlook.glb').write_bytes(payload)
    print(len(vertices),'vertices',len(indices)//3,'triangles',len(payload),'bytes')


if __name__ == '__main__':
    export()
