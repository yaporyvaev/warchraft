"""Wave ten. Original articulated v800 geometry, face and coat based on the supplied poster."""
from math import cos, sin, pi, tau


def build(p):
    u,f,block,chunk,name=p.u,p.f,p.block,p.chunk,p.name
    box,cone,ball,face=p.box,p.cone,p.ball,p.face
    palette='101d16 254514 4c811b 85ae32 d0e4eb fff8eb d6171e 881317 f49729 ffe666 380f15 703019 bed54c 94362b 28330b ff5421'.split()
    raw=(p.out/'Festive.blp').read_bytes()
    colors=b''.join(bytes.fromhex(c)[::-1]+b'\0' for c in palette).ljust(1024,b'\0')
    (p.out/'Coat.blp').write_bytes(raw[:156]+colors+raw[1180:])
    assert (p.out.parent/'ReplaceableTextures/CommandButtons/BTNGrinch.blp').is_file(), 'Run node tools/grinch_texture.cjs <poster> first'

    def oval(x,y,z,w,d,h,c,n=8):
        old=len(p.verts)
        for t in range(4):
            a,b=(t-2)*pi/4,(t-1)*pi/4
            cone(0,0,z+h*sin(a),max(.01,cos(a)),max(.01,cos(b)),h*(sin(b)-sin(a)),c,n)
        p.verts[old:]=[(x+i*w,y+j*d,k) for i,j,k in p.verts[old:]]

    def coords(x,y,z):
        return -y,x,z

    def track(tag,keys):
        return tag+u(len(keys),1,0xffffffff)+b''.join(u(t)+f(*v) for t,v in keys)

    def motion(t,angle,axis=1):
        v=[0.,0.,0.,cos(angle/2)]
        v[axis]=sin(angle/2)
        return t,v

    def sequence(label,start,end,extent):
        loop=label.split()[0] in ('Stand','Walk','Portrait')
        return name(label)+u(start,end)+f(250 if label.startswith('Walk') else 0)+u(int(not loop),0,0)+extent

    def mesh(label,seq,bones,groups,portrait=False):
        verts=[coords(*v) for v in p.verts]
        norms=[coords(*v) for v in p.normals]
        extent=p.bounds(verts+[(-110,-80,-220),(105,80,150)] if portrait else [(-80,-80,-80),(80,80,80)])
        data=p.header(label,extent,sequences=b''.join(sequence(*row,extent) for row in seq))
        mats=p.material(0)
        tex=p.texture('Coat')
        geo=p.geoset(verts,norms,p.uv,p.indices,0,groups,len(seq),extent)
        data+=chunk('MTLS',mats)+chunk('TEXS',tex)+chunk('GEOS',geo)
        nodes=b''
        for i,(tag,parent,pivot,keys) in enumerate(bones):
            nodes+=block(name(tag)+u(i,parent,256)+keys)+u(0xffffffff,0xffffffff)
        data+=chunk('BONE',nodes)
        pivots=b''.join(f(*coords(*b[2])) for b in bones)
        if portrait:
            mounts=b''
            for j,(tag,parent,pos) in enumerate([('origin',0,(0,0,0)),('chest',0,(0,0,48)),('head',1,(0,-7,98)),('overhead',0,(0,0,144)),('hand right',2,(-27,-15,47)),('hand left',3,(27,-15,47))]):
                mounts+=block(block(name(tag+' Ref')+u(len(bones)+j,parent,2048))+bytes(260)+u(j))
                pivots+=f(*coords(*pos))
            data+=chunk('ATCH',mounts)
            data+=chunk('CAMS',block(name('Portrait')+f(141,-36,101,.72,600,4,0,0,84)))
            pivots+=f(0,0,0)
            data+=chunk('CLID',block(name('Pick')+u(len(bones)+6,0,8192))+u(2)+f(0,0,50,45))
        data+=chunk('PIVT',pivots)
        (p.out/(label+'.mdx')).write_bytes(data)
        print(label,len(p.indices)//3,'triangles',len(bones),'bones')
        for a in (p.verts,p.normals,p.uv,p.indices):a.clear()

    groups=[]
    def finish(idx):
        groups.extend([idx]*(len(p.verts)-len(groups)))

    # Red jacket over pear-shaped green body, shaggy cuffs and a sack of presents.
    oval(0,1,37,21,17,15,[2,3,2],10)
    cone(0,0,37,24,16,24,[6,6,7,6],12)
    cone(0,0,60,16,21,10,6,10)
    cone(0,0,35,25,25,7,[4,5,5],12)
    for i in range(12):
        a=i*pi/6
        ball(24*cos(a),24*sin(a),37,5,5)
    for j in range(5):ball(0,-23+j*1.35,43+j*5,4,5)
    for j in range(3):ball(5,-23+j*2.35,45+j*8,2,8)
    oval(0,15,57,20,16,23,11)
    cone(0,15,74,13,9,7,8)
    cone(0,15,81,10,17,6,13)
    for x,z,w,c in [(-8,83,14,2),(7,85,13,6)]:
        box(x,20,z,w,w,w,c)
        box(x,20,z,3,w+1,w+1,9)
        box(x,20,z,w+1,3,w+1,9)
    cone(0,0,66,21,14,10,[4,5],10)
    finish(0)
    # Project the grin over both cheek volumes so it survives the high camera.
    oval(0,-9,87,20,17,18,[2,3,3],12)
    oval(0,-18,80,13,10,9,3)
    for i in (-1,1):
        oval(i*12,-15,84,11,11,10,3)
        for z in (80,85,90):
            face(3,(i*12,-21,z-6),(i*27,-14,z+4),(i*13,-11,z+6))
        oval(i*7,-24,89,6.6,4.2,5.6,9)
        oval(i*5.7,-28,89,2.7,1.3,3.8,13,6)
        oval(i*5.6,-29,89,1.6,.8,2.9,0,6)
        ball(i*5.2,-29.8,90,1,5)
        for a,b in [((0,-29,90),(8,-29,94)),((8,-29,94),(15,-25,95)),((15,-25,95),(20,-20,98))]:
            x,y,z=a;X,Y,Z=b
            face(1,(i*x,y,z),(i*X,Y,Z),(i*X,Y-1,Z+2),(i*x,y-1,z+3))
        # Upturned mouth and a dimple on each cheek.
        path=[(0,-29,77),(6,-29.3,78),(13,-27.5,81),(17,-26.1,85)]
        for (x,y,z),(X,Y,Z) in zip(path,path[1:]):
            face(0,(i*x,y,z),(i*X,Y,Z),(i*X,Y-.5,Z+1.4),(i*x,y-.5,z+1.4))
        face(1,(i*13,-26.5,85),(i*17,-26,87),(i*20,-25,85))
    oval(0,-28,84.5,4,2.4,2.8,2)
    oval(0,-30,85,2.7,1.5,1.6,1)
    oval(0,-28.3,75.2,5,1.2,1.1,12)
    cone(0,-6,96,21,21,8,[5,4,5],12)
    for j in range(12):
        a=tau*j/12
        ball(20*cos(a),-6+20*sin(a),100,5,5)
    cone(0,-6,103,19,10,17,[6,7,6,6],10)
    cone(2,-6,118,10,5,9,6)
    finish(1)
    for i in (-1,1):
        x=i*26
        oval(x,0,59,11,11,14,6)
        cone(x,-5,48,10,10,8,5)
        oval(x,-9,45,7,10,8,3)
        for j in range(3):
            cone(x+i*(j-1)*4,-16,28+abs(j-1)*4,.3,2.4,16-abs(j-1)*4,[2,3],5)
        if i<0:
            box(x,-19,22,1,1,22,9)
            cone(x,-19,25,4,4,4,8)
            oval(x,-19,17,10,10,10,6)
            ball(x,-28,20,3,5)
        finish(2 if i<0 else 3)
    for i in (-1,1):
        cone(10*i,0,8,5,9,23,[2,3,2],8)
        oval(10*i,-5,6,8,15,6,7,6)
        cone(i*10,0,8,7,7,6,6)
        ball(10*i,-18,8,5,6)
        finish(4 if i<0 else 5)
    for i in range(5):ball(4+i*4,-5,122-i*i*.96,9-i,6)
    oval(23,-6,102,7,7,7,5)
    finish(6)
    # Ornament pauldrons and a gold collar expand only on the alternate form.
    for i in (-1,1):
        x=i*28
        cone(x,0,60,16,13,12,[15,7,6],8)
        cone(x,0,59,17,17,4,8,8)
        for dx in (-6,5):
            cone(x+dx*i,0,71,7,.2,21+dx,[8,9,15],5)
        oval(x,-14,62,7,7,8,8,6)
        ball(x,-20,65,3,9)
    cone(0,0,63,22,24,5,8)
    ball(0,-25,64,8,9)
    finish(7)
    seq=[]
    bob=[]; turns=[[] for _ in range(7)]; armor=[]
    for alt in (0,1):
        for j,(tag,dur) in enumerate([('Stand',1400),('Walk',640),('Attack',500),('Death',1200),('Dissipate',1600),('Morph',350),('Portrait',1300)]):
            start=100+alt*12000+j*1700
            seq.append((tag+(' Alternate' if alt else ''),start,start+dur))
            for k in range(5):
                t=start+int(k*dur/4)
                stride=cos(k*pi/2)
                swing=stride if tag=='Walk' else 0
                hit=[-.12,-1.26,-1.58,-.38,-.12][k] if tag=='Attack' else 0
                fall=([0,.4,1,1,1][k] if tag=='Death' else float(tag=='Dissipate'))
                height=-20*fall+(4*abs(swing) if tag=='Walk' else 1.6*stride)
                if tag=='Dissipate':height-=k*41
                bob.append((t,(0,0,height)))
                for b,ang in enumerate([-fall*1.52,-.43+.06*stride,-.48*swing+hit,.48*swing+hit*.52,.66*swing,-.66*swing,.2*stride]):
                    turns[b].append(motion(t,ang,0 if b==6 else 1))
                size=(1-k/4 if alt else k/4) if tag=='Morph' else alt
                armor.append((t,(max(.001,size),)*3))
    bones=[]
    for i,(label,pos) in enumerate([('Body',(0,0,42)),('Head',(0,-7,74)),('Bauble',(-26,0,64)),('Hand',(26,0,64)),('Right',(-10,0,29)),('Left',(10,0,29)),('Cap',(4,-5,122))]):
        keys=(track(b'KGTR',bob) if i==0 else b'')+track(b'KGRT',turns[i])
        bones.append((label,0xffffffff if not i else 1 if i==6 else 0,pos,keys))
    bones.append(('Mantle',0,(0,0,62),track(b'KGSC',armor)))
    mesh('Grinch',seq,bones,groups,True)

    # Spinning present with a short burst of stars on impact.
    p.gift(0,0,28,6,9)
    p.verts[:]=[(x,y,z-11) for x,y,z in p.verts]
    groups=[]
    finish(0)
    for i in range(8):
        a=i*pi/4
        ball(34*cos(a),0,34*sin(a),6,9 if i%2 else 15)
    finish(1)
    spin=track(b'KGRT',[motion(100+i*150,i*pi/2) for i in range(5)])
    shrink=track(b'KGSC',[(t,(s,)*3) for t,s in [(100,1),(700,1),(800,1),(850,.001),(1170,.001)]])
    pop=track(b'KGSC',[(t,(s,)*3) for t,s in [(100,.001),(700,.001),(800,.01),(960,1.8),(1170,.001)]])
    mesh('Parcel',[('Stand',100,700),('Death',800,1170)],
         [('Box',0xffffffff,(0,0,0),spin+shrink),('Sparks',0xffffffff,(0,0,0),pop)],groups)
