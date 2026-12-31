"""Deduplicate primary/backup requests using committed publication time, not CDN state."""
import datetime as dt
import json
import os
import re
import subprocess

def due(event, published_at, now):
    if event in ('push','workflow_dispatch'):
        return True
    stamp=dt.datetime.fromisoformat(published_at.replace('Z','+00:00'))
    age=(now-stamp).total_seconds()
    return age<0 or age>=480

def deploys_application(event, changed_paths=None):
    if event == 'workflow_dispatch':
        return True
    if event != 'push':
        return False
    if changed_paths is None:
        return True  # Unknown diff: fail safe by validating/deploying the application.
    folders = ('js/','css/','eastcast/','ui-prototype/','prototypes/inundation-explorer/')
    files = {'index.html','push-sw.js','manifest.webmanifest','alerts-privacy.html','alerts-terms.html','scripts/refresh_due.py'}
    return any(path.startswith(folders) or path in files or ('/' not in path and path.endswith(('.png','.svg','.ico','.html','.webmanifest'))) for path in changed_paths)


def push_paths():
    try:
        with open(os.environ['GITHUB_EVENT_PATH']) as event_file:
            before = json.load(event_file).get('before','')
        if not re.fullmatch('[0-9a-f]{40}',before) or before == '0'*40:
            return None
        subprocess.run(['git','fetch','--depth=1','--quiet','origin',before],check=True)
        return subprocess.check_output(['git','diff','--name-only',before,'HEAD'],text=True).splitlines()
    except (OSError, KeyError, subprocess.CalledProcessError, ValueError):
        return None


if __name__=='__main__':
    manifest=json.load(open('/tmp/last-publication.json'))
    event=os.environ['EVENT']
    result=due(event,manifest['published_at'],dt.datetime.now(dt.timezone.utc))
    deploy=deploys_application(event,push_paths() if event=='push' else None)
    with open(os.environ['GITHUB_OUTPUT'],'a') as output:
        output.write('refresh='+str(result).lower()+'\n')
        output.write('deploy='+str(deploy).lower()+'\n')
