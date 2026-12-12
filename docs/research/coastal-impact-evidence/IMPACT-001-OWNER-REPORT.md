# IMPACT-001: Historical Coastal Impact Evidence Library

Date: 2026-12-12 UTC  
Repository: `nycguy/saco-coast-watch`  
Branch: `research/coastal-impact-evidence`  
Checkpoint: `f0eac004355a48a9447b2cd1f64d8f2a115a1d44` (research deliverables; final checkpoint commit follows)

## Result

IMPACT-001 produced a provenance-first, machine-readable historical evidence
library for Saco Bay and adjacent southern Maine. It prioritizes the December
23, 2022 event and the January 10 and January 13, 2024 events. The library
contains 3 event dossiers and 16 evidence records: 3 NOAA Portland gauge
measurements, 2 independently sourced Camp Ellis native-gage peaks from the
verified DATA-003 reconstruction, 3 Saco municipal records, 3 Biddeford
municipal records, 1 Old Orchard Beach record, and 4 regional/official context
records.

The public records keep measurements, reports, administrative actions and
secondary context distinct. Portland values remain MLLW; Camp Ellis values
remain native USGS gage height. No local flood depth, road water depth,
inundation polygon, wave runup, erosion volume or property-level damage is
inferred from a threshold, photograph, narrative or temporal association.

## Evidence coverage

| Event | Independent evidence | Actual findings |
|---|---:|---|
| 2022-12-23 | 3 | Portland 13.716 ft MLLW at 15:24Z; regional coastal York road/bridge flooding report; MGS 13.45-ft annualized/hourly context kept as a separate sampling series |
| 2024-01-10 | 3 | Portland 13.834 ft MLLW at 13:42Z; Camp Ellis native peak 8.53 ft at 14:18Z; state infrastructure/flooding context |
| 2024-01-13 | 10 | Portland 14.572 ft MLLW at 17:06Z; Camp Ellis native peak 9.43 ft at 17:00Z; NWS record statement; Saco access restriction, Camp Ellis damage and Eastern Avenue closure; Biddeford road closures and Pool Beach damage; OOB dune/beach/public-infrastructure damage |

The strongest future calibration/validation candidates are the paired
Portland/Camp Ellis station observations, followed by municipal road-access
windows and cross-community infrastructure/erosion reports. The candidate
inventory explicitly gates use on a defensible Camp Ellis datum tie, road
geometry and event-specific surveyed or rights-cleared impact data.

## Durable private source preservation

Eligible NOAA CO-OPS JSON responses and official NWS/Saco HTML source bytes were
preserved in the private Google Drive `SacoCast Research Data` evidence area.
The private manifest records 4 exact byte objects (3 JSON responses plus one
ZIP bundle containing 4 original HTML responses), totaling 239,026 bytes. The
largest object is 72,224 bytes, below the 20 MiB limit. Drive-reported SHA-256
matched local SHA-256 for every object, and ZIP integrity passed.

The first HTML uploads were normalized by the text connector and were excluded
from the verified manifest. The original HTML bytes were then preserved inside
an opaque ZIP bundle. Private Drive identifiers are intentionally absent from
this public report and the public datasets.

Biddeford, Old Orchard Beach, Maine Geological Survey, Southern Maine Planning
and Development Commission and Maine state pages were readable through the
authorized browser extractor but returned HTTP 403 to direct acquisition. They
are retained as source-linked summaries with the access limitation recorded;
no copyrighted image or article was copied or republished.

## Files

- `research/coastal-impact-evidence/IMPACT-001-EVIDENCE.json` — evidence records and event windows.
- `research/coastal-impact-evidence/IMPACT-001-EVENT-DOSSIERS.json` — event-level synthesis and non-claims.
- `research/coastal-impact-evidence/IMPACT-001-CALIBRATION-CANDIDATES.json` — prioritized independent candidates and gates.
- `research/coastal-impact-evidence/IMPACT-001-SOURCE-REGISTER.json` — provenance, rights and acquisition status.
- `research/coastal-impact-evidence/IMPACT-001-SCHEMA.json` — machine-readable contract.
- `scripts/validate_impact_evidence.py` and `tests/test_impact_evidence.py` — deterministic validation.

## Verification

Passed on this branch:

```text
python3 scripts/validate_impact_evidence.py
PASS: IMPACT-001 schema, provenance, coordinates, joins and 16 evidence records validated

python3 -m unittest tests/test_impact_evidence.py -v
3 tests passed
```

The validator checks event/evidence joins, required provenance, HTTPS source
URLs, WGS84 coordinate bounds, time precision, native measurement datum,
independence groups, explicit limitations, source-register coverage and the
absence of private Drive identifiers.

## Limitations and next actions

- No surveyed Saco Bay high-water mark was located in this campaign.
- No rights-cleared historical aerial/oblique imagery was retained.
- Camp Ellis measurement datum remains unresolved; no Portland threshold was
  transferred to it.
- Municipal records are authoritative for their reported actions or damage,
  but mostly lack exact coordinates, surveyed elevations and complete closure
  logs.
- No dynamic hindcast, model calibration score or flood prediction is supported
  by this library alone.

Next research should obtain an authoritative Camp Ellis datum tie, coordinate
road segments and closure intervals, and recover permission-cleared survey or
imagery products before any spatial model validation. No production, main,
Worker/D1, schedule, subscriber, notification or deployment state changed.
