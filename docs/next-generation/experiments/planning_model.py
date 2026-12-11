import pathlib,json,csv
P=pathlib.Path(__file__).resolve().parents[1];C=P/'completion'
def out(name,rows):
 with (C/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
resources=[]
for users in [10,100,1000,10000]:
 for scenario,sessions,minutes,notif in [('routine',2,10,2),('storm',4,30,12)]:
  attempts=min(users*notif,30000)
  resources.append(dict(users=users,scenario=scenario,sessions_day=sessions,session_minutes=minutes,acquisition_day=144,history_day=96,health_day=96,worker_requests_day=users*sessions+480,worker_free_limit=100000,d1_rows_read_day=users*149,d1_read_limit=5000000,notification_demand_day=users*notif,attempts_including_retries_max=attempts,d1_rows_write_day=attempts*2+users*2,d1_write_limit=100000,email_global_max_day=80,email_global_max_month=2400,mail_transactional_reserve_day=20,static_uncached_gb_month=round(users*sessions*.00035*30,3),static_cached_gb_month=round(users*sessions*.0001*30,3),worker_proxy_if_minutely=users*sessions*minutes,account_usage_measured=False,limitations='Public plan limits; assumed indexed queries,2writes/send; other apps/CPU/actual amplification unknown; hard guards required'))
out('resource-model-v2.csv',resources)
base=list(csv.DictReader((P/'feature-disposition.csv').open()))
for ident,name in [('F-032','Upstream River Context'),('F-033','Complete Issued Forecast Archive'),('F-034','Regional Wave Detail Text'),('F-035','Historical Shoreline Context'),('F-036','Numerical Wave Energy Flux'),('F-037','Local Beach Exposure Estimate'),('F-038','Daily Email Summaries')]:
 base.append(dict(id=ident,capability=name,current_implementation='Proposed',user_purpose=name,justification='Capability limited by explicit source,science andcost gate',dependencies='Source/scientific acceptance below',testing='Boundary fixtures and recorded experiments'))
ready={'Marine Buoy Details','Manual Refresh','Flood Threshold Reference','January 2024 Reference','Water Summary Cards','Decorative Weather Graphics','Wind and Air Temperature'}
states={
'Local Flood Extent Forecast':('Not recommended','Portland-to-terrain property flood forecast unsupported','scientific/geographic'),
'Compound Flood Prediction':('Requires additional scientific validation','Calibrated estuary model and mouth observations absent','scientific'),
'Numerical Wave Energy Flux':('Requires additional scientific validation','Depth,frequency bandwidth,finite-depth applicability and independent validation unverified','scientific'),
'Local Beach Exposure Estimate':('Requires additional scientific validation','Geometric normals,land/sea sign and physical transfer unvalidated','geographic'),
'Beach Advisories':('Requires additional technical validation','Maine static metadata verified;current authoritative advisory source absent','data'),
'Ferry Event Archive':('Requires source-owner permission','Extended archival/redistribution rights unresolved','permission'),
'Daily Email Summaries':('Not recommended','Unbounded volume exceeds free mail caps;strictly capped alternative required','cost'),
'Forecast Accuracy':('Requires additional scientific validation','No eligible advance point pairs or sufficient independent events','scientific'),
'Airport Temperature Notifications':('Requires owner decision','Retain saved categories;product visibility/scope decision required','owner'),
'Complete Issued Forecast Archive':('Requires additional technical validation','Resolve genuine issuance,station equivalence,datum and fullsubset','data'),
'Location Profiles':('Ready with explicit conditions','Public metadata only;CampEllis hardcodedcoordinates excluded',''),
'Unified Coastal Outlook':('Ready with explicit conditions','Display-only native intervals;no composite risk;production deep links/time tests',''),
'Upstream River Context':('Ready with explicit conditions','Bounded USGS/NWPS metadata verified;repeat latency,provisional/stale UI gate',''),
'Regional Wave Detail Text':('Ready with explicit conditions','ExactANZ154 and issue/interval parsing;ambiguous text retained as text',''),
'Historical Shoreline Context':('Ready with explicit conditions','Historical proxy/date/attribution;not current shoreline or inundation','')}
weights={'value':.22,'coastal_relevance':.18,'science':.18,'data':.12,'feasibility':.10,'cost':.10,'maintenance':.10}
readiness=[];requirements=[];backlog=[]
for i,f in enumerate(base,1):
 name=f['capability'];state,gate,veto=states.get(name,('Ready with explicit conditions','Preserve existing source/scientific semantics;capability regression and owner release authorization',''))
 if name in ready:state='Ready for implementation';gate='Layout/discovery/copy only;no new scientific inference,source,schedule or subscriber change'
 score=dict(value=5 if name in ready else 4,coastal_relevance=2 if 'Temperature' in name else 5,science=1 if veto in ['scientific','geographic','scientific/geographic'] else 5,data=2 if veto in ['data','permission'] else 5,feasibility=2 if veto in ['scientific','geographic'] else 4,cost=1 if veto=='cost' else 4,maintenance=3)
 weighted=round(sum(weights[k]*v for k,v in score.items()),3);priority=None if veto else round(weighted/(2 if name in ready else 5),3)
 acceptance=f.get('testing','Boundary fixture tests')+'; '+gate
 readiness.append(dict(id=f['id'],capability=name,classification=state,conditions=gate,hard_veto=veto or 'none',user_value=score['value'],scientific_defensibility=score['science'],data_availability=score['data'],technical_feasibility=score['feasibility'],cost_sustainability=score['cost'],implementation_complexity='Low:1-3days' if name in ready else 'Gate-dependent',maintenance='Existing module or monitored connector;no silent new service',dependencies=f.get('dependencies',''),security_privacy='Public coarse location;no subscriber exports;mockproviders',testability='Fixtures/boundaries;external and physical tests explicit',acceptance=acceptance,evidence='Schemas;source catalog;baseline and completion experiments',weighted_score=weighted,priority_after_veto=priority))
 requirements.append(dict(requirement_id=f'NG-{i:03}',feature_id=f['id'],capability=name,user_need=f.get('user_purpose',name),functional=f.get('justification',name),scientific=gate,data='Geography,unit,datum,issue/valid/retrieved identity preserved',technical='Incremental modules;atomicbase+isolatedoptionalpack',accessibility='Named controls,keyboard,visiblefocus,textalternatives,6widths',performance='350KBinitial compressed target;lazyoptionalhistory/map;measure',security='No private identifiers,untrustedHTML or arbitraryURLfetch',failure='Missing/stale/malformed/conflict explicit;neverall-clear',dependencies=f.get('dependencies',''),schema='../schemas/ plus18connectorcontracts',experiment='../evidence/completion/ plusbaseline',tests=acceptance,acceptance=acceptance,readiness=state,release='S1' if name in ready else 'Gated' if not veto else 'Blocked/decision'))
 backlog.append(dict(id=f'NG-B-{i:03}',requirement=f'NG-{i:03}',capability=name,classification=state,**score,weighted_score=weighted,hard_veto=veto or 'none',priority=priority,dependencies=f.get('dependencies',''),release='S1' if name in ready else 'Gated',effort_days='1-3' if name in ready else '3-10 after gates;advanced research unestimated'))
out('implementation-readiness-v2.csv',readiness);out('requirements-traceability-v2.csv',requirements);out('prioritized-backlog-v2.csv',backlog)
(C/'prioritization-model.json').write_text(json.dumps(dict(weights=weights,scale='1low-5high;explicit judgment scores,not measured user study',formula='sum(weight*score)/effort divisor(2existingUI,5otherplanning)',hard_veto='Priority null for invalidscience,unsupportedgeo,unaffordablecost,missingdata/permission orownerdecision',note='Scientific/data/permission/cost gates cannot be outweighed by value'),indent=2)+'\n')
if __name__=='__main__':print('Wrote38capability requirements/readiness/backlog and8resource scenarios')
