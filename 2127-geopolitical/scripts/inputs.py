"""Freeze country observations and UN scenarios. No aggregate rows in country sums."""
from pathlib import Path
import csv,zipfile,io,gzip,json,hashlib,shapefile
from collections import defaultdict
raw=Path('.tools/data')
out=Path('data')
regions=['North America','Latin America & Caribbean','Europe','Russia & Central Asia','Middle East & North Africa','West & Central Africa','East & Southern Africa','South Asia','East Asia','Southeast Asia & Oceania']
def region(i,s):
    if i in ['RUS','BLR'] or s=='Central Asia':return 3
    if i=='IRN' or s in ('Western Asia','Northern Africa'):return 4
    if 'Europe' in s:return 2
    if s in ('Western Africa','Middle Africa'):return 5
    if 'Africa' in s:return 6
    if s=='Northern America':return 0
    if 'America' in s or s=='Caribbean':return 1
    if s=='Southern Asia':return 7
    if s=='Eastern Asia':return 8
    return 9
def iso(r):
    return 'XKX' if r['ADM0_A3']=='KOS' else r['ADM0_A3'] if r['ISO_A3']=='-99' else r['ISO_A3']
geo={iso(r):(r['NAME_LONG'],r['SUBREGION']) for r in shapefile.Reader(str(raw/'ne_50m_admin_0_countries.shp')).records()}
sources={}
def record(p,url):
    sources[p.name]=[url,hashlib.sha256(p.read_bytes()).hexdigest()]
obs={}
for name,code in zip(['gdp','mil','forces','power','pop'],['NY.GDP.MKTP.KD','MS.MIL.XPND.GD.ZS','MS.MIL.TOTL.P1','EG.USE.ELEC.KH.PC','SP.POP.TOTL']):
    p=raw/(code+'.zip')
    record(p,'https://api.worldbank.org/v2/country/all/indicator/'+code+'?downloadformat=csv')
    z=zipfile.ZipFile(p)
    rows=list(csv.reader(io.StringIO(z.read(next(x for x in z.namelist() if x.startswith('API'))).decode('utf-8-sig'))))
    obs[name]={r[1]:{int(y):float(v) for y,v in zip(rows[4][4:],r[4:]) if y and v} for r in rows[5:] if r}
panel=defaultdict(dict)
for var in ['Medium','OtherVariants']:
    p=raw/(var+'.gz')
    record(p,'https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_'+var+'.csv.gz')
    for r in csv.reader(gzip.open(p,'rt',encoding='utf-8-sig')):
        if not r or not r[14] or r[7]!='Country/Area' or not r[3] or r[11] not in ['High','Low','Medium'] or int(r[12])<2026:continue
        i=r[3]
        d=panel[i]
        if 'name' not in d:
            name,sub=geo.get(i,(r[9],{910:'Eastern Africa',931:'South America',957:'Polynesia',915:'Caribbean', 922:'Polynesia',954:'Micronesia',925:'Southern Europe',830:'Northern Europe'}.get(int(r[8]),'')))
            if i not in geo:print('small area',i,name,r[8],sub)
            d.update(name=name,r=region(i,sub),**{k:[] for k in ['Low','High','Medium']})
            for k in obs:
                ser=obs[k].get(i,{})
                t=max((y for y in ser if y>=2018 and (k=='pop' or y in obs['pop'].get(i,{}))),default=None)
                d[k]=[ser[t],t,obs['pop'][i][t]] if t else None
        d[r[11]].append(round(float(r[14])*1000))
for i,d in panel.items():
    assert all(len(d[v])==75 for v in ('Low','Medium','High')),i
out.joinpath('countries.json').write_text(json.dumps(panel,separators=(',',':')))
out.joinpath('sources.json').write_text(json.dumps(sources,indent=2))
out.joinpath('history.json').write_text(json.dumps({i:{k:{y:v for y,v in x.get(i,{}).items() if y>=1990} for k,x in obs.items()} for i in panel},separators=(',',':')))
with out.joinpath('anchors.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['ISO','region','country','pop26_M','pop50_M','pop100_low_M','pop100_M','pop100_high_M','gdp_bn_2015','year','defense_pct','year','personnel','year','kwh_pc','year','real_pc_cagr_2005_2024_pct'])
    for i,d in sorted(panel.items(),key=lambda t:(t[1]['r'],-t[1]['Medium'][0])):
        def pc(y):return obs['gdp'].get(i,{}).get(y,0)/(obs['pop'].get(i,{}).get(y) or 1)
        w.writerow([i,d['r'],d['name']]+[round(x/1e6,5) for x in [d['Medium'][0],d['Medium'][24],d['Low'][-1],d['Medium'][-1],d['High'][-1]]]+[v for k in ['gdp','mil','forces','power'] for v in ([round(d[k][0]/(1e9 if k=='gdp' else 1),4),d[k][1]] if d[k] else ['',''])]+[round(100*((pc(2024)/pc(2005))**(1/19)-1),3) if pc(2024)*pc(2005)>0 else ''])
print(len(panel),sum(d['Medium'][0] for d in panel.values()),sum(d['Medium'][-1] for d in panel.values()))
