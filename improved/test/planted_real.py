"""Planted errors on the real API tabulations: each must make test/check.py fail.
Usage: python3 test/planted_real.py <inputs folder>"""
import os, shutil, subprocess, sys, tempfile
inp = os.path.abspath(sys.argv[1]); root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def trial(name, edit_inputs=None, edit_code=None):
    t = tempfile.mkdtemp(); ti = os.path.join(t, 'inputs'); tc = os.path.join(t, 'code')
    shutil.copytree(inp, ti); shutil.copytree(os.path.join(root, 'code'), tc)
    if edit_inputs: edit_inputs(ti)
    if edit_code:
        p = os.path.join(tc, 'run_all.py'); s = open(p).read(); s2 = edit_code(s); assert s2 != s, name; open(p, 'w').write(s2)
    out = os.path.join(t, 'out')
    r1 = subprocess.run([sys.executable, '-I', os.path.join(tc, 'run_all.py'), ti, out], capture_output=True)
    r2 = subprocess.run([sys.executable, '-I', os.path.join(root, 'test', 'check.py'), out, os.path.join(root, 'test'), ti], capture_output=True) if r1.returncode == 0 else r1
    caught = r2.returncode != 0
    print(f'{name}: {"caught" if caught else "NOT CAUGHT"}'); shutil.rmtree(t); return caught
def swap(a, b):
    return lambda ti: shutil.copy(os.path.join(ti, 'raw', a), os.path.join(ti, 'raw', b))
def drop_code(code):
    def f(ti):
        p = os.path.join(ti, 'occupation-code-match.tsv'); L = open(p).read().splitlines(True)
        open(p, 'w').writelines([l for l in L if f'\t{code}\t' not in l])
    return f
def swap_code(old, new):
    def f(ti):
        p = os.path.join(ti, 'occupation-code-match.tsv'); s = open(p).read(); assert f'\t{old}\t' in s
        open(p, 'w').write(s.replace(f'\t{old}\t', f'\t{new}\t'))
    return f
res = [trial('baseline (must pass, so NOT caught is right)')]
res += [trial('wrong weight: unweighted records', swap('tab-n-OCCP-employed.json', 'tab-w-OCCP-employed.json')),
        trial('wrong filter: no ESR filter', swap('tab-w-OCCP-all.json', 'tab-w-OCCP-employed.json')),
        trial('wrong merge: smallest code 1710 dropped', drop_code('1710')),
        trial('wrong code of near-equal size: 0360 swapped for 8365 (added at the second check)', swap_code('0360', '8365')),
        trial('wrong denominator: all persons, unemployed and not in labor force too', edit_code=lambda s: s.replace("esr[e] for e in '1245')", "esr[e] for e in '123456')", 1))]
sys.exit(0 if (not res[0] and all(res[1:])) else 1)
