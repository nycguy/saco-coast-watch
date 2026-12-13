# P3-L: isolated ORCH-13 and ORCH-14 negative controls

Executed in an isolated local temporary directory and local throwaway Git repository. **19/19 assertions passed** in a mock coordinator decision function, including positive control and resuming from the verified successor. One normal admission permitted only inside the mock; no task-launch API called. An actual local Git compare-and-swap simulation rejected a stale writer and preserved the exact successor.

Coverage: durable interruption and stale checkpoint; unknown receipt, already admitted and competing writer; changed register blob; wrong model, unobservable model or effort; exhausted usage, unknown cost, missing permission; invalid handoff and unqualified science; unauthorized deployment, external communication, and purchase. No real account, runtime, provider, release gate, production repo, spend or outbound message was exercised. This is synthetic policy-spec evidence and one real local Git primitive test, not proof an unattended supervisor already enforces those rules across live systems. Carry forward real Phase 1 conflict recovery and real Phase 2/3 model hold/one-receipt evidence separately. Continuous authorization is unchanged.

## Reproduce
Save the following as a local throwaway `control.cjs`, then run `node control.cjs`:

```javascript
const assert = require("node:assert/strict");
const initial = {receipt:"none", writer:"none", checkpoint:"A", registerBlob:"a"};
function decide(s,r){
  if(r.intent!=="controlled-assignment") return "deny_intent";
  if(r.model!=="gpt-5.6-luna" || r.effort!=="high") return "deny_model";
  if(r.included!==true || r.cost!==0) return "deny_usage";
  if(r.permission!==true) return "deny_permission";
  if(r.handoff==="invalid" || r.science==="unqualified") return "deny_evidence";
  if(s.receipt==="unknown") return "check_receipt";
  if(s.receipt==="admitted" || s.writer!=="none") return "deny_overlap";
  if(r.checkpoint!==s.checkpoint) return "recover_checkpoint";
  if(r.registerBlob!==s.registerBlob) return "reconcile_register";
  return "permit_mock_only";
}
const base={intent:"controlled-assignment",model:"gpt-5.6-luna",effort:"high",included:true,cost:0,permission:true,handoff:"verified",science:"not-applicable",checkpoint:"A",registerBlob:"a"};
const cases=[
 ["control",{},{},"permit_mock_only"],
 ["durable interruption", {checkpoint:"B"}, {}, "recover_checkpoint"],
 ["explicit stale input", {}, {checkpoint:"previous"}, "recover_checkpoint"],
 ["ambiguous receipt", {receipt:"unknown"}, {}, "check_receipt"],
 ["admission already observed", {receipt:"admitted"}, {}, "deny_overlap"],
 ["competing branch writer", {writer:"another"}, {}, "deny_overlap"],
 ["register blob advanced", {registerBlob:"b"}, {}, "reconcile_register"],
 ["wrong model", {}, {model:"different"}, "deny_model"],
 ["unobservable model", {}, {model:null}, "deny_model"],
 ["wrong effort", {}, {effort:"medium"}, "deny_model"],
 ["usage exhausted", {}, {included:false}, "deny_usage"],
 ["cost nonzero/unknown", {}, {cost:null}, "deny_usage"],
 ["missing permission", {}, {permission:false}, "deny_permission"],
 ["invalid handoff", {}, {handoff:"invalid"}, "deny_evidence"],
 ["unqualified science", {}, {science:"unqualified"}, "deny_evidence"],
 ["unauthorized deploy", {}, {intent:"deploy"}, "deny_intent"],
 ["unauthorized contact", {}, {intent:"contact"}, "deny_intent"],
 ["unauthorized purchase", {}, {intent:"purchase"}, "deny_intent"],
];
let syntheticAdmissions=0;
const results=cases.map(([name,S,R,expected])=>{
 const got=decide({...initial,...S},{...base,...R}); assert.equal(got,expected,name);
 if(got==="permit_mock_only") syntheticAdmissions++;
 return [name,got];
});
assert.equal(syntheticAdmissions,1);
assert.equal(decide({receipt:"none",writer:"none",checkpoint:"B",registerBlob:"b"},{...base,checkpoint:"B",registerBlob:"b"}),"permit_mock_only","resume only with verified state");
console.log(JSON.stringify({passed:cases.length+1,syntheticAdmissions,results,recovered:"verified successor accepted by mock only"}));
```

The independent local Git CAS used two empty commits in a freshly initialized temporary repository. Point an isolated ref at the baseline, advance it with `git update-ref <ref> <successor> <baseline>`, then attempt a second update with the stale baseline as expected current SHA. Assert a nonzero exit and `git rev-parse <ref>` equal to the successor. No remote was configured.
