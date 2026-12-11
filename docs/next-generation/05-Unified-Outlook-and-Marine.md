> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Unified Coastal Outlook and Marine Intelligence

Use UTC internally and America/New_York for labels, including repeated DST hours with offsets. Default next 72 hours, expanded past 24 hours and 7/14-day tide-only views. Each series stops at its actual horizon. No extrapolation or zero-filling.

Preserve lanes: Portland observed/tide/model (ft MLLW), Camp Ellis official total-water point (ft MLLW, separate lane), offshore buoy observations, official marine-zone forecast intervals with Wave Detail, point weather intervals, and official alert effective/onset/expiry. A shared cursor shows original valid times and nearest-sample distance. Hourly rendering is a presentation choice, never a source-resolution claim. Water interpolation is bounded by source cadence and gap policy; no cross-gap smoothing. Categorical intervals retain their native bounds. Circular direction interpolation uses vectors; never arithmetic 359°/1° averaging.

Initial impact-window experiment is a transparent truth table (science.py): official hazard takes precedence; missing required inputs yields Insufficient Data; coincident elevated inputs yields Additional Attention; one elevated input yields Elevated Conditions. Numeric trigger selection, wind orientation and calibrated duration are **not accepted**. Preserve existing high-water windows until retrospective paired comparison proves added value. Require at least one example where the combined display changes a useful decision and counterexamples where tide-only/wave-only context must not create flooding claims.

Routine/elevated are contextual application labels; Official Hazard Period must link exact product/zone; Improving requires multiple comparable fresh time intervals; insufficient data never becomes routine. Do not issue new notifications from this experiment.

Marine forecast first path: parse and attribute ANZ154 (coverage must still be verified geometrically) from retrieved CWFGYX text, keeping original prose available. Wave Detail appears for some intervals, not all. Alternative: test NOAA wave model point subset/GRIB for Hs, periods, directional partitions and spectral coverage; NOMADS request failed this pass. No operational forecast-grid integration proven. Regional offshore conditions remain offshore.

## Targeted Follow-Up

See [15-Targeted-Findings.md](15-Targeted-Findings.md) for successful bounded river acquisition, actual NWS wave grid variables and spectral consistency tests. Earlier failed/unbounded requests remain evidence; they do not negate the follow-up success. These findings refine, but do not complete, the scientific acceptance gates.
