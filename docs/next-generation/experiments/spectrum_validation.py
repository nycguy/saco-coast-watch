"""Reconstruct m0, Hm0 and Te from actual NDBC density bins.
Checks internal consistency against independently published buoy table, not
independent instrument calibration. Trapezoidal endpoints; finite frequency band.
"""
import json,math,pathlib,re
P=pathlib.Path(__file__).resolve().parents[1];S=P/'evidence/sources'
def trap(x,y): return sum((x[i+1]-x[i])*(y[i]+y[i+1])/2 for i in range(len(x)-1))
def moments(pairs):
 if len(pairs)<3 or any(f<=0 or e<0 or e==999 or not math.isfinite(f+e) for e,f in pairs):raise ValueError('invalid spectrum')
 x=[f for e,f in pairs];y=[e for e,f in pairs]
 if any(a>=b for a,b in zip(x,x[1:])):raise ValueError('nonascending frequency')
 m0=trap(x,y);mneg1=trap(x,[e/f for e,f in pairs]);m2=trap(x,[e*f*f for e,f in pairs])
 return {'m0':m0,'hm0_m':4*math.sqrt(m0),'energy_period_s':mneg1/m0 if m0 else None,'tm02_s':math.sqrt(m0/m2) if m2 else None}
def parse_spectrum_line(line):
 fields=line.split(None,6)
 if len(fields)!=7:raise ValueError('incomplete spectral row')
 key=tuple(fields[:5]);payload=fields[6]
 pattern=r'(-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|MM)\s+\((\d+(?:\.\d+)?)\)'
 matches=list(re.finditer(pattern,payload))
 if re.sub(pattern,'',payload).strip() or any(m[1]=='MM' for m in matches):raise ValueError('missing or malformed spectral bin')
 pairs=[(float(m[1]),float(m[2])) for m in matches]
 moments(pairs) # Reject signed negatives, fill values, nonascending frequencies and nonfinite values.
 return key,pairs

def main():
 obs={}
 for line in (S/'ndbc_44007.body').read_text().splitlines():
  if line.startswith('#'):continue
  a=line.split()
  if a[8]!='MM': obs[tuple(a[:5])]=float(a[8])
 rows=[]
 for line in (S/'ndbc_spectrum.body').read_text().splitlines():
  if line.startswith('#'):continue
  try:
   key,pairs=parse_spectrum_line(line);r=moments(pairs)
  except ValueError:continue
  if key not in obs:continue
  rows.append({'time_parts':key,**r,'published_hs_m':obs[key],'difference_m':r['hm0_m']-obs[key]})
 result={'matched_rows':len(rows),'mae_hs_m':sum(abs(r['difference_m']) for r in rows)/len(rows) if rows else None,'latest':rows[:5],'limitations':['Finite-band trapezoid approximation, edge bins and rounded density may differ from NOAA processing.','Comparison is within buoy products, not independent instrument validation.','Te is spectral energy period, not dominant period.','No nearshore transformation, shoreline risk, or deep-water flux validity established.']}
 (P/'evidence/spectrum-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
