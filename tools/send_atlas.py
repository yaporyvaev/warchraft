"""Extract ExTD sends from the current barracks and JASS counters."""
from pathlib import Path
import json,re

def publish_sends(out,version,digest,matrix,template,j,t,profile,ability):
    folder=out/'sends'
    folder.mkdir(exist_ok=True)
    shops={'h05C':'Базовые','h05D':'Расширенные · закрыты','h0D9':'Расширенные · частично',
           'h0AZ':'Расширенные · без демона','h0B0':'Расширенные · полные',
           'h35D':'Ультра · закрыты','h45D':'Ультра · 1 из 4','ha5D':'Ультра · все'}
    if version.startswith('ExTD Next'):
        shops['h45D']='Ультра · 1 из 4 и специалисты'
        shops['ha5D']='Ультра · 4 из 4 и специалисты'
    counters={}
    body=j.split('function CreateBothIncomeTexttags takes')[1].split('endfunction')[0]
    for cond,key,value in re.findall(r"if (id_1==[^\n]+) then\s+set (resultTrash|result_1)=(\d+)",body):
        for k in re.findall(r"'(\w{4})'",cond):
            assert k not in counters,k
            counters[k]=(key,int(value))
    sold={k:t[k]['sellunits'].split(',') for k in shops}
    ids={x for items in sold.values() for x in items}
    rows=[]
    for k in sorted(ids|set(counters)):
        obj=profile(k)
        b,w,d=obj['stats'],obj['weapon'],obj['data']
        sellers=[x for x in shops if k in sold[x]]
        stock=int(b.get('stockMax',0))
        counter,shown=counters.get(k,(None,0))
        wood=int(b.get('lumbercost',0))
        income=int(d.get('points',0))
        level=int(b.get('level',0))
        types=b.get('type','').split(',')
        eligible='summoned' in types and not {'giant','undead'}.intersection(types)
        status='Вне продажи' if not sellers else ('Без запаса' if not stock else 'Засыл')
        tier='I' if 'h05C' in sellers else 'III' if set(sellers)&{'h35D','h45D','ha5D'} else 'II' if sellers else '—'
        dice=int(w.get('dice1',0))
        lo=int(w.get('dmgplus1',0))+dice
        hi=lo+dice*(int(w.get('sides1',1))-1)
        cd=float(w.get('cool1',0))
        dps=(lo+hi)/2/cd if cd and int(w.get('weapsOn',0))&1 else 0
        hp=int(b.get('HP',0))
        checks=[]
        marker='AA63' in obj['abilities']
        if status=='Засыл':
            if not eligible:checks.append('Проверь классификацию PQE')
            if not marker:checks.append('Нет AA63 в abilList. Проверь награду за убийство.')
            if shown!=wood:checks.append(f'Счётчик {shown}, цена {wood}')
            for field,value in [('Hit Points',hp),('Speed',cd),('Range',int(w.get('rangeN1',0)))]:
                m=re.search(field+r':\s*([\d.]+)',obj['tip'],re.I)
                if m and float(m[1])!=value:checks.append(f'{field} в тексте {m[1]}, в таблице {value}')
            m=re.search(r'\+(\d+)\s*income',obj['tip'],re.I)
            if m and int(m[1])!=income:checks.append(f'В тексте +{m[1]}, points {income}')
        rows.append(dict(id=k,name=obj['name'],status=status,tier=tier,sellers=sellers,wood=wood,
            gold=int(b.get('goldcost',0)),income=income,level=level,nh=level*20,marker=marker,
            eligible=eligible,stock=stock,regen=int(b.get('stockRegen',0)),counter=counter,shown=shown,
            requires=t[k].get('requires'),hotkey=t[k].get('hotkey'),slot=t[k].get('buttonpos'),
            hp=hp,armor=int(b.get('def',0)),defense=b.get('defType'),attack=w.get('atkType1'),
            low=lo,high=hi,interval=cd,distance=int(w.get('rangeN1',0)),dps=round(dps,2),
            income100=round(income*100/wood,3) if wood else None,hp100=round(hp*100/wood,2) if wood else None,
            dps100=round(dps*100/wood,2) if wood else None,checks=checks,unit=obj))
    rows.sort(key=lambda u:(u['status']!='Засыл',u['wood'],u['id']))
    abilities={k:ability(k) for k in sorted({k for u in rows for k in u['unit']['abilities']})}
    data=dict(version=version,sha256=digest,shops=shops,sold=sold,units=rows,abilities=abilities,matrix=matrix)
    raw=json.dumps(data,ensure_ascii=False)
    (folder/'atlas.json').write_text(raw,encoding='utf8')
    page=Path(__file__).with_name('send_atlas.html').read_text(encoding='utf-8-sig')
    page=page.replace('ExTD　/',version+'　/').replace('ExTD · Засыл',version+' · Засыл')
    style=template.split('<style>')[1].split('</style>')[0]
    (folder/'index.html').write_text(page.replace('/*STYLE*/',style).replace('/*DATA*/',raw.replace('</','<\\/')),encoding='utf8')
    guide=['# Засыл '+version,'','[Каталог](index.html) · [Данные](atlas.json) · [Бойцы](../index.html) · [Герои](../heroes/index.html)','',
    'Основа отбора — Sellunits восьми вариантов казарм, используемых в NXE, PPE и Change_ALL_Barracks. Положительный stockMax означает наличие запаса в таблице. Проверяй текущую казарму, Requires, таймеры и состояние игрока. Копии без запаса и записи только из счётчика исключены из сравнений. Старые Trains и тестовые магазины не доказывают доступность.',
    '', '## Как меняются казармы','',
    'Указаны значения Now_Level в коде. Базовые h05C создаются в PPE при 1. Начальные WC и WWC — h05D и h35D. При 6 WC меняется на h0D9, при 9 через 6 с на h05D, при 10 на h0B0, при 11 через 6 с на h0AZ. При 12 и выше, кроме 19 и 20, через 10,4 с доход от 360 даёт h0B0 и h45D, от 760 — ha5D вместо h45D. При 19 через 6 с ставятся h05D и h35D. Пропущенная замена не означает сброс. Сверяй момент срабатывания ChangeBarrackTime и переход 20 → 30.',
    '', '## Расчёты','',
    'PQE проверяет типы и владельца. PSE копирует тот же ID, при UI=false добавляет points к доходу и отдельно прибавляет level × 20 к NH. CreateBothIncomeTexttags считает дерево команды. Если вражеский король добивает засыл с AA63, каждый активный игрок отправившей команды получает четверть награды за юнита с округлением вниз, как в BASE. Например, при полной награде за лучника уровня 5 каждый получает 1 золота. Учитываются штраф за прорыв и ограничения выплат. Для засыла без AA63 действуют условия волны. DPS без брони и способностей. Доход на 100 дерева измеряет прирост золота за выплату. Это разные ресурсы.',
    '', '| ID | Юнит | Казарма | Дерево | Доход | Доход / 100 | HP | DPS | Запас |','|---|---|---|---:|---:|---:|---:|---:|---:|']
    active=[u for u in rows if u['status']=='Засыл']
    for u in active:
        guide.append('| '+' | '.join(str(u[k]) for k in 'id name tier wood income income100 hp dps stock'.split())+' |')
    (folder/'README.md').write_text('\n'.join(guide)+'\n',encoding='utf8')
    print(folder,len(active),len(rows),len(abilities))
