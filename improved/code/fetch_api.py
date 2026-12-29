"""Fetch the weighted (PWGTP) and unweighted tabulations of OCCP by ESR from the Census API, 2018 ACS 1-year PUMS.
Usage: python3 code/fetch_api.py <inputs folder> [<key file>]   (key file default: ~/.config/census/key)
The key is read at run time, never printed or saved; it is masked as KEY in any message."""
import json, os, sys, urllib.request, urllib.parse
BASE = 'https://api.census.gov/data/2018/acs/acs1/pums'
QUERIES = {'tab-w-ESR.json': 'tabulate=weight(PWGTP)&col+ESR',
           'tab-w-OCCP-employed.json': 'tabulate=weight(PWGTP)&row+OCCP&ESR=1,2,4,5',
           'tab-w-OCCP-civilian.json': 'tabulate=weight(PWGTP)&row+OCCP&ESR=1,2',
           'tab-w-OCCP-all.json': 'tabulate=weight(PWGTP)&row+OCCP',
           'tab-n-OCCP-employed.json': 'tabulate&row+OCCP&ESR=1,2,4,5'}
def main():
    inp = sys.argv[1]
    kf = os.path.expanduser(sys.argv[2] if len(sys.argv) > 2 else '~/.config/census/key')
    if not os.path.exists(kf):
        sys.exit('missing key file (see README: a free key from api.census.gov/data/key_signup.html)')
    key = open(kf).read().strip()
    mask = lambda s: s.replace(key, 'KEY') if key else s
    os.makedirs(os.path.join(inp, 'raw'), exist_ok=True)
    for fname, q in QUERIES.items():
        url = f'{BASE}?{q}&key={urllib.parse.quote(key)}'
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'census-project-script'}), timeout=300) as r:
                body = r.read()
                final = r.geturl()
        except Exception as e:
            sys.exit(mask(f'fetch failed for {BASE}?{q}: {e}'))
        if 'missing_key' in final or 'invalid_key' in final or not body.lstrip().startswith(b'['):
            sys.exit(mask(f'answer is not data for {BASE}?{q}: {final} {body[:200]!r}'))
        json.loads(body)
        open(os.path.join(inp, 'raw', fname), 'wb').write(body)
        print(f'{fname}\t{BASE}?{q}\t{len(body)} bytes')
main()
