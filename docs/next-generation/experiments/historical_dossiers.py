"""Acquire published NCEI annual CSV and retain only relevant public event evidence.
No forecasts are reconstructed. Bulk response compressed hash is recorded; only
regional records are retained to avoid uncontrolled archive growth.
"""
import concurrent.futures,csv,datetime,gzip,hashlib,io,json,pathlib,re,urllib.request
import completion_acquire as a
E=a.ROOT;html=(E/'ncei_csv_index.body').read_text()
def fetch_year(year):
 if (E/f'ncei-events-{year}.json').exists():return {'year':year,'status':'retained prior successful acquisition'}
 names=sorted(set(re.findall(r'StormEvents_details-ftp_v1\.0_d'+str(year)+r'_c\d+\.csv\.gz',html)))
 if not names:return {'year':year,'error':'no listed annual file'}
 name=names[-1];url='https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/'+name
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':a.UA}),timeout=40) as r:
   compressed=r.read(32_000_001)
  if len(compressed)>32_000_000:raise ValueError('compressed cap')
  text=gzip.decompress(compressed)
  if len(text)>200_000_000:raise ValueError('uncompressed cap')
  rows=[]
  for row in csv.DictReader(io.StringIO(text.decode('utf-8-sig'))):
   if row['STATE'] not in ['MAINE','NEW HAMPSHIRE']:continue
   if not any(t in row.get('CZ_NAME','') for t in ['YORK','CUMBERLAND','ROCKINGHAM']):continue
   if row['EVENT_TYPE'] not in ['Coastal Flood','High Surf','Storm Surge/Tide','Flood','Flash Flood','High Wind','Strong Wind','Tropical Storm','Hurricane (Typhoon)']:continue
   rows.append({k:row.get(k) for k in ['EVENT_ID','EPISODE_ID','EVENT_TYPE','BEGIN_DATE_TIME','END_DATE_TIME','CZ_TIMEZONE','STATE','CZ_NAME','MAGNITUDE','MAGNITUDE_TYPE','EVENT_NARRATIVE','EPISODE_NARRATIVE','SOURCE']})
  d={'year':year,'url':url,'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'compressed_sha256':hashlib.sha256(compressed).hexdigest(),'compressed_bytes':len(compressed),'retained_scope':'Maine/New Hampshire York/Cumberland/Rockingham coastal/flood/wind/tropical records; no historical forecasts','records':rows}
  (E/f'ncei-events-{year}.json').write_text(json.dumps(d,indent=2)+'\n');return {'year':year,'records':len(rows)}
 except Exception as e:return {'year':year,'error':str(e)}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as p:results=list(p.map(fetch_year,[2007,2012,2018,2022]))
 (E/'ncei-acquisition-results.json').write_text(json.dumps(results,indent=2)+'\n');print(results)
