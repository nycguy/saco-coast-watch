# ISSUE-014 research checkpoint

Date: 2026-12-28T14:50:26Z
Issue: https://github.com/nycguy/saco-coast-watch/issues/14  
Branch: `research/issue-14-coastal-model-evidence`  
Baseline: `d5a55a59ab7872b186f785ace5118bce7c876465`  
Assignment commit: `36b4f5bcc904b8c41858643af9c77bad59730141`  
Evidence-register commit: `363207ea3ea15eb387c5ab54cc69d38efa8f3f70`

## Executive finding

Issue #14 is admitted as a bounded research-evidence assignment, not as a new model-build or forecast-scoring session. Existing work already covers most of the proposed science:

- GIS-003/GIS-004 cover Saco terrain, water geometry, chart bathymetry, Camp Ellis reference context and the dynamic-model gate.
- SCI-001/SCI-002 cover targeted bathymetry/datum work, historical evidence, spatial validation and the remaining scientific gates.
- FCST-001/FCST-002 cover issued-source identity, archive rules, prospective capture design and pair eligibility.
- STORM-001 covers the December 2026 event capture/validation boundary.

The non-duplicative work completed here is a repository-first provenance and gap reconciliation plus a bounded zero-cost public retrieval attempt. NOAA CO-OPS January 2024 astronomical predictions and a NOAA/NWS STOFS transition notice were retrieved and hash-recorded, but neither is an as-issued forecast archive. Maine, ArcGIS and NOMADS hosts remained blocked by CONNECT-tunnel HTTP 403. The current record therefore still does not establish ME-CFRM provenance or an operational Maine model endpoint, does not provide original January 2024 as-issued forecast snapshots, and does not support a forecast-skill statistic.

## Reconciled ownership and overlap

| Existing task | Current disposition | ISSUE-014 treatment |
| --- | --- | --- |
| GIS-003 | Partial scope; provisional water AOI, incomplete bathymetry, datum and calibration gaps | Reuse report; no terrain re-acquisition |
| GIS-004 | Partial scope; 3DHP/ENC evidence qualified, continuous surface and sensor-zero gates open | Reuse source metadata; no dynamic run |
| SCI-001 | Partial scope; W00449/H12726 and datum context acquired, direct tie unresolved | Reuse blockers; no new inquiry |
| SCI-002 | Continuation with scientific gates open | Do not write its branch or repeat its backlog |
| FCST-001 | Partial scope; two current issued products, zero eligible pairs | Reuse source register and pair inventory |
| FCST-002 | Partial scope; 278 candidates, zero eligible pairs; activation not authorized | Do not provision or activate collection |
| STORM-001 | Raw capture stopped; post-event validation held at zero eligible pairs | Do not restart capture or invent snapshots |

The assignment owns only `research/issue-14/**` on this branch. It does not own any existing research branch or production path.

## Findings

### ME-CFRM provenance

No verified ME-CFRM primary-source record was present in the inspected repository artifacts. Direct Maine and ArcGIS retrieval returned CONNECT-tunnel HTTP 403, and a GitHub code search found no source record in the SacoCast repository. Therefore the following remain unknown, rather than inferred:

- sponsor and contractor;
- ADCIRC/SWAN configuration, domain and resolution;
- scenario definitions and whether outputs are static risk scenarios or operational forecasts;
- release/version history, maintenance and contact;
- data downloads/APIs, licensing and redistribution terms.

Decision: do not treat ME-CFRM as an operational forecast or propose an integration until a primary-source record is retrieved, hashed and independently reviewed.

### Operational alternatives

The existing FCST evidence gives the only qualified operational-source results in this checkpoint:

- NWS GYX grid `waveHeight`: one real current run; it is a model-grid value, not a Portland gauge or Camp Ellis beach forecast.
- NWS Gray RR9 Camp Ellis: one real as-issued total-water product in ft MLLW; it is point-specific, and its component decomposition is not available.
- NOAA Portland CO-OPS: 367 observations and 480 astronomical predictions were captured in FCST-001; a fresh January 2024 prediction response was also retrieved and hash-recorded in `PUBLIC-RETRIEVAL-20261228.json`. Predictions are not issued forecasts and remain excluded from skill calculations.
- NDBC 44007: direct request returned HTTP 403 in FCST-001; no bytes or statistics are claimed.
- STOFS, ETSS, GoMOFS and broader NWPS/NOS comparison: a NOAA/NWS STOFS transition notice was retrieved as documentation only; the required version, coverage, cadence, datum, lead-time and skill evidence remains open. NOMADS archive retrieval was blocked.

