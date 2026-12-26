"""Fixed historical falsification exercise. Frozen rule, matched windows, revised-vintage data."""
import json,math,statistics as s
from pathlib import Path
history=json.load(open('data/history.json'))
# 10-year pseudo-OOS. No future WPP or 2126 elicited assumptions in the historical replay.
rows=[]
for key in ['pop','gdp','mil','forces','power']:
 for start in (2000,2005,2010,2014):
    errors=[]
    for code,h in history.items():
        def v(t):
            x=h[key].get(str(t))
            if key in ('gdp','forces'):
                p=h['pop'].get(str(t))
                return x/p if x and p else None
            return x
        a,b,c=[v(t) for t in (start-10,start,start+10)]
        if not (a and b and c): continue
        errors.append([100*abs(y/c-1) for y in (b,b*b/a,b*math.sqrt(b/a))])
    if errors:
        rows.append(dict(series=key,start=start,n=len(errors),medAPE=[round(s.median(q),2) for q in zip(*errors)]))
Path('data/checks.json').write_text(json.dumps(rows,indent=2))
print(*rows,sep='\n')
