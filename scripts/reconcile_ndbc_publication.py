"""Independently compare published NDBC values with source rows at matching timestamps."""
import json
import math
import sys
from urllib.request import Request, urlopen

def rows(raw):
    header=None
    result={}
    for line in raw.splitlines():
        fields=line.split()
        if line.startswith('#'):
            cols=[v.lstrip('#') for v in fields]
            if all(k in cols for k in ('WSPD','GST','WDIR')): header=cols
            continue
        if not header or len(fields)<len(header): continue
        row=dict(zip(header,fields))
        try:
            year=int(row.get('YY',row.get('YYYY')))
            if year<100: year+=2000
            stamp=f"{year:04d}-{int(row['MM']):02d}-{int(row['DD']):02d}T{int(row['hh']):02d}:{int(row['mm']):02d}:00Z"
        except (ValueError,TypeError,KeyError): continue
        result[stamp]=row
    return result

def number(raw):
    try:
        value=float(raw)
        return value if math.isfinite(value) else None
    except (ValueError,TypeError): return None

def compare(station,raw):
    source=rows(raw)
    if not source: return ['No parseable source observations']
    row=source.get(station['observed_at'])
    if row is None: return ['Published timestamp absent from independent source']
    errors=[]
    for source_key,published_key,factor,offset in [('WSPD','speed_mph',2.2369362921,0),('GST','gust_mph',2.2369362921,0),('WDIR','direction_deg',1,0),('ATMP','air_temp_f',1.8,32)]:
        value=number(row.get(source_key))
        expected=round(value*factor+offset,1) if value is not None else None
        if expected!=station.get(published_key):
            errors.append(f'{published_key}: expected {expected}, published {station.get(published_key)}')
    wave_time=station.get('wave_observed_at')
    if wave_time:
        wave=source.get(wave_time)
        if wave is None: errors.append('Wave timestamp absent from source')
        else:
            value=number(wave.get('WVHT'))
            expected=round(value*3.280839895,1) if value is not None else None
            if expected!=station.get('wave_height_ft'):
                errors.append(f'wave_height_ft: expected {expected}, published {station.get("wave_height_ft")}')
    return errors

def audit(publication,fetch):
    mismatches=[]
    inconclusive=0
    checked=0
    for station_id,station in publication.get('stations',{}).items():
        if station is None:
            print(f'{station_id}: unavailable in publication; INCONCLUSIVE')
            inconclusive+=1
            continue
        try: raw=fetch(station_id)
        except Exception as exc:
            print(f'{station_id}: independent source unavailable ({type(exc).__name__}); INCONCLUSIVE')
            inconclusive+=1
            continue
        errors=compare(station,raw)
        checked+=1
        if errors: mismatches.extend(f'{station_id}: {e}' for e in errors)
        else: print(f'{station_id}: MATCH at published source timestamps')
    print(f'NDBC reconciliation: matched={checked-len(set(x.split(":")[0] for x in mismatches))}, mismatches={len(mismatches)}, inconclusive={inconclusive}')
    return mismatches

def fetch_source(station_id):
    request=Request(f'https://www.ndbc.noaa.gov/data/realtime2/{station_id}.txt',headers={'User-Agent':'SacoCast-independent-source-audit/1.0'})
    with urlopen(request,timeout=20) as response:
        return response.read(2000000).decode('utf-8','replace')

if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8') as handle: published=json.load(handle)
    failures=audit(published,fetch_source)
    for failure in failures: print('MISMATCH:',failure,file=sys.stderr)
    sys.exit(bool(failures))
