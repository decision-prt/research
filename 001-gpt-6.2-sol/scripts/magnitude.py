"""Recompute Research 001 price magnitudes from a user-supplied, split-adjusted CSV."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

CUTOFF="2026-11-27"
D=Decimal

def measure(points,cutoff=CUTOFF):
    series=sorted((day,D(str(price))) for day,price in points if day<=cutoff)[-756:]
    if len({day for day,_ in series})!=len(series) or any(not q.is_finite() or q<=0 for _,q in series):
        raise ValueError("duplicate dates or nonpositive/nonfinite price")
    returns=[100*(new/old-1) for (_,old),(_,new) in zip(series,series[20:])]
    plus=[x for x in returns if x>0]; minus=[-x for x in returns if x<0]
    q=lambda x:str((sum(x)/len(x)).quantize(D(".1"),rounding=ROUND_HALF_EVEN)) if x else ""
    return dict(n_days=len(series),first_day=series[0][0] if series else "",last_day=series[-1][0] if series else "",
                cutoff=cutoff,n_windows=len(returns),gain=q(plus),loss=q(minus))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("--frozen",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--cutoff",default=CUTOFF)
    a=p.parse_args()
    date.fromisoformat(a.cutoff)
    rows=defaultdict(list)
    with a.input.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            d=date.fromisoformat(r["date"]).isoformat()
            rows[r["ticker"].strip().upper()].append((d,r["close"]))
    with a.frozen.open(encoding="utf-8-sig",newline="") as f:
        freeze={r["ticker"]:r for r in csv.DictReader(f)}
    output=[]
    for ticker in sorted(set(rows)|set(freeze)):
        r=measure(rows[ticker],a.cutoff); base=freeze.get(ticker,{})
        delta={x+"_minus_frozen_pp":str(D(r[x])-D(base[x])) if r[x] and base.get(x) else "" for x in ("gain","loss")}
        output.append({"ticker":ticker,**r,**{x+"_frozen":base.get(x,"") for x in ("gain","loss")},**delta})
    with a.output.open("x",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(output[0]));w.writeheader();w.writerows(output)
if __name__=="__main__":main()
