"""Conservative reliability summary: missing opportunities remain in denominators."""
import datetime as dt
import math

def assess(entries, now, interval=600):
    current=[e for e in entries if e.get('protocol')=='authoritative-ref-v2']
    if not current:
        return {'status':'pending','reason':'No post-release samples'}
    start=dt.datetime.fromisoformat(current[0]['checked_at'].replace('Z','+00:00'))
    elapsed=(now-start).total_seconds()
    expected=max(1,math.floor(elapsed/interval)+1)
    slots={math.floor((dt.datetime.fromisoformat(e['checked_at'].replace('Z','+00:00'))-start).total_seconds()/interval) for e in current if e['status']=='healthy' and e.get('integrity_verified')}
    success=len(slots);coverage=min(1,success/expected)
    publications=sorted({e.get('manifest',{}).get('published_at') for e in current if e.get('manifest',{}).get('published_at')})
    stamps=[dt.datetime.fromisoformat(value.replace('Z','+00:00')) for value in publications]
    gaps=[(b-a).total_seconds()/60 for a,b in zip(stamps,stamps[1:])]
    consecutive=0
    for entry in reversed(current):
        if entry['status']=='healthy':break
        consecutive+=1
    failures=sum(e['status']!='healthy' for e in current)
    return {'status':'collecting' if elapsed<72*3600 else 'review_required',
            'started_at':current[0]['checked_at'],'elapsed_hours':round(elapsed/3600,2),
            'expected_10_minute_opportunities':expected,'verified_healthy_slots':success,
            'missing_or_unhealthy_slots':max(0,expected-success),'observed_delivery_success_fraction':coverage,
            'longest_observed_publication_interval_minutes':max(gaps,default=None),'consecutive_failed_samples':consecutive,'failed_samples':failures,'automatic_acceptance':False,
            'limitations':['User-device LKG usage is local only; no subscriber telemetry collected.',
                          'Workflow run success and cancellations must be reviewed alongside delivery slots.',
                          'A slot with no observation is not counted as successful.']}
