"""Research calculations, never local flood forecasts. Standard library only."""
import datetime as dt, json, math, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]; SOURCES=ROOT/'evidence/sources'
sys.path.insert(0,str(ROOT.parents[1]/'scripts'))
from fetch_wave_runup import parse_product

def onshore(speed,from_degrees,seaward_normal):
 if any(v is None or not math.isfinite(v) for v in [speed,from_degrees,seaward_normal]) or speed<0: return None
 return speed*math.cos(math.radians(from_degrees-seaward_normal))

def wave_power(hs,energy_period):
 """Deep-water flux W/m. Requires energy period Te, not dominant period Tp."""
 if any(v is None or not math.isfinite(v) for v in [hs,energy_period]) or hs<0 or energy_period<=0:return None
 return 1025*9.80665**2/(64*math.pi)*hs**2*energy_period

def metrics(pairs):
 if not pairs:return {'n':0,'mae':None,'rmse':None,'bias':None}
 errors=[f-o for f,o in pairs]
 return {'n':len(errors),'mae':sum(map(abs,errors))/len(errors),'rmse':math.sqrt(sum(e*e for e in errors)/len(errors)),'bias':sum(errors)/len(errors)}

def compare_contract(f,o):
 keys=['station','datum','units','variable']
 if any(f.get(k) is None or f.get(k)!=o.get(k) for k in keys): raise ValueError('incompatible identity, units or datum')
 if not f.get('issued_at') or not f.get('valid_at'):raise ValueError('missing issuance or valid time')
 issue=dt.datetime.fromisoformat(f['issued_at'].replace('Z','+00:00'));valid=dt.datetime.fromisoformat(f['valid_at'].replace('Z','+00:00'))
 if issue>=valid:raise ValueError('not an advance forecast')
 return (valid-issue).total_seconds()/3600

def attention(elevated_water,onshore_wind,official=False):
 # Experimental coincidence, not calibrated risk; null is never false/all-clear.
 if official:return 'Official Hazard Period'
 if elevated_water is None or onshore_wind is None:return 'Insufficient Data'
 if elevated_water and onshore_wind:return 'Additional Attention'
 if elevated_water or onshore_wind:return 'Elevated Conditions'
 return 'Routine Inputs'

def main():
 r={}
 camp=parse_product(json.loads((SOURCES/'camp_ellis_rr9.body').read_text()))
 r['camp_ellis']={'issued_at':camp['source']['issued_at'],'n':len(camp['series']),'peak':camp['summary'],'limitations':camp['measurement']['limitations']}
 (ROOT/'evidence/camp-ellis-normalized.json').write_text(json.dumps(camp,indent=2)+'\n')
 raw=json.loads((SOURCES/'portland_ofs.body').read_text())['data']
 r['ofs_test']={'n':len(raw),'first':raw[0]['t'],'last':raw[-1]['t'],'finding':'date=recent returned retrospective/model-nowcast values, not a future forecast contract; excluded from forecast skill'}
 for name in ['historical_20240110','historical_20240113']:
  d=json.loads((SOURCES/(name+'.body')).read_text());a=[x for x in d.get('data',[]) if x.get('v') and x['v']!=''];peak=max(a,key=lambda x:float(x['v'])) if a else None
  r[name]={'resolution':'hourly; NOT six-minute event peak','n':len(a),'sample_peak':peak}
 h=json.loads((SOURCES/'history.body').read_text());r['verification']={'snapshots':len(h['snapshots']),'backfill_model_archive':h['backfill']['model_archive']['summary'],'eligible_point_forecast_pairs':0,'metrics':{str(lead):metrics([]) for lead in [6,12,24,48,72]},'finding':'Current retained realtime snapshots summarize peaks/high tides; they are not complete run-specific issued point series. Archive summary reports 27 reconstructed cycles but supplies no eligible point pairs in this response. No forecast skill estimate is justified.'}
 # Quantify existing fixed high-tide windows WITHOUT combining wave height with water.
 tides=h['snapshots'][-1]['water'].get('high_tides',[])
 r['timeline_high_tides']=tides
 r['wave_example']={'hs_m':0.4,'dominant_period_s':8,'energy_period_s':None,'energy_flux_w_m':wave_power(.4,None),'reason':'Dominant period is not energy period; no measured flux result.'}
 r['onshore_unit_examples']={'toward_shore':onshore(10,90,90),'alongshore':onshore(10,180,90),'offshore':onshore(10,270,90),'location_status':'No shoreline-normal estimates validated; unit examples only'}
 (ROOT/'evidence/science-results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__': main()
