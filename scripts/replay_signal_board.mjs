#!/usr/bin/env node
/* Deterministic, test-only replay runner for the Signal Board contract. */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url);
const {buildSignalBoard}=require('../js/signal-board.js');
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
export const DEFAULT_FIXTURE=path.join(ROOT,'tests/fixtures/signal_board_replay.json');

function isObject(value){return value&&typeof value==='object'&&!Array.isArray(value);}
export function deepMerge(base,override){
  if(!isObject(base)||!isObject(override))return override;
  const result={...base};
  for(const [key,value] of Object.entries(override))result[key]=isObject(value)&&isObject(result[key])?deepMerge(result[key],value):value;
  return result;
}
function expectMatch(actual,expected,pathName){
  for(const [key,value] of Object.entries(expected||{})){
    const current=actual?.[key],currentPath=pathName?pathName+'.'+key:key;
    if(key==='contradictionsAtLeast'){
      if(!Array.isArray(actual?.contradictions)||actual.contradictions.length<value)throw Error(`${currentPath}: expected at least ${value}, got ${actual?.contradictions?.length??'missing'}`);
    }else if(isObject(value))expectMatch(current,value,currentPath);
    else if(current!==value)throw Error(`${currentPath}: expected ${JSON.stringify(value)}, got ${JSON.stringify(current)}`);
  }
}
export function summarize(board){
  return{
    state:board.state,
    currentStatus:board.current.status,
    currentQuality:board.quality.observation,
    currentBand:board.current.band.key,
    comparisonStatus:board.comparison24.status,
    forecast24Status:board.forecast24.status,
    forecast72Status:board.forecast72.status,
    comparisonDelta:board.comparison24.delta,
    comparisonBaselineAt:board.comparison24.previousAt?new Date(board.comparison24.previousAt).toISOString():null,
    comparisonCurrentAt:board.comparison24.currentAt?new Date(board.comparison24.currentAt).toISOString():null,
    forecast24Peak:board.forecast24.peak?.v??null,
    forecast24PeakAt:board.forecast24.peak?.t?new Date(board.forecast24.peak.t).toISOString():null,
    forecast72Peak:board.forecast72.peak?.v??null,
    forecast72PeakAt:board.forecast72.peak?.t?new Date(board.forecast72.peak.t).toISOString():null,
    alertsStatus:board.alerts.status,
    modelQuality:board.quality.model,
    briefingQuality:board.quality.briefing,
    contradictions:board.contradictions,
    provenance:{
      evaluation_at:board.provenance.evaluation_at,
      next24_start:board.provenance.forecast_windows.next24.start_exclusive,
      next24_end:board.provenance.forecast_windows.next24.end_inclusive,
      next72_end:board.provenance.forecast_windows.next72.end_inclusive,
      fixed_baseline_at:board.provenance.fixed_baseline_at,
      comparison_current_at:board.provenance.comparison_current_at
    }
  };
}
export function loadReplayFixture(filename=DEFAULT_FIXTURE){
  const fixture=JSON.parse(fs.readFileSync(filename,'utf8'));
  if(fixture.schema_version!==1||!isObject(fixture.base)||!Array.isArray(fixture.scenarios))throw Error('Invalid Signal Board replay fixture');
  return fixture;
}
export function runReplay(filename=DEFAULT_FIXTURE){
  const fixture=loadReplayFixture(filename),report=[];
  for(const scenario of fixture.scenarios){
    const at=Date.parse(scenario.at);
    if(!Number.isFinite(at))throw Error(`${scenario.id}: invalid anchor ${scenario.at}`);
    const input=deepMerge(fixture.base,scenario.input||{});
    input.at=at;
    const board=buildSignalBoard(input);
    const summary=summarize(board);
    try{expectMatch(summary,scenario.expect,scenario.id);report.push({id:scenario.id,pass:true,summary});}
    catch(error){report.push({id:scenario.id,pass:false,error:String(error.message||error),summary});}
  }
  return report;
}
function main(){
  const filename=process.argv[2]||DEFAULT_FIXTURE,report=runReplay(filename),failed=report.filter(row=>!row.pass);
  if(process.argv.includes('--json'))console.log(JSON.stringify(report,null,2));
  else for(const row of report)console.log(`${row.pass?'PASS':'FAIL'} ${row.id}${row.pass?'':` — ${row.error}`}`);
  if(failed.length)process.exitCode=1;
  else if(!process.argv.includes('--json'))console.log(`Signal Board replay lab: ${report.length} scenarios passed`);
}
if(import.meta.url===`file://${process.argv[1]}`)main();
