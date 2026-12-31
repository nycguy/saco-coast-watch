import datetime as dt
import json
import pathlib
import tempfile
import subprocess
import os
import io
import urllib.error
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import production_health
import workflow_metrics
from publication_guard import check
from refresh_due import due, deploys_application
from reliability_metrics import assess
import record_operational_validation as recorder
from verify_data_delivery import verify_convergence, resolve

class ReliabilityTests(unittest.TestCase):
    def test_workflow_windows_keep_cancellations_and_partial_runs_visible(self):
        rows=[{'id':i,'created_at':'2026-12-10T00:'+stamp+'Z','conclusion':state,'status':'completed','event':'repository_dispatch','head_sha':'a'*40} for i,stamp,state in [(1,'03:00','success'),(2,'10:33','success'),(3,'20:40','cancelled')]]
        with patch.dict(os.environ,{'GH_TOKEN':'unit-token','GITHUB_REPOSITORY':'owner/repo'}),patch.object(workflow_metrics.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps({'workflow_runs':rows}).encode())):
            result=workflow_metrics.collect('2026-12-10T00:00:52Z')
        self.assertEqual(result['initial_partial_window_runs'],1)
        self.assertEqual(result['observed_slots'],2)
        self.assertEqual(result['successful_run_slots'],1)
        self.assertEqual(result['conclusions']['cancelled'],1)
        self.assertEqual(len(result['runs']),3)

    def test_jitter_does_not_create_false_missing_cron_opportunities(self):
        entries=[{'checked_at':'2026-12-10T00:'+stamp+'Z','protocol':'authoritative-ref-v2','status':'healthy','integrity_verified':True} for stamp in ('00:52','10:45','20:51','30:44')]
        result=assess(entries,dt.datetime(2026,12,10,0,30,55,tzinfo=dt.timezone.utc))
        self.assertEqual(result['expected_10_minute_opportunities'],3)
        self.assertEqual(result['verified_healthy_slots'],3)
        self.assertEqual(result['missing_or_unhealthy_slots'],0)
        self.assertEqual(result['initial_partial_window_samples'],1)

    def test_failed_and_absent_cron_windows_remain_in_denominator(self):
        entries=[{'checked_at':'2026-12-10T00:00:52Z','protocol':'authoritative-ref-v2','status':'healthy','integrity_verified':True}, {'checked_at':'2026-12-10T00:10:45Z','protocol':'authoritative-ref-v2','status':'healthy','integrity_verified':True}, {'checked_at':'2026-12-10T00:20:45Z','protocol':'authoritative-ref-v2','status':'unavailable','integrity_verified':False}]
        result=assess(entries,dt.datetime(2026,12,10,0,30,55,tzinfo=dt.timezone.utc))
        self.assertEqual(result['missing_or_unhealthy_slots'],2)
        self.assertEqual(result['failed_samples'],1)
        self.assertAlmostEqual(result['observed_delivery_success_fraction'],1/3)

    def test_initial_partial_window_is_explicit_not_a_fictitious_cron_target(self):
        entry={'checked_at':'2026-12-10T00:00:52Z','protocol':'authoritative-ref-v2','status':'healthy','integrity_verified':True}
        result=assess([entry],dt.datetime(2026,12,10,0,0,52,tzinfo=dt.timezone.utc))
        self.assertEqual(result['expected_10_minute_opportunities'],0)
        self.assertIsNone(result['observed_delivery_success_fraction'])

    def test_only_application_payload_changes_trigger_application_deployment(self):
        for path in ['index.html','js/publication.mjs','css/app.css','eastcast/app.mjs','push-sw.js','favicon.svg']:
            self.assertTrue(deploys_application('push',[path]),path)
        self.assertTrue(deploys_application('push',['scripts/refresh_due.py']))
        self.assertTrue(deploys_application('push',['prototypes/inundation-explorer/index.html']))
        self.assertFalse(deploys_application('push',['.github/workflows/update-wind-and-publish.yml','tests/test_workflow_contract.py']))
        self.assertFalse(deploys_application('repository_dispatch',['index.html']))
        self.assertTrue(deploys_application('workflow_dispatch',[]))
        self.assertTrue(deploys_application('push',None))

    def test_superseded_cohort_preserves_failed_workflow_evidence(self):
        manifest={'manifest_schema_version':1,'published_at':'2026-12-10T00:00:00Z','publication_id':'a','delivery':{'protocol':'authoritative-ref-v2'},'datasets':{'wind':{'generated_at':'2026-12-10T00:00:00Z','max_age_minutes':45}}}
        with tempfile.TemporaryDirectory() as directory:
            history=pathlib.Path(directory)/'history.json';output=pathlib.Path(directory)/'out.json'
            history.write_text(json.dumps({'entries':[],'assessment':{'started_at':'2026-12-09T23:00:00Z'},'workflow_metrics':{'conclusions':{'failure':1}}}))
            with patch.dict(os.environ,{'GITHUB_ACTIONS':'true','GH_TOKEN':''}),patch.object(recorder,'fetch_manifest',return_value=manifest),patch.object(recorder,'probe',return_value={'application':{'available':True,'release_available':False},'worker':{'available':True}}):
                recorder.run('base',history,output,now=dt.datetime(2026,12,10,0,5,tzinfo=dt.timezone.utc))
            result=json.loads(output.read_text())
            self.assertEqual(result['assessment']['status'],'pending')
            self.assertEqual(result['cohort_history'][0]['workflow_metrics']['conclusions']['failure'],1)

    def test_authoritative_discovery_never_reads_stale_mutable_objects(self):
        revision='a'*40
        with patch('verify_data_delivery.urllib.request.urlopen',return_value=io.BytesIO(json.dumps({'object':{'sha':revision}}).encode())) as request,patch('verify_data_delivery.fetch',side_effect=AssertionError('mutable cache read')):
            base=resolve('https://raw.githubusercontent.com/nycguy/saco-coast-watch/data-delivery/current')
        self.assertEqual(base,'https://raw.githubusercontent.com/nycguy/saco-coast-watch/'+revision+'/current')
        self.assertIn('/git/ref/heads/data-delivery',request.call_args.args[0].full_url)

    def test_invalid_authoritative_reference_is_never_accepted(self):
        with patch('verify_data_delivery.urllib.request.urlopen',return_value=io.BytesIO(b'{"object":{"sha":"bad"}}')):
            with self.assertRaisesRegex(RuntimeError,'invalid authoritative'):
                resolve('https://raw.githubusercontent.com/nycguy/saco-coast-watch/data-delivery/current')

    def test_service_probe_identifies_itself_and_checks_real_worker_configuration(self):
        class Response:
            status=200
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self):return b'SacoCast 20261228-coastal-alert-1' if self.application else b'{"configurationReady":true,"cron":{"available":true}}'
        def open_request(request,timeout):
            self.assertIn('SacoCast-Operations',request.get_header('User-agent'))
            response=Response();response.application=request.full_url==production_health.APP;return response
        with patch.object(production_health.urllib.request,'urlopen',side_effect=open_request):
            result=production_health.probe()
        self.assertTrue(result['application']['release_available']);self.assertTrue(result['worker']['available'])

    def test_service_probe_does_not_hide_http_rejection(self):
        with patch.object(production_health.urllib.request,'urlopen',side_effect=urllib.error.HTTPError('url',403,'denied',{},None)):
            result=production_health.probe()
        self.assertFalse(result['worker']['available']);self.assertEqual(result['worker']['http_status'],403)

    def test_non_fast_forward_push_prevents_concurrent_publication_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory);remote=root/'remote.git'
            def git(*args, cwd=root, check=True):
                return subprocess.run(['git','-c','user.name=Reliability Test','-c','user.email=test@example.invalid',*args],cwd=cwd,check=check,capture_output=True,text=True)
            git('init','--bare','--initial-branch=data-delivery',str(remote))
            seed=root/'seed';git('clone',str(remote),str(seed))
            (seed/'publication.json').write_text('seed')
            git('add','.',cwd=seed);git('commit','-m','seed',cwd=seed);git('push','origin','HEAD:data-delivery',cwd=seed)
            left=root/'left';right=root/'right'
            for clone in (left,right):git('clone',str(remote),str(clone))
            for clone in (left,right):
                (clone/'publication.json').write_text(clone.name)
                git('add','.',cwd=clone);git('commit','-m',clone.name,cwd=clone)
            git('push','origin','HEAD:data-delivery',cwd=left)
            rejected=git('push','origin','HEAD:data-delivery',cwd=right,check=False)
            self.assertNotEqual(rejected.returncode,0)
            self.assertEqual(git('--git-dir='+str(remote),'show','HEAD:publication.json').stdout,'left')

    def test_validation_clock_waits_for_live_application_release(self):
        manifest={'manifest_schema_version':1,'published_at':'2026-12-10T00:00:00Z','publication_id':'a','delivery':{'protocol':'authoritative-ref-v2'},'datasets':{'wind':{'generated_at':'2026-12-10T00:00:00Z','max_age_minutes':45}}}
        with tempfile.TemporaryDirectory() as directory:
            output=pathlib.Path(directory)/'out.json'
            with patch.dict(os.environ,{'GITHUB_ACTIONS':'true','GH_TOKEN':''}),patch.object(recorder,'fetch_manifest',return_value=manifest),patch.object(recorder,'probe',return_value={'application':{'available':True,'release_available':False},'worker':{'available':True}}):
                recorder.run('base',None,output,now=dt.datetime(2026,12,10,0,5,tzinfo=dt.timezone.utc))
            self.assertEqual(json.loads(output.read_text())['assessment']['status'],'pending')

    def test_duplicate_primary_backup_request_skips_but_manual_release_runs(self):
        now=dt.datetime(2026,12,10,0,5,tzinfo=dt.timezone.utc)
        for event in ('schedule','repository_dispatch'):
            self.assertFalse(due(event,'2026-12-10T00:00:00Z',now))
            self.assertTrue(due(event,'2026-12-09T23:50:00Z',now))
        self.assertTrue(due('push','2026-12-10T00:00:00Z',now))

    def test_concurrent_or_older_publication_rejected(self):
        for stamp in ['2026-12-09T00:00:00Z','2026-12-10T00:00:00Z']:
            with self.assertRaises(ValueError):
                check({'published_at':'2026-12-10T00:00:00Z','publication_id':'a'}, {'published_at':stamp,'publication_id':'b'})
    def test_newer_valid_publication_is_success(self):
        expected={'published_at':'2026-12-10T00:00:00Z','publication_id':'a'}
        newer={'published_at':'2026-12-10T00:10:00Z','publication_id':'b'}
        with patch('verify_data_delivery.resolve',return_value='immutable'),patch('verify_data_delivery.verify',return_value=newer):
            self.assertEqual(verify_convergence('mutable',expected),newer)
    def test_delayed_pointer_over_60_seconds_does_not_mix_payloads(self):
        expected={'published_at':'2026-12-10T00:00:00Z','publication_id':'a'}
        with patch('verify_data_delivery.resolve',return_value='immutable'),patch('verify_data_delivery.verify',side_effect=[OSError('propagation')]*13+[expected]),patch('verify_data_delivery.time.sleep') as wait:
            self.assertEqual(verify_convergence('mutable',expected,attempts=14),expected)
            self.assertEqual(wait.call_count,13)
    def test_unavailable_sample_preserves_history(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'history.json';out=pathlib.Path(d)/'out.json'
            p.write_text(json.dumps({'entries':[{'checked_at':'2026-12-10T00:00:00Z','status':'healthy'}]}))
            with patch.object(recorder,'fetch_manifest',side_effect=TimeoutError('source timeout')):
                self.assertEqual(recorder.run('base',p,out,now=dt.datetime(2026,12,10,0,10,tzinfo=dt.timezone.utc)),1)
            entries=json.loads(out.read_text())['entries'];self.assertEqual(len(entries),2);self.assertEqual(entries[-1]['status'],'unavailable')
    def test_missing_slots_never_become_green_or_complete_early(self):
        e={'checked_at':'2026-12-10T00:00:00Z','protocol':'authoritative-ref-v2','status':'healthy','integrity_verified':True}
        result=assess([e],dt.datetime(2026,12,10,1,tzinfo=dt.timezone.utc))
        self.assertEqual(result['expected_10_minute_opportunities'],7)
        self.assertEqual(result['missing_or_unhealthy_slots'],6)
        self.assertEqual(result['status'],'collecting')
