"""Read-only production interactions; no enrollment/save/test/disable sends."""
import pathlib,json,sys
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P.parents[1]/'tests'))
from browser_runtime import launch_configured_browser
rows=[]
with sync_playwright() as p:
 b=launch_configured_browser(p,'completion-live-read-only')
 for width in [375,768,1440]:
  for route in ['', 'eastcast/']:
   c=b.new_context(viewport={'width':width,'height':900},reduced_motion='reduce',accept_downloads=True);page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('https://nycguy.github.io/saco-coast-watch/'+route,wait_until='domcontentloaded',timeout=60000);page.wait_for_timeout(6000)
   out={'width':width,'route':route,'default_overflow':page.evaluate('document.documentElement.scrollWidth>innerWidth'),'controls':page.locator('button,input,select,summary').evaluate_all('(els)=>els.map(e=>({tag:e.tagName,id:e.id,text:e.getAttribute("aria-label")||e.innerText||e.name,type:e.type,visible:!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length)}))'),'page_errors':errors}
   if not route:
    page.locator('#alertsButton').click();out['alert_dialog_visible']=page.locator('#alertsDialog').is_visible();out['alert_settings_text']=page.locator('#alertsDialog').inner_text();page.keyboard.press('Escape');out['dialog_closed_escape']=not page.locator('#alertsDialog').is_visible();out['focus_after_escape']=page.evaluate('document.activeElement.id')
    page.locator('#briefOpen').click();out['briefing_open']=page.locator('#briefModalTitle').is_visible();page.locator('#briefClose').click()
    out['chart_ranges']=[]
    for days in ['1','3','7','14','30']:
     page.locator('[data-days="'+days+'"]').click();out['chart_ranges'].append({'days':days,'pressed':page.locator('[data-days="'+days+'"]').get_attribute('aria-pressed')})
    page.locator('details').evaluate_all('(els)=>els.forEach(e=>e.open=true)');out['expanded_overflow']=page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.get_by_role('button',name='Abellona Inn',exact=True).click();out['abellona_selected']=page.locator('[data-camera="abellona-camera"]').get_attribute('aria-pressed');page.get_by_role('button',name='Ferry Beach',exact=True).click()
   page.screenshot(path=str(P/f'evidence/completion/live-{route and "eastcast" or "sacocast"}-{width}.png'),full_page=True)
   c.set_offline(True);out['offline_label_text']=page.locator('body').inner_text()[-1500:];out['offline_scope']='Already loaded page; no offline reload claim for production';rows.append(out);c.close()
 b.close()
(P/'evidence/completion/production-interactions.json').write_text(json.dumps(rows,indent=2)+'\n');print('captured',len(rows))
