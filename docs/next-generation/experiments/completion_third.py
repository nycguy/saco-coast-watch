import completion_acquire as a,concurrent.futures,json
p=a.ROOT
items={
'advisory_meta':'https://services5.arcgis.com/O5K6bb5dZVZcTo5M/arcgis/rest/services/BEACH_ADVISORY_STATUS/FeatureServer/0?f=pjson',
'advisory_data':'https://services5.arcgis.com/O5K6bb5dZVZcTo5M/arcgis/rest/services/BEACH_ADVISORY_STATUS/FeatureServer/0/query?where=1%3D1&outFields=*&f=geojson&resultRecordCount=500',
'advisory_item':'https://www.arcgis.com/sharing/rest/content/items/4c9e49feb3134de2becb208e50f387ba?f=json',
'river_conway':'https://api.water.noaa.gov/nwps/v1/gauges/CNWN3',
'river_cornish_series':'https://api.water.noaa.gov/nwps/v1/gauges/CNHM1/stageflow',
'gomofs_header':'https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/GOMOFS/MODELS/2026/12/10/gomofs.t18z.20261210.stations.forecast.nc.das',
'gomofs_dims':'https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/GOMOFS/MODELS/2026/12/10/gomofs.t18z.20261210.stations.forecast.nc.dds',
'mgs_service':'https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer?f=pjson',
'ndbc_nc_header':'https://dods.ndbc.noaa.gov/thredds/dodsC/data/swden/44007/44007w2026.nc.das',
}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 for r in pool.map(lambda kv:a.fetch(*kv),items.items()):print(r)
