from lobby import *
import re,subprocess
def script(n):return (d/(n+'.j')).read_text(encoding='utf8')
orig=script('Winter_MM')
new=script('Winter_Compact')
def functions(t):return {m[1]:m[0] for m in re.finditer(r'(?ms)^function (\w+) takes .*?^endfunction',t)}
old=functions(orig); now=functions(new)
def variant(name,t,base='Winter_Compact'):
 f=d/(name+'.j')
 f.write_text(t,encoding='utf8')
 r=subprocess.run(['tools/pjass.exe',str(d/'War3Patch-common.j'),str(d/'War3Patch-Blizzard.j'),str(f)],capture_output=True)
 if r.returncode:print((r.stdout+r.stderr)[110:450]);return
 make(name,base,script=f.name)
 p=d/(name+'.w3x')
 with p.open('r+b') as a:
  header=a.read(512);a.seek(0)
  a.write(header[:8]+name.encode()+b' '+header[8:511-len(name)])
def restore(t,keys):
 for k in keys.split():
  t=t.replace(now[k],old.get(k,''))
 return t
def fixes(t):
 t=t.replace('function CheckKingArea takes real x1, real y1, real x2, real y2, code action returns nothing','function CheckKingArea takes real x1, real y1, real x2, real y2, code areaCallback returns nothing').replace('call ForGroup(g,action)','call ForGroup(g,areaCallback)')
 t=t.replace('call ClearMapMusic()','call StopMusic(true)')
 t=t.replace('hashtable TempSlots=InitHashtable()','hashtable TempSlots=null').replace('call A9V()','set TempSlots=InitHashtable()\ncall A9V()')
 t=re.sub('(?m)^(group|boolexpr) (PackScratch|PackFilter|AuraScan|AuraFilter)$',r'\1 \2=null',t)
 t=t.replace('returns nothing\nendfunction','returns nothing\nreturn\nendfunction')
 return t
if __name__=='__main__':
 variant('D1',fixes(new))
 variant('D2',restore(new,'GrowTempPool A9V A5V A4V CollectPackUnit ClearPackUnits ReadPackUnits N_E KHE CollectWaveBuffs FOX CollectMeridian W3E CheckKingArea Trig_KingCheck_Actions RefreshWaveOrder BeginOrderTick LLE LZE Unit_Attacked_function').replace('function A5V takes',old['A9V1']+'\nfunction A5V takes'))
 variant('D3',new)

