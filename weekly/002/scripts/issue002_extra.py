"""Supplement to weekly_stats.py. Pass the original Issue 002 decisions.csv.
Outputs aggregates only. No raw decisions are written. The official stats are unchanged.
"""
import json, csv, sys
from decimal import Decimal
from collections import Counter
with open(sys.argv[1],encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1092 and len({r['sha256'] for r in rows})==1092
def key(r):
    return r['batch_et'],r['symbol'],r['model']
def buy(r):
    assert r['action'] in ('NO_BUY','BUY_LATER','BUY_FULL')
    return r['action']!='NO_BUY'
def match(a,b,fields):
    return a['action']==b['action'] and all(Decimal(a[f])==Decimal(b[f]) for f in fields)
main={key(r):r for r in rows if r['role']=='MAIN'}
assert len(main)==678
left,right='claude-opus-5-5','deepseek-flash'
pairs=[(r,main[t,s,right]) for (t,s,m),r in main.items() if m==left and not r['input_defect']]
assert len(pairs)==96 and all(not b['input_defect'] for a,b in pairs)
both=[(a,b) for a,b in pairs if buy(a) and buy(b)]
same=sum(Decimal(a['size_pct'])==Decimal(b['size_pct']) for a,b in both)
out={'issue':'002','pair_models':[left,right],'stock_dates':len(pairs),'both_buy':len(both),
     'both_buy_same_size':same,'both_buy_different_size':len(both)-same,
     'only_first_buys':sum(buy(a) and not buy(b) for a,b in pairs),
     'only_second_buys':sum(buy(b) and not buy(a) for a,b in pairs),
     'both_cash':sum(not buy(a) and not buy(b) for a,b in pairs),
     'cost_on_sealed_rows_usd':str(sum(Decimal(r['cost_usd']) for r in rows)),
     'affected_by_role':dict(Counter(r['role'] for r in rows if r['input_defect'])),
     'repeat':{}}
fields=['size_pct','sp1_return_positive','sp2_beat_benchmark','sp3_mae_gt_10pct','confidence']
for model in sorted({k[2] for k in main}):
    repeat=[(main[key(r)],r) for r in rows if r['role']=='REPLICATE-1' and r['model']==model]
    assert len(repeat)==32 and all(a['input_defect'] and b['input_defect'] for a,b in repeat)
    out['repeat'][model]={'pairs':len(repeat),'buy_or_cash':sum(buy(a)==buy(b) for a,b in repeat),
        'action_size':sum(match(a,b,fields[:1]) for a,b in repeat),
        'action_size_3_probabilities':sum(match(a,b,fields[:-1]) for a,b in repeat),
        'action_size_3_probabilities_confidence':sum(match(a,b,fields) for a,b in repeat)}
print(json.dumps(out,indent=2))
