from map import *
import re,subprocess
for name in ['common','Blizzard']:
    p=root/'tools'/(name+'.j')
    p.with_suffix('.clean.j').write_bytes(re.sub(rb'(?<!/)/\*.*?\*/',b'',p.read_bytes(),flags=re.S))
result=subprocess.run(['tools/pjass.exe','tools/common.clean.j','tools/Blizzard.clean.j','source/scripts/war3map.j'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=root)
(root/'tools/latest.log').write_bytes(result.stdout)
print(result.stdout[:450], result.stdout[-120:])

