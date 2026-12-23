from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page()
 p.on('pageerror',lambda e: print(e))
 p.goto((Path(os.environ['D'])/'index.html').as_uri())
 p.wait_for_function('v.readyState>=1',timeout=15000)
 print(p.evaluate('[v.duration,v.videoWidth,btn.length,track.cues.length,v.textTracks.length]'))
 p.locator('button').nth(5).click()
 p.wait_for_timeout(1200)
 print(p.evaluate('[v.currentTime,v.paused,v.error]'))
 print(p.evaluate("()=>{$('band').value=400;plot();return [$('res').value,$('cap').value]}"))
 b.close()
