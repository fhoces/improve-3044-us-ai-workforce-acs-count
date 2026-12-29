"""Count workers in the 54 AI occupations of Gehlhaus and Mutis (2021) in the 2018 ACS 1-year PUMS.
Usage: python3 code/run_all.py <inputs folder> [<out folder>]
<inputs folder> holds occupation-code-match.tsv and raw/ with the API tabulations written by code/fetch_api.py.
Choices are those of log/frozen.txt: employed = ESR in {1,2,4,5}; weight PWGTP; denominator = all employed."""
import csv, json, os, sys
from collections import defaultdict

def load_codes(inp):
    code_type = {}
    for r in csv.DictReader(open(os.path.join(inp, 'occupation-code-match.tsv')), delimiter='\t'):
        code_type.setdefault(r['occp_2018'], r['type'])   # 1240 holds three printed titles: counted once
    return code_type

def by_occp(path):
    """API answer [["tabulate","OCCP"],[value,"code"],...] -> {code: value}."""
    rows = json.load(open(path))
    assert rows[0] == ['tabulate', 'OCCP'], f'unexpected header in {path}'
    out = defaultdict(int)
    for v, c in rows[1:]:
        out[str(c).zfill(4)] += int(v)
    return out

def by_esr(path):
    rows = json.load(open(path))
    return {d['ESR']: int(v) for d, v in zip(rows[0], rows[1])}

def summarize(tab, code_type):
    num = defaultdict(int)
    for c, v in tab.items():
        if c in code_type:
            num[code_type[c]] += v
    return num

def main():
    if len(sys.argv) < 2:
        sys.exit('usage: run_all.py <inputs folder> [<out folder>]')
    inp = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'out'
    need = ['occupation-code-match.tsv'] + [f'raw/{f}' for f in ('tab-w-ESR.json', 'tab-w-OCCP-employed.json',
            'tab-w-OCCP-civilian.json', 'tab-w-OCCP-all.json', 'tab-n-OCCP-employed.json')]
    for f in need:
        if not os.path.exists(os.path.join(inp, f)):
            sys.exit(f'missing input: {f} (run code/fetch_api.py first)')
    os.makedirs(out, exist_ok=True)
    code_type = load_codes(inp)
    missing = [c for c in code_type if c not in by_occp(os.path.join(inp, 'raw/tab-w-OCCP-employed.json'))]
    if missing:
        sys.exit(f'codes absent from the data: {missing}')
    esr = by_esr(os.path.join(inp, 'raw/tab-w-ESR.json'))
    den = {'frozen_employed_ESR1245': sum(esr[e] for e in '1245'), 'diag_civilian_ESR12': sum(esr[e] for e in '12')}
    tabs = {'frozen_employed_ESR1245': 'tab-w-OCCP-employed.json', 'diag_civilian_ESR12': 'tab-w-OCCP-civilian.json'}
    lines = []
    for name, f in tabs.items():
        tab = by_occp(os.path.join(inp, 'raw', f))
        # the OCCP rows of the employed must add up to the ESR total (every employed person has an occupation code)
        lines.append((name, 'sum_of_occp_rows', sum(tab.values())))
        num = summarize(tab, code_type); tot = sum(num.values())
        for g in ('T1', 'T2', 'PT', 'CT'):
            lines.append((name, g, num[g]))
        lines += [(name, 'total_count', tot), (name, 'denominator', den[name]), (name, 'total_share_pct', round(100 * tot / den[name], 4))]
    tab_all = by_occp(os.path.join(inp, 'raw/tab-w-OCCP-all.json'))
    lines.append(('diag_any_ESR', 'total_count', sum(summarize(tab_all, code_type).values())))
    tab_n = by_occp(os.path.join(inp, 'raw/tab-n-OCCP-employed.json'))
    lines.append(('info_records_employed', 'total_count', sum(summarize(tab_n, code_type).values())))
    with open(os.path.join(out, 'result.tsv'), 'w') as fh:
        fh.write('variant\tgroup\tvalue\n')
        for l in lines:
            fh.write('\t'.join(map(str, l)) + '\n')
    emp = by_occp(os.path.join(inp, 'raw/tab-w-OCCP-employed.json'))
    with open(os.path.join(out, 'by_code.tsv'), 'w') as fh:
        fh.write('occp\ttype\temployed_ESR1245\trecords\n')
        for c in sorted(code_type):
            fh.write(f'{c}\t{code_type[c]}\t{emp[c]}\t{tab_n.get(c, 0)}\n')
    print(open(os.path.join(out, 'result.tsv')).read())

if __name__ == '__main__':
    main()
