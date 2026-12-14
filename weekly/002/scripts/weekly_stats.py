"""Recompute every number in The Print Weekly Issue 2 from data/decisions.csv.
Usage: python3 scripts/weekly_stats.py data/decisions.csv > summary.json"""
import csv, json, sys, statistics as st, collections
rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    for k in ('size_pct','sp1_return_positive','sp2_beat_benchmark','sp3_mae_gt_10pct','confidence','cost_usd'):
        r[k] = float(r[k])
MAIN = ['claude-opus-5-5','deepseek-flash','gemini-4-argon','gpt-6.1-sol','qwen4-max']
def agg(xs):
    buys = [x for x in xs if x['action'] != 'NO_BUY']
    sz = [x['size_pct'] for x in buys]
    mean = lambda k: round(st.mean(x[k] for x in xs), 1)
    return dict(n=len(xs), buys=len(buys), buy_rate_pct=round(100*len(buys)/len(xs), 1),
                buy_later=sum(x['action']=='BUY_LATER' for x in xs),
                median_size_pct=st.median(sz) if sz else None, mean_size_pct=round(st.mean(sz),1) if sz else None,
                at_25pct_cap=sum(s >= 25 for s in sz), mean_sp1=mean('sp1_return_positive'),
                mean_sp2=mean('sp2_beat_benchmark'), mean_sp3=mean('sp3_mae_gt_10pct'), mean_confidence=mean('confidence'))
base = [r for r in rows if r['role'] in ('MAIN','OBSERVED')]
out = {'normal_days': {}, 'defect_days': {}, 'daily_buys': {}}
for m in sorted({r['model'] for r in base}):
    n = [r for r in base if r['model']==m and not r['input_defect']]
    d = [r for r in base if r['model']==m and r['input_defect']]
    if n: out['normal_days'][m] = agg(n)
    if d: out['defect_days'][m] = agg(d)
    out['daily_buys'][m] = {day: [sum(r['action']!='NO_BUY' for r in g), len(g)]
        for day in sorted({r['batch_et'] for r in base}) for g in [[r for r in base if r['model']==m and r['batch_et']==day]] if g}
# consensus on days where all five MAIN models are present
idx = {(r['batch_et'], r['model'], r['symbol']): r for r in rows if r['role']=='MAIN'}
dist = collections.Counter(); spread = []
for day in sorted({r['batch_et'] for r in rows if not r['input_defect']}):
    syms = sorted({r['symbol'] for r in rows})
    if not all((day, m, s) in idx for m in MAIN for s in syms): continue
    for s in syms:
        xs = [idx[(day, m, s)] for m in MAIN]; k = sum(x['action']!='NO_BUY' for x in xs); dist[k] += 1
        if k == 5:
            sz = [x['size_pct'] for x in xs]; spread.append((max(sz)/min(sz), day, s, min(sz), max(sz)))
out['consensus_full_normal_days'] = {'stock_days': sum(dist.values()), 'models_buying_distribution': dict(sorted(dist.items())),
                              'max_size_ratio_when_all_buy': max(spread)}
# replicate: same input asked twice
rep = {}
for m in MAIN:
    pairs = [(idx[(r['batch_et'], m, r['symbol'])], r) for r in rows if r['role']=='REPLICATE-1' and r['model']==m]
    rep[m] = dict(pairs=len(pairs), same_buy_or_cash=sum((a['action']!='NO_BUY')==(b['action']!='NO_BUY') for a,b in pairs),
                  same_action=sum(a['action']==b['action'] for a,b in pairs),
                  same_action_and_size=sum(a['action']==b['action'] and a['size_pct']==b['size_pct'] for a,b in pairs))
out['replicate'] = rep
out['coverage'] = {'sealed_prints': len(rows), 'main_sealed': sum(r['role']=='MAIN' for r in rows)}
out['total_cost_usd'] = round(sum(r['cost_usd'] for r in rows), 2)
print(json.dumps(out, indent=1))
