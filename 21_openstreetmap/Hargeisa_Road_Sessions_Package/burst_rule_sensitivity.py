"""Day 21 (OpenStreetMap), third map | How much does the headline (the share of the roads created in bursts) depend on the burst rule? No network.   python -I burst_rule_sensitivity.py

Reads data/roads.csv (made by prepare_data.py). The map's rule: a day is busy if at least 100 of today's roads were created on it, and busy days no more than 8 days apart form one burst. Here the same is done for a minimum of 50, 100 and 200 roads a day and a gap of 3, 8 and 14 days.
Writes data/burst_rule_sensitivity.json (one row a combination: bursts, days covered, roads in bursts, share of all 10,342 roads).
"""
import collections, csv, json
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / 'data'
rows = list(csv.DictReader(open(DATA / 'roads.csv', encoding='utf-8'))); n = len(rows); dated = [r for r in rows if r['created']]
cnt = collections.Counter(r['created'][:10] for r in dated); out = []
for thr in (50, 100, 200):
    for gap in (3, 8, 14):
        busy = sorted(d for d, c in cnt.items() if c >= thr); runs = []; s = p = None
        for d in busy:
            dd = date.fromisoformat(d)
            if p is None or (dd - p).days > gap:
                if s: runs.append((s, p))
                s = dd
            p = dd
        if s: runs.append((s, p))
        inb = sum(1 for r in dated if any(a <= date.fromisoformat(r['created'][:10]) <= b for a, b in runs))
        out.append({'min_roads_a_day': thr, 'merge_gap_days': gap, 'bursts': len(runs), 'days_covered': sum((b - a).days + 1 for a, b in runs), 'roads_in_bursts': inb, 'share_of_all_roads_pct': round(100 * inb / n, 1)})
        print(out[-1])
(DATA / 'burst_rule_sensitivity.json').write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
row = next(o for o in out if o['min_roads_a_day'] == 100 and o['merge_gap_days'] == 8)
assert (row['bursts'], row['days_covered'], row['roads_in_bursts']) == (8, 41, 6727), row   # the rule used on the map
