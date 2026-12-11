"""Read-only deployed page audit. Does not enroll, send tests, or change preferences."""
import json, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]/'tests'))
from browser_runtime import launch_configured_browser
from playwright.sync_api import sync_playwright
out=pathlib.Path(__file__).resolve().parents[1]/'evidence/browser';out.mkdir(parents=True,exist_ok=True)
results=[]
with sync_playwright() as p:
 browser=launch_configured_browser(p,'next-generation-read-only')
 for width in [390,1366]:
  for view in ['', 'eastcast/']:
   page=browser.new_page(viewport={'width':width,'height':844},device_scale_factor=1)
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('https://nycguy.github.io/saco-coast-watch/'+view,wait_until='domcontentloaded',timeout=60000)
   page.wait_for_timeout(15000)
   name=('eastcast' if view else 'sacocast')+'-'+str(width)
   page.screenshot(path=str(out/(name+'.png')),full_page=True)
   (out/(name+'.txt')).write_text(page.locator('body').inner_text())
   row={'view':view,'width':width,'browser':browser.version,'horizontal_overflow':page.evaluate('document.documentElement.scrollWidth > innerWidth'),'headings':page.locator('h1,h2,h3,h4').all_text_contents(),'details':page.locator('details summary').all_text_contents(),'page_errors':errors}
   if not view:
    for summary in page.locator('details summary').all():
     try:summary.click(timeout=1500)
     except Exception:pass
    page.screenshot(path=str(out/(name+'-expanded.png')),full_page=True)
    (out/(name+'-expanded.txt')).write_text(page.locator('body').inner_text())
   results.append(row);page.close()
 browser.close()
(out/'results.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
