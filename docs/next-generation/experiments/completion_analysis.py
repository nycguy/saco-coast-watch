"""Deterministic second-cohort semantic validation and privacy minimization."""
import json,pathlib,math,datetime,re,hashlib,csv
P=pathlib.Path(__file__).resolve().parents[1];E=P/'evidence/completion';O=P/'completion'
def load(k):return json.loads((E/(k+'.body')).read_text())
def sanitize():
 for name in ['healthy_sample','maine_shorelines','healthy_item','advisory_item']:
  f=E/(name+'.body')
  if not f.exists():continue
  d=json.loads(f.read_text())
  def walk(v):
   if isinstance(v,dict):return {k:walk(x) for k,x in v.items() if not any(w in k.lower() for w in ['contact','owner','author','thumbnail','accessinformation'])}
   if isinstance(v,list):return [walk(x) for x in v]
   return v
  b=(json.dumps(walk(d),indent=2)+'\n').encode();m=loadmeta(name)
  if b!=f.read_bytes():
   m.setdefault('original_response_sha256',m['sha256']);m['sha256']=hashlib.sha256(b).hexdigest();m['retained_bytes']=len(b);m['redaction']='Personal contact/owner/author fields removed; scientific/source fields retained';f.write_bytes(b);(E/(name+'.meta.json')).write_text(json.dumps(m,indent=2)+'\n')
def loadmeta(k):return json.loads((E/(k+'.meta.json')).read_text())
def main():
 sanitize();results={}
 a,b=load('usgs_small'),load('usgs_page2');ids=lambda d:{r['id'] for r in d['features']}
 assert not ids(a)&ids(b);assert not load('usgs_empty')['features'];assert loadmeta('usgs_invalid')['status']==400
 for d in [a,b]:
  assert all(f['properties']['monitoring_location_id']=='USGS-01066000' for f in d['features'])
  assert all('2026-12-10' in f['properties']['time'] for f in d['features'])
 n=load('nwps_cornish');results['river']={'pagination_disjoint':True,'bounded_pages':2,'empty_query':True,'malformed_query_400':True,'gage_id':n['lid'],'station_name':n['name'],'datum':n['datums']['vertical']['value'],'inundation':n['inundation'],'official_forecast_status':n['status']['forecast'],'finding':'NWPS advertises routine forecasts but actual forecast is sentinel/not current: display unavailable, never -999.'}
 for year in ['2007','2018','2022']:
  d=load('coops_'+year);v=[x for x in d.get('data',[]) if x.get('v') not in [None,''] and float(x['v'])<99]
  results['coops_'+year]={'n':len(v),'start':v[0]['t'] if v else None,'end':v[-1]['t'] if v else None,'peak':max(v,key=lambda x:float(x['v'])) if v else None,'meaning':'Portland six-minute window maximum, not Saco impact; fixed requested dates; retain QA flags'}
 results['waves']={}
 for k in ['nws_offshore_grid','nws_adjacent_grid']:
  d=load(k);results['waves'][k]={'url':loadmeta(k)['url'],'polygon':d['geometry'],'updated':d['properties'].get('updateTime'),'fields':{v:{'n':len(d['properties'].get(v,{}).get('values',[])),'unit':d['properties'].get(v,{}).get('uom')} for v in ['waveHeight','wavePeriod','wavePeriod2','waveDirection','primarySwellHeight','secondarySwellHeight']}}
 beach=load('healthy_sample');sites=load('healthy_sites');rows=[]
 for f in beach['features']:
  r=f['properties'];name=r['Beach_Management_Area']
  if name in ['FERRY BEACH (SACO)','KINNEY SHORES','BAY VIEW','OOB - OCEAN PARK','OOB - CENTRAL','OOB - NORTH END','PINE POINT']:
   rows.append({'id':name.lower().replace(' ','-'),'name':name,'longitude':r['Longitude'],'latitude':r['Latitude'],'coordinate_role':'Beach management reference point, not property or precise shoreline','coordinate_source':'Maine Healthy Beaches MHB_BMA','regional_station':'8418150','offshore_station':'44007','local_official_water_forecast':None,'shoreline_normal_deg':None,'beach_sites':[s['properties']['Site'] for s in sites['features'] if s['properties']['Beach_Management_Area']==name],'advisory_status':'unknown','reason':'Maine service is static management/site metadata; no current advisory fields'})
 rows.append({'id':'camp-ellis','name':'Camp Ellis','longitude':-70.37,'latitude':43.50,'coordinate_role':'NWS RR9 published application forecast reference; approximate, not property point','coordinate_source':'Existing reviewed RR9 collector','regional_station':'8418150','offshore_station':'44007','local_official_water_forecast':'CAMP_ELLIS_SPLASHOVER','shoreline_normal_deg':None,'beach_sites':[],'advisory_status':'unknown'})
 (O/'location-profiles-v2.json').write_text(json.dumps(rows,indent=2)+'\n')
 foreign=load('advisory_data');results['beach']={'management_areas':len(beach['features']),'sites':len(sites['features']),'advisory_candidate_rejected':all(f['geometry']['coordinates'][0]<-80 for f in foreign['features']),'reason':'Search-returned advisory webmap is Louisiana, not Maine; rejected on geographic mismatch. MHB static service has no advisory/sample-status fields.'}
 (E/'semantic-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
if __name__=='__main__':main()
