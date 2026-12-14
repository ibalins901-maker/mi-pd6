"""Sintētisku darījumu analīze. Rezultāts ir JSON standarta izvadē."""
import argparse, csv, json, re
from decimal import Decimal
from pathlib import Path

def cents(x):
    v = Decimal(x)*100
    if not v.is_finite() or v < 0 or v != int(v):
        raise ValueError('Nederīga summa')
    return int(v)

def read(path, names):
    rows = {}
    with open(path, encoding='utf-8-sig', newline='') as f:
        data = csv.DictReader(f)
        if data.fieldnames != names.split():
            raise ValueError('Nepieciešamās kolonnas šādā secībā: '+names)
        for i, row in enumerate(data, 2):
            try:
                key, raw, score, *label = row.values()
                score = int(score)
                if not re.fullmatch(r'[\w.-]+',key) or key in rows or not 0 <= score <= 100:
                    raise ValueError()
                if label and label[0] not in ('0','1'):
                    raise ValueError()
                rows[key] = (cents(raw),score,*map(int,label))
            except Exception as e:
                raise ValueError(f'{path}, rinda {i}: nederīgi dati vai atkārtots ID') from e
    if not rows:
        raise ValueError('Tukša datne')
    return rows

def analyze(folder, manual=None):
    tx = read(folder/'darijumi.csv','transaction_id amount risk_score is_fraud')
    rules = read(folder/'noteikumi.csv','rule_id amount_threshold risk_score_threshold')
    if manual and (manual[0] not in rules or not 0 <= int(manual[2]) <= 100):
        raise ValueError('Pārbaudi ID un riska slieksni')
    positives = {k for k,v in tx.items() if v[2]}
    def money(keys):
        return sum(tx[k][0] for k in keys)
    total = money(positives)
    def hits(a,s):
        return {k for k,(x,y,_) in tx.items() if x>=a and y>=s}
    def stats(h):
        true = h & positives
        return (len(h)-len(true),len(true),money(true))
    def div(a,b):
        return a/b if b else None
    def metrics(h):
        fp,tp,val = stats(h)
        fn = len(positives)-tp
        tn = len(tx)-fp-len(positives)
        return dict(TP=tp, FP=fp, FN=fn, TN=tn, alerts=len(h), detected_eur=val/100,
                    precision=div(tp,tp+fp),TPR=div(tp,tp+fn),FPR=div(fp,fp+tn),
                    alert_rate=div(len(h),len(tx)),F1=div(2*tp,2*tp+fp+fn),
                    FDR=div(val,total),FP_TP=div(fp,tp))
    base = {k:hits(*v) for k,v in rules.items()}
    grid = []
    for a in range(10000,200001,10000):
        for s in range(10,101,5):
            grid.append((*stats(hits(a,s)),a,s))
    results = []
    for k,(a,s) in rules.items():
        others = set().union(*(h for j,h in base.items() if j!=k))
        fp,tp,val = stats(base[k])
        candidates = [r for r in grid if r[0]<fp and r[1]>=tp and r[2]>=val]
        best = min(candidates,key=lambda r:(r[0],-r[1],-r[2],r[3],r[4])) if candidates and total else None
        sys_fp,sys_tp,sys_val = stats(others | base[k])
        safe = []
        for candidate in candidates:
            z,t,v = stats(others | hits(*candidate[3:]))
            if z<=sys_fp and t>=sys_tp and v>=sys_val:
                safe.append((z,candidate[0],-t,-v,*candidate[3:]))
        pick = min(safe)[-2:] if safe and total else (a,s)
        variants = [('Sākums',a,s),('Atsevišķi',*(best[3:] if best else (a,s))),('Kopā',*pick)]
        if manual and manual[0]==k:
            variants.append(('Manuāli',cents(manual[1]),int(manual[2])))
        for mode,x,y in variants:
            h = hits(x,y)
            results.append(dict(rule=k,mode=mode,amount=x/100,score=y,**metrics(h),
                overlap=len(h & others), unique_tp=len((h-others)&positives),
                system=metrics(h|others)))
    return dict(n=len(tx), fraud=len(positives),fraud_eur=total/100,grid=len(grid),results=results)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--manual',nargs=3,metavar=('ID','EUR','SCORE'))
    args=p.parse_args()
    print(json.dumps(analyze(args.folder,args.manual),ensure_ascii=True,indent=2))
