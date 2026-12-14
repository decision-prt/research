"""Build the Issue 002 cover figure (SVG) from data/decisions.csv.
Usage: python3 scripts/make_cover.py data/decisions.csv figures/
Compares claude-opus-5-5 and deepseek-flash on the same stock and batch,
first three batches (no input defect), cases where both chose to buy.
Writes figures/01_size_pairs.svg and figures/01_size_pairs.json (aggregates only).
The PNG is the same SVG rendered at 2x in a headless browser."""
import csv, json, os, sys
from collections import Counter
from decimal import Decimal
from html import escape

rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig', newline='')))
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
assert len(rows) == 1092
A, B = 'claude-opus-5-5', 'deepseek-flash'
main = {(r['batch_et'], r['symbol'], r['model']): r for r in rows if r['role'] == 'MAIN'}
pairs = [(r, main[(t, s, B)]) for (t, s, m), r in main.items() if m == A and not r['input_defect']]
assert len(pairs) == 96
buy = lambda r: r['action'] != 'NO_BUY'
both = [(a, b) for a, b in pairs if buy(a) and buy(b)]
cells = Counter((Decimal(a['size_pct']), Decimal(b['size_pct'])) for a, b in both)
same = sum(n for (x, y), n in cells.items() if x == y)
a_larger = sum(n for (x, y), n in cells.items() if x > y)
b_larger = sum(n for (x, y), n in cells.items() if y > x)
assert len(both) == 85 and same == 1
json.dump({'pair_models': [A, B], 'stock_dates': len(pairs), 'both_buy': len(both), 'same_size': same,
           'first_larger': a_larger, 'second_larger': b_larger,
           'cells': [{'size_' + A: str(x), 'size_' + B: str(y), 'n': n} for (x, y), n in sorted(cells.items())]},
          open(os.path.join(OUT, '01_size_pairs.json'), 'w'), indent=2)

BLUE, ORANGE = '#346fb3', '#d9642e'
INK, INK2, GRID, AXIS = '#1f2a33', '#56616c', '#e8ecef', '#c9d0d6'
FONT = 'Liberation Sans, Arial, Helvetica, sans-serif'
W, H = 1600, 900
PX0, PY1, SIDE, VMAX = 200, 800, 560, 25   # square plot: same scale on both axes
sx = lambda v: PX0 + SIDE * float(v) / VMAX
sy = lambda v: PY1 - SIDE * float(v) / VMAX
rad = lambda n: 6 + 4.2 * n ** 0.5           # area grows with count

def text(x, y, s, size, color=INK, weight='normal', anchor='start'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')

p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
     text(70, 84, 'Two AI models agreed to buy in 85 cases. They chose the same size once.', 42, weight='bold'),
     text(70, 128, f'{A} vs {B} · same stock, same batch · batches of 30 Nov – 2 Dec 2026 · vendor default settings', 24, INK2)]
for v in range(0, VMAX + 1, 5):
    p.append(f'<line x1="{sx(v):.1f}" y1="{sy(0):.1f}" x2="{sx(v):.1f}" y2="{sy(VMAX):.1f}" stroke="{GRID}" stroke-width="1"/>')
    p.append(f'<line x1="{sx(0):.1f}" y1="{sy(v):.1f}" x2="{sx(VMAX):.1f}" y2="{sy(v):.1f}" stroke="{GRID}" stroke-width="1"/>')
    p.append(text(sx(v), PY1 + 32, f'{v}%', 21, INK2, anchor='middle'))
    p.append(text(PX0 - 14, sy(v) + 7, f'{v}%', 21, INK2, anchor='end'))
p.append(f'<line x1="{sx(0)}" y1="{sy(0)}" x2="{sx(VMAX)}" y2="{sy(0)}" stroke="{AXIS}" stroke-width="1"/>')
p.append(f'<line x1="{sx(0)}" y1="{sy(0)}" x2="{sx(0)}" y2="{sy(VMAX)}" stroke="{AXIS}" stroke-width="1"/>')
p.append(text(sx(VMAX / 2), PY1 + 72, f'{A}: position size', 22, INK2, anchor='middle'))
p.append(f'<text x="{PX0 - 78}" y="{sy(VMAX / 2):.1f}" font-family="{FONT}" font-size="22" fill="{INK2}" '
         f'text-anchor="middle" transform="rotate(-90 {PX0 - 78} {sy(VMAX / 2):.1f})">{escape(B)}: position size</text>')
# equal-size diagonal
p.append(f'<line x1="{sx(0)}" y1="{sy(0)}" x2="{sx(VMAX)}" y2="{sy(VMAX)}" stroke="{INK2}" stroke-width="2" stroke-dasharray="6 6"/>')
p.append(text(sx(17.5) + 14, sy(16.5) + 6, 'same size', 20, INK2))
# bubbles: largest first so small ones stay on top
for (x, y), n in sorted(cells.items(), key=lambda kv: -kv[1]):
    col = ORANGE if x == y else BLUE
    p.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="{rad(n):.1f}" fill="{col}" fill-opacity="0.85" stroke="#ffffff" stroke-width="2"/>')
# selective labels: the biggest cells and the single match
for (x, y), n in cells.items():
    if x == y:
        p.append(text(sx(x) + rad(n), sy(y) - rad(n) - 14, '1 case: both 25%', 22, INK, 'bold', 'end'))
    elif n >= 12:
        p.append(text(sx(x), sy(y) + 8, str(n), 22, '#ffffff', 'bold', 'middle'))
# region notes and right-hand summary
p.append(text(sx(1), sy(22.5), f'{B} larger: {b_larger}', 21, INK2))
p.append(text(sx(24), sy(1.5), f'{A} larger: {a_larger}', 21, INK2, anchor='end'))
RX = 900
p += [text(RX, 300, '85', 120, BLUE, 'bold'),
      text(RX + 190, 268, 'stock-batch cases where both', 28, INK),
      text(RX + 190, 304, 'models chose to buy', 28, INK),
      text(RX, 480, '1', 120, ORANGE, 'bold'),
      text(RX + 190, 448, 'case with the same', 28, INK),
      text(RX + 190, 484, 'position size', 28, INK),
      text(RX, 590, 'Each circle is a pair of sizes; its area shows how many cases.', 22, INK2),
      text(RX, 622, 'Sizes are % of a $1M paper portfolio, capped at 25%.', 22, INK2),
      text(RX, 654, 'Buy includes a commitment to buy four trading days later.', 22, INK2),
      text(RX, 790, 'The Print Weekly · Issue 2 · DecisionPrint', 22, INK2),
      text(RX, 822, 'Paper trading only; not investment advice.', 22, INK2),
      '</svg>']
open(os.path.join(OUT, '01_size_pairs.svg'), 'w').write('\n'.join(p))
print(json.dumps({'both_buy': len(both), 'same_size': same, 'first_larger': a_larger, 'second_larger': b_larger}))
