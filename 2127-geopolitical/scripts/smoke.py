from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
 errors=[]
 page.on('pageerror',lambda e: (print(e),errors.append(str(e))))
 page.on('console',lambda e: print(e.type,e.text[:180]) if e.type=='error' else None)
 page.goto(Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').absolute().as_uri())
 page.wait_for_timeout(1600)
 print(page.locator('#panel').inner_text()[:430])
 page.screenshot(path='.tools/start.png')
 page.set_default_timeout(2800)
 def click(sel):page.locator(sel).first.click()
 def shot(n):page.wait_for_timeout(180);page.screenshot(path='.tools/'+n+'.png')
 assert page.locator('#year').inner_text()
 click('#layers');click('[data-act="layer:1"]');shot('pop')
 click('#prev');assert page.inner_text('#year')=='2114'
 click('[data-act="year:0"]');assert page.inner_text('#year')=='2026'
 click('#play');page.wait_for_timeout(850);click('#play');print(page.inner_text('#year'));assert int(page.inner_text('#year'))>2026
 click('[data-act="year:100"]');click('#scenario');click('[data-act="branch:0"]')
 click('#search');page.fill('#search','India');page.keyboard.press('Enter');assert 'India' in page.inner_text('#panel')
 click('[data-act=detail]');shot('detail');click('#close')
 click('#forecasts');click('[data-act="show:rank"]');page.select_option('#rankby','5');assert 'Defense' in page.inner_text('#content') or 'GDP' in page.inner_text('#content')
 click('#close');click('#methods');click('[data-act=findings]');assert '9.822 billion' in page.inner_text('#content');click('#close')
 click('#forecasts');click('#content [data-act="event:16"]');assert '49.44–53.56%' in page.inner_text('#panel');click('[data-act=world]')
 click('#edit');page.select_option('#origin','CAN');page.fill('#stateName','Test Dominion');click('[data-act=apply]');assert 'Test Dominion' in page.inner_text('#panel')
 click('[data-act=undo]');click('#edit');click('#atlas');click('#layers');click('[data-act="layer:0"]')
 click('#scenario');click('[data-act="branch:1"]')
 page.set_viewport_size({'width':390,'height':844});shot('phone')
 print('overflow',page.evaluate('document.documentElement.scrollWidth'));print('errors',errors);assert not errors
 b.close()
