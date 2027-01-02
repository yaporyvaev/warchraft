from map import archive,read,close,root
import re,json,statistics,collections,hashlib
import sys
from pathlib import Path
next_mode='--next' in sys.argv
src=root/('build/next/source' if next_mode else 'source')
out=root/('balance/next' if next_mode else 'balance')
out.mkdir(exist_ok=True)
mpq=Path(sys.argv[2]) if next_mode and len(sys.argv)>2 else root/('ExTD Next v0.10.w3x' if next_mode else 'ExTD v0.8.w3x')
archive(mpq)
diff=[]
def load(n):
 b=(src/n).read_bytes()
 if (read(n.replace('/','\\')) or b'')!=b:diff.append(n)
 return b.decode('utf-8-sig')
j=load('scripts/war3map.j')
misc=load('war3mapMisc.txt')
def slk(n):
 rows={}
 for line in load('Units/'+n+'.slk').splitlines():
  m=re.match(r'C;X(\d+)(?:;Y(\d+))?;K(.*)',line)
  if not m:continue
  x,y,v=m.groups()
  if y:r={}
  v=v.strip('"')
  if y=='1':h=r
  if r is h:r[x]=v
  elif x=='1':rows[v]=r
  else:r[h[x]]=v
 return rows
b,w,a,d,s=map(slk,['unitbalance','unitweapons','unitabilities','unitdata','abilitydata'])
t=collections.defaultdict(dict)
for p in sorted((src/'Units').glob('*.txt')):
 if not re.search('(Unit|Ability)(Func|Strings)',p.name):continue
 for line in load(p.relative_to(src).as_posix()).splitlines():
  if line.startswith('['):key=line.strip('[]')
  elif '=' in line:
   k,v=line.split('=',1)
   t[key][k.lower()]=v.strip('"')
close()
def decode(x):return bytes.fromhex(x[1:]).decode() if x.startswith('$') else x.strip("'")
def arr(k):return list(map(decode,re.findall(r'(?m)^set '+k+r"\[EE\]\s*=\s*(\$\w{8}|'\w{4}'|0)",j)))
pairs=dict(zip(arr('WE'),arr('YE')))
tiers={x:i for i,k in enumerate('MQSTUW',1) for x in arr(k+'B')}
build=set(t['u00T']['builds'].split(','))
def walk(x,path):
 yield path+[x]
 for y in t[x].get('upgrade','').split(','):
  if y and y!='_' and y not in path:yield from walk(y,path+[x])
paths=[p for x in tiers for p in walk(x,[])]

paths+=sum([list(walk(x,[])) for x in sorted(build-tiers.keys())],[])
paths=[p for p in paths if p[-1] in pairs]

assert len(arr('WE'))==len(arr('YE'))==len(pairs) and not diff
owners=collections.defaultdict(list)
def clean(v):
 return re.sub(r'\|c[\da-f]{8}|\|r','',v,flags=re.I).replace('|n','\n').strip()
for k,v in t.items():
 for x in v.get('builds','').split(','):
  if x in b:owners[x].append(clean(v.get('name',k)))
seen={p[-1] for p in paths}
for x in sorted(owners):
 if x=='h024' or x in pairs:
  for p in walk(x,[]):
   if p[-1] not in seen and p[-1] in b:
    paths.append(p)
    seen.add(p[-1])
refs=collections.defaultdict(set)
for line in j.splitlines():
 line=line.split('//')[0]
 if line.startswith('function '):fn=line.split()[1]
 for k in re.findall(r"'[A-Za-z0-9]{4}'|\$[0-9a-fA-F]{8}",line):
  try:refs[decode(k)].add(locals().get('fn','globals'))
  except UnicodeError:pass
def ids(x):return [z for z in a.get(x,{}).get('abilList','').split(',') if z and z!='_']
def profile(x):
 return dict(id=x,name=clean(t[x].get('name',x)),tip=clean(t[x].get('ubertip','')),abilities=ids(x),auto=a.get(x,{}).get('auto'),jass=sorted(refs[x]),stats=b.get(x),weapon=w.get(x),data=d.get(x))
units=[]
for p in paths:
 x=p[-1];y=pairs.get(x)
 if y=='0':y=None
 z=w.get(y,{})
 def num(k):return float(z.get(k,0))
 lo=num('dmgplus1')+num('dice1')
 hi=num('dmgplus1')+num('dice1')*num('sides1')
 def cost(k):return sum(int(b[q].get(k,0)) for q in p)
 g=cost('goldcost')
 hp=int(b.get(y,{}).get('HP',0))
 cd=num('cool1')
 dps=(lo+hi)/2/cd if cd else 0
 tier=tiers.get(p[0],{'h996':'Алтарь','h17W':'Вне пула','h024':'Ферма'}.get(p[0],'Другие'))
 row=dict(path=p,tier=tier,builders=owners[p[0]],tower=profile(x),fighter=profile(y) if y else None,
  requires=t[x].get('requires'),upgrade=t[x].get('upgrade'),gold=g,wood=cost('lumbercost'),step=int(b[x].get('goldcost',0)),stepWood=int(b[x].get('lumbercost',0)),
  hp=hp,armor=int(b.get(y,{}).get('def',0)),defense=b.get(y,{}).get('defType'),attack=z.get('atkType1'),weapon=z.get('weapTp1'),distance=num('rangeN1'),low=lo,high=hi,interval=cd,dps=round(dps,2),hp100=round(hp*100/g,2) if g else None,dps100=round(dps*100/g,2) if g else None)
 if not y:
  for field in ('hp','armor','distance','low','high','interval','dps','hp100','dps100'):row[field]=None
 units.append(row)
