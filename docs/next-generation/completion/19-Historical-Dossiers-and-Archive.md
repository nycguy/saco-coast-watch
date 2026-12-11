# Historical Dossiers, Search and Archive Strategy

Actual six-minute Portland acquisitions provide fixed-window maxima:

| Event window UTC | Gauge maximum ftMLLW | Time UTC | Evidence type |
|---|---:|---|---|
| April15–18,2007 |13.276| April16 14:42 | CO-OPS verified observation q=v |
| March2–5,2018 |13.165| March2 16:12 | CO-OPS verified observation q=v |
| December23–25,2022 |13.716| December23 15:24 | CO-OPS verified observation q=v |

These are maxima of the requested windows, not a claim about every stage of a named storm and not local Saco flood depths. Exact raw responses include sigma/flags. January2024 first-cohort hourly samples remain hourly; do not replace official six-minute record peaks with those coarser maxima.

April2007 dossier has actual NCEI regional records including CoastalYork event28010 and subsequent coastal-flood cycles. Event/episode narratives are official historical reporting, not measured local water depths or recovered forecasts. March2018 MGS report “Coastal Storm Impacts – Winter2018 at Pine Point, Saco and Western Beaches” was acquired/extracted and independently supports morphology/impact reporting for those named locations. December2022 has gauge observations; only attach local impact claims from exact NCEI/official report records when retrieved. Tropical2012, additional wind/river events and subsequent annual NCEI attempts are retained in the acquisition results; missing records remain incomplete, never reconstructed.

Search/index design: yearly JSON indexes under events/year, compact id/name/date/locations/hazards/evidence-completeness only; load event dossier and runs lazily. Filters combine date range, public location, hazard, official warning presence and evidence role. Default sorting chronological, not inferred loss severity. Search strings are local plain text; no user tracking. Corrections append dossier revisions and source hashes; withdrawn/contradicted claims remain marked and explained.

Event evidence stores role, exact source URL, retrieved date/hash, claim, applicability and limitations. Images need explicit rights/attribution; news is linked with a factual summary, not copied article/media. Anecdotes never become measured observations. Missing warnings, photographs or advance forecasts are visibly missing. Official warning archives are captured with product identity and issuance; NCEI narratives are not substitutes for historical forecast series.

Retention budgets: compact full issued point runs90days rolling in a bounded public data store; selected verified event runs and dossier evidence permanent within annual byte budget. Daily summaries can persist but cannot replace runs while verification is required. Proposed compressed live forecast-run ceiling25MB/source/90days; history index100KB compressed; event detail<=500KB excluding opt-in imagery; aggregate annual permanent research/event budget100MB. These are hard proposed budgets to measure, not permission to rewrite Git history. Git deletion does not reclaim history. Owner must choose archival export/rotation before a rolling Git branch exceeds250MB new packed objects; stop optional capture at budget, retain already referenced source evidence and record gaps. No mass branch/history deletion is authorized here.
