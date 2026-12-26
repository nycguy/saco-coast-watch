/* Private Local Impact Evidence contract. Test-only; never loaded by the public app. */
export const LOCAL_IMPACT_SCHEMA_VERSION=1;
export const INITIAL_LOCATION=Object.freeze({
  location_id:'eastern-ave-corner',
  location_name:'Eastern Ave corner',
  latitude:43.465036,
  longitude:-70.381060,
  coordinate_reference:'WGS84',
  spatial_radius_ft:15,
  spatial_radius_status:'provisional'
});
export const PHENOMENA=Object.freeze(['splashover','overwash','roadway_flooding','standing_water','erosion_or_debris']);
export const EVIDENCE_MATURITY=Object.freeze(['reported','corroborated','analogue_eligible','validated_relationship']);
export const SOURCE_CONTRACT=Object.freeze({
  camp_ellis:{role:'NWS official forecast guidance',native_measurement:'Camp Ellis total-water forecast point'},
  portland_8418150:{role:'NOAA Portland gauge observation',native_measurement:'Portland station 8418150 water level'},
  ndbc_44007:{role:'NOAA offshore buoy observation',native_measurement:'Offshore wind and wave context'},
  nws:{role:'NWS official alert or forecast',native_measurement:'Official alert/forecast context'},
  cameras:{role:'Official camera capture',native_measurement:'Visual context, not a measurement'}
});

const ISO=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{3}))?)?Z$/;
const PRIVATE_KEYS=new Set(['observation_text_private','raw_report_ref','media_refs','location_notes','reviewer_notes','identity','contact','private_media']);
const SAFE_CAPTURE_KEYS=new Set(['capture_status','native_value','native_units','native_datum','observation_or_forecast','issue_time_utc','valid_time_utc','retrieval_time_utc','observation_time_utc','frame_time_utc','source_url','alert_identity','alert_status','camera_identity','frame_ref','wave_height','wave_period','wave_direction','wind_speed','gust']);
const has=(object,key)=>Object.prototype.hasOwnProperty.call(object||{},key);
const stringValue=(value)=>typeof value==='string'?value.trim():'';
function validIso(value){
  if(typeof value!=='string')return false;
  const match=value.match(ISO);if(!match)return false;
  const [,year,month,day,hour,minute,second='0',millisecond='0']=match;
  const date=new Date(Date.UTC(Number(year),Number(month)-1,Number(day),Number(hour),Number(minute),Number(second),Number(millisecond)));
  return Number.isFinite(date.getTime())&&date.getUTCFullYear()===Number(year)&&date.getUTCMonth()===Number(month)-1&&date.getUTCDate()===Number(day)&&date.getUTCHours()===Number(hour)&&date.getUTCMinutes()===Number(minute)&&date.getUTCSeconds()===Number(second)&&date.getUTCMilliseconds()===Number(millisecond);
}
const unique=(values)=>[...new Set(values)];
function easternTime(utc){
  if(!validIso(utc))return'';
  const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(Date.parse(utc));
  const values=Object.fromEntries(parts.filter(part=>part.type!=='literal').map(part=>[part.type,part.value]));
  return `${values.year}-${values.month}-${values.day} ${values.hour}:${values.minute} ET`;
}
function safeEnvironmentalContext(input={}){
  const safe={};
  for(const source_key of Object.keys(SOURCE_CONTRACT)){
    const rows=Array.isArray(input[source_key])?input[source_key]:[];
    safe[source_key]=rows.filter(row=>row&&typeof row==='object').map(row=>Object.fromEntries(Object.entries(row).filter(([key])=>SAFE_CAPTURE_KEYS.has(key))));
  }
  return safe;
}
function safeDerivedRule(input){
  if(!input||typeof input!=='object')return null;
  const thresholdDatum=input.threshold_units_and_datum&&typeof input.threshold_units_and_datum==='object'?Object.fromEntries(['camp_ellis','portland_8418150'].filter(key=>typeof input.threshold_units_and_datum[key]==='string').map(key=>[key,input.threshold_units_and_datum[key]])):{};
  const applicability=input.applicability&&typeof input.applicability==='object'?{location_id:typeof input.applicability.location_id==='string'?input.applicability.location_id:'',spatial_radius_ft:Number(input.applicability.spatial_radius_ft)}:{};
  return{
    rule_type:typeof input.rule_type==='string'?input.rule_type:'',
    trigger_sources:Array.isArray(input.trigger_sources)?input.trigger_sources.filter(key=>Object.hasOwn(SOURCE_CONTRACT,key)):[],
    trigger_mode:typeof input.trigger_mode==='string'?input.trigger_mode:'',
    modifiers:Array.isArray(input.modifiers)?input.modifiers.filter(value=>typeof value==='string'):[],
    threshold_value:input.threshold_value===null||Number.isFinite(input.threshold_value)?input.threshold_value:null,
    threshold_units_and_datum:thresholdDatum,
    threshold_is_approximate:Boolean(input.threshold_is_approximate),
    rule_status:typeof input.rule_status==='string'?input.rule_status:'',
    applicability,
    candidate_status:typeof input.candidate_status==='string'?input.candidate_status:'',
    missing_sources:Array.isArray(input.missing_sources)?input.missing_sources.filter(key=>Object.hasOwn(SOURCE_CONTRACT,key)):[]
  };
}

