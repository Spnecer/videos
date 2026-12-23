from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(viewport={'width':1420,'height':920});p.on('pageerror',lambda e: print('ERR',e,flush=True));p.on("console",lambda x:print(x.text[:190],flush=True) if x.type=='error' else None)
 p.goto((Path(os.environ['D'])/'live.html').as_uri())
 p.wait_for_function('window.loaded||document.querySelector("#error").textContent.length',timeout=20000)
 print(p.evaluate('[window.loaded,document.querySelector("#error").textContent]'),flush=True)
 p.wait_for_timeout(1200)
 p.screenshot(path='/tmp/live.png')
 p.keyboard.down('w');p.wait_for_timeout(450);p.keyboard.up('w');assert 'on' not in p.locator('#follow').get_attribute('class');p.click('#follow')
 p.click('#play');p.wait_for_timeout(700)
 p.mouse.move(400,430);p.mouse.down();p.mouse.move(635,490,steps=6);p.mouse.up();p.mouse.wheel(0,-100)
 print('orbit',p.evaluate('[document.querySelector("#follow").className,document.querySelector("video").currentTime]'),flush=True)
 p.select_option('#chap','5');p.wait_for_timeout(600);p.click("button[data-view=Posts]");p.wait_for_timeout(1200);p.screenshot(path='/tmp/posts.png')
 p.click('#swap');p.wait_for_timeout(700)
 print('swap',p.evaluate('[document.querySelector("video").paused,document.querySelector("video").currentTime]'),flush=True)
 p.click('#swap');p.click('#follow');p.click('#cc');p.select_option('#chap','3');p.wait_for_timeout(1000)
 print(p.evaluate('[document.querySelector("#caption").textContent,document.querySelector("video").paused]'),flush=True)
 p.screenshot(path='/tmp/radio.png')
 b.close()
