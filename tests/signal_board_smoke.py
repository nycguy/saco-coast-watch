#!/usr/bin/env python3
"""Desktop/mobile browser smoke for the nonproduction Signal Board candidate."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_runtime import launch_configured_browser
from tide_outlook_smoke import install_noaa_fixture

BASE=os.environ.get('SACOCAST_SMOKE_URL','http://127.0.0.1:8765/').rstrip('/')+'/'
OUT=Path(os.environ.get('SACOCAST_SIGNAL_BOARD_SCREENSHOT_DIR','docs/intelligence/evidence'))

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as playwright:
        browser=launch_configured_browser(playwright,'signal-board-candidate')
        for width in (1440,390,375,320):
            page=browser.new_page(viewport={'width':width,'height':900},has_touch=width<500,is_mobile=width<500)
            install_noaa_fixture(page)
            page.goto(BASE,wait_until='domcontentloaded',timeout=30000)
            page.wait_for_function("state.lastFetched.model && state.briefing && document.querySelector('#signalBoard')",timeout=20000)
            page.evaluate("""()=>{
              const at=Date.now();
              state.briefing.generated_at=new Date(at-5*60000).toISOString();
              state.briefing.current_snapshot={snapshot_at:new Date(at-5*60000).toISOString(),water:{latest_observed_ft:10.5,latest_observed_at:new Date(at-5*60000).toISOString()}};
              state.briefing.forecast_change_24h={comparison:{baseline_at:new Date(at-24*3600000+10*60000).toISOString(),previous_peak_ft:10.1,current_peak_ft:11.2}};
              state.obs=[{t:at-2*60000,v:10.5}];
              state.alerts=[];
              state.errors.alerts=null;
              state.errors.model=null;
              state.lastFetched.alerts=at;
              renderSignalBoard();
            }""")
            page.wait_for_function("document.querySelector('#signalBoardState').textContent==='SUPPORTED'",timeout=5000)
            assert page.locator('#signalBoardConclusion').inner_text()
            assert page.locator('#signalBoardDrivers li').count()>=2
            assert page.locator('#signalBoardSources li').count()==7
            assert page.locator('#signalBoardState').get_attribute('aria-live')=='polite'
            assert page.locator('#signalBoardAlerts').get_attribute('aria-live')=='polite'
            assert 'Unknown is not an all-clear' not in page.locator('#signalBoardConclusion').inner_text()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'), 'Signal Board overflows viewport'
            page.evaluate("""()=>{
              state.obs=[{t:'not-a-time',v:10.5}];
              state.errors.observed=null;
              renderSignalBoard();
            }""")
            page.wait_for_function("document.querySelector('#signalBoardState').textContent==='LIMITED DATA'",timeout=5000)
            assert 'limited data' in page.locator('#signalBoardConclusion').inner_text().lower()
            assert 'Malformed' in page.locator('#signalBoardCurrent').inner_text(), page.locator('#signalBoardCurrent').inner_text()
            page.evaluate("""(at)=>{
              state.obs=[{t:at-2*60000,v:10.5}];
              state.errors.observed=null;
              renderSignalBoard();
            }""", page.evaluate('Date.now()'))
            page.wait_for_function("document.querySelector('#signalBoardState').textContent==='SUPPORTED'",timeout=5000)
            page.evaluate("""()=>{
              window.__signalBoardModelFixture=state.model;
              state.model=[];
              state.errors.model='fixture HTTP 503';
              renderSignalBoard();
            }""")
            page.wait_for_function("document.querySelector('#signalBoardState').textContent==='LIMITED DATA'",timeout=5000)
            assert 'Unavailable' in page.locator('#signalBoardNext24').inner_text()
            assert 'Unavailable' in page.locator('#signalBoardNext72').inner_text()
            page.evaluate("""()=>{
              state.model=window.__signalBoardModelFixture;
              state.errors.model=null;
              renderSignalBoard();
            }""")
            page.wait_for_function("document.querySelector('#signalBoardState').textContent==='SUPPORTED'",timeout=5000)
            summary=page.locator('.signal-board-evidence summary')
            summary.focus()
            page.keyboard.press('Enter')
            assert page.locator('.signal-board-evidence').get_attribute('open') is not None
            assert page.locator('#signalBoardNotes').is_visible()
            assert page.locator('#signalBoardQuality li').count()==6
            assert page.locator('#signalBoardProvenance li').count()==5
            assert page.locator('#signalBoardProvenance time').count()==7
            assert page.locator('#signalBoardProvenance time').first.get_attribute('datetime').endswith('Z')
            assert 'Evaluation anchor' in page.locator('#signalBoardProvenance').inner_text()
            assert 'Next 24h window' in page.locator('#signalBoardProvenance').inner_text()
            if width in (1440,390):
                path=OUT/f'signal-board-{width}.png'
                page.screenshot(path=str(path),full_page=True,animations='disabled')
                print(f'PASS Signal Board browser viewport {width}px -> {path}',flush=True)
            else:
                print(f'PASS Signal Board browser viewport {width}px',flush=True)
        browser.close()

if __name__=='__main__':
    main()
