import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const now=Date.UTC(2026,9,18,16,0,0),fresh=now-60_000;
class FixedDate extends Date {static now(){return now;}}
class Element {
 constructor(){this.children=[];this.hidden=false;this.className='';this.textContent='';this.style={};this.attributes={};const classes=new Set();this.classList={add(...items){items.forEach(x=>classes.add(x));},remove(...items){items.forEach(x=>classes.delete(x));},contains(item){return classes.has(item);}};}
 append(child){this.children.push(child);}
 replaceChildren(...children){this.children=[...children];}
 setAttribute(name,value){this.attributes[name]=value;}
}
const section=new Element(),list=new Element();
const context={Date:FixedDate,Number,Math,String,Array,Object,document:{querySelector:()=>section,createElement:()=>new Element()},$:()=>list,now:()=>now,dayTime:()=> 'Oct 18, 12:00 PM'};
vm.runInNewContext(readFileSync(new URL('../js/alerts.js',import.meta.url),'utf8')+'\nglobalThis.api={assessNwsAlertFeed,filterPresentedNwsAlerts,renderAlerts,NWS_SEVERITY_CLASS};',context);
const {assessNwsAlertFeed:assess,filterPresentedNwsAlerts:filterPresented,renderAlerts:render}=context.api;
function alert(severity='Minor',overrides={}){return{properties:{event:`${severity||'Unspecified'} alert`,severity,expires:new Date(now+60*60_000).toISOString(),effective:new Date(now-60*60_000).toISOString(),headline:'Official NWS alert headline',...overrides}};}
function feed(features,opts={}){return assess({features},{nowMs:now,fetchedAtMs:fresh,...opts});}
function setState({alerts=[],lastFetched=fresh,error=null}={}){context.state={alerts,lastFetched:{alerts:lastFetched},errors:error?{alerts:error}:{}};section.hidden=false;section.className='panel alertpanel';list.replaceChildren();}

test('a valid zero-alert response hides the entire card without a placeholder',()=>{
 setState();context.state.alerts=[];render();
 assert.equal(section.hidden,true);assert.equal(list.children.length,0);
 assert.equal(feed([]).status,'none');
});

for(const [severity,css] of Object.entries({Minor:'minor',Moderate:'moderate',Severe:'severe',Extreme:'extreme'}))test(`${severity} NWS alert selects its own full-card severity class`,()=>{
 const result=feed([alert(severity)]);assert.equal(result.status,'active');assert.equal(result.severity,severity);
 setState({alerts:[alert(severity)]});render();assert.equal(section.classList.contains(`alertpanel--${css}`),true);
 assert.match(list.children[0].textContent,new RegExp(severity));
});

test('multiple active alerts remain accessible and sort most severe first',()=>{
 const alerts=[alert('Minor'),alert('Extreme'),alert('Moderate'),alert('Severe')];
 const result=feed(alerts);assert.deepEqual(Array.from(result.alerts,x=>x.severity),['Extreme','Severe','Moderate','Minor']);
 setState({alerts});render();assert.equal(list.children.length,5);assert.equal(list.children[1].children[0].textContent,'Extreme alert');
});

test('expired, future, and canceled alerts do not appear active',()=>{
 const rows=[alert('Severe',{expires:new Date(now-1).toISOString()}),alert('Extreme',{effective:new Date(now+1).toISOString()}),alert('Moderate',{messageType:'Cancel'})];
 assert.equal(feed(rows).status,'none');
});

test('an active alert without severity is retained and labeled unknown without fabricating a level',()=>{
 const unknown=alert(null,{severity:null});const result=feed([unknown]);
 assert.equal(result.status,'active');assert.equal(result.severity,null);assert.equal(result.alerts[0].severity,null);
 setState({alerts:[unknown]});render();assert.equal(section.classList.contains('alertpanel--unknown'),true);
 assert.match(list.children[0].textContent,/Severity unavailable/);assert.match(list.children[1].children[1].textContent,/severity unavailable/i);
});

test('a failed alert feed stays visible as unavailable rather than claiming no alerts',()=>{
 setState({error:'network failure'});render();
 assert.equal(section.hidden,false);assert.equal(section.classList.contains('alertpanel--unknown'),true);
 assert.match(list.children[0].textContent,/status unavailable/i);assert.doesNotMatch(list.children[0].textContent,/no active alerts/i);
 assert.equal(feed([],{error:'network failure'}).status,'unavailable');
});

test('stale, future-dated, or malformed feed data is unavailable, not an all-clear',()=>{
 assert.equal(feed([],{fetchedAtMs:now-6*60_000}).status,'unavailable');
 assert.equal(feed([],{fetchedAtMs:now+11*60_000}).status,'unavailable');
 assert.equal(assess({features:'bad'},{nowMs:now,fetchedAtMs:fresh}).status,'unavailable');
 assert.equal(feed([{properties:{event:'Malformed with no expiration',severity:'Extreme'}}]).status,'unavailable');
});

