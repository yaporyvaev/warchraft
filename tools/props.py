"""Original static Warcraft III v800 props. Dimensions in game units."""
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
            ball(.94*r*m.cos(t),.94*r*m.sin(t),z+s*(9+6*m.cos(t*4)),s*7,[c,g,9][i%3])
    for i in range(10):
        def tip(k):
            t=k*m.pi/5; r=25 if k%2==0 else 11
            return (s*r*m.sin(t),0,s*(296+r*m.cos(t)))
        face(9 if i%2 else g,(0,-10*s,296*s),tip(i+1),tip(i))
    gift(-42*s,-61*s,34*s,c,g);gift(34*s,-66*s,27*s,g,c)
def save(label):
    n=len(verts)
    extent=f(460,-200,-200,-40,200,200,430)
    def array(tag,items):return tag.encode()+u(len(items))+b''.join(f(*p) for p in items)
    geo=array('VRTX',verts)+array('NRMS',normals)+b'PTYP'+u(1,4)+b'PCNT'+u(1,len(indices))+b'PVTX'+u(len(indices))+pack('H'*len(indices),*indices)
    geo+=b'GNDX'+u(n)+bytes(n)+b'MTGC'+u(1,1)+b'MATS'+u(1,0)+u(0,0,0)+extent+u(1)+extent+b'UVAS'+u(1)+array('UVBS',uv)
    layer=block(u(0,16,0,0xffffffff,0)+f(1))
    mdx=b'MDLX'+chunk('VERS',u(800))+chunk('MODL',name(label)+bytes(260)+extent+u(150))
    mdx+=chunk('SEQS',name('Stand')+u(0,1000,0,0,0,0)+extent)
    mdx+=chunk('MTLS',block(u(0,0)+b'LAYS'+u(1)+layer))+chunk('TEXS',u(0)+name(r'Winter\Festive.blp',260)+u(0))
    mdx+=chunk('GEOS',block(geo))+chunk('BONE',block(name('Root')+u(0,0xffffffff,256))+u(0,0xffffffff))+chunk('PIVT',f(0,0,0))
    (out/(label+'.mdx')).write_bytes(mdx)
    print(label,n,len(indices)//3)
    for a in (verts,normals,uv,indices):a.clear()
for side,c,g in [('West',6,8),('East',10,12)]:
    tree(1.24,c,g);save(side+'Fir')
    tree(.64,c,g);save(side+'Pine')
    for x in (-89,89):
        cone(x,0,-5,9,6,118,0)
        cone(x,0,105,14,14,27,9)
        cone(x,0,132,22,2,22,4)
        gift(x,-18,28,c,g)
    for i in range(-10,11):
        ball(i*8.6,0,83+.32*i*i,6,[g,c,9][i%3])
    save(side+'Lights')
    for z,r in [(36,43),(83,32),(123,24)]:
        cone(0,0,z-r,3,r,r,4);cone(0,0,z,r,3,r,5)
    cone(0,0,97,32,30,11,c);box(12,-29,67,13,6,39,c)
    cone(0,0,139,32,32,5,0);cone(0,0,144,21,19,30,14);cone(0,0,145,22,22,9,g)
    for x in [-9,9]:ball(x,-18,127,4,14)
    ball(0,-24,119,7,15)
    for z in [79,61,40]:ball(0,-(32 if z>50 else 42),z,4,14)
    save(side+'Snowman')
for i in range(8):
    t=i*m.pi/4
    cone(13*m.cos(t),13*m.sin(t),4,5,.3,14+9*(i%2),[10,12,5],5)
cone(0,0,2,16,17,6,12)
save('Crown')
