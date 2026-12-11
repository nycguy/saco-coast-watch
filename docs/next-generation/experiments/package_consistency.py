import pathlib,json,csv,hashlib,re,math
P=pathlib.Path(__file__).resolve().parents[1];C=P/'completion';E=P/'evidence/completion'
def rows(name):return list(csv.DictReader((C/name).open()))
checks=[]
def check(name,condition):
 if not condition:raise AssertionError(name)
 checks.append(name)
for f in P.rglob('*.json'):json.loads(f.read_text())
check('AllJSONparsed',True)
registry=rows('deliverables-31.csv');check('31deliverables',len(registry)==31)
for r in registry:
 for path in r['artifacts'].split(';'):check('Exists:'+path,(P/path).exists())
ready=rows('implementation-readiness-v2.csv');req=rows('requirements-traceability-v2.csv');backlog=rows('prioritized-backlog-v2.csv')
check('38capabilitieslinked',len(ready)==len(req)==len(backlog)==38)
check('UniqueNGrequirements',len({r['requirement_id'] for r in req})==38)
check('Allfeatureslinked',{r['id'] for r in ready}=={r['feature_id'] for r in req})
for r in ready:
 if r['hard_veto']!='none':check('Veto:'+r['id'],not r['priority_after_veto'])
for folder in [P/'evidence/sources',E]:
 for f in folder.glob('*.meta.json'):
  d=json.loads(f.read_text());b=f.with_name(d['id']+'.body')
  if b.exists():check('Hash:'+str(b.relative_to(P)),hashlib.sha256(b.read_bytes()).hexdigest()==d['sha256'])
profiles=json.loads((C/'location-profiles.json').read_text());camp=next(p for p in profiles if p['id']=='camp-ellis');check('NoCampEllisGuessedGeometry',camp['reference_coordinates'] is None);check('NoUnsupportedNormals',all(p['shoreline_normal_deg'] is None for p in profiles))
for d in json.loads((C/'historical-dossiers.json').read_text()):
 check('NoInventedForecast:'+d['id'],not any(x['role']=='official_forecast' for x in d['evidence']))
proto=json.loads((E/'prototype-browser-results.json').read_text());check('SixWidthsTwoLayouts',len(proto)==12 and {r['width'] for r in proto}=={320,375,390,430,768,1440});check('204ScenarioCombinations',sum(r['scenarios'] for r in proto)==204);check('OfflineAndLabels',all(r['offline_reload'] and r['semantics']['unlabelled_inputs']==0 for r in proto))
# Exact token contrasts, not full rendered accessibility certification.
def luminance(h):
 c=[int(h[i:i+2],16)/255 for i in [1,3,5]];c=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c];return sum(x*w for x,w in zip(c,[.2126,.7152,.0722]))
ratios=[]
for fg,bg in [('#e7f2f5','#102f3c'),('#b3cbd4','#102f3c'),('#08242c','#24dac4'),('#ffd56c','#081e28')]:
 a,b=sorted([luminance(fg),luminance(bg)]);ratio=(b+.05)/(a+.05);check('Contrast:'+fg+bg,ratio>=4.5);ratios.append({'foreground':fg,'background':bg,'ratio':round(ratio,2)})
(E/'consistency-results.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks,'contrast_tokens':ratios,'limits':['Token checks are not rendered full WCAG audit','Currentbaseline andresearchtestsreportedseparately','No external expert certification or physicaliPhone test']},indent=2)+'\n');print('Consistencychecks:',len(checks))