export function intakeQuestions(draft={}){
  const questions=[];
  if(!Array.isArray(draft.phenomena)||!draft.phenomena.length)questions.push({key:'phenomena',question:'Which observed phenomenon applies: splashover, overwash, roadway flooding, standing water, or erosion/debris?'});
  if(!validIso(draft.onset_time_utc))questions.push({key:'onset_time_utc',question:'What is the best known onset time in Eastern Time, and how precise is it?'});
  if(!['directly_observed','reported_by_contact','derived_from_media'].includes(draft.directness))questions.push({key:'directness',question:'Was this directly observed, reported by a contact, or derived from media?'});
  if(!draft.timing_basis)questions.push({key:'timing_basis',question:'What supports the timing: direct observation, photo timestamp, video timestamp, witness statement, or sequence inference?'});
  if(!has(draft,'evidence_media_available'))questions.push({key:'evidence_media_available',question:'Were any private photos or videos available? Store only a private reference, never the media in this public repository.'});
  return questions;
}

export function normalizeEvidenceRecord(input={}){
  const location={...INITIAL_LOCATION,...(input.location||{})};
  const phenomena=Array.isArray(input.phenomena)?unique(input.phenomena.map(stringValue).filter(Boolean)):[];
  return{
    schema_version:LOCAL_IMPACT_SCHEMA_VERSION,
    record_id:stringValue(input.record_id),
    created_at_utc:stringValue(input.created_at_utc),
    created_by:'owner-curated',
    source_role:stringValue(input.source_role)||'first_hand_owner_observation',
    location,
    phenomena,
    onset_time_utc:stringValue(input.onset_time_utc),
    onset_time_et:easternTime(input.onset_time_utc),
    peak_time_utc:stringValue(input.peak_time_utc),
    peak_time_et:easternTime(input.peak_time_utc),
    recovery_time_utc:stringValue(input.recovery_time_utc),
    recovery_time_et:easternTime(input.recovery_time_utc),
    time_precision:stringValue(input.time_precision),
    timing_basis:stringValue(input.timing_basis),
    directness:stringValue(input.directness),
    evidence_media_available:Boolean(input.evidence_media_available),
    follow_up_questions:Array.isArray(input.follow_up_questions)?input.follow_up_questions.map(stringValue).filter(Boolean):[],
    evidence_maturity:stringValue(input.evidence_maturity)||'reported',
    public_release_status:stringValue(input.public_release_status)||'private',
    environmental_context:safeEnvironmentalContext(input.environmental_context),
    derived_rule:safeDerivedRule(input.derived_rule)
  };
}

export function validateEvidenceRecord(input={},options={}){
  const record=normalizeEvidenceRecord(input),errors=[];
  if(!/^lie-[a-z0-9-]{3,80}$/.test(record.record_id))errors.push('record_id must be an opaque lie-* identifier');
  if(!validIso(record.created_at_utc))errors.push('created_at_utc must be a UTC ISO timestamp');
  if(!['first_hand_owner_observation','owner_curated_local_report'].includes(record.source_role))errors.push('source_role is not an allowed owner-curated role');
  if(record.location.location_id!==INITIAL_LOCATION.location_id||record.location.location_name!==INITIAL_LOCATION.location_name)errors.push('location must be the approved Eastern Ave corner record');
  if(record.location.coordinate_reference!=='WGS84'||record.location.latitude!==INITIAL_LOCATION.latitude||record.location.longitude!==INITIAL_LOCATION.longitude)errors.push('location coordinates must remain the approved WGS84 point');
  if(record.location.spatial_radius_ft!==15||record.location.spatial_radius_status!=='provisional')errors.push('initial location radius must remain provisional 15 ft');
  if(!record.phenomena.length||record.phenomena.some(value=>!PHENOMENA.includes(value)))errors.push('phenomena must contain only known observed classes');
  if(!validIso(record.onset_time_utc))errors.push('onset_time_utc is required and must be UTC');
  for(const key of ['peak_time_utc','recovery_time_utc'])if(record[key]&&!validIso(record[key]))errors.push(`${key} must be UTC when present`);
  if(record.peak_time_utc&&validIso(record.onset_time_utc)&&Date.parse(record.peak_time_utc)<Date.parse(record.onset_time_utc))errors.push('peak_time_utc cannot precede onset_time_utc');
  if(record.recovery_time_utc&&validIso(record.onset_time_utc)&&Date.parse(record.recovery_time_utc)<Date.parse(record.onset_time_utc))errors.push('recovery_time_utc cannot precede onset_time_utc');
  if(!['exact','approximate_to_minute','approximate_to_15_minutes','approximate_to_hour','date_only'].includes(record.time_precision))errors.push('time_precision is required');
  if(!['direct_observation','photo_timestamp','video_timestamp','witness_statement','inferred_from_sequence'].includes(record.timing_basis))errors.push('timing_basis is required');
  if(!['directly_observed','reported_by_contact','derived_from_media'].includes(record.directness))errors.push('directness is required');
  if(!EVIDENCE_MATURITY.includes(record.evidence_maturity))errors.push('evidence_maturity is invalid');
  if(!['private','review_pending','derived_only','released_compact'].includes(record.public_release_status))errors.push('public_release_status is invalid');
  if(!options.allowPrivateRefs)for(const key of PRIVATE_KEYS)if(has(input,key)&&input[key])errors.push(`${key} is private and cannot enter this public contract`);
  return{ok:errors.length===0,errors,record,follow_up_questions:errors.length?intakeQuestions(input):[]};
}

