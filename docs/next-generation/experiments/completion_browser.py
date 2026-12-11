import functools,http.server,json,pathlib,threading,sys,time
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P.parents[1]/'tests'))
from browser_runtime import launch_configured_browser
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(P/'prototype')));threading.Thread(target=server.serve_forever,daemon=True).start();rows=[]
try:
 with sync_playwright() as p:
  b=launch_configured_browser(p,'completion-prototype')
  for width in [320,375,390,430,768,1440]:
   for layout in ['tasks','sections']:
    context=b.new_context(viewport={'width':width,'height':900},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));start=time.monotonic();page.goto(f'http://127.0.0.1:{server.server_port}/?layout={layout}')
    page.locator('#reviewControls').evaluate('e=>e.open=true')
    for i in range(page.locator('#scenario option').count()):
     page.select_option('#scenario',index=i);assert page.locator('#status').inner_text();assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'),(width,layout,i)
    page.select_option('#scenario',index=0);page.click('#tableToggle');assert page.locator('#table').is_visible();page.click('#tableToggle')
    page.locator('#cursor').focus();page.keyboard.press('ArrowRight');assert page.locator('#cursor').input_value()=='1'
    page.click('[data-view=History]');page.fill('#search','January 13');assert page.locator('#events article').count()==1
    page.click('[data-view=Alerts]');page.click('[type=submit]');assert 'No Production' in page.locator('#saved').inner_text()
    page.click('[data-view=Location]');assert page.locator('#shorelineMap polyline').count()>0
    # 200% font-size stress, not a claim of physical zoom or screen-reader testing.
    page.add_style_tag(content='body{font-size:34px}');assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'),(width,layout,'enlarged')
    page.reload();page.wait_for_function('navigator.serviceWorker.controller !== null');context.set_offline(True);page.reload();assert 'Offline' in page.locator('#connection').inner_text();context.set_offline(False)
    page.click('[data-view=Outlook]');page.locator('#reviewControls').evaluate('e=>e.open=false');page.screenshot(path=str(P/f'evidence/completion/prototype-{layout}-{width}.png'),full_page=True)
    # HTML accessibility semantics are inspected separately from visual rendering.
    semantic={'unlabelled_inputs':page.locator('input,select').evaluate_all('(els)=>els.filter(e=>!(e.labels?.length||e.getAttribute("aria-label"))).length'),'main':page.locator('main').count(),'chart_title':page.locator('#chart title').count(),'motion':page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')}
    assert semantic['unlabelled_inputs']==0,semantic
    assert not errors,errors;rows.append({'width':width,'layout':layout,'scenarios':17,'overflow':False,'font_200_percent':True,'offline_reload':True,'keyboard_slider':True,'history_filter':True,'semantics':semantic,'elapsed_s':round(time.monotonic()-start,2),'page_errors':errors,'browser':b.version});context.close()
  b.close()
finally:server.shutdown()
(P/'evidence/completion/prototype-browser-results.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))
