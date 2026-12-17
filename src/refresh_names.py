#!/usr/bin/env python3
"""Name the offerings FedRAMP's status changelog lists by ID only.

FedRAMP removed vendor and offering names from fedramp-status-changelog.json in late 2026. Most IDs are named by the daily record or the
package file (see build.change_names). For the rest, usually this week's new listings, FedRAMP publishes one small file per offering at
products/<FedRAMP ID>.json. This reads those files for the IDs still unnamed and saves the names to src/data/changelog_names.json.
Run after the changelog refresh. If it fails, the build still works: an unnamed offering is left off the site until it has a name.

Run:  python3 src/refresh_names.py
"""
import json, os, sys, datetime, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B

SRC = 'https://raw.githubusercontent.com/FedRAMP/marketplace-fedramp-gov-data/main/products/%s.json'
PATH = os.path.join(B.DATA, 'changelog_names.json')
LIMIT = 300      # a normal night needs a few dozen at most

def main():
    cutoff = (datetime.date.today() - datetime.timedelta(days=365)).isoformat()
    todo = sorted({x['product_id'] for x in B.load_changes_all() if x.get('product_id') and not (x['csp'] and x['cso']) and (x.get('transition_date') or '')[:10] >= cutoff})
    try: store = json.load(open(PATH))
    except Exception: store = {'names': {}}
    got = 0
    for pid in todo[:LIMIT]:
        if not pid.replace('-', '').replace('_', '').isalnum(): continue
        try:
            with urllib.request.urlopen(SRC % pid, timeout=20) as r: si = json.load(r).get('serviceIdentification') or {}
            v, n = si.get('providerName'), si.get('serviceName')
            if isinstance(v, str) and isinstance(n, str) and v.strip() and n.strip(): store['names'][pid] = [v.strip(), n.strip()]; got += 1
        except Exception as e: print('no name for', pid, '-', str(e)[:80])
    if got: json.dump(store, open(PATH, 'w'), indent=0, ensure_ascii=False)
    print(f'{len(todo)} offerings without a name; named {got}')

if __name__ == '__main__': main()
