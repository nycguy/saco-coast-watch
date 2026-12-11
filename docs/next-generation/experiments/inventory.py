"""Complete static UI surface register; runtime-generated surfaces listed separately."""
from html.parser import HTMLParser
import pathlib,csv,json
P=pathlib.Path(__file__).resolve().parents[1];repo=P.parents[1]
class Inventory(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.items=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);node={'tag':tag,'attrs':a,'text':[]};self.stack.append(node)
  if tag in ['input','img','meta','link','br','hr','source']:self.handle_endtag(tag)
 def handle_data(self,data):
  for node in self.stack:node['text'].append(data)
 def handle_endtag(self,tag):
  found=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i]['tag']==tag),None)
  if found is None:return
  node=self.stack[found];a=node['attrs'];text=' '.join(' '.join(node['text']).split())
  if a.get('id') or tag in ['button','select','input','summary','dialog','canvas','svg','video','iframe','nav','section','h1','h2','h3','h4','table','a']:
   self.items.append({'tag':tag,'id':a.get('id',''),'label':a.get('aria-label') or text[:160] or a.get('title') or a.get('name',''),'type':a.get('type',''),'role':a.get('role',''),'href':a.get('href',''),'hidden_in_source':'hidden' in a,'parent':next((x['attrs'].get('id') for x in reversed(self.stack[:found]) if x['attrs'].get('id')),''),'attrs':a})
  self.stack=self.stack[:found]
rows=[]
for file in ['index.html','eastcast/index.html','alerts-privacy.html','alerts-terms.html']:
 parser=Inventory();parser.feed((repo/file).read_text())
 for i,r in enumerate(parser.items):
  label=r['label'];r.update(surface_id=f'{file}:{r["id"] or r["tag"]+"-"+str(i)}',file=file)
  disp='Retained unchanged';why='Existing independently useful information/control; preserve meaning and compatibility.'
  if r['tag']=='summary':disp='Improved';why='Keep detail but improve discoverability/deep-link opening and explicit expanded state.'
  if r['id']=='refreshBtn' and file=='index.html':disp='Replaced';why='Replace full reload with bounded data refresh and last-check status; preserve recovery path.'
  if r['id'] in ['healthModel','deliveryStatus','lastUpdated']:disp='Improved';why='Separate acquisition age, source age, revision integrity and local cache state.'
  if r['id']=='thresholdHeading' or 'January 2024' in label:disp='Consolidated';why='Use one shared Portland threshold explainer and sourced historical dossiers; retain contextual links.'
  if 'marine44007' in r['id']:disp='Expanded';why='Promote height/period/direction/water temperature without changing offshore applicability.'
  if r['id'] in ['pushTest','pushEnable','thresholdSave','pushDisable']:why='Preserve device-owned explicit action and authentication; only mocked delivery tests permitted in research.'
  r.update(disposition=disp,justification=why,user_value='See exact label/task and parent context',scientific_risk='Location/unit/time identity must survive relocation',complexity='Low for layout; Medium for data or interaction behavior',maintenance='Reuse existing module and source; no new service',dependencies=r['parent'],acceptance='Preserve action and accessible name; keyboard + viewport + missing/stale regression',release='S1 if layout-only; otherwise capability roadmap',coverage='Static source inventory; runtime behavior evidence in browser/tests')
  rows.append(r)
(P/'completion/ui-surface-inventory.json').write_text(json.dumps(rows,indent=2)+'\n')
with (P/'completion/feature-disposition-detailed.csv').open('w',newline='') as f:
 fields=[k for k in rows[0] if k!='attrs'];w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows({k:r[k] for k in fields} for r in rows)
print('Static surfaces',len(rows))
