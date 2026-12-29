"""Compare out/ with the printed targets (test/ only). Usage: python3 test/check.py <out folder> <test folder> <inputs folder>"""
import csv, sys, os
out, tst, inp = sys.argv[1:4]
res = {(r['variant'], r['group']): float(r['value']) for r in csv.DictReader(open(f'{out}/result.tsv'), delimiter='\t')}
tg = {r['item']: float(r['printed']) for r in csv.DictReader(open(f'{tst}/targets.tsv'), delimiter='\t')}
def rule(ours, printed, digits=None):
    band = abs(ours / printed - 1) <= 0.04 and (ours > 0) == (printed > 0)
    rnd = True if digits is None else digits(ours)
    return band and rnd
lines = []
v = 'frozen_employed_ESR1245'
c = res[(v, 'total_count')]; s = res[(v, 'total_share_pct')]
lines.append(('MAIN count', c, tg['total_count'], rule(c, tg['total_count'], lambda x: round(x / 1e6) == 14)))
lines.append(('MAIN share pct', s, tg['total_share_pct'], rule(s, tg['total_share_pct'], lambda x: round(x, 1) == 8.9)))
for g in ('T1', 'T2', 'PT', 'CT'):
    o = res[(v, g)]; lines.append((f'side {g}', o, tg[g], rule(o, tg[g])))
# per code against Figure A3 (printed rows of one code; 1240 holds three titles printed as one row)
m = list(csv.DictReader(open(f'{inp}/occupation-code-match.tsv'), delimiter='\t'))
a3 = {r['printed_title']: float(r['printed_2018_employment']) for r in csv.DictReader(open(f'{tst}/targets-figureA3.tsv'), delimiter='\t')}
bc = {r['occp']: float(r['employed_ESR1245']) for r in csv.DictReader(open(f'{out}/by_code.tsv'), delimiter='\t')}
for r in m:
    if r['printed_title'] in a3:
        o = bc[r['occp_2018']]; p = a3[r['printed_title']]
        lines.append((f"row {r['occp_2018']} {r['printed_title'][:40]}", o, p, rule(o, p)))
# completeness: every printed Figure A3 row must have a code in the match and a count in the output
titles = {r['printed_title'] for r in m}
for t in a3:
    ok = t in titles and next(r['occp_2018'] for r in m if r['printed_title'] == t) in bc if t in titles else False
    if not ok:
        lines.append((f'complete: {t[:40]} has no count', 0.0, a3[t], False))
lines.append(('complete: number of codes = 52', float(len(bc)), 52.0, len(bc) == 52))
# added at the second check: the brief prints each number to the ten, so each must lie within 5 workers of it.
# Catches a wrong code of near-equal size, which the 4 percent band passes (planted: 0360 swapped for 8365).
for g in ('total_count', 'T1', 'T2', 'PT', 'CT'):
    o = res[(v, g)]; lines.append((f'tight {g} (within 5 of the printed ten)', o, tg[g], abs(o - tg[g]) <= 5))
for r in m:
    if r['printed_title'] in a3:
        o = bc[r['occp_2018']]; p = a3[r['printed_title']]
        lines.append((f"tight row {r['occp_2018']} (within 5 of the printed ten)", o, p, abs(o - p) <= 5))
# added at the second check: every employed person has an occupation code, so the code rows must add up to the denominator
lines.append(('employed code rows add up to the denominator', res[(v, 'sum_of_occp_rows')], res[(v, 'denominator')],
              res[(v, 'sum_of_occp_rows')] == res[(v, 'denominator')]))
with open(f'{out}/checks.txt', 'w') as f:
    for name, o, p, ok in lines:
        f.write(f"{name}\tours {o:,.1f}\tprinted {p:,.1f}\t{'passed' if ok else 'FAILED'}\n")
print(open(f'{out}/checks.txt').read())
sys.exit(0 if all(ok for *_, ok in lines) else 1)
