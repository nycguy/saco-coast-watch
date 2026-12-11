import pathlib,json,csv,datetime
P=pathlib.Path(__file__).resolve().parents[1];C=P/'completion';E=P/'evidence/completion'
# Curated accepted data meanings. Everything else remains discovery/documentation or blocked.
meaning={
'portland_observed':('NOAA CO-OPS','Portland water observations','water_level ft MLLW;sigma/QA flags','Station8418150 point','6minutes','Observation,not forecast','Regional context;45mincurrent gate'),
'portland_predictions':('NOAA CO-OPS','Astronomical tide','predicted water ft MLLW','Station8418150 point','Hourly requested;native6minavailable','73hours in sample','Tideonly,nosurge/waves'),
'portland_ofs':('NOAA CO-OPS','OFS recent guidance','modelwater ft MLLW','Station8418150 request','6minutes sample','Past720samples only','Retrospective request cannot support advance accuracy'),
'camp_ellis_rr9':('NWS Gray','RR9 total-water forecast','combinedtotalwater ft MLLW','CAMP_ELLIS_SPLASHOVER officialpoint','Hourly','72hours sample','No components;invalidforlongperiodswell;coordinatesunverified'),
'ndbc_44007':('NOAA NDBC','44007 standardmeteorological','WVHTm;DPD/APDs;MWDdegtrue;windm/s;WTMPC','Offshorepoint43.525,-70.140','Field-specific10/30minsample','Observed only;realtimefilehistory','Offshore notbeachbreakingwaves;perfieldtimestamps'),
'ndbc_spectrum':('NOAA NDBC','44007 spectraldensity','densitym2/Hz;frequencyHz','Offshorepoint44007','30minsample','Observedfilewindow','999fill;finiteband/trapezoidnotexactNOAAbandwidthalgorithm'),
'usgs_small':('USGS','OGCv1continuous','00060ft3/s;00065ftstationgagedatum','SacoRiveratCornish01066000','15minsample','ExplicitUTCboundedquery','Provisional/estimatedqualifiers;notmouth'),
'usgs_page2':('USGS','OGCv1nextpage','Sameasboundedquery','Cornish01066000','15min','Nextcursorretained','DisjointpageIDsandboundedtimeschecked;maxpages/bytesrequired'),
'nwps_cornish':('NOAA NWS NWPS','CNHM1metadata','stageft;flowkcfs;floodstages;datums','Cornishpoint','Observation23:45UTCinresponse','Actualforecastnotcurrent','Gagezero262.92ftNAVD88;inundationdisabled;sentinelsnotvalues'),
'nws_offshore_grid':('NWS Gray','Offshoreforecastgrid','waveHeightm;periodsseconds;windnativeunits','Actualdiscoveredpolygoninresponse','NativeISODurationintervals','Nativevalidrange;nostandardhorizonpromised','Directional/swellfieldsempty;definitionsandcellapplicabilitygates'),
'nws_grid_actual':('NWS Gray','CoastalGYX70,49grid','waveHeightm;wavePeriod/2seconds','Exactnativegridpolygon','Nativeintervals','Forecastvalidintervals','Coarsezeroheightnotlocalcalm/surf;notallvariablesavailable'),
'marine_gyx':('NWS Gray','CWFGYXANZ154','Windkt;seasft;WaveDetaildirection/seconds','CapeElizabethtoMerrimackout25NM','Namedforecastperiods','Nativeissuance/periods','Regionalzone;ambiguousperiodsstaytext'),
'healthy_sample':('Maine DEP','MHBmanagementareas','Publicbeachreferencecoordinates/names','68managementareas;notstatuscoverage','Staticmetadata','Noforecast','NoAdvisory/samplefield;notwaterqualityorsafecondition'),
'healthy_sites':('Maine DEP','MHBroutinesites','SiteIDs;coordinates;siteType','95sitesresponse','Staticmetadata','Noforecast','Samplingseason/frequency/latencynotestablished'),
'mgs_beach_subset':('Maine Geological Survey','Surveyedshorelinetypes','VEG/HWL/WALLlines;year/date/proxy/uncertainty','SacoBaybboxEPSG4326','Surveyyears2005-2026','Historicalonly','552curves;proxytypesnotinterchangeable;nofloodforecast'),
'usgs_3dep':('USGS','3DEP1mDEMmetadata','BareearthDEMmeter;project/tilemetadata','8productsinrequestedSacoBaybbox','Project2020metadata','Historicalterrain','Metadataonly;tileCRS/verticalreference/calibrationnotvalidated'),
'neracoos_44007_sample':('NERACOOS/NOAA','NDBC44007ERDDAP','WVHTm;DPD/APDseconds;MWDdegtrue;WTMPC','44007regionaloffshorepoint','Nativeobservations','Boundedtimequery','Sameupstreambuoy,notindependentvalidation;explicitfreeuselicenseterms'),
'neracoos_b01_sample':('NERACOOS/UMaine','B01directionalwaves','Hs/maxheightm;dominantperiods;directiondegree;QC','B01offshoreNHregion,notSacoBaylocal','Nativeobservations','Boundedtimequery','Spatiallydifferent;checkQC;cannotcalibrateSaconearshorefromthisalone')}
rows=[]
for folder in [P/'evidence/sources',E]:
 for f in sorted(folder.glob('*.meta.json')):
  d=json.loads(f.read_text());k=d['id'];b=folder/(k+'.body');sem={};payload=None
  if b.exists():
   try:payload=json.loads(b.read_text())
   except Exception:pass
  org,product,variables,coverage,res,horizon,limits=meaning.get(k,('Seeauthoritativehost','Discovery/documentation/experiment;notacceptedoperationalconnector','Notestablished','Notestablished','Notestablished','Notestablished','Transport/metadataalonecannotestablishintegration;do notuseasmeasurement'))
  status='verified payload with release conditions' if k in meaning and d.get('status')==200 else 'metadata/documentation only' if d.get('status')==200 else 'unavailable in this experiment'
  if k=='advisory_data':status='unsuitable';limits='Louisiana coordinates/beaches;wronggeographiccoverageforMaine'
  if k.startswith('gomofs'):status='requires technical/scientific validation';limits='Header/coordsacquired;pointsubset400;station/datum/issuanceequivalencenotvalidated'
  if d.get('semantic_error'):status='malformed/semanticerror'
  lic='Notclearedforproductionredistribution;linkonlyuntilspecifictermsverified'
  if org.startswith(('NOAA','NWS','USGS')):lic='Federalnumericaldata generallypublicdomain;retainagency/provenanceandanythirdpartyterms'
  if k.startswith('mgs_'):lic='MGSserviceitem:Publicuse;userassumesrisk;retainattribution'
  if k.startswith('neracoos_') and 'sample' in k:lic='Datasetinfoexplicitlypermitsfreeuse/redistributionwithaccuracy/liabilitydisclaimer'
  times=[]
  if isinstance(payload,dict):
   a=payload.get('data') or payload.get('predictions') or []
   if isinstance(a,list):times=[r.get('t') for r in a if isinstance(r,dict) and r.get('t')]
  rows.append(dict(attempt_id=k,cohort=str(folder.relative_to(P)),organization=org,product=product,endpoint=d['url'],classification=status,response_evidence=str(b.relative_to(P)) if b.exists() else 'HTTPerror/timeoutmetadataonly',status=d.get('status'),retrieved_at=d['retrieved_at'],variables_units=variables,horizontal_datum='EPSG4326requestedforGIS;stationnativecoordinateCRSnotindependentlyverified' if k.startswith(('mgs','healthy')) else 'Sourcenative;notinferablefromnumericcoordinatesalone',vertical_datum='MLLWforrequestedPortland/RR9water;stationgagedatumforriver;notapplicabletowaves;othersmustbeverified',coverage=coverage,spatial_resolution='Point/nativegridpolygon/1mDEMmetadataasstated;otherdiscoveryunknown',temporal_resolution=res,publication_frequency_latency='Notpromised;observedsource/acquisitiontimestampsretained;multi-cycleSLAunverified',forecast_horizon=horizon,historical_availability='Fixedquery/eventevidence;completenessnotinferred',license=lic,authentication='PublicGETnoneused;researchUserAgent',rate_limits='Numericproviderquotalargelyunpublished;backoff/cap/cache;platformlimitsin23',cors=d.get('headers',{}).get('access-control-allow-origin','Notestablished;serverretrievalnotbrowserproof'),reliability_failure='SeeHTTPstatus/semanticchecks;single/two-cohortretrievalnotuptimeevidence',free_tier='No paidAPIactivated;newintegrationstillrequiresrequest/storagebudgets',integration_complexity='Existingadapterorboundedbatchconnector;notpervisitorproxy',scientific_limitations=limits,proposed_use='Scopeddisplayaftergates' if k in meaning else 'Researchreference/discoveryonly',observed_first=times[0] if times else None,observed_last=times[-1] if times else None,retained_bytes=d.get('retained_bytes',d.get('bytes',0))))
with (C/'source-catalog-v2.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
(E/'source-attempt-summary.json').write_text(json.dumps({'attempts':len(rows),'http200':sum(r['status']==200 for r in rows),'accepted_meanings':len(meaning),'note':'Attempts include documentation/alternatives/errors;successfulHTTPcountisnotintegrationcount'},indent=2)+'\n')
print('catalog attempts',len(rows))
