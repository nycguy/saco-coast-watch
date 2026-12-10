"""Deduplicate primary/backup requests using committed publication time, not CDN state."""
import datetime as dt
import json
import os

def due(event, published_at, now):
    if event in ('push','workflow_dispatch'):
        return True
    stamp=dt.datetime.fromisoformat(published_at.replace('Z','+00:00'))
    age=(now-stamp).total_seconds()
    return age<0 or age>=480

if __name__=='__main__':
    manifest=json.load(open('/tmp/last-publication.json'))
    result=due(os.environ['EVENT'],manifest['published_at'],dt.datetime.now(dt.timezone.utc))
    with open(os.environ['GITHUB_OUTPUT'],'a') as output:
        output.write('refresh='+str(result).lower()+'\n')
