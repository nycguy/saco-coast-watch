"""Executable research acceptance checks; not a production schema library."""
import datetime as dt,math,urllib.parse
VARIABLES={'water_level':('ft','MLLW'),'tide':('ft','MLLW'),'significant_wave_height':('m',None),'discharge':('ft3/s',None),'gage_height':('ft','station_gage_datum')}
def timestamp(s):
 if not isinstance(s,str):raise ValueError('timestamp missing')
 t=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
 if t.tzinfo is None:raise ValueError('timezone absent')
 return t

def measurement(r,now):
 if r['status']=='available':
  if isinstance(r['value'],bool) or not isinstance(r['value'],(float,int)) or not math.isfinite(r['value']):raise ValueError('missing/nonfinite value')
  if r['valid_at'] is None:raise ValueError('valid time absent')
 else:
  if not r.get('reason'):raise ValueError('status reason required')
 if r['variable'] in VARIABLES and (r['unit'],r['vertical_datum'])!=VARIABLES[r['variable']]:raise ValueError('unit/datum identity')
 if r['status']=='available' and r['kind']=='official_forecast' and r['issued_at'] is None:raise ValueError('forecast issue absent')
 if r['kind']=='observation' and r['valid_at'] is not None and timestamp(r['valid_at'])>timestamp(now)+dt.timedelta(minutes=5):raise ValueError('future observation')
 if not r['geographic_id']:raise ValueError('geography absent')
 return r

def safe_next(url):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or u.hostname!='api.waterdata.usgs.gov' or not u.path.startswith('/ogcapi/'):raise ValueError('untrusted pagination link')
 return url

def fixed_lead_pairs(runs,observations,lead_hours,cohort_start,cohort_end):
 # Exact lead only. Tolerance must be an explicit future policy, not hidden selection.
 out=[];obs={o['valid_at']:o for o in observations}
 for run in runs:
  issue=timestamp(run['issued_at'])
  for p in run['points']:
   valid=timestamp(p['valid_at'])
   if not timestamp(cohort_start)<=valid<timestamp(cohort_end) or (valid-issue).total_seconds()!=lead_hours*3600:continue
   if timestamp(run['first_captured_at'])>valid or run['capture_kind']!='realtime':continue
   o=obs.get(p['valid_at'])
   if not o or o.get('status')!='available' or any(run[k]!=o[k] for k in ['variable','geographic_id','unit','vertical_datum']):continue
   if p['value'] is None or o['value'] is None:continue
   if not all(isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in [p['value'],o['value']]):continue
   out.append({'product_id':run['product_id'],'run_id':run['run_id'],'valid_at':p['valid_at'],'issued_at':run['issued_at'],'forecast':p['value'],'observed':o['value'],'lead_hours':lead_hours})
 # One forecast for each predeclared issue/valid identity, avoiding duplicate capture weighting.
 return list({(r['product_id'],r['run_id'],r['issued_at'],r['valid_at']):r for r in out}.values())
