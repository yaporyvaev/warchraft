"""Apply the winter edition once to a clean extraction."""
from map import *
import struct as st
s=root/'source'
updates={}
archive(src)
def stage(n,fn):
    old=read(n)
    p=s/n
    new=fn(old)
    if p.read_bytes() not in (old,new):raise RuntimeError('Local edits: '+n)
    updates[p]=new
def one(b,a,z):
    assert b.count(a)==1,a
    return b.replace(a,z)
def terrain(b):
    assert st.unpack_from('<IIff',b,69)==(129,129,-8192,-6144)
    assert b[17:57]==b'YdrtYdtrYblmYbtlYsqdYrtlYgsbYhdgYwmbVgrs'
    return b[:17]+b'IsnwNsnrItbkIbsqIrbkIiceWsnwIdkiNsnwWsng'+b[57:61]+b'CIsnCIrb'+b[69:]
stage('war3map.w3e',terrain)
def trees(b):
    tex=b'btxf'+st.pack('<I',3)+br'ReplaceableTextures\LordaeronTree\LordaeronSnowTree.blp'+bytes(5)
    k=b'LTlt'+bytes(4)
    i=b.index(k)+8
    assert b[i:i+4]==st.pack('<I',1)
    b=b[:i]+st.pack('<I',2)+tex+b[i+4:]
    count=st.unpack_from('<I',b,4)[0]
    extra=b'YTft'+bytes(4)+st.pack('<I',1)+tex
    return b[:4]+st.pack('<I',count+1)+extra+b[8:]
stage('war3map.w3b',trees)
def workers(b):
    i=b.index(b'K"e003"'); j=b.index(b'C;X1;',i)
    row=one(b[i:j],br'units\nightelf\Wisp\Wisp',br'units\critters\HighElfPeasant\HighElfPeasant')
    return b[:i]+one(row,b'X37;K1.0',b'X37;K0.78')+b[j:]
stage(r'Units\unitui.slk',workers)
def imports(b):
    names=sorted(p.name for p in (s/'Winter').iterdir() if p.suffix in ('.blp','.mdx'))
    assert len(names)==10
    return b[:4]+st.pack('<I',st.unpack_from('<I',b,4)[0]+len(names))+b[8:]+b''.join(b'\rWinter\\'+n.encode()+b'\0' for n in names)
stage('war3map.imp',imports)
w=read('war3map.wpm')
def blocked(x,y):return w[16+((y+6144)//32)*512+(x+8192)//32]&2
lines=[]
def place(model,x,y):
    lines.append('call AddSpecialEffect("Winter\\\\%s.mdx",%d.,%d.)'%(model,x,y))
for sign,team in [(-1,'West'),(1,'East')]:
    for model,x,y in [('Fir',5480,-3460),('Snowman',3536,-3296),('Snowman',5504,-2180),('Snowman',3952,400),('Snowman',5136,1056),('Snowman',3952,4710),('Pine',3500,-2688),('Pine',5520,-1472),('Pine',3970,-244),('Pine',5110,-244),('Pine',3970,1664),('Pine',5110,1664),('Pine',3980,5270),('Pine',5110,5270)]:
        options=[(dx*dx+dy*dy,x+dx,y+dy) for dx in range(-96,97,16) for dy in range(-96,97,16) if blocked(sign*(x+dx),y+dy) and blocked(-sign*(x+dx),y+dy)]
        _,x,y=min(options)
        place(team+model,sign*x,y)
    for x in ([-5500,-3200] if sign<0 else [3600,5925]):
        for y in [400,4100]: place(team+'Lights',x,y-73)
def script(b):
    nl=b'\r\n' if b'\r\n' in b else b'\n'
    def before(anchor,rows):
        nonlocal b
        b=one(b,anchor,nl.join(t.encode() for t in rows)+nl+anchor)
    before(b'call CreateUnit(RSE,$75303133,-295.,-1445.,300.)',[
        r'call AddSpecialEffectTarget("war3mapImported\\SantaHat.mdx",LKing,"head")',
        r'call AddSpecialEffectTarget("Winter\\Crown.mdx",RKing,"head")',
        'call SetUnitVertexColor(LKing,255,194,163,255)',
        'call SetUnitVertexColor(RKing,169,221,255,255)'])
    before(b'function init_PogodaEffects takes nothing returns boolean',['function WinterDecor takes nothing returns nothing',*lines,'endfunction'])
    b=one(b,b'Rect(-8120.,-4600.,8120.,4600.)',b'Rect(-8120.,-4600.,8120.,8900.)')
    before(b'set PogodaEffects_pogoda[0]=0',[
        'call WinterDecor()',
        'call SetTerrainFogEx(0,2450.,5400.,0.22,0.61,0.76,0.92)',
        "set PogodaEffects_wethEff[0]=AddWeatherEffect(PogodaEffects_allmap,'SNls')",
        'call EnableWeatherEffect(PogodaEffects_wethEff[0],true)',
        'set i_1=1','loop','exitwhen i_1>7','set PogodaEffects_wethEff[i_1]=PogodaEffects_wethEff[0]','set i_1=i_1+1','endloop'])
    return b
stage(r'scripts\war3map.j',script)
close()
for p,b in updates.items():p.write_bytes(b)
print('Winter props:',len(lines))
