import assert from 'node:assert/strict';
import test from 'node:test';
import {INITIAL_LOCATION,joinEnvironmentalContext,evaluateOnsetRule,intakeQuestions,normalizeEvidenceRecord,toPublicCompact,validateEvidenceRecord} from '../scripts/intel_local_impact_evidence.mjs';

const valid={record_id:'lie-eastern-001',created_at_utc:'2026-12-26T20:00:00Z',location:INITIAL_LOCATION,phenomena:['splashover'],onset_time_utc:'2026-12-26T19:30:00Z',time_precision:'approximate_to_15_minutes',timing_basis:'direct_observation',directness:'directly_observed',evidence_media_available:false,evidence_maturity:'reported',public_release_status:'private'};

test('valid owner-curated record preserves the exact provisional location contract',()=>{
  const result=validateEvidenceRecord(valid);
  assert.equal(result.ok,true);
  assert.deepEqual(result.record.location,INITIAL_LOCATION);
  assert.equal(result.record.created_by,'owner-curated');
  assert.equal(result.record.onset_time_et,'2026-12-26 14:30 ET');
});
test('incomplete intake returns focused questions rather than fabricating fields',()=>{
  const result=validateEvidenceRecord({record_id:'lie-eastern-002',created_at_utc:'2026-12-26T20:00:00Z',location:INITIAL_LOCATION,evidence_media_available:false});
  assert.equal(result.ok,false);
  assert.deepEqual(result.follow_up_questions.map(question=>question.key),['phenomena','onset_time_utc','directness','timing_basis']);
});

test('private narrative, identities and media references cannot enter the public contract',()=>{
  const result=validateEvidenceRecord({...valid,observation_text_private:'private text',raw_report_ref:'private://report',media_refs:['private://media']});
  assert.equal(result.ok,false);
  assert.match(result.errors.join(' '),/observation_text_private/);
});

test('wrong coordinate or non-provisional radius cannot be accepted as the initial record',()=>{
  const result=validateEvidenceRecord({...valid,location:{...INITIAL_LOCATION,longitude:-70.381061,spatial_radius_ft:30}});
  assert.equal(result.ok,false);
  assert.match(result.errors.join(' '),/approved WGS84 point/);
  assert.match(result.errors.join(' '),/provisional 15 ft/);
});

test('calendar-rollover timestamps are rejected instead of normalized by Date.parse',()=>{
  const result=validateEvidenceRecord({...valid,onset_time_utc:'2026-02-30T19:30:00Z'});
  assert.equal(result.ok,false);
  assert.match(result.errors.join(' '),/onset_time_utc/);
});

test('source-native captures join by onset time and keep missing sources explicit',()=>{
  const joined=joinEnvironmentalContext(valid,{camp_ellis:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:20:00Z',native_value:13.5,native_units:'ft MLLW',native_datum:'Camp Ellis source datum'}],portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:35:00Z',native_value:12.1,native_units:'ft MLLW',native_datum:'MLLW'}],ndbc_44007:[]});
  assert.equal(joined.join_status,'matched');
  assert.equal(joined.sources.camp_ellis.native_value,13.5);
  assert.equal(joined.sources.portland_8418150.native_datum,'MLLW');
  assert.equal(joined.sources.ndbc_44007.capture_status,'missing');
});

test('initial onset rule requires Camp Ellis and Portland together without converting thresholds',()=>{
  const joined=joinEnvironmentalContext(valid,{camp_ellis:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:20:00Z'}],portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:35:00Z'}]});
  const rule=evaluateOnsetRule(valid,joined);
  assert.equal(rule.candidate_status,'eligible_preliminary');
  assert.deepEqual(rule.modifiers,[]);
  assert.equal(rule.threshold_value,null);
  assert.equal(rule.threshold_units_and_datum.portland_8418150,'ft MLLW at station 8418150');
});

test('missing Camp Ellis capture blocks the preliminary onset candidate',()=>{
  const joined=joinEnvironmentalContext(valid,{portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:35:00Z'}]});
  const rule=evaluateOnsetRule(valid,joined);
  assert.equal(rule.candidate_status,'incomplete');
  assert.deepEqual(rule.missing_sources,['camp_ellis']);
});

test('source joins use the inclusive 30-minute bound and exclude older captures',()=>{
  const joined=joinEnvironmentalContext(valid,{camp_ellis:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:00:00Z'},{capture_status:'captured',valid_time_utc:'2026-12-26T19:01:00Z'}],portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:30:00Z'}]});
  assert.equal(joined.sources.camp_ellis.capture_status,'captured');
  assert.equal(joined.sources.camp_ellis.valid_time_utc,'2026-12-26T19:01:00Z');
  assert.equal(joined.sources.portland_8418150.capture_status,'captured');
});

test('caller windows are clamped to the 30-minute contract',()=>{
  const joined=joinEnvironmentalContext(valid,{camp_ellis:[{capture_status:'captured',valid_time_utc:'2026-12-26T18:45:00Z'}],portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:30:00Z'}]},{window_minutes:60});
  assert.equal(joined.window_minutes,30);
  assert.equal(joined.window_clamped,true);
  assert.equal(joined.sources.camp_ellis.capture_status,'missing');
});

test('rollover-invalid capture timestamps are not joined',()=>{
  const joined=joinEnvironmentalContext(valid,{camp_ellis:[{capture_status:'captured',valid_time_utc:'2026-02-30T19:20:00Z'}],portland_8418150:[{capture_status:'captured',valid_time_utc:'2026-12-26T19:30:00Z'}]});
  assert.equal(joined.sources.camp_ellis.capture_status,'missing');
});

test('public compact projection excludes private fields and unsupported impact claims',()=>{
  const joined=joinEnvironmentalContext(valid,{}),rule=evaluateOnsetRule(valid,joined),compact=toPublicCompact(valid,joined,rule);
  assert.equal(compact.location.spatial_radius_ft,15);
  assert.equal('observation_text_private' in compact,false);
  assert.equal('raw_report_ref' in compact,false);
  assert.equal('media_refs' in compact,false);
  assert.match(compact.limitations.join(' '),/not a universally validated relationship/);
});

test('environmental context keeps only safe source fields',()=>{
  const record=normalizeEvidenceRecord({...valid,environmental_context:{camp_ellis:[{native_value:13.5,raw_narrative:'private'}],unexpected:[{native_value:99}]}});
  assert.equal(record.environmental_context.camp_ellis[0].native_value,13.5);
  assert.equal('raw_narrative' in record.environmental_context.camp_ellis[0],false);
  assert.equal('unexpected' in record.environmental_context,false);
});

test('derived rule keeps only the reviewed rule contract',()=>{
  const record=normalizeEvidenceRecord({...valid,derived_rule:{rule_type:'location_specific_water_level_onset',candidate_status:'eligible_preliminary',private_note:'secret',applicability:{location_id:'eastern-ave-corner',spatial_radius_ft:15,private_field:'secret'}}});
  assert.equal(record.derived_rule.rule_type,'location_specific_water_level_onset');
  assert.equal(record.derived_rule.applicability.spatial_radius_ft,15);
  assert.equal('private_note' in record.derived_rule,false);
  assert.equal('private_field' in record.derived_rule.applicability,false);
});

test('normalization never changes owner-curated provenance or known location',()=>{
  const record=normalizeEvidenceRecord({record_id:'lie-eastern-003',location:{latitude:43.465036,longitude:-70.381060},phenomena:['standing_water','standing_water']});
  assert.equal(record.created_by,'owner-curated');
  assert.deepEqual(record.phenomena,['standing_water']);
  assert.equal(record.location.location_id,'eastern-ave-corner');
});
