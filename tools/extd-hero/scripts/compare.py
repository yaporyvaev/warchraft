"""Read-only ExTD altar comparison. Run from the map project root."""
import argparse, hashlib, json, math, statistics, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
p=argparse.ArgumentParser(description='Герои ExTD. Сравнение уровней и сценарий действия ауры.')
p.add_argument('id',help='ID постройки или боевой формы любого уровня')
p.add_argument('--basis',type=float,help='Суммарная подходящая база эффекта под аурой')
p.add_argument('--uptime',type=float,default=1,help='Доля боя в радиусе от 0 до 1')
p.add_argument('--prototype',type=Path,help='JSON с тремя уровнями для сравнения')
p.add_argument('--next',action='store_true',help='Справочник ExTD Next')
a=p.parse_args()
data=json.loads(Path('balance/next/heroes/atlas.json' if a.next else 'balance/heroes/atlas.json').read_text(encoding='utf8'))
mpq=Path(data['version']+'.w3x')
if not mpq.exists() or hashlib.sha256(mpq.read_bytes()).hexdigest()!=data['sha256']:
    p.error('Обнови каталог и проверь путь к архиву')
units=data['units']
match=[x for x in units if a.id in (x['tower']['id'],x['fighter']['id'])]
if len(match)!=1:p.error('Нужен уникальный ID уровня героя, например h0DY')
if not 0<=a.uptime<=1 or (a.basis is not None and (not math.isfinite(a.basis) or a.basis<0)):
    p.error('Проверь базу и долю времени')
branch=sorted([x for x in units if x['hero']==match[0]['hero']],key=lambda x:x['level'])
proto=None
if a.prototype:
    proto=json.loads(a.prototype.read_text(encoding='utf-8-sig'))
    if not isinstance(proto,list) or len(proto)!=3:p.error('Ожидаются три уровня')
    for row in proto:
        for key in ('gold','wood','hp','low','high','cool'):
            n=row.get(key) if isinstance(row,dict) else None
            if type(n) not in (int,float) or not math.isfinite(n) or n<0 or (key in ('hp','cool') and not n):
                p.error('Недопустимый параметр '+key)
        if row['high']<row['low']:p.error('Перепутаны границы урона')
# Basis means the sum for eligible targets, not the entire army.
labels={'Aakb':'изменение базового DPS подходящих целей','AEar':'добавка к дальнему DPS',
        'AOae':'добавка к DPS при исходной скорости атаки','AUav':'лечение/с от нанесённого урона в ближнем бою',
        'AEah':'отражение/с от подходящего входящего DPS','AHab':'мана/с от суммы максимальной маны',
        'AUau':'здоровье/с по числу раненых','AHad':'сумма бонусов брони по числу целей',
        'Aasl':'изменение DPS врагов при исходной скорости атаки'}
g,w=data['altar']['gold'],data['altar']['wood']
last=None
for x in branch:
    lvl=x['level']
    print(x['tower']['name'],x['tower']['id'],'→',x['fighter']['id'])
    print('  Шаг',x['step'],x['stepWood'],'всего с алтарём',x['gold'],x['wood'],'без него',x['heroGold'],x['heroWood'],'points',x['points'])
    peers=[y for y in units if y['level']==lvl and y['hero']!=x['hero']]
    for key in ('hp','dps'):
        print(' ',key,x[key], 'медиана остальных',round(statistics.median(y[key] for y in peers),2) if peers else '—')
    print('  Способности WE / YE',','.join(x['tower']['abilities']),'/',','.join(x['fighter']['abilities']))
    for k in x['auras']:
        ab=data['abilities'][k]
        if 'next' in ab:
            effect=ab['next']
            print(' ',k,ab['name'],'радиус',effect['radius'],ab['tip'])
            if a.basis is not None:
                # The input is eligible damage only, or summed targets for armor/regen.
                cases={
                    'h0FK':('DPS основной цели',(.10,.16,.22)),
                    'h0EO':('DPS ближних без других ускорений',(.05,.07,.10)),
                    'h0GI':('HP/с до лимита 5% на бойца',(.12,.20,.28)),
                    'h0EJ':('возврат от ближних атак в секунду',(.20,.35,.50)),
                    'h0G5':('маны/с до лимита на бойца',(.03,.05,.07)),
                    'h0DE':('HP/с раненым без перелечения',(6,12,18)),
                    'h0EK':('сумма бонусов брони',(2,3,4)),
                    'h0EQ':('DPS дальних, без брони ближних',(.06,.10,.15)),
                    'h0H6':('изменение DPS врагов от скорости атаки',(-.03,-.06,-.09))}
                if x['hero'] in cases:
                    caption,rates=cases[x['hero']]
                    print('  Оценка',caption,round(rates[lvl-1]*a.basis*a.uptime,2))
                else: print('  Для метки нужны броня и урон по конкретной цели.')
            continue
        s=ab['slk']
        code=s['code']
        print(' ',k,ab['name'],'радиус',s.get('Area1'),'цели',s.get('targs1'),'A/B',s.get('DataA1'),s.get('DataB1'))
        if a.basis is not None and code in labels:
            field='DataB1' if code in ('AOae','AUau','Aasl') else 'DataA1'
            value=float(s.get(field,0))*a.basis*a.uptime
            print('  Оценка:',labels[code],round(value,2))
    if last:
        print('  Прирост HP / DPS',x['hp']-last['hp'],round(x['dps']-last['dps'],2))
    if x['checks']:print('  Проверить:',*x['checks'])
    if proto:
        r=proto[lvl-1]
        g+=r['gold']
        w+=r['wood']
        dps=(r['low']+r['high'])/(2*r['cool'])
        print('  Прототип с алтарём',g,w,'HP',r['hp'],'DPS',round(dps,2),'разница с героем по HP / DPS',r['hp']-x['hp'],round(dps-x['dps'],2))
    last=x
