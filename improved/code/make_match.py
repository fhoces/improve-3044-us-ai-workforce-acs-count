"""Match the printed 2018 Census titles of Figure A3 to OCCP codes of the 2018 ACS PUMS (run once, output kept in inputs/)."""
import json, re, csv, sys, collections
inp = sys.argv[1]
d = json.load(open(f'{inp}/raw/OCCP-2018-variable.json'))['values']['item']
def n(s): return ' '.join(re.sub(r'[^a-z ]', '', s.lower()).split())
def body(v): return v.split('-', 1)[1] if '-' in v[:4] else v
rows = list(csv.DictReader(open(f'{inp}/occupations-as-printed.tsv'), delimiter='\t'))
manual = {
 'Medical Scientists': ('1650', 'contained', 'PUMS 2018 aggregates SOC 19-1042 Medical Scientists with Life Scientists All Other (SOCP 1910XX, whose label names Medical Scientists)'),
 'Computer, Teller, and Office Machine Repairers': ('7010', 'title', 'same occupation; the PUMS label spells out Automated Teller'),
 'Mathematical Science Occupations, All Other (inc. Data Scientists)': ('1240', 'title', 'PUMS label Other Mathematical Science Occupations; the brief (Figure A3, note **) says the Census Bureau aggregated into this code'),
 'Mathematicians': ('1240', 'contained', 'brief, Figure A3 note **: counted in Mathematical science occupations, all other'),
 'Statisticians': ('1240', 'contained', 'brief, Figure A3 note **: counted in Mathematical science occupations, all other'),
 'Bioengineers and Biomedical Engineers': ('1340', 'contained', 'PUMS 2018 aggregates them with agricultural engineers (SOCP 1720XX, Biomedical And Agricultural Engineers)'),
 'Electrical and Electronics Repairers, Industrial and Utility': ('7100', 'contained', 'SOC 49-2094 and 49-2095 have no code of their own in PUMS 2018; they fall in SOCP 49209X, Other Electrical And Electronic Equipment Mechanics, Installers, and Repairers'),
 'Engineers, All Other': ('1530', 'contained', 'SOC 17-2199 falls in SOCP 1721YY, Other Engineers'),
}
out = []
for r in rows:
    t = r['printed_title']
    if t in manual:
        c, kind, note = manual[t]
    else:
        ex = [k for k, v in d.items() if n(body(v)) == n(t)]
        assert len(ex) == 1, t
        c, kind, note = ex[0], 'exact', 'same title'
    out.append([t, r['type'], c, d[c], kind, note])
with open(f'{inp}/occupation-code-match.tsv', 'w') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['printed_title', 'type', 'occp_2018', 'pums_label', 'match', 'note']); w.writerows(out)
codes = [o[2] for o in out]
print(len(out), 'titles', len(set(codes)), 'codes', collections.Counter(o[4] for o in out))
