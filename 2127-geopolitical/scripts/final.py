from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1560,'height':970},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('index.html').absolute().as_uri())
 page.set_default_timeout(15000);page.wait_for_selector('#play svg')
 def go(q):page.locator(q).first.click()
 def setyear(y):page.evaluate('y=>{let x=document.getElementById("scrub");x.value=y-2026;x.dispatchEvent(new Event("input"))}',y)
 go('#conflicts');go('[data-act=tour]');go('#play')
 for i,y in enumerate([2027,2033,2038,2045,2051,2057,2064,2077,2083,2091,2105]):
  setyear(y+3)
  assert f'{i+1} / 11' in page.inner_text('#panel')
 setyear(2125);go('#play');page.wait_for_timeout(1500);assert page.inner_text('#year')=='2126'
 go('#atlas')
 go('#scenario');go('[data-act="path:3"]');assert 'MEMBER 3' in page.inner_text('#panel')
 go('#scenario');go('[data-act="path:0"]')
 go('#forecasts');go('[data-act="show:members"]');go('[data-act="note:6"]');assert 'Ethiopia' in page.inner_text('#content') or 'ETH' in page.inner_text('#content')
 go('#close');go('#atlas')
 page.mouse.move(6,8)
 page.screenshot(path='Meridian.png')
 go('[data-act="points"]')
 go('#layers');go('[data-act="fronts"]')
 page.add_style_tag(content='#app{grid-template-rows:0 minmax(0,1fr) 0!important}main{grid-row:2;grid-template-columns:100%!important}header,aside,footer,.toolbar,#edit,.zoom,#frontBadge,#legend,#hover{display:none!important}')
 page.set_viewport_size({'width':1800,'height':900});page.wait_for_timeout(350)
 page.locator('#map').screenshot(path='Frontiers-2126.png')
 page.evaluate('document.querySelector("#scenario").click()');go('[data-act="branch:0"]')
 page.locator('#map').screenshot(path='Panel-2126.png')
 print('Tour, panel, source notes, map exports passed. Errors:',errors)
 assert not errors
 b.close()
