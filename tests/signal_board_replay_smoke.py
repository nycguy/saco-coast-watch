#!/usr/bin/env python3
"""Replay the Signal Board fixture matrix inside the assembled browser artifact."""
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser
from tide_outlook_smoke import install_noaa_fixture

BASE=os.environ.get('SACOCAST_SMOKE_URL','http://127.0.0.1:8765/').rstrip('/')+'/'
FIXTURE=Path(__file__).with_name('fixtures')/'signal_board_replay.json'
EVIDENCE_DIR=Path(os.environ.get('SACOCAST_REPLAY_EVIDENCE_DIR',str(Path(__file__).parents[1]/'docs/intelligence/evidence/replay')))
EVIDENCE_SCENARIOS={'supported-baseline','model-transport-failure','contradictory-model'}

def merge(base,override):
    if not isinstance(base,dict) or not isinstance(override,dict):
        return override
    result=dict(base)
    for key,value in override.items():
        result[key]=merge(result[key],value) if isinstance(value,dict) and isinstance(result.get(key),dict) else value
    return result

def main():
    fixture=json.loads(FIXTURE.read_text())
    scenarios=fixture['scenarios']
    with sync_playwright() as playwright:
        browser=launch_configured_browser(playwright,'signal-board-replay')
        page=browser.new_page(viewport={'width':390,'height':900},has_touch=True,is_mobile=True)
        install_noaa_fixture(page)
        page.goto(BASE,wait_until='domcontentloaded',timeout=30000)
        page.wait_for_function("state.lastFetched.model && state.briefing && document.querySelector('#signalBoard')",timeout=20000)
        for scenario in scenarios:
            data=merge(fixture['base'],scenario.get('input',{}))
            data['at']=scenario['at']
            page.evaluate("""({data})=>{
              state.briefing=data.briefing||{};
              state.lastKnownGood=data.lastKnownGood||null;
              state.obs=data.observations||[];
              state.model=data.forecast||[];
              state.pred=data.tide||[];
              state.alerts=data.alerts||[];
              state.errors={...(state.errors||{}),observed:data.observationError||null,predicted:data.tideError||null,model:data.modelError||null,alerts:data.alertError||null};
              state.briefingError=data.briefingError||null;
              state.lastFetched={...(state.lastFetched||{}),alerts:data.alertsFetched?Date.now():null};
              renderSignalBoard(Date.parse(data.at),data.deliveryMode||null);
            }""",{'data':data})
            page.evaluate("document.querySelector('.signal-board-evidence').open=false")
            expected=scenario['expect']
            state=page.locator('#signalBoardState').inner_text()
            assert state==expected['state'],(scenario['id'],state,expected['state'])
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),scenario['id']
            provenance_time_count=page.locator('#signalBoardProvenance time').count()
            assert provenance_time_count==scenario.get('browser_expect',{}).get('provenanceTimeCount',7),(scenario['id'],provenance_time_count)
            page.locator('.signal-board-evidence summary').focus()
            page.keyboard.press('Enter')
            assert page.locator('#signalBoardQuality li').count()==6,scenario['id']
            if scenario['id'] in EVIDENCE_SCENARIOS:
                EVIDENCE_DIR.mkdir(parents=True,exist_ok=True)
                page.locator('#signalBoard').screenshot(path=str(EVIDENCE_DIR/f"{scenario['id']}-mobile.png"))
            page.keyboard.press('Escape')
            print(f"PASS replay {scenario['id']}",flush=True)
        browser.close()
    print(f"Signal Board browser replay: {len(scenarios)} scenarios passed",flush=True)

if __name__=='__main__':
    main()
