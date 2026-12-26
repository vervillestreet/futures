from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
    err=[]
    page.on('pageerror',lambda e:err.append(str(e)))
    page.goto(Path('index.html').absolute().as_uri())
    page.set_default_timeout(5000)
    page.wait_for_selector('#play svg')
    def go(q):page.locator(q).first.click()
    def setyear(y):
        page.evaluate('y=>{const s=document.querySelector("#scrub");s.value=y-2026;s.dispatchEvent(new Event("input"))}',y)
        assert page.inner_text('#year')==str(y)
    for i,y in enumerate([2027,2033,2038,2045,2051,2057,2064,2077,2083,2091,2105]):
        go('#conflicts');go(f'#content [data-act="watch:{i}"]')
        assert page.inner_text('#year')==str(y)
        setyear(y+5)
        page.screenshot(path=f'.tools/front{i}.png')
        def count():
            return page.evaluate('''()=>{let c=document.querySelector("#geo"),d=c.getContext("2d").getImageData(0,0,c.width,c.height).data,n=0,m=0;for(let j=0;j<d.length;j+=16){if(d[j]-d[j+1]>72)n++;if(d[j+2]-d[j]>65)m++}return [n,m]}''')
        a=count();setyear(y+6);z=count();setyear(y+5)
        print(i,a,z,flush=True)
        assert min(a)>25 and a!=z and a==count()
    go('[data-act="world"]');setyear(2026);go('#scenario');go('[data-act="branch:0"]')
    assert page.locator('#scenario').inner_text()=='Panel borders'
    setyear(2126);page.screenshot(path='.tools/mean.png')
    print('errors',err);assert not err
    b.close()
