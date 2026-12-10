"""Read-only production service probes; never touches a notification endpoint."""
import json
import urllib.request

APP='https://nycguy.github.io/saco-coast-watch/'
WORKER='https://saco-coastal-alerts.mikewiley-nyc.workers.dev/health'

def probe():
    result={}
    for name,url in [('application',APP),('worker',WORKER)]:
        try:
            with urllib.request.urlopen(url,timeout=15) as response:
                body=response.read()
                value={'available':response.status==200}
                if name=='worker':
                    health=json.loads(body)
                    value.update(configuration_ready=health.get('configurationReady'),cron=health.get('cron'))
                    value['available']=value['available'] and health.get('configurationReady') is True
                else:
                    value['available']=value['available'] and b'SacoCast' in body
                    value['release_available']=b'20261210-atomic-publication-1' in body
                result[name]=value
        except Exception as error:
            result[name]={'available':False,'error':type(error).__name__}
    return result
