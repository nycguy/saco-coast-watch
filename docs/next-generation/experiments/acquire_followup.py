import acquire
from concurrent.futures import ThreadPoolExecutor
items={'history':acquire.SOURCES['history'],'usgs_new':'https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&limit=5&monitoring_location_id=USGS-01066000','historical_20240113':acquire.BASE+'&product=hourly_height&begin_date=20240113&end_date=20240114&datum=MLLW','historical_20240110':acquire.BASE+'&product=hourly_height&begin_date=20240109&end_date=20240111&datum=MLLW','gyx_srf_index':'https://api.weather.gov/products/types/SRF/locations/GYX','webcoos_terms':'https://webcoos.org/','fema':'https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer?f=pjson'}
with ThreadPoolExecutor(max_workers=4) as ex:
 for result in ex.map(acquire.fetch,items.items()):print(result)
