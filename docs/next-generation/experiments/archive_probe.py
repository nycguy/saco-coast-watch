"""Inspect native NOAA run-specific point subset over OPeNDAP ASCII, no NetCDF install."""
import completion_acquire as a,json,re,math,urllib.parse
BASE='https://opendap.co-ops.nos.noaa.gov/thredds/dodsC/NOAA/GOMOFS/MODELS/2026/12/10/gomofs.t18z.20261210.stations.forecast.nc.ascii?'
r=a.fetch('gomofs_coords',BASE+urllib.parse.quote('lon_rho,lat_rho',safe='[],.'))
if r['status']==200:
 text=(a.ROOT/'gomofs_coords.body').read_text()
 def values(name):
  block=re.split(r'(?m)^'+re.escape(name)+r'\[\d+\]\s*\n',text)[1].strip().split('\n')[0]
  return [float(x) for x in block.split(',') if x.strip()]
 try:
  # DAP ASCII arrays include dimension sizes in the section header; inspect exact response before selecting.
  lon=values('lon_rho');lat=values('lat_rho')
  idx=min(range(len(lon)),key=lambda i:(lat[i]-43.65806)**2+((lon[i]+70.24417)*math.cos(math.radians(43.65806)))**2)
  subset=f'ocean_time[0:1:720],zeta[0:1:720][{idx}:1:{idx}]'
  result=a.fetch('gomofs_point_series',BASE+urllib.parse.quote(subset,safe='[],.'))
  (a.ROOT/'gomofs-selection.json').write_text(json.dumps({'index':idx,'latitude':lat[idx],'longitude':lon[idx],'native_only':True,'cycle_nominal':'2026-12-10T18:00:00Z','note':'Not operationally captured in advance; model MSL datum equivalence and publication time still require verification','request':result},indent=2)+'\n')
 except Exception as e:(a.ROOT/'gomofs-selection.json').write_text(json.dumps({'error':str(e),'status':'parse failure retained; no fabricated station selection'},indent=2))
