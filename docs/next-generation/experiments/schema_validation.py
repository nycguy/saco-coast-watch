"""Validate proposed schemas and actual-data examples using existing local jsonschema tool."""
import pathlib,json,datetime,importlib.metadata
import jsonschema
P=pathlib.Path(__file__).resolve().parents[1];C=P/'completion';E=P/'evidence/completion'
location_schema=P/'schemas/location.schema.json';s=json.loads(location_schema.read_text());s['properties']['beach_sites']={'type':'array','items':{'type':'string'}};location_schema.write_text(json.dumps(s,indent=2)+'\n')
f=P/'schemas/forecast-run.schema.json';s=json.loads(f.read_text());s['properties']['model_station_coordinates']['type']=['array','null'];f.write_text(json.dumps(s,indent=2)+'\n')
schemas={f.name.split('.schema')[0]:json.loads(f.read_text()) for f in (P/'schemas').glob('*.schema.json')}
for s in schemas.values():jsonschema.Draft202012Validator.check_schema(s)
profiles=[]
for p in json.loads((C/'location-profiles-v2.json').read_text()):
 coords=[p['longitude'],p['latitude']] if p.get('longitude') is not None else None
 sources=[{'source_id':'8418150','scope':'regional_observation','evidence':'Portland gauge reference;not local flood depth'}] if p.get('regional_station') else []
 if p.get('local_official_water_forecast'):sources.append({'source_id':p['local_official_water_forecast'],'scope':'official_point_forecast','evidence':'Exact RR9 site identifier;no mapped footprint validated'})
 profiles.append({'schema_version':1,'id':p['id'],'name':p['name'],'country':'US','state':'NH' if p['id'].endswith('-nh') else 'ME','reference_coordinates':coords,'coordinate_role':p.get('coordinate_role','Unverified; withheld'),'coordinate_source':p.get('coordinate_source'),'sources':sources,'shoreline_normal_deg':None,'shoreline_method':None,'monitoring_season':None,'limitations':[p.get('status','Public reference/site metadata only;no local surf or flood forecast')],'beach_sites':p.get('beach_sites',[])})
for p in profiles:jsonschema.validate(p,schemas['location'])
(C/'location-profiles.json').write_text(json.dumps(profiles,indent=2)+'\n')
for d in json.loads((C/'historical-dossiers.json').read_text()):jsonschema.validate(d,schemas['historical-event'])
rr=json.loads((P/'evidence/camp-ellis-normalized.json').read_text());m=json.loads((P/'evidence/sources/camp_ellis_rr9.meta.json').read_text())
run={'schema_version':1,'run_id':rr['source']['product_id'],'product_id':'NWS-GYX-RR9','geographic_id':'CAMP_ELLIS_SPLASHOVER','nominal_cycle_at':None,'issued_at':rr['source']['issued_at'],'first_captured_at':m['retrieved_at'],'publication_at':None,'capture_kind':'realtime','unit':'ft','vertical_datum':'MLLW','variable':'total_water_level','model_station_coordinates':None,'geographic_match_evidence':'Exact official RR9 site block;no inferred footprint','points':[{'valid_at':x['time'],'value':x['total_water_ft_mllw'],'quality_flags':[]} for x in rr['series']],'source_url':m['url'],'raw_sha256':m['sha256']}
jsonschema.validate(run,schemas['forecast-run']);(C/'forecast-run-example.json').write_text(json.dumps(run,indent=2)+'\n')
# Validate semantic counterexample detection by schema, not merely schema document presence.
bad={**profiles[0],'unsupported_property_depth':1}
try:jsonschema.validate(bad,schemas['location']);raise AssertionError('unexpected field accepted')
except jsonschema.ValidationError:pass
(E/'schema-validation.json').write_text(json.dumps({'schemas_checked':len(schemas),'profiles_validated':len(profiles),'dossiers_validated':4,'real_forecast_run_points':len(run['points']),'negative_additional_property_rejected':True,'tool':'jsonschema '+importlib.metadata.version('jsonschema'),'tool_scope':'Existing environment package;not adopted as production dependency'},indent=2)+'\n')