function captureTime(capture){const value=capture?.valid_time_utc||capture?.observation_time_utc||capture?.frame_time_utc||'';return validIso(value)?Date.parse(value):NaN;}
function sourceCapture(source_key,captures,at,windowMinutes){
  const rows=Array.isArray(captures?.[source_key])?captures[source_key]:[];
  const matches=rows.filter(row=>row&&row.capture_status==='captured'&&Number.isFinite(captureTime(row))&&Math.abs(captureTime(row)-at)<=windowMinutes*60000).sort((a,b)=>Math.abs(captureTime(a)-at)-Math.abs(captureTime(b)-at));
  return matches[0]||{source_key,capture_status:'missing',native_value:null,native_units:null,native_datum:null};
}
export function joinEnvironmentalContext(record,captures={},options={}){
  const at=Date.parse(record?.onset_time_utc||'');
  const requestedWindow=Number(options.window_minutes),windowMinutes=Number.isFinite(requestedWindow)?Math.min(30,Math.max(0,requestedWindow)):30;
  const joined={};
  for(const source_key of Object.keys(SOURCE_CONTRACT))joined[source_key]=sourceCapture(source_key,captures,at,windowMinutes);
  return{join_status:Number.isFinite(at)&&joined.camp_ellis.capture_status==='captured'&&joined.portland_8418150.capture_status==='captured'?'matched':'partial',window_minutes:windowMinutes,window_clamped:Number.isFinite(requestedWindow)&&requestedWindow!==windowMinutes,anchor_time_utc:Number.isFinite(at)?new Date(at).toISOString():null,sources:joined};
}

export function evaluateOnsetRule(record,joined){
  const required=['camp_ellis','portland_8418150'];
  const missing=required.filter(key=>joined?.sources?.[key]?.capture_status!=='captured');
  return{
    rule_type:'location_specific_water_level_onset',
    trigger_sources:required,
    trigger_mode:'both source-native values captured within the join window',
    modifiers:[],
    threshold_value:null,
    threshold_units_and_datum:{camp_ellis:'source-native; no conversion',portland_8418150:'ft MLLW at station 8418150'},
    threshold_is_approximate:true,
    rule_status:'preliminary_documented_precedent',
    applicability:{location_id:record?.location?.location_id||INITIAL_LOCATION.location_id,spatial_radius_ft:15},
    candidate_status:missing.length?'incomplete':'eligible_preliminary',
    missing_sources:missing
  };
}

export function toPublicCompact(record,joined,rule){
  return{
    schema_version:LOCAL_IMPACT_SCHEMA_VERSION,
    record_id:record.record_id,
    location:{location_id:record.location.location_id,location_name:record.location.location_name,spatial_radius_ft:15,spatial_radius_status:'provisional'},
    phenomena:record.phenomena,
    onset_time_utc:record.onset_time_utc,
    evidence_maturity:record.evidence_maturity,
    source_roles:Object.entries(joined?.sources||{}).map(([source_key,value])=>({source_key,capture_status:value.capture_status,role:SOURCE_CONTRACT[source_key]?.role||'unknown',valid_time_utc:value.valid_time_utc||null})),
    rule_status:rule?.candidate_status||'incomplete',
    limitations:['One documented observation is not a universally validated relationship.','Camp Ellis and Portland values remain source-native; no local flood depth, road safety, closure, routing or property claim is derived.','Local Impact Evidence is hidden from the public UI until separately authorized reviewed evidence exists.']
  };
}
