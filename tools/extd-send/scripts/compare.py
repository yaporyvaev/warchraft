"""Read-only ExTD send comparison, run from the project root."""
import argparse, hashlib, json, math, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
p=argparse.ArgumentParser(description='Сравнение засыла ExTD на одном бюджете дерева')
mode=p.add_mutually_exclusive_group(required=True)
mode.add_argument('--unit',help='ID продажи')
mode.add_argument('--prototype',type=Path,help='Прототип JSON')
mode.add_argument('--pack',nargs='+',help='ID или ID*количество')
p.add_argument('--budget',type=int,default=1500)
p.add_argument('--payments',type=int,default=3)
p.add_argument('--shop',help='Конкретная версия казармы для сравнения')
p.add_argument('--next',action='store_true',help='Справочник ExTD Next')
a=p.parse_args()
data=json.loads(Path('balance/next/sends/atlas.json' if a.next else 'balance/sends/atlas.json').read_text(encoding='utf8'))
mpq=Path(data['version']+'.w3x')
if not mpq.exists() or hashlib.sha256(mpq.read_bytes()).hexdigest()!=data['sha256']:
    p.error('Архив и каталог расходятся')
if min(a.budget,a.payments)<0:p.error('Бюджет и число выплат не могут быть отрицательными')
pool={x['id']:x for x in data['units'] if x['status']=='Засыл'}
if a.shop and a.shop not in data['shops']:p.error('Неизвестная казарма')
def get(k):
    if k not in pool:p.error('Нет продажи с запасом для '+k)
    u=pool[k]
    if a.shop and a.shop not in u['sellers']:p.error(k+' отсутствует в '+a.shop)
    return u

def show(u):
    n=min(a.budget//u['wood'],u['stock'])
    print(u['id'],u['name'],'·',u['tier'],'дерево',u['wood'],'доход',u['income'],
          'уровень',u['level'],'запас',u['stock'],'пополнение',u['regen'])
    print('  На 100 дерева: доход / HP / DPS',*[round(u[k]*100/u['wood'],2) for k in ('income','hp','dps')])
    print('  В бюджет',n,'шт. Остаток',a.budget-n*u['wood'],'золото за выплаты',a.payments*n*u['income'],
          'HP',n*u['hp'],'DPS',round(n*u['dps'],2))
    if 'unit' in u:
        print('  Способности',', '.join(u['unit']['abilities']),'·',*u['checks'])

if a.pack:
    counts={}
    for token in a.pack:
        k,sep,num=token.partition('*')
        u=get(k)
        if sep and (not num.isdecimal() or int(num)<1):p.error('Проверь количество')
        counts[k]=counts.get(k,0)+(int(num) if sep else 1)
        if counts[k]>u['stock']:p.error('Превышен запас '+k)
    def total(field):return sum(pool[k][field]*n for k,n in counts.items())
    if total('wood')>a.budget:p.error('Превышен бюджет')
    for tier in sorted({pool[k]['tier'] for k in counts}):
        possible=set.intersection(*(set(pool[k]['sellers']) for k in counts if pool[k]['tier']==tier))
        if not possible:p.error('Несовместимые варианты казармы '+tier)
        print(tier,'варианты',*sorted(possible))
    print('Дерево',total('wood'),'остаток',a.budget-total('wood'),'доход',total('income'),
          'золото за выплаты',total('income')*a.payments,'HP',total('hp'),'DPS',round(total('dps'),2))
else:
    if a.unit:u=get(a.unit)
    else:
        u=json.loads(a.prototype.read_text(encoding='utf-8-sig'))
        if not isinstance(u,dict) or u.get('tier') not in ('I','II','III'):p.error('Нужен tier I, II или III')
        for k in 'wood income hp low high cool level stock regen distance'.split():
            v=u.get(k)
            if type(v) not in (int,float) or not math.isfinite(v) or v<0 or (k!='cool' and type(v)!=int):
                p.error('Проверь '+k)
        if min(u['wood'],u['hp'],u['cool'],u['stock'])<=0 or u['high']<u['low']:p.error('Проверь цену, запас, HP и атаку')
        u.update(id='новый',name='Прототип',dps=(u['low']+u['high'])/(2*u['cool']))
    show(u)
    others=[x for x in pool.values() if x['tier']==u['tier'] and x['id']!=u['id'] and (not a.shop or a.shop in x['sellers'])]
    print('Аналоги по цене и дальности',len(others))
    for x in sorted(others,key=lambda x:(abs(x['wood']-u['wood']),abs(x['distance']-u['distance'])))[:5]:show(x)
