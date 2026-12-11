import pathlib,json,math,collections
P=pathlib.Path(__file__).resolve().parents[1];E=P/'evidence/completion'
d=json.loads((E/'mgs_beach_subset.body').read_text());profiles=json.loads((P/'completion/location-profiles-v2.json').read_text());lines=d['features'];years=sorted({f['properties']['Survey_Year'] for f in lines});types=collections.Counter(f['properties']['Shore_Type'] for f in lines)
# Keep source curves and native historical dates; no guessed normal or local forecast transfer.
latest={}
for f in lines:
 k=(f['properties']['Beach_Name'],f['properties']['Shore_Type']);latest[k]=max(latest.get(k,0),f['properties']['Survey_Year'])
selected=[f for f in lines if f['properties']['Survey_Year']==latest[(f['properties']['Beach_Name'],f['properties']['Shore_Type'])]]
mini={'type':'FeatureCollection','source':'Maine Geological Survey MGS_Beach_Mapping layer0; public use, user assumes risk','meaning':'Historical surveyed shoreline types; not flood extent or current shoreline','features':[]}
for f in selected:
 g=f['geometry'];coords=g['coordinates'];mini['features'].append({'type':'Feature','properties':f['properties'],'geometry':g})
(P/'prototype/shorelines.js').write_text('window.SHORELINES='+json.dumps(mini,separators=(',',':'))+';\n')
for p in profiles:
 if p['id']=='camp-ellis':
  p['longitude']=None;p['latitude']=None;p['coordinate_role']='Not verified; hard-coded collector reference is not authoritative site geometry';p['coordinate_source']=None
 p['shoreline_normal_deg']=None;p['wave_transformation_status']='unsupported without calibrated nearshore model';p['locality_class']='Regional observations plus actual site metadata; no property forecast'
profiles += [{'id':'hampton-beach-nh','name':'Hampton Beach, NH','longitude':None,'latitude':None,'local_official_water_forecast':'HAMPTON_SPLASHOVER','coordinate_source':None,'shoreline_normal_deg':None,'regional_station':None,'status':'RR9 site exists; launch requires NH tide/alert/beach applicability verification'}, {'id':'rye-nh','name':'Rye, NH','longitude':None,'latitude':None,'local_official_water_forecast':None,'shoreline_normal_deg':None,'status':'Adjacent NH candidate; no local numerical forecast approved'}]
(P/'completion/location-profiles-v2.json').write_text(json.dumps(profiles,indent=2)+'\n')
(E/'location-analysis.json').write_text(json.dumps({'source_lines':len(lines),'survey_years':years,'shore_types':dict(types),'latest_per_beach_type_lines':len(selected),'bounds_query':'-70.40,43.45,-70.32,43.55','limitations':['Do not use vegetation and high-water proxies interchangeably.','No independent shore-normal validation; leave derived exposure null.','Sample-site points describe beach monitoring, not property conditions.','Terrain metadata returned eight 1m DEM products; no bulk DEM downloaded or datum transformed.']},indent=2)+'\n')
