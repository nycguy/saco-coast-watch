import completion_acquire as a,json,urllib.parse,concurrent.futures
P=a.ROOT
small=json.loads((P/'usgs_small.body').read_text())
nexturl=next((r['href'] for r in small.get('links',[]) if r['rel']=='next'),None)
off=json.loads((P/'nws_offshore_point.body').read_text())['properties']['forecastGridData']
items={
 'nws_offshore_grid':off,
 'ndbc_units_alternate':'https://ndbc.noaa.gov/faq/measdes.shtml',
 'ndbc_bands_alternate':'https://ndbc.noaa.gov/faq/wavespectra.shtml',
 'ndbc_station_alternate':'https://ndbc.noaa.gov/station_page.php?station=44007',
 'ndbc_bandwidth_alternate':'https://ndbc.noaa.gov/data/5day2/44007_5day.spectral',
 'mgs_beach_layer':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer/0?f=pjson',
 'mgs_beach_subset':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer/0/query?where=1%3D1&geometry=-70.40,43.45,-70.32,43.55&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&f=geojson&resultRecordCount=1000',
 'healthy_item':'https://www.arcgis.com/sharing/rest/content/items/d0b9ed9763694f3397e3182364c40ba0?f=json',
 'conway_correct':'https://api.water.noaa.gov/nwps/v1/gauges/CWYN3/stageflow',
 'neracoos_hydromet':'https://data.neracoos.org/erddap/info/NWS_Hydromet_GYX/index.json',
}
if nexturl:items['usgs_page2']=nexturl
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
 for r in p.map(lambda kv:a.fetch(*kv),items.items()):print(r)
