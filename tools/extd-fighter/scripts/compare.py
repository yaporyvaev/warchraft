"""Read-only ExTD prototype comparison. Run from the project root."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

sys.stdout.reconfigure(encoding="utf-8")
parser = argparse.ArgumentParser(description="Сравнить прототип с бойцами ExTD")
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument("--tier", type=int, choices=range(1, 7))
mode.add_argument("--parent", help="ID постройки, которую улучшаем")
mode.add_argument("--unit", help="ID существующей постройки")
for name in ("gold", "wood", "hp", "distance", "low", "high"):
    parser.add_argument("--"+name, type=int, default=0 if name=="wood" else None)
parser.add_argument("--cool", type=float)
parser.add_argument("--attack")
parser.add_argument('--next',action='store_true',help='Справочник ExTD Next')
args = parser.parse_args()
data = json.loads(Path('balance/next/atlas.json' if args.next else 'balance/atlas.json').read_text(encoding="utf8"))
archive = Path(data["version"]+".w3x")
if not archive.exists() or hashlib.sha256(archive.read_bytes()).hexdigest()!=data["sha256"]:
    parser.error("Архив и справочник расходятся. Сначала установи актуальную версию.")
pool = [u for u in data["units"] if isinstance(u["tier"],int) and u["fighter"]]
by = {u["tower"]["id"]: u for u in pool}
def get(key):
    if key not in by:
        parser.error(f"{key} отсутствует в шести пулах. Нужен ID постройки с точным регистром.")
    return by[key]

fields = [args.gold,args.hp,args.distance,args.low,args.high,args.cool]
if args.unit:
    if any(v is not None for v in fields) or args.wood or args.attack:
        parser.error("--unit используется без параметров прототипа")
    u = get(args.unit)
else:
    if (None in fields or min(fields+[args.wood])<0 or not math.isfinite(args.cool)
        or not args.cool or not args.hp or args.low>args.high):
        parser.error("Нужны --gold (цена шага), --hp, --distance, --low, --high, --cool. Проверь диапазон.")
    parent = get(args.parent) if args.parent else None
    u = dict(tier=parent["tier"] if parent else args.tier,
             path=(parent["path"] if parent else [])+["новый"],
             gold=args.gold+(parent["gold"] if parent else 0),
             wood=args.wood+(parent["wood"] if parent else 0),
             step=args.gold,stepWood=args.wood,hp=args.hp,distance=args.distance,
             dps=(args.low+args.high)/(2*args.cool),attack=args.attack)
matrix = {k.lower():v for k,v in data["matrix"].items()}
if u["attack"] and u["attack"] not in matrix:
    parser.error("Тип атаки отсутствует в DamageBonus")
def show(x):
    print(" → ".join(x["path"]),x.get("tower",{}).get("name",""),"золото/дерево",
          f"{x['gold']}/{x['wood']}", "HP",x["hp"],"DPS",round(x["dps"],2),
          "дальность",x["distance"],x["attack"] or "—")
    if x["gold"]:
        print("  На 100 золота, HP и DPS",*[round(x[k]*100/x["gold"],2) for k in ("hp","dps")])
    if len(x["path"])>1:
        prev=get(x["path"][-2])
        print("  Шаг",f"{x['step']}/{x['stepWood']}","ΔHP",x["hp"]-prev["hp"],
              "ΔDPS",round(x["dps"]-prev["dps"],2))
    if "fighter" in x:
        print("  Форма",x["fighter"]["id"],"броня",x["defense"],x["armor"],
              "способности",", ".join(x["fighter"]["abilities"]))
        if int(x["tower"]["data"].get("points",0))!=x["gold"]:
            print("  Проверь отличающееся points",x["tower"]["data"].get("points"))
show(u)
if u["attack"]:
    print("DPS по порядку DamageBonus до числовой брони",*[round(u["dps"]*m,2) for m in matrix[u["attack"]]])
peers=[v for v in pool if v["tier"]==u["tier"] and len(v["path"])==len(u["path"])
       and v["path"]!=u["path"] and (v["distance"]<=200)==(u["distance"]<=200)]
print("Тир",u["tier"],"аналогов по ступени и группе дальности",len(peers))
if len(peers)>=4:
    for key in ("gold","wood","hp","dps"):
        print(key,"Q1 / медиана / Q3",*[round(q,2) for q in statistics.quantiles(
            [x[key] for x in peers],method="inclusive")])
else:
    print("Малая выборка. Отдельно проверь соседние тиры и альтернативы родителя.")
for x in sorted(peers,key=lambda v:(abs(v["gold"]-u["gold"]),abs(v["wood"]-u["wood"]),
                                    abs(v["distance"]-u["distance"])))[:5]:
    show(x)
