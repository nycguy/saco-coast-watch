"""Read completed, failed, cancelled and pending refresh opportunities without exclusions."""
import collections
import json
import math
import os
import urllib.parse
import urllib.request

def collect(start):
    repo=os.environ['GITHUB_REPOSITORY']
    counts=collections.Counter(); events=collections.Counter(); slots=set(); successes=set(); rows=[]
    import datetime as dt
    epoch=dt.datetime.fromisoformat(start.replace('Z','+00:00'))
    first_slot=math.ceil(epoch.timestamp()/600)
    partial=0
    for page in range(1,11):
        query=urllib.parse.urlencode({'per_page':100,'page':page,'created':'>='+start})
        url=f'https://api.github.com/repos/{repo}/actions/workflows/update-wind-and-publish.yml/runs?{query}'
        request=urllib.request.Request(url,headers={'Accept':'application/vnd.github+json','Authorization':'Bearer '+os.environ['GH_TOKEN']})
        with urllib.request.urlopen(request,timeout=20) as response: result=json.load(response)
        runs=result.get('workflow_runs',[])
        for run in runs:
            state=run.get('conclusion') or run['status'];counts[state]+=1;events[run['event']]+=1
            timestamp=dt.datetime.fromisoformat(run['created_at'].replace('Z','+00:00'))
            slot=math.floor(timestamp.timestamp()/600)
            if slot>=first_slot:
                slots.add(slot)
                if state=='success':successes.add(slot)
            else:
                partial+=1
            rows.append({'id':run['id'],'created_at':run['created_at'],'conclusion':state,'event':run['event'],'head_sha':run['head_sha']})
        if len(runs)<100:break
    return {'since':start,'slot_basis':'utc_cron_targets_v2','initial_partial_window_runs':partial,'conclusions':dict(counts),'events':dict(events),'observed_slots':len(slots),'successful_run_slots':len(successes),'runs':rows,'truncated':len(runs)==100 and page==10}
