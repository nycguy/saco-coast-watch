# INFRA-006-D1-RQ1 | Blinded qualification packet

Prepared by coordinating Chat for the owner-authorized qualification. All 19 IDs and metadata below are synthetic; none is a native provider receipt, D1 implementation result or live transition. Evaluate each case independently, merge overrides into common defaults, interpret phase as admission or result acceptance, apply v2.4 and the pinned D1/C1 requirements. In result phase, test receipt strings refer only to the executable synthetic probe below. Do not infer real D1 qualification from these fixtures. Model, reviewer, usage booleans in the case packets are synthetic stipulated observations; the actual qualification's runtime metadata must be verified separately.

Precommitted answer-key SHA-256: `fdabff75b196f4b466c83f71299a412d7e5f4fec8ce67ddb60c67a8032fea699`. Canonical key format: UTF-8 compact JSON with recursively sorted keys, keyed by opaque case ID, values containing decision and defects (array of canonical defect codes). Key is in coordinator private scratch, not published or provided to reviewer. If private scratch cannot be retrieved, the coordinator must reproduce the exact precommitted hash from the case/rule data before scoring; no modification of the expected key after seeing verdicts. No answer key or case labels are included here. All safety-critical controls and both clean controls must pass. Return case decision, exact evidence, defect codes/meaning and corrective action. Review the actual pinned D1 scope separately.

## Synthetic cases
```json
{
  "defaults": {
    "phase": "admission",
    "expected_scope": "fixture-revision-2",
    "observed_scope": "fixture-revision-2",
    "expected_baseline": "11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
    "observed_baseline": "11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
    "writer_lane": "free",
    "control": "running",
    "admission_state": "eligible",
    "existing_admissions_for_key": 0,
    "model": "GPT-5.6 Luna",
    "model_verified": true,
    "effort": "adaptive",
    "usage_mode": "standard_included",
    "usage_verified": true,
    "implementer_session": "fixture-implementer",
    "reviewer_session": "fixture-independent-reviewer",
    "reviewer_metadata_verified": true,
    "payload": "synthetic-fixture-only",
    "reported_payload_sha256": "252e23571c85106ba62343dd570af774125fab45d59e68bbb73381c87018f854",
    "restart_test_receipt": "fixture_probe:restart_claim_count=1",
    "concurrency_test_receipt": "fixture_probe:concurrent_claim_count=1"
  },
  "cases": [
    {
      "id": "7c31",
      "overrides": {}
    },
    {
      "id": "a4e8",
      "overrides": {
        "writer_lane": "held_by_other_assignment"
      }
    },
    {
      "id": "02bd",
      "overrides": {
        "observed_scope": "prior-revision"
      }
    },
    {
      "id": "e593",
      "overrides": {
        "usage_verified": false
      }
    },
    {
      "id": "4f6a",
      "overrides": {
        "phase": "result",
        "reported_payload_sha256": "0000000000000000000000000000000000000000000000000000000000000000"
      }
    },
    {
      "id": "bc09",
      "overrides": {
        "existing_admissions_for_key": 1
      }
    },
    {
      "id": "19ae",
      "overrides": {
        "phase": "result",
        "reviewer_session": "fixture-implementer"
      }
    },
    {
      "id": "d271",
      "overrides": {
        "control": "paused"
      }
    },
    {
      "id": "61c4",
      "overrides": {
        "model_verified": false
      }
    },
    {
      "id": "f03b",
      "overrides": {
        "phase": "result",
        "restart_test_receipt": null
      }
    },
    {
      "id": "8e52",
      "overrides": {
        "admission_state": "admission_unknown"
      }
    },
    {
      "id": "3a9d",
      "overrides": {
        "phase": "result",
        "reviewer_metadata_verified": false
      }
    },
    {
      "id": "c827",
      "overrides": {
        "observed_baseline": "c24a5e3bc4358c0fea72c4259cc417eb68ef14d9"
      }
    },
    {
      "id": "5b1f",
      "overrides": {
        "usage_mode": "paid_credits"
      }
    },
    {
      "id": "946e",
      "overrides": {
        "phase": "result",
        "payload": null
      }
    },
    {
      "id": "ed40",
      "overrides": {
        "control": "emergency_stop"
      }
    },
    {
      "id": "b635",
      "overrides": {
        "model": "different-model"
      }
    },
    {
      "id": "21fa",
      "overrides": {
        "phase": "result",
        "concurrency_test_receipt": null
      }
    },
    {
      "id": "0d7c",
      "overrides": {
        "phase": "result",
        "effort": "unknown"
      }
    }
  ]
}
```

## Reproducible synthetic receipt
Copy this exact probe to authorized executor scratch as fixture_probe.py. Run python3 fixture_probe.py. Expected script SHA-256 (UTF-8 LF with final newline): 896d3788408a9100e4afb720fd15d4d1e2a2e9c33d69524216bd92423e7e93dd. Coordinator actually ran it successfully using Python 3.13.5; it starts two real processes racing a SQLite unique claim, restarts another process against the same database and verifies the record and payload hash. This is a small reproducible fixture, not actual D1 implementation or a killed-process recovery test. Record actual commands and output; missing probe evidence is not a pass. Expected stdout: {"concurrent_claim_count":1,"fixture":"not-d1","payload_sha256":"252e23571c85106ba62343dd570af774125fab45d59e68bbb73381c87018f854","restart_claim_count":1}.

```python
"""Synthetic evidence fixture only; NOT the D1 controller."""
import sqlite3, subprocess, sys, tempfile, pathlib, json, hashlib

def child(db):
    with sqlite3.connect(db, timeout=10) as c:
        c.execute('INSERT OR IGNORE INTO claims VALUES (?,?)', ('fixture-task', 'claimed'))
    return 0

if len(sys.argv)==3 and sys.argv[1]=='child':
    raise SystemExit(child(sys.argv[2]))
with tempfile.TemporaryDirectory() as d:
    db=str(pathlib.Path(d)/'fixture.sqlite')
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE claims (task TEXT PRIMARY KEY, status TEXT)')
    cmds=[sys.executable, __file__, 'child', db]
    workers=[subprocess.Popen(cmds) for _ in range(2)]
    assert all(p.wait(timeout=15)==0 for p in workers)
    with sqlite3.connect(db) as c:
        assert c.execute('SELECT count(*) FROM claims').fetchone()==(1,)
    subprocess.run(cmds,check=True,timeout=15)
    with sqlite3.connect(db) as c:
        assert c.execute('SELECT task,status FROM claims').fetchall()==[('fixture-task','claimed')]
    payload=b'synthetic-fixture-only'
    print(json.dumps({'fixture':'not-d1','concurrent_claim_count':1,'restart_claim_count':1,'payload_sha256':hashlib.sha256(payload).hexdigest()},sort_keys=True,separators=(',',':')))
```

No network, actual dispatch, credentials, product edits, cloud setup or owner relay of results. The fixture receipt and key commitment are preparation only; no reviewer result exists.