def ability(k):
 v=t[k]
 return dict(name=clean(v.get('tip','')).strip(',') or clean(v.get('name',k)),tip=clean(v.get('ubertip','')),slk=s.get(k),jass=sorted(refs[k]))
abilities={}
for u in units:
 for obj in [u['tower'],u['fighter']]:
  if not obj:continue
  for k in obj['abilities']:
   abilities[k]=ability(k)
matrix={k:list(map(float,v.split(','))) for k,v in re.findall(r'DamageBonus(\w+)=(.*)',misc)}
for u in units:
 if u['fighter']:
  u['dpsByArmor']=[round(u['dps']*c,2) for c in matrix[u['attack'].title()]]
 u['checks']=[]
 for field,key in [('Hit Points','hp'),('Speed','interval'),('Range','distance'),('Armor','armor')]:
  m=re.search(field+r':\s*(-?\d+(?:\.\d+)?)',u['tower']['tip'],re.I)
  if m and u['fighter'] and float(m[1])!=u[key]:u['checks'].append(f'{field}: {m[1]} → {u[key]}')
digest=hashlib.sha256(mpq.read_bytes()).hexdigest()
template=(root/'tools/atlas.html').read_text(encoding='utf-8-sig').replace('ExTD v0.2',mpq.stem)
heroes=[u for u in units if u['path'][0]=='h996']
units=[u for u in units if u['path'][0]!='h996']
altar, *heroes=heroes
assert altar['path']==['h996']
branches=altar['upgrade'].split(',')
assert {u['path'][1] for u in heroes}==set(branches)
aura_codes={'Aakb','AEar','AOae','AUav','AHad','AUau','AEah','AHab','Aasl'}
for u in heroes:
 u['level']=len(u['path'])-1
 u['hero']=u['path'][1]
 u['heroGold']=u['gold']-altar['gold']
 u['heroWood']=u['wood']-altar['wood']
 u['slot']=t[u['tower']['id']].get('buttonpos')
 u['hotkey']=t[u['tower']['id']].get('hotkey')
 u['points']=int(u['tower']['data'].get('points',0))
 u['auras']=[k for k in u['fighter']['abilities'] if (abilities[k]['slk'] or {}).get('code') in aura_codes or (next_mode and k.startswith('XH') and k[2:].isdigit() and 1<=int(k[2:])<=30)]
 if u['points']!=u['heroGold']:u['checks'].append(f"points {u['points']} · цена без алтаря {u['heroGold']}")
 if next_mode and u['auras']:
  from next.heroes import AUROS
  for key in u['auras']:
   if key in AUROS:abilities[key]['next']=AUROS[key]
 if not u['auras']:u['checks'].append('Проверь код ауры или её реализацию в JASS')
for key in branches:
 assert sorted(u['level'] for u in heroes if u['hero']==key)==[1,2,3],key
def publish(folder,rows,base=None):
 folder.mkdir(exist_ok=True)
 keys={k for u in rows+([base] if base else []) for obj in [u['tower'],u['fighter']] if obj for k in obj['abilities']}
 data=dict(version=mpq.stem,sha256=digest,matrix=matrix,units=rows,abilities={k:abilities[k] for k in sorted(keys)})
 if base:data['altar']=base
 raw=json.dumps(data,ensure_ascii=False)
 (folder/'atlas.json').write_text(raw,encoding='utf8')
 page=template.replace('/*DATA*/',raw.replace('</','<\\/'))
 if base:page=page.replace('Баланс бойцов','Герои алтаря').replace('· Баланс</title>','· Герои</title>')
 (folder/'index.html').write_text(page,encoding='utf8')
 print(folder,len(rows),len(keys))
