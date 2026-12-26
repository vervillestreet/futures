"""Reproject Natural Earth shaded relief to the same polynomial graticule as the web map."""
import numpy as np, json, shapefile, hashlib
from pathlib import Path
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
raw=Path('.tools/data')
im=np.array(Image.open(raw/'SR_50M.tif'),dtype=np.float32)
w,h=5760,2800
dst=np.zeros((h,w),dtype=np.uint8)
for y in range(0,h,100):
    yy,xx=np.mgrid[y:y+100,0:w]
    lat=(96-(yy+.5)/16)/1.10
    lon=((xx+.5)/16-180)/(1-.29*(lat/90)**2)
    z=map_coordinates(im,[(90-lat)*30-.5,(lon+180)*30-.5],order=1,cval=206)
    dst[y:y+100]=np.clip(128+1.8*(z-206)+.75*(z-gaussian_filter(z,4)),0,255)
Image.fromarray(dst).save('web/relief.webp',quality=88,method=5)
a=json.loads(Path('.tools/admin.json').read_text())
a['objects']={'world':next(iter(a['objects'].values()))}
for j,g in enumerate(a['objects']['world']['geometries']):
    p=g.pop('properties')
    i=p['adm0_a3']
    i={'PSX':'PSE','SDS':'SSD','SAH':'ESH','KOS':'XKX'}.get(i,i)
    if p['gu_a3'] in ['MTQ','GLP','GUF','MYT','REU','TKL']: i=p['gu_a3']
    if i=='NLD' and p['name'] in ['Bonaire','St. Eustatius','Saba']:i='BES'
    if i=='RUS' and p['name'] in ['Crimea','Sevastopol']:i='UKR'
    g['properties']=[i,p['name_en'] or p['name'] or p['iso_3166_2'],p['gu_a3'],p['iso_3166_2'],p['region']]
Path('data/world.json').write_text(json.dumps(a,separators=(',',':')))
lines=[]
for item in shapefile.Reader(str(raw/'ne_50m_lakes.shp')).iterShapeRecords():
    if item.record['scalerank']<=3:
        for part in [list(item.shape.points[a:b]) for a,b in zip(item.shape.parts,list(item.shape.parts)[1:]+[None])]:
            lines.append([[round(x,3),round(y,3)] for x,y in part])
Path('data/lakes.json').write_text(json.dumps(lines,separators=(',',':')))
Path('data/map-sources.json').write_text(json.dumps({url:hashlib.sha256((raw/file).read_bytes()).hexdigest() for file,url in [('admin.zip','https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_1_states_provinces.zip'),('relief.zip','https://naturalearth.s3.amazonaws.com/50m_raster/SR_50M.zip')]+[(f'ne_50m_{k}.zip',f'https://naturalearth.s3.amazonaws.com/50m_{s}/ne_50m_{k}.zip') for k,s in [('lakes','physical'),('admin_0_countries','cultural')]]},indent=2))
