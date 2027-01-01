"""Original winter Warcraft III v800 props. Dimensions in game units."""
import math as m, struct as st
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'source/Winter'
out.mkdir(exist_ok=True)
def pack(fmt,*args): return st.pack('<'+fmt,*args)
def u(*a): return pack('I'*len(a),*a)
def f(*a): return pack('f'*len(a),*a)
def chunk(tag,b): return tag.encode()+u(len(b))+b
def block(b): return u(4+len(b))+b
def name(s,n=80): return s.encode().ljust(n,b'\0')
# Each face samples the centre of one cell of a shared palette.
colors='183449 176451 298768 55ac87 d8edff ffffff e52c46 a21636 ffbd36 fff49d 2087d9 143c98 70edff 724332 302838 ff7828'.split()
pal=b''.join(bytes.fromhex(c)[::-1]+b'\0' for c in colors).ljust(1024,b'\0')
mips=[bytes(min(3,4*y//n)*4+min(3,4*x//n) for y in range(n) for x in range(n)) for n in (64,32,16,8,4,2,1)]
sizes=list(map(len,mips))
(out/'Festive.blp').write_bytes(b'BLP1'+u(1,0,64,64,5,1)+u(*[1180+sum(sizes[:i]) for i in range(7)]).ljust(64,b'\0')+u(*sizes).ljust(64,b'\0')+pal+b''.join(mips))
verts=[]; normals=[]; uv=[]; indices=[]
def face(c,*points):
    a,b,d=points[:3]
    x,y,z=[i-j for i,j in zip(b,a)]
    q,r,s=[i-j for i,j in zip(d,a)]
    N=(y*s-z*r,z*q-x*s,x*r-y*q)
    length=m.hypot(*N)
    assert length>0
    base=len(verts)
    for p in points:
        verts.append(p); normals.append(tuple(v/length for v in N))
        uv.append(((c%4+.5)/4,(c//4+.5)/4))
    for j in range(1,len(points)-1):indices.extend([base,base+j,base+j+1])
def cone(x,y,z,r,R,h,c,n=8):
    def ring(a,b):return [(x+a*m.cos(i*m.tau/n),y+a*m.sin(i*m.tau/n),b) for i in range(n)]
    lo,hi=ring(r,z),ring(R,z+h)
    for i in range(n):
        face(c[i%len(c)] if isinstance(c,list) else c,lo[i-1],lo[i],hi[i],hi[i-1])
    face(c[0] if isinstance(c,list) else c,*hi)
def box(x,y,z,w,d,h,c):
    a,b=x-w/2,x+w/2; l,r=y-d/2,y+d/2
    pts=[(a,l),(b,l),(b,r),(a,r)]
    for i in range(4):
        p,q=pts[i-1],pts[i]
        face(c,(*p,z),(*q,z),(*q,z+h),(*p,z+h))
    face(c,*[(i,j,z+h) for i,j in pts])
def ball(x,y,z,r,c):
    ring=[(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z)]
    for i in range(4):
        face(c,ring[i-1],ring[i],(x,y,z+r))
        face(c,ring[i],ring[i-1],(x,y,z-r))
def gift(x,y,w,c,g):
    box(x,y,-4,w,w,w,c);box(x,y,w-6,w+3,w+3,7,c)
    box(x,y,-3,w*.21,w+5,w+6,g);box(x,y,-3,w+5,w*.21,w+6,g)
    for i in (-1,1): ball(x+i*w*.14,y,w+5,w*.18,g)
def tree(s,c,g):
    cone(0,0,-12,14,12,70,13)
    for j,(r,z,h) in enumerate([(83,44,106),(68,101,96),(51,159,92),(34,211,79)]):
        r*=s; z*=s; h*=s
        cone(0,0,z,r,2,h,[1,2,1,3],12)
        cone(0,0,z+h*.26,r*.82,1,h*.79,[4,5,4],12)
        for i in range(12):
            t=m.tau*(i+j*.5)/12
            ball(.94*r*m.cos(t),.94*r*m.sin(t),z+s*(9+6*m.cos(t*4)),s*7,[c,g,5 if c==10 else 9][i%3])
            if i%3==1:
                glow(.94*r*m.cos(t),.94*r*m.sin(t),z+s*(9+6*m.cos(t*4)),17*s)
    rays=6 if c==10 else 5
    glow(0,-6,296*s,60*s)
    if rays==6:
        for i in range(6):
            a=i*m.pi/3
            for sign in (-1,1):
                def ice(dx,dy):
                    return (s*(dx*m.cos(a)+dy*m.sin(a)),-s,s*(296+dy*m.cos(a)-dx*m.sin(a)))
                face(5,ice(0,12),ice(9*sign,19),ice(9*sign,22),ice(0,16))
    for i in range(2*rays):
        def tip(k):
            t=k*m.pi/rays; r=27 if k%2==0 else (7 if rays==6 else 11)
            return (s*r*m.sin(t),0,s*(296+r*m.cos(t)))
        face((5 if c==10 else 9) if i%2 else g,(0,-10*s,296*s),tip(i+1),tip(i))
    gift(-42*s,-61*s,34*s,c,g);gift(34*s,-66*s,27*s,g,c)
# Soft additive discs. Black edges contribute nothing, even on the lowest mip.
def radial(label, rgb):
    palette=b''.join(bytes(round(ch*i/255) for ch in rgb[::-1])+b'\0' for i in range(256))
    def intensity(x,y,n):
        r=m.hypot((2*x+1)/n-1,(2*y+1)/n-1)
        return round(255*max(0,1-r)**2) if n>2 else 0
    data=b''.join(bytes(intensity(x,y,n) for y in range(n) for x in range(n))
                  for n in (64,32,16,8,4,2,1))
    (out/(label+'.blp')).write_bytes((out/'Festive.blp').read_bytes()[:156]+palette+data)

radial('Amber',(255,148,34))
radial('Frost',(55,192,255))
radial('Mist',(88,91,100))
halos=[]
windows=[]
def glow(x,y,z,r,ground=False):
    # Tilt toward the default RTS camera. Flat discs sit just above the ground.
    dy,dz=(r,0) if ground else (.66*r,.75*r)
    halos.append([(x-r,y-dy,z-dz),(x+r,y-dy,z-dz),(x+r,y+dy,z+dz),(x-r,y+dy,z+dz)])

def array(tag,items):
    return tag.encode()+u(len(items))+b''.join(f(*p) for p in items)

def bounds(points):
    return f(max(m.hypot(*p) for p in points),*map(min,zip(*points)),*map(max,zip(*points)))

def geoset(v,normals,uv,indices,material,groups=None,frames=1,animated_bounds=None):
    n=len(v)
    assert n<65536
    extent=animated_bounds or bounds(v)
    geo=array('VRTX',v)+array('NRMS',normals)+b'PTYP'+u(1,4)+b'PCNT'+u(1,len(indices))+b'PVTX'+u(len(indices))+pack('H'*len(indices),*indices)
    skin=bytes(n) if groups is None else bytes(groups)
    assert len(skin)==n
    count=max(skin)+1
    geo+=b'GNDX'+u(n)+skin+b'MTGC'+u(count,*([1]*count))+b'MATS'+u(count,*range(count))+u(material,0,0)+extent+u(frames)+extent*frames+b'UVAS'+u(1)+array('UVBS',uv)
    return block(geo)

def texture(label):
    return u(0)+name('Winter\\'+label+'.blp',260)+u(0)

def material(index):
    # Additive, unshaded, two sided, no depth writes on the light layer.
    layer=block(u(3 if index else 0,0x91 if index else 16,index,0xffffffff,0)+f(1))
    return block(u(index,0)+b'LAYS'+u(1)+layer)

def header(label,extent,duration=1000,sequences=None):
    data=b'MDLX'+chunk('VERS',u(800))+chunk('MODL',name(label)+bytes(260)+extent+u(150))
    return data+chunk('SEQS',sequences or name('Stand')+u(0,duration,0,0,0,0)+extent)

def chimney(texture_id):
    # A single slow particle per second, local to the model. No JASS timers.
    node=block(name('Chimney')+u(1,0xffffffff,4096))
    props=f(37,.12,.17,-2,2.4,1.3,8,8)+u(1,1,1,0)+f(0,.42)
    props+=f(.8,.85,1, .95,.96,1, .8,.86,1)+bytes([90,130,0])+f(19,31,44)
    props+=u(0,0,1)*4+u(texture_id,0,1,0)
    return chunk('PRE2',block(node+props))

def save(label,smoke=False):
    geo=geoset(verts,normals,uv,indices,0)
    textures=texture('Festive')
    materials=material(0)
    points=verts.copy()
    for index,group in enumerate([halos,windows],1):
        if not group:continue
        h=[v for quad in group for v in quad]
        points+=h
        faces=[j+i for j in range(0,len(h),4) for i in (0,1,2,0,2,3)]
        geo+=geoset(h,[(0,0,1)]*len(h),[(0,0),(1,0),(1,1),(0,1)]*len(group),faces,index)
        textures+=texture('Frost' if index==1 and (label.startswith('East') or label=='Crown') else 'Amber')
        materials+=material(index)
    if smoke:
        assert halos
        textures+=texture('Mist')
        points.append((60,30,360))
    mdx=header(label,bounds(points))
    mdx+=chunk('MTLS',materials)+chunk('TEXS',textures)+chunk('GEOS',geo)
    mdx+=chunk('BONE',block(name('Root')+u(0,0xffffffff,256))+u(0xffffffff,0xffffffff))
    if smoke:mdx+=chimney(3 if windows else 2)
    mdx+=chunk('PIVT',f(0,0,0)+(f(52,23,214) if smoke else b''))
    (out/(label+'.mdx')).write_bytes(mdx)
    print(label,len(verts),len(indices)//3)
    for a in (verts,normals,uv,indices,halos,windows):a.clear()

def twilight():
    # Terrain light only. Preserve unit lighting and the engine's time of day.
    key=b'KGRT'+u(1,0,0)+u(0)+f(.36,-.23,-.45,m.sqrt(1-.36**2-.23**2-.45**2))
    node=block(name('WinterSky')+u(0,0xffffffff,512)+key)
    def cycle(tag,night,day):
        keys=[(0,night),(14000,night),(18500,day),(40000,day),(45500,night),(60000,night)]
        return tag+u(len(keys),1,0)+b''.join(u(t)+f(*color) for t,color in keys)
    light=node+u(1)+f(80,200,.78,.85,1,1.13,.77,.83,1,.28)
    light+=cycle(b'KLAC',(.39,.48,.72),(.61,.70,.90))
    light+=cycle(b'KLBC',(.56,.64,.85),(.69,.78,1))
    data=header('Twilight',f(1,-1,-1,-1,1,1,1),60000)
    data+=chunk('GLBS',u(60000))+chunk('LITE',block(light))+chunk('PIVT',f(0,0,0))
    (out/'Twilight.mdx').write_bytes(data)

def bow(x,y,z,c,g):
    for sign in (-1,1):
        face(c,(x,y,z),(x+sign*17,y,z+10),(x+sign*14,y,z-6))
        face(c,(x,y,z),(x+sign*14,y,z-23),(x+sign*5,y,z-20))
    ball(x,y-2,z,5,g)

def wreath(x,y,z,c,g):
    for i in range(14):
        t=i*m.tau/14
        ball(x+16*m.cos(t),y,z+16*m.sin(t),8,[1,2,3][i%3])
    bow(x,y-5,z-12,c,g)

def cottage(c,g):
    # Gable projects toward the player. Long eaves, divided windows, snow cap.
    dark=7 if c==6 else 11
    box(0,0,-12,188,140,38,0)
    box(0,0,22,176,132,90,13)
    for h in (24,96):
        box(0,-67,h,180,8,6,14)
    for x in (-83,-25,25,83):box(x,-68,22,9,10,95,14)
    for x in (-54,54):
        box(x,-70,48,38,6,42,8)
        box(x,-74,51,32,4,36,9)
        box(x,-77,48,4,4,42,13)
        box(x,-77,67,38,4,4,13)
        box(x,-77,44,46,12,5,5)
        glow(x,-82,69,55)
        if c==10:windows.append(halos.pop())
    box(0,-69,20,40,9,69,14)
    box(0,-78,2,60,28,21,0)
    box(0,-88,16,61,19,6,4)
    for x in (-17,17):box(x,-75,29,4,3,56,g)
    ball(12,-78,53,4,g)
    face(13,(-88,-66,111),(88,-66,111),(0,-66,192))
    face(13,(-88,66,111),(88,66,111),(0,66,192))
    for sign in (-1,1):
        x=sign*108
        for offset,color in ((0,dark),(9,c),(18,4)):
            face(color,(0,-86,193+offset),(x,-86,99+offset),(x,-86,108+offset),(0,-86,202+offset))
        for y1,y2 in [(-86,-44),(-44,0),(0,44),(44,86)]:
            edge=sign*(73 if y1 in (-86,0) else 92)
            face(dark,(0,y1,202),(x,y1,108),(x,y2,108),(0,y2,202))
            face(5,(0,y1,220),(edge,y1,220-abs(edge)*.87),(edge,y2,220-abs(edge)*.87),(0,y2,220))
            face(4,(edge,y1,220-abs(edge)*.87),(edge,y2,220-abs(edge)*.87),(edge,y2,200-abs(edge)*.87),(edge,y1,200-abs(edge)*.87))
        box(x,0,99,8,173,10,14)
        if c==10:
            for j in range(5):cone(x,-78+j*36,73+7*(j%3),.2,6,35-7*(j%3),[4,12,5],5)
    box(52,23,132,27,27,77,0)
    box(52,23,204,36,36,10,4)
    wreath(0,-90,125,c,g)
    glow(0,-120,4,86,True)
    cone(-64,-77,-6,35,10,22,4)

def lamp(c,g):
    east=c==10
    metal=0 if east else 13
    cone(0,0,-10,27,20,37,0,6)
    cone(0,0,25,21,19,6,4)
    box(0,0,22,13,13,116,metal)
    box(0,0,114,19,19,10,g)
    cone(0,0,126,9,28,21,metal,6)
    cone(0,0,147,21,25,40,12 if east else 9,6)
    for i in range(6):
        a=i*m.tau/6
        box(21*m.cos(a),21*m.sin(a),145,4,4,43,metal)
    cone(0,0,187,33,5,25,metal,6)
    cone(0,0,195,26,3,21,4,6)
    ball(0,0,220,10,g)
    bow(0,-10,106,c,g)
    glow(0,-8,166,121)
    glow(0,0,5,189,True)

def garland(c,g):
    # Two runs of lights along the north-south edges of the shared grid.
    for y in (-128,0,128):
        box(0,y,-12,15,16,91,13)
        box(0,y,76,19,20,8,4)
        ball(0,y,86,7,c)
    for sign in (-1,1):
        for i in range(1,12):
            y=sign*i*128/12
            z=66-28*m.sin(i*m.pi/12)
            ball(0,y,z,13,1+i%2)
            if i%2:
                ball(0,y,z+9,7,[c,g,5][i%3])
                glow(0,y,z+11,24)

def crown():
    for i in range(8):
        t=i*m.pi/4
        cone(13*m.cos(t),13*m.sin(t),4,5,.3,16+10*(i%2),[10,12,5],5)
    cone(0,0,2,16,17,6,12)
    ball(0,-16,8,4,5)
    glow(0,0,19,31)
    save('Crown')

def hat(c,g):
    cone(0,0,-2,16,15,7,5,12)
    cone(0,0,5,15,7,14,c,12)
    cone(0,0,18,8,2,6,c)
    ball(6,1,20,7,c)
    ball(12,1,16,6,5)
    ball(0,-15,3,3,g)

def snowdrift():
    for x,y,z,r in [(-51,4,15,41),(0,0,25,58),(51,2,17,37)]:
        cone(x,y,-8,r,r*.75,z,4)
        cone(x,y,z-8,r*.75,r*.21,z*.56,5)
    save('Drift')

def frost():
    for z,r,R,h,color in [(-9,92,87,20,0),(11,88,96,23,4),(34,80,80,6,12),(40,25,16,55,0),(91,46,58,18,4),(109,49,49,6,12)]:
        cone(0,0,z,r,R,h,color,12)
    for i in range(12):
        t=i*m.pi/6
        cone(51*m.cos(t),51*m.sin(t),49+12*(i%3),1,9,60-12*(i%3),[4,12,5],5)
    for x,y,z,r in [(0,0,115,22),(-66,-46,35,10),(62,-32,37,13)]:
        cone(x,y,z,r,1,r*3.2,[10,5,12],5)
        glow(x,y,z+1.6*r,2.7*r)
    save('EastFountain')
    for x,y,h in [(-23,-2,51),(0,4,94),(22,0,42)]:
        cone(x,y,-8,15,11,h*.68,[10,4,12],5)
        cone(x,y,h*.68-8,11,.3,h*.32,[12,4,5],5)
    glow(0,0,32,55)
    save('EastCrystal')

def sleigh():
    for y in (-34,34):
        box(0,y,0,171,9,9,8)
        for x in (-55,55):box(x,y,6,8,8,25,8)
        for i in range(4):box(84+i*5,y,6+i*7,11,9,11,8)
        box(-8,y,27,139,8,37,7)
        box(-8,y,64,146,11,6,8)
        bow(-15,y-5,47,6,8)
    for x in (-52,25):
        box(x,-40,30,6,5,33,8)
    box(-8,0,24,139,74,9,13)
    box(-74,0,28,9,75,64,6)
    box(-74,0,92,11,77,6,8)
    for x,y,w,c,g in [(-43,6,51,1,8),(3,-11,32,8,6),(26,16,31,6,5)]:
        first=len(verts)
        gift(x,y,w,c,g)
        verts[first:]=[(a,b,z+35) for a,b,z in verts[first:]]
    save('WestSleigh')
    for j in range(10):cone(0,0,j*9-6,9,9,9,[5,6][j%2])
    for j in range(8):
        t=m.pi*j/7
        ball(19*(1-m.cos(t)),0,84+19*m.sin(t),12,[5,6][j%2])
    save('WestCandy')

for side,c,g in [('West',6,8),('East',10,12)]:
    tree(1.53,c,g);save(side+'Fir')
    tree(.64,c,g);save(side+'Pine')
    for x in (-89,89):
        cone(x,0,-5,12,8,118,13 if c==6 else 11)
        cone(x,0,-5,20,16,19,4)
        cone(x,0,91,12,12,9,g)
        cone(x,0,105,14,14,27,9 if c==6 else 12)
        glow(x,0,117,43)
        cone(x,0,132,22,2,22,4)
        gift(x,-18,28,c,g)
    for i in range(-10,11):
        ball(i*8.6,0,83+.32*i*i,6,[g,c,5][i%3])
        if i%2==0:glow(i*8.6,0,83+.32*i*i,18)
    save(side+'Lights')
    for z,r in [(36,43),(83,32),(123,24)]:
        for k in range(-3,3):
            a=k*m.pi/6
            b=(k+1)*m.pi/6
            cone(0,0,z+r*m.sin(a),max(1,r*m.cos(a)),max(1,r*m.cos(b)),r*(m.sin(b)-m.sin(a)),4 if k<0 else 5)
    cone(0,0,97,32,30,11,c);box(12,-29,67,13,6,39,c)
    cone(0,0,139,32,32,5,0);cone(0,0,144,21,19,30,14);cone(0,0,145,22,22,9,g)
    for x in [-9,9]:ball(x,-22,127,4,14)
    ball(0,-27,119,8,15)
    for z in [79,61,40]:ball(0,-(31 if z>50 else 43),z,4,14)
    save(side+'Snowman')
    lamp(c,g);save(side+'Lamp')
    cottage(c,g);save(side+'Lodge',smoke=True)
    garland(c,g);save(side+'Garland')
    hat(c,g);save(side+'Cap')
    # Paired stanchions in front of the building, leaving the door and banner legible.
    for x in (-64,64):
        box(x,0,-6,10,11,100,13 if c==6 else 0)
        cone(x,0,92,10,1,18,g,6)
        box(x,0,52,32,6,36,c)
        wreath(x,-7,68,c,g)
        glow(x,0,99,24)
        cone(x,0,-5,22,6,17,4)
    # Shallow, snow-capped awning supported by the two decorated posts.
    box(0,0,81,151,18,10,c)
    box(0,3,91,155,8,5,4)
    for x in range(-63,64,18):
        box(x,-6,86,13,11,6,c if x%4==1 else g)
    for x in range(-72,73,18):
        ball(x,-11,80,5,g)
        glow(x,-12,80,15)
        if c==10:cone(x,-12,56+(x%5)*3,.2,4,26-(x%5)*3,4,5)
    glow(0,-10,5,69,True)
    save(side+'Wreaths')
# Stacked logs beside the lumber yards. Bark, end grain and snow.
for y,z in [(-23,10),(0,10),(23,10),(-12,29),(12,29),(0,48)]:
    ring=[(y+12*m.cos(i*m.pi/4),z+12*m.sin(i*m.pi/4)) for i in range(8)]
    for i in range(8):
        face(4 if z==48 and i in (2,3) else 13,
             (-45,*ring[i-1]),(-45,*ring[i]),(45,*ring[i]),(45,*ring[i-1]))
    for x in (-45,45):face(8,*[(x,*p) for p in ring])
save('Woodpile')
twilight()
crown()
snowdrift()
frost()
sleigh()

import sys, grinch, village
village.build(sys.modules[__name__])
grinch.build(sys.modules[__name__])

# Both the untrimmed source and the actual release import list need the same props.
for manifest in (out.parent/'war3map.imp',Path(__file__).with_name('compact.imp')):
    raw=manifest.read_bytes()
    rows=[row for row in raw[8:].split(b'\0') if row and not row[1:].startswith(b'Winter\\')]
    for icon in (r'ReplaceableTextures\CommandButtons\BTNGrinch.blp',r'ReplaceableTextures\CommandButtonsDisabled\DISBTNGrinch.blp'):
        entry=b'\r'+icon.encode()
        if entry not in rows:rows.append(entry)
    rows+=[b'\rWinter\\'+p.name.encode() for p in sorted(out.iterdir(),key=lambda p:p.name)
           if p.suffix in ('.mdx','.blp')]
    manifest.write_bytes(raw[:4]+u(len(rows))+b'\0'.join(rows)+b'\0')