from send_atlas import publish_sends
publish_sends(out,mpq.stem,digest,matrix,template,j,t,profile,ability)
publish(out,units)
publish(out/'heroes',heroes,altar)
guide=['# Герои алтаря '+mpq.stem,'','[Герои](index.html) · [Данные](atlas.json) · [Обычные бойцы](../index.html)','',
'В units лежат только уровни героев. Алтарь записан в altar. step и stepWood означают цену текущего шага, heroGold и heroWood — вложения после постройки алтаря, gold и wood — весь путь. Поле points хранится отдельно и может отличаться. Базовый DPS не учитывает ауры, броню, заклинания и призывы. В auras перечислены распознанные по коду SLK ауры боевой формы. Проверяй также события JASS и описания обеих форм.','',
'| Герой | Уровень | WE → YE | Шаг, зол. / дер. | Всего с алтарём | HP | DPS | Аура в бою |',
'|---|---:|---|---|---|---:|---:|---|']
for u in heroes:
 guide.append(f"| {u['tower']['name'].split(' - [')[0]} | {u['level']} | {u['tower']['id']} → {u['fighter']['id']} | {u['step']} / {u['stepWood']} | {u['gold']} / {u['wood']} | {u['hp']} | {u['dps']} | {', '.join(u['auras'])} |")
(out/'heroes/README.md').write_text('\n'.join(guide)+'\n',encoding='utf8')
lines=['# ExTD v0.2 · ориентиры для проектирования бойцов','','[Открыть каталог](index.html) · [Данные](atlas.json) · [Засыл](sends/index.html)','',
'В ReRollNah и BalancedPickRoll выбирается по одной постройке из MB, QB, SB, TB, UB, WB. Для обычного набора используй только числовые tier. Путь path начинается с постройки u00T и продолжается через Upgrade. PXE заменяет WE на YE. Цена берётся у постройки, боевые параметры у YE. Идентификаторы чувствительны к регистру.','',
'## Базовые постройки','','В таблице медианы по каждому столбцу независимо. В скобках указаны границы центральных 50% наблюдений.','','| Тир | Число | Золото | HP | DPS | HP / 100 зол. | DPS / 100 зол. |','|---|---:|---:|---:|---:|---:|---:|']
for i in range(1,7):
 group=[u for u in units if u['tier']==i and len(u['path'])==1]
 def band(k):
  q,m,r=statistics.quantiles([u[k] for u in group],method='inclusive')
  q,m,r=[round(x,2) for x in (q,m,r)]
  return f'{m:g} ({q:g}–{r:g})'
 lines.append(f'| {i} | {len(group)} | '+' | '.join(map(band,['gold','hp','dps','hp100','dps100']))+' |')
lines+=['',"""## Как оценивать нового бойца

1. Выбери тир, ступень и дальность. В каталоге открой близкого бойца и сравни аналоги по полной цене. Проверяй отдельно дерево, требования, тип атаки, броню и цели. Для улучшения сравни прирост HP и DPS с предыдущей формой за цену шага.
2. Урон за удар равен dmgplus1 + dice1 × бросок от 1 до sides1. Базовый DPS равен полусумме границ урона, делённой на cool1. Для конкретного типа защиты используй DamageBonus из war3mapMisc.txt в исходном порядке. Числовая броня, движение, задержки анимации, промахи и способности в DPS не включены. Отсутствующие числовые поля цены считаются нулём. Путь суммирует затраты без возвратов и скриптовых поправок.
3. Для эффекта с шансом p и множителем критического удара k оцени DPS × (1 + p × (k − 1)). Для заклинания считай число применений за бой по стартовой мане, регенерации и перезарядке. Для ауры считай прибавку всей группе, для призыва — время жизни и число существ. Не складывай бонусы повторно. Проверь функции из jass, включая вызываемые ими обработчики. Прямые ссылки по ID не доказывают выполнение кода.
4. На одинаковом бюджете проверь в клиенте против одиночной цели, плотной волны и разных типов брони. Сравни время зачистки, выживших и утечки. Центральные 50% — ориентир для первого прототипа. Выход за границы требует объяснения ролью или способностями.

## Охват и ограничения

[Герои и алтарь](heroes/index.html) вынесены отдельно. Алтарь h996 и Sea Giant h17W перечислены в Builds вне шести пулов. Фермы и дополнительные ветки других строителей вынесены отдельно. Доступность этих объектов в конкретном режиме не подтверждена. Ссылка H0DC в Upgrade не имеет пары WE/YE, не подменять её h0DC. В JSON abilities содержит непосредственно назначенные способности обеих форм. Описания взяты из TXT, числовые поля из SLK. У A11G входящий урон иллюзии указан как 200% по DataC1. Автопроверка подсказок сравнивает только распознанные HP, интервал, дальность и броню.

Для обновления запусти tools/atlas.py из корня проекта через Python из AGENTS.md. Генератор сверяет прочитанные JASS, SLK, TXT с ExTD v0.2.w3x. После изменения версии обнови имя архива. SHA-256 сборки хранится в atlas.json.
"""]
readme='\n'.join(lines).replace('ExTD v0.2',mpq.stem)
if next_mode:
 readme=readme.replace('запусти tools/atlas.py','запусти tools/next/build.py --release').replace('После изменения версии обнови имя архива.','Данные Next проверяются по временной копии build/next/source.')
(out/'README.md').write_text(readme,encoding='utf8')
