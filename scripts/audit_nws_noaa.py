"""Read-only independent NWS station and NOAA Portland datum checks.

No fabricated observations: network failures are explicitly INCONCLUSIVE.
"""
import json
import math
from urllib.request import Request, urlopen

NWS='https://api.weather.gov/stations/KPWM/observations/latest'
NOAA='https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=8418150&product=water_level&date=latest&datum=MLLW&units=english&time_zone=gmt&format=json'

def fetch(url):
    request=Request(url,headers={'User-Agent':'SacoCast-scientific-audit/1.0 (github.com/nycguy/saco-coast-watch)','Accept':'application/geo+json, application/json'})
    with urlopen(request,timeout=18) as response: return json.load(response)

def wind_mph(measurement):
    if not isinstance(measurement,dict): return None
    value=measurement.get('value')
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:return None
    units={'wmoUnit:km_h-1':0.621371192237334,'wmoUnit:m_s-1':2.2369362920544,'wmoUnit:kn':1.150779448,'wmoUnit:mi_h-1':1}
    factor=units.get(measurement.get('unitCode'))
    return value*factor if factor is not None else None

def temperature_f(measurement):
    if not isinstance(measurement,dict):return None
    value=measurement.get('value')
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):return None
    unit=measurement.get('unitCode')
    return value*1.8+32 if unit=='wmoUnit:degC' else value if unit=='wmoUnit:degF' else (value-273.15)*1.8+32 if unit=='wmoUnit:K' else None

def nws_observation(data):
    p=data.get('properties') or {}
    if not p.get('timestamp'):raise ValueError('NWS timestamp missing')
    return {'timestamp':p['timestamp'],'wind_mph':wind_mph(p.get('windSpeed')),'gust_mph':wind_mph(p.get('windGust')),'temperature_f':temperature_f(p.get('temperature'))}

def portland_level(data):
    if data.get('error'):raise ValueError('NOAA API reported an error')
    meta=data.get('metadata') or {}
    if str(meta.get('id'))!='8418150':raise ValueError('Wrong NOAA station')
    observations=data.get('data')
    if not isinstance(observations,list) or not observations:raise ValueError('No NOAA water-level observations')
    latest=observations[-1]
    value=float(latest['v'])
    if not math.isfinite(value):raise ValueError('Invalid NOAA water level')
    return {'station':'8418150','datum':'MLLW','units':'ft','timestamp':latest['t'],'level_ft':value,'stage':'Major' if value>=14 else 'Moderate' if value>=13 else 'Minor' if value>=12 else 'Below minor'}

def run(fetcher=fetch):
    failures=[]
    for label,url,parser in [('KPWM',NWS,nws_observation),('Portland',NOAA,portland_level)]:
        try:
            result=parser(fetcher(url))
            print(label+': VERIFIED SOURCE '+json.dumps(result,sort_keys=True))
        except (OSError,TimeoutError) as exc:
            print(label+': INCONCLUSIVE upstream unavailable ('+type(exc).__name__+')')
        except Exception as exc:
            failures.append(label+': '+type(exc).__name__+': '+str(exc))
    for failure in failures:print('FAIL:',failure)
    return failures

if __name__=='__main__':
    raise SystemExit(bool(run()))