Decision: the existing RR9/grid sources may remain research evidence, but no source is promoted to a local hazard predictor or skill claim by this checkpoint.

### January 2024 forensic verification

The repository reports these observed Portland peaks:

| Event | Portland observed peak | Peak timestamp | Pre-peak as-issued snapshots | Status |
| --- | --- | --- | --- | --- |
| 2024-01-10 | 13.834 ft MLLW | Unknown in this checkpoint | None verified | Observation is repository-reported; forecast timeline unavailable |
| 2024-01-13 | 14.572 ft MLLW | Unknown in this checkpoint | None verified | Observation is repository-reported; forecast timeline unavailable |

GIS-003 also reports Camp Ellis values of 8.53 ft and 9.43 ft in its native published radar context. They were not converted to Portland MLLW. No 24h/12h/6h/3h forecast crest, issue time, lead time or error is reported. This is intentional: current endpoints, hindcasts, astronomical predictions and post-event summaries cannot be relabeled as issued forecasts.

### Saco Bay utility

The existing science record remains decisive:

- the Phase III terrain collar covers 7.338408 km² of a 113.581003 km² computational domain (6.461%); that is not continuous offshore or seabed coverage;
- GIS-004 reports 287 NOAA ENC depth areas, 311 contours and 1,498 soundings, but these are chart-derived native-datum evidence, not a continuous local elevation surface;
- six VDatum samples provide a modeled MLLW-in-NAVD88 context of 1.515–1.522 m with 0.117 m reported uncertainty, but no direct Camp Ellis sensor-zero tie;
- no independent spatial calibration/validation set is qualified.

Decision: no dynamic model, local flood extent, overtopping/runup, road closure, property impact or safe-passage claim is supportable from this checkpoint.

## Scientific and cost gates

All of the following remain closed:

1. ME-CFRM primary provenance/access/license gate.
2. Original January 2024 as-issued forecast archive gate.
3. Compatible forecast/observation pair and minimum-cohort skill gate; current qualified count remains 0.
4. Continuous local bathymetry/common vertical reference gate.
5. Camp Ellis sensor-zero continuity gate.
6. Independent spatial calibration/validation gate.
7. Rights/redistribution gates for restricted or private records.
8. Independent regular-Chat review of this exact checkpoint.

No production, main, Worker/D1, schedule, notification, subscriber, deployment, credential, external-correspondence or paid-service change occurred.

## Reproducibility

The machine-readable evidence register is at `docs/research/issue-14/EVIDENCE-REGISTER.json`. It records source roles, URLs, retrieval state, repository evidence, datum/units, limitations and the exact external-network blocker.

Repository-only retrieval examples:

```sh
curl -L 'https://api.github.com/repos/nycguy/saco-coast-watch/contents/docs/forecast-verification/FCST-001-SOURCE-REGISTER.json?ref=research/coastal-forecast-verification'
curl -L 'https://api.github.com/repos/nycguy/saco-coast-watch/contents/research/coastal-terrain-and-flood-modeling/metadata/phase4-source-retrieval.json?ref=research/coastal-terrain-and-flood-modeling'
```

Save the returned UTF-8 `content`, record the GitHub blob SHA, and run `sha256sum` on the saved bytes. These commands reproduce repository evidence only; they do not prove current reachability of an external URL.

## Acceptance disposition

Status: `checkpoint_completed_partial_scope`  
Independent review: required and not yet performed.  
External-source acquisition: partial; NOAA documentation/prediction endpoints retrieved, Maine/ArcGIS/NOMADS blocked.
Forecast skill: not claimed.  
Dynamic modeling: not run.  
Production eligibility: false.

## Next action

After the blocked hosts are reachable, resume this same branch and retrieve only the missing primary records: ME-CFRM provenance/data-access documents; versioned STOFS/ETSS/GoMOFS/NWPS/NOS documentation; and archived January 2024 pre-peak forecast snapshots. Preserve original bytes or page captures, UTC/ET timestamps, datum, license, URL and SHA-256. The retrieved CO-OPS prediction and STOFS notice are retained as non-qualifying evidence. Then request independent regular-Chat review against this report. Do not reopen existing FCST/GIS/SCI/STORM assignments or change release gates.
