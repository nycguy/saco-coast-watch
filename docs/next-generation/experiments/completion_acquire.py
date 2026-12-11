"""Second-cohort read-only acquisition. Never overwrites first-cohort evidence."""
import concurrent.futures,datetime,hashlib,json,pathlib,urllib.request,urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]/'evidence/completion'
UA='SacoCastResearch/2.0 (public coastal research; github.com/nycguy/saco-coast-watch)'
SOURCES={
'ndbc_units':'https://www.ndbc.noaa.gov/faq/measdes.shtml',
'ndbc_bands':'https://www.ndbc.noaa.gov/faq/wavespectra.shtml',
'ndbc_station':'https://www.ndbc.noaa.gov/station_page.php?station=44007',
'ndbc_bandwidth':'https://www.ndbc.noaa.gov/data/5day2/44007_5day.spectral',
'nws_definitions':'https://api.weather.gov/openapi.json',
'nws_offshore_point':'https://api.weather.gov/points/43.50,-70.20',
'nws_adjacent_grid':'https://api.weather.gov/gridpoints/GYX/75,50',
'coops_api_docs':'https://api.tidesandcurrents.noaa.gov/api/prod/',
'usgs_page':'https://waterdata.usgs.gov/monitoring-location/USGS-01066000/',
'usgs_small':'https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=json&limit=5&monitoring_location_id=USGS-01066000&datetime=2026-12-10T00:00:00Z/2026-12-11T01:00:00Z',
'usgs_empty':'https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=json&limit=5&monitoring_location_id=USGS-01066000&datetime=1900-01-01T00:00:00Z/1900-01-02T00:00:00Z',
'usgs_invalid':'https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=json&limit=5&datetime=not-a-date',
'nwps_cornish':'https://api.water.noaa.gov/nwps/v1/gauges/01066000',
'nwps_conway':'https://api.water.noaa.gov/nwps/v1/gauges/CWYN3',
'nwps_gage_list':'https://api.water.noaa.gov/nwps/v1/gauges',
'nwps_cornish_page':'https://water.noaa.gov/gauges/01066000',
'healthy_service':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/Maine_Healthy_Beaches/FeatureServer?f=pjson',
'healthy_layer':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/Maine_Healthy_Beaches/FeatureServer/2?f=pjson',
'healthy_sample':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/Maine_Healthy_Beaches/FeatureServer/2/query?where=1%3D1&outFields=*&f=geojson&resultRecordCount=200',
'healthy_sites':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/Maine_Healthy_Beaches/FeatureServer/4/query?where=1%3D1&outFields=*&f=geojson&resultRecordCount=200',
'healthy_map':'https://arcgis.com/sharing/rest/content/items/a8ec9ba61a7e49ca8750a78a8c093223/data?f=pjson',
'mgs_saco':'https://www.maine.gov/dacf/mgs/explore/marine/virtual/saco/virtual_saco_bay.pdf',
'mgs_erosion':'https://www.maine.gov/dacf/mgs/explore/marine/firms/2003_coastal_erosion_assessment_for_firms.pdf',
'maine_shorelines':'https://www.arcgis.com/sharing/rest/search?f=json&q=Maine%20Beach%20Mapping%20DSAS&num=20',
'maine_lidar':'https://www.fisheries.noaa.gov/inport/item/71691',
'usgs_3dep':'https://tnmaccess.nationalmap.gov/api/v1/products?bbox=-70.45,43.40,-70.30,43.60&datasets=Digital%20Elevation%20Model%20%28DEM%29%201%20meter&max=5&outputFormat=JSON',
'fema_service':'https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer?f=pjson',
'noaa_bathy':'https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer?f=pjson',
'neracoos_index':'https://data.neracoos.org/erddap/info/index.json?page=1&itemsPerPage=1000',
'neracoos_nomogram':'https://p5.neracoos.org/products/nomogram',
'mgs_2018':'https://digitalmaine.com/cgi/viewcontent.cgi?article=1537&context=mgs_publications',
'ncei_2007':'https://www.ncei.noaa.gov/stormevents/eventdetails.jsp?id=26763',
'ncei_csv_index':'https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/',
'coops_2007':'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&station=8418150&begin_date=20070415&end_date=20070418&datum=MLLW&units=english&time_zone=gmt&format=json',
'coops_2018':'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&station=8418150&begin_date=20180302&end_date=20180305&datum=MLLW&units=english&time_zone=gmt&format=json',
'coops_2022':'https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&station=8418150&begin_date=20221223&end_date=20221225&datum=MLLW&units=english&time_zone=gmt&format=json',
'usgs_2024':'https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=json&limit=10000&monitoring_location_id=USGS-01066000&datetime=2024-01-09T00:00:00Z/2024-01-15T00:00:00Z',
'd1_pricing':'https://developers.cloudflare.com/d1/platform/pricing/',
'github_rate':'https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api',
'webcoos_data_policy':'https://webcoos.org/about/',
'nhc_gis':'https://www.nhc.noaa.gov/gis/',
'nhc_surge_alternative':'https://www.nhc.noaa.gov/experimental/inundation/',
'noaa_slr':'https://coast.noaa.gov/slr/',
'noaa_shoreline':'https://shoreline.noaa.gov/',
}
def fetch(key,url):
 ROOT.mkdir(parents=True,exist_ok=True)
 meta={'id':key,'url':url,'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  req=urllib.request.Request(url,headers={'User-Agent':UA,'Origin':'https://nycguy.github.io'})
  with urllib.request.urlopen(req,timeout=25) as r:
   b=r.read(8_000_001)
   if len(b)>8_000_000:raise ValueError('research response cap exceeded')
   meta.update(status=r.status,final_url=r.url,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),headers={k.lower():v for k,v in r.headers.items() if k.lower() in ['content-type','last-modified','date','access-control-allow-origin','etag','cache-control']})
  (ROOT/(key+'.body')).write_bytes(b)
  try:
   obj=json.loads(b);meta['json_type']=type(obj).__name__;meta['semantic_error']=obj.get('error') if isinstance(obj,dict) else None
  except (ValueError,UnicodeError):meta['json_type']=None
 except Exception as e:meta.update(status=getattr(e,'code',None),error=str(e))
 (ROOT/(key+'.meta.json')).write_text(json.dumps(meta,indent=2)+'\n');return {k:meta.get(k) for k in ['id','status','bytes','semantic_error','error']}
def run():
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(lambda kv:fetch(*kv),SOURCES.items()))
 (ROOT/'index.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
if __name__=='__main__':run()
