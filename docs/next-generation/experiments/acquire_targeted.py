import acquire, concurrent.futures
items={
 'nws_grid_actual':'https://api.weather.gov/gridpoints/GYX/70,49',
 'nws_hourly_actual':'https://api.weather.gov/gridpoints/GYX/70,49/forecast/hourly',
 'usgs_bounded':'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&limit=200&monitoring_location_id=USGS-01066000&datetime=2026-12-10T00%3A00%3A00Z/2026-12-11T01%3A00%3A00Z',
 'usgs_location':'https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/USGS-01066000?f=json',
 'gyx_marine_zone':'https://api.weather.gov/zones/forecast/ANZ154',
 'ww3_nomads':'https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod/gfs.20261211/00/wave/gridded/',
 'digital_coast':'https://coast.noaa.gov/digitalcoast/data/',
 'usgs_coastal':'https://www.usgs.gov/programs/cmhrp/science/coastal-change-hazards',
 'nhc_surge':'https://www.nhc.noaa.gov/surge/inundation/',
 'engineering_release':'https://api.github.com/repos/nycguy-apps/engineering-framework/git/ref/tags/v1.0.0',
}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
 for r in p.map(acquire.fetch,items.items()):print(r)
