"""Geographic hit-tests against the actual canvas after each scenario transition."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path('index.html').absolute().as_uri())
    page.set_default_timeout(5000)
    page.wait_for_selector('#play svg')
    def go(selector):
        page.locator(selector).first.click()
    def watch(i):
        go('#conflicts')
        go(f'#content [data-act="watch:{i}"]')
    def at(cx,cy,z,x,y):
        r=page.locator('#geo').bounding_box()
        scale=min(r['width']/350,(r['height']-55)/166)*z
        def proj(lon,lat):
            return lon*(1-.29*(lat/90)**2)
        px=r['x']+r['width']/2+(proj(x,y)-proj(cx,cy))*scale
        py=r['y']+r['height']/2+(cy-y)*1.10*scale
        page.mouse.move(px,py)
        return page.inner_text('#hover')
    for i,k in [(1,'syunik'),(3,'aegean'),(5,'belarus'),(8,'labrador')]:
        watch(i)
        go(f'[data-act="brief:{k}"]')
        assert page.locator('#content a').count()>=1
        go('details.paper summary')
        assert len(page.inner_text('details.paper .text'))>1800
        assert page.locator('details.paper a').count()>=5
        if k=='labrador':
            assert '13.75%' in page.inner_text('#joint')
            page.locator('#conditional').press('End')
            assert '27.50%' in page.inner_text('#joint')
            page.locator('#conditional').press('Home')
            assert '0.00%' in page.inner_text('#joint')
        go('#close')
    page.add_style_tag(content="#pins,.toolbar,#legend,#edit,.zoom,#frontBadge,#hover{opacity:0!important}")
    for year,expected in [(2072,'Canada'),(2092,'Québec'),(2072,'Canada')]:
        watch(8)
        go(f'[data-act="settle:{year}"]')
        assert page.inner_text('#year')==str(year)
        names=[at(-62,53.6,12,x,y) for x,y in [(-62,54.2),(-56,48.6),(-68,53)]]
        page.mouse.move(6,8)
        page.wait_for_timeout(100)
        page.locator('#geo').screenshot(path=f'Labrador-{year}.png')
        print(year,names,flush=True)
        assert names==[expected,'Canada','Québec']
    for year,expected in [(2066,'Russia–Belarus Union'),(2088,'Belarus')]:
        watch(5)
        go(f'[data-act="settle:{year}"]')
        m=at(28,53.6,14,27.56,53.91)
        page.mouse.move(6,8)
        page.wait_for_timeout(100)
        page.locator('#geo').screenshot(path=f'Belarus-{year}.png')
        print(year,m,flush=True)
        assert m==expected
    assert not errors, errors
    browser.close()
