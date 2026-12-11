import functools,http.server,json,pathlib,threading,sys
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parents[1]/'tests'))
from browser_runtime import launch_configured_browser
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT/'prototype'))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
rows=[]
try:
 with sync_playwright() as p:
  b=launch_configured_browser(p,'next-generation-prototype')
  for width in [320,390,430,1366]:
   page=b.new_page(viewport={'width':width,'height':844},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(f'http://127.0.0.1:{server.server_port}/')
   for i in range(10):
    page.select_option('#scenario',index=i);assert page.locator('#status').inner_text()
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'),(width,i)
   page.select_option('#scenario',index=0);page.click('#tableToggle');assert page.locator('#table').is_visible()
   page.locator('#cursor').focus();page.keyboard.press('ArrowRight');assert page.locator('#cursor').input_value()=='1'
   page.click('[data-view=History]');page.fill('#search','January 13');assert page.locator('#events article').count()==1
   page.click('[data-view=Alerts]');page.click('[type=submit]');assert 'No Production' in page.locator('#saved').inner_text()
   page.select_option('#location',label='Pine Point');assert 'No validated local' in page.locator('#profile').inner_text()
   page.select_option('#scenario',index=0)
   page.screenshot(path=str(ROOT/f'evidence/prototype-{width}.png'),full_page=True)
   assert not errors,errors
   rows.append({'width':width,'ten_scenarios':True,'overflow':False,'table':True,'keyboard_slider':True,'history_filter':True,'demo_preferences':True,'page_errors':errors,'browser':b.version})
   page.close()
  b.close()
finally:server.shutdown()
(ROOT/'evidence/prototype-smoke.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