test('malformed effective is not masked by a valid onset',()=>{
 const result=assess({features:[{properties:{event:'Coastal Flood Warning',effective:'bad',onset:new Date(now-1000).toISOString(),expires:new Date(now+60*60_000).toISOString()}}]},{nowMs:now,fetchedAtMs:now});
 assert.equal(result.status,'unavailable');
});

test('a fresh valid active response restores the card after a valid empty response',()=>{
 setState();render();assert.equal(section.hidden,true);
 setState({alerts:[alert('Severe')]});render();assert.equal(section.hidden,false);assert.equal(section.classList.contains('alertpanel--severe'),true);
});

test('message expiry and expected condition end retain distinct labels and official text',()=>{
 const item=alert('Minor',{ends:new Date(now+2*60*60_000).toISOString(),areaDesc:'Coastal Waters Near Saco Bay; Additional Official Marine Zones',description:'Official advisory description',instruction:'Official boating instruction'});
 setState({alerts:[item]});render();
 const card=list.children[1];
 assert.match(card.children[1].textContent,/Message Expires/);
 assert.doesNotMatch(card.children[1].textContent,/NWS Severity/);
 assert.match(card.children[2].textContent,/Conditions Expected Through/);
 assert.equal(card.children.length,4,'full zone list belongs in the official details');
 const details=card.children.at(-1);
 assert.match(details.children[1].textContent,/Affected Area: Coastal Waters Near Saco Bay; Additional Official Marine Zones/);
 assert.match(details.children[1].textContent,/Official advisory description/);
 assert.match(details.children[1].textContent,/Official boating instruction/);
});

test('an advisory already shown in Event Focus is omitted from the separate official panel only when it is the same product',()=>{
 const start=new Date(now-60*60_000).toISOString(),end=new Date(now+60*60_000).toISOString();
 const presented={event:'Small Craft Advisory',product_id:'nws-sca-123',effective:start,ends:end,area:'Coastal Waters Near Saco Bay',headline:'Small craft headline',description:'Small craft description',instruction:'Small craft instruction'};
 const exact={properties:{event:'Small Craft Advisory',id:'nws-sca-123',effective:start,expires:end,areaDesc:'Coastal Waters Near Saco Bay',headline:'Small craft headline',description:'Small craft description',instruction:'Small craft instruction'}};
 const differentProduct={properties:{...exact.properties,id:'nws-sca-456'}};
 const differentArea={properties:{...exact.properties,areaDesc:'Coastal Waters Far From Saco Bay'}};
 const overlappingPeriod={properties:{...exact.properties,expires:new Date(now+2*60*60_000).toISOString()}};
 const visible=filterPresented([exact,differentProduct,differentArea,overlappingPeriod],[presented],true);
 assert.deepEqual(visible,[differentProduct,differentArea,overlappingPeriod]);
 context.normalizedEventState=()=>({show_focus:true,official_alerts:[presented]});
 setState({alerts:[exact]});render();
 assert.equal(section.hidden,true,'the lower panel hides when its only product is already presented above');
 delete context.normalizedEventState;
});

test('fallback matching suppresses a feed copy without a shared product id but preserves changed content',()=>{
 const start=new Date(now-60*60_000).toISOString(),end=new Date(now+60*60_000).toISOString();
 const presented={event:'Small Craft Advisory',effective:start,ends:end,area:'Coastal Waters Near Saco Bay',headline:'Headline',description:'Description',instruction:'Instruction'};
 const matching={id:'https://api.weather.gov/alerts/feed-copy',properties:{event:'Small Craft Advisory',effective:start,expires:end,areaDesc:'Coastal Waters Near Saco Bay',headline:'Headline',description:'Description',instruction:'Instruction'}};
 const changed={id:'https://api.weather.gov/alerts/different-content',properties:{...matching.properties,description:'Changed description'}};
 assert.deepEqual(filterPresented([matching,changed],[presented],true),[changed]);
});

test('a CAP product id still matches a feed-url-only copy through the safe fallback fields',()=>{
 const start=new Date(now-60*60_000).toISOString(),end=new Date(now+60*60_000).toISOString();
 const presented={event:'Small Craft Advisory',product_id:'urn:oid:2.49.0.1.840.0.abc',effective:start,ends:end,area:'Coastal Waters Near Saco Bay',headline:'Headline',description:'Description',instruction:'Instruction'};
 const feedUrlOnly={id:'https://api.weather.gov/alerts/urn:oid:2.49.0.1.840.0.feed-copy',properties:{event:'Small Craft Advisory',effective:start,expires:end,areaDesc:'Coastal Waters Near Saco Bay',headline:'Headline',description:'Description',instruction:'Instruction'}};
 assert.deepEqual(filterPresented([feedUrlOnly],[presented],true),[]);
});
