"""Read-only research acquisition; no production writes, credentials or notifications.
Run from repository root: python3 docs/next-generation/experiments/acquire.py
"""
import concurrent.futures, datetime, hashlib, json, pathlib, urllib.request, urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]/"evidence"/"sources"
ROOT.mkdir(parents=True,exist_ok=True)
BASE="https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=8418150&units=english&time_zone=gmt&format=json&application=SacoCastResearch"
SOURCES={
"portland_observed":BASE+"&product=water_level&date=recent&datum=MLLW",
"portland_predictions":BASE+"&product=predictions&begin_date=20261211&range=72&datum=MLLW&interval=h",
"portland_datums":"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/8418150/datums.json?units=english",
"portland_metadata":"https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/8418150.json?expand=details",
"portland_ofs":BASE+"&product=ofs_water_level&date=recent&datum=MLLW",
"ndbc_44007":"https://www.ndbc.noaa.gov/data/realtime2/44007.txt",
"ndbc_spectrum":"https://www.ndbc.noaa.gov/data/realtime2/44007.data_spec",
"ndbc_swell":"https://www.ndbc.noaa.gov/data/realtime2/44007.spec",
"nws_point":"https://api.weather.gov/points/43.472,-70.385",
"nws_alerts":"https://api.weather.gov/alerts/active?point=43.472,-70.385",
"camp_ellis_rr9":"https://api.weather.gov/products/types/RR9/locations/GYX/latest",
"surf_gyx":"https://api.weather.gov/products/types/SRF/locations/GYX/latest",
"marine_gyx":"https://api.weather.gov/products/types/CWF/locations/GYX/latest",
"usgs_saco":"https://waterservices.usgs.gov/nwis/iv/?format=json&sites=01066000&parameterCd=00060,00065&period=P7D",
"nwc_locations":"https://api.water.noaa.gov/nwps/v1/gauges?state=ME",
"nomads_wave":"https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod/",
"gomofs":"https://opendap.co-ops.nos.noaa.gov/thredds/catalog/NOAA/GOMOFS/MODELS/catalog.html",
"neracoos":"https://www.neracoos.org/erddap/info/index.json?page=1&itemsPerPage=1000",
"healthy_beaches":"https://www.maine.gov/dep/water/beaches/",
"mgs":"https://www.maine.gov/dacf/mgs/hazards/coastal/index.shtml",
"ncei_storms":"https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/",
"nws_january2024":"https://www.weather.gov/gyx/PortlandRecordTide",
"pages_limits":"https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits",
"workers_limits":"https://developers.cloudflare.com/workers/platform/limits/",
"d1_limits":"https://developers.cloudflare.com/d1/platform/limits/",
"resend_limits":"https://resend.com/pricing",
"production":"https://nycguy.github.io/saco-coast-watch/",
"history":"https://raw.githubusercontent.com/nycguy/saco-coast-watch/coastal-history/data/history/coastal-history.json",
"validation":"https://raw.githubusercontent.com/nycguy/saco-coast-watch/ops-validation/operational-validation.json",
}
def fetch(item):
 key,url=item; start=datetime.datetime.now(datetime.timezone.utc).isoformat(); meta={"id":key,"url":url,"retrieved_at":start}
 try:
  req=urllib.request.Request(url,headers={"User-Agent":"SacoCastResearch/1.0 (github.com/nycguy/saco-coast-watch)","Origin":"https://nycguy.github.io"})
  with urllib.request.urlopen(req,timeout=30) as r:
   body=r.read(50_000_001);
   if len(body)>50_000_000: raise ValueError("response exceeded 50 MB research cap")
   meta.update(status=r.status,headers={k:v for k,v in r.headers.items() if k.lower() in {"content-type","content-length","last-modified","etag","access-control-allow-origin","date","cache-control"}},bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
  (ROOT/(key+".body")).write_bytes(body)
  try:
   obj=json.loads(body); meta["semantic_error"]=obj.get("error") if isinstance(obj,dict) else None
  except (ValueError,AttributeError): pass
 except Exception as e: meta.update(status=getattr(e,"code",None),error=str(e))
 (ROOT/(key+".meta.json")).write_text(json.dumps(meta,indent=2)+"\n")
 return {k:meta.get(k) for k in ("id","status","bytes","error","semantic_error")}
if __name__=="__main__":
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  results=list(pool.map(fetch,SOURCES.items()))
 (ROOT/"index.json").write_text(json.dumps(results,indent=2)+"\n")
 print(json.dumps(results,indent=2))
