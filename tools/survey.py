from pathlib import Path
import struct,collections,re
s=Path('source')
d=(s/'war3map.doo').read_bytes()
a=collections.defaultdict(list)
for i in range(16,len(d)-8,50):
 k,x,y,z=struct.unpack_from('<4s4xfff',d,i)
 a[k.decode()].append((round(x),round(y),round(z)))
for k in ['LObz','LTlt','D002','YTfc']: print(k,[p[:2] for p in a[k] if p[0]>0])
b=(s/'war3map.w3e').read_bytes()
print(collections.Counter(x&15 for x in b[89::7]))
for y in range(83,0,-6):print(y*128-6144,''.join('0123456789'[b[89+7*(y*129+x)]&15] for x in range(0,129,2)))

ids=set()
for p in (s/'Units').glob('*UnitStrings.txt'):
 for block in p.read_text(errors='replace').split('['):
    if re.search(r'(?m)^Name=(Worker|Peasant|.*Barrack|Wisp)',block):ids.add(block[:4])
for row in (s/'Units/unitui.slk').read_text(errors='replace').split('C;X1;Y'):
 vals=re.findall('K"([^"]*)"',row)
 if vals and vals[0] in ids|{'h00K','h06H','h02K','h10K','h11K'}: print(vals[:3],vals[0].encode().hex().upper())
w=(s/'war3map.wpm').read_bytes()
for y in (-3904,-3552,-3104,-2720,-2150,-1640,-1250,-680,0,736,1376,2016,3020,3700,4450,4900,5400):
 print(y,''.join('#' if w[16+((y+6144)//32)*512+(x+8192)//32]&2 else '.' for x in range(3008,6208,64)))

