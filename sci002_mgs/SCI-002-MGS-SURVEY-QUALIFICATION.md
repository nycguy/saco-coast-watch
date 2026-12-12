# SCI-002 MGS Survey Qualification

## Result

The private MGS-NSS archive was reassembled from its existing two Drive chunks and independently verified:

- 35,018,111 bytes
- SHA-256 `6ce317f99e3376911d77f31c5c07c0d0f404d0e4cca3f4a94e88005b263febee`
- 417,175 unique records
- 202,688 records in the Phase III primary research AOI
- 412,677 records in the computational domain
- 0 missing geometry, timestamps, or elevations
- 0 duplicate OBJECTIDs
- horizontal CRS EPSG:26919
- elevation field `Elev_m_NAVD`

This is a source-qualification result, not a release of the point cloud.

## Survey segmentation

The public layer exposes 41 date-based events when segmented by `Beach_Name` plus UTC calendar date. `SurveyGroupName` is populated only for the Camp Ellis Fall 2016 and Camp Ellis Summer 2017 records. Saco, Old Orchard Beach, and the later Camp Ellis records do not carry a usable survey-group identifier, so their UTC date is the narrowest defensible event key.

The event records, bounds, counts, AOI membership, elevation distributions, and populated survey-group names are preserved in [SCI-002-MGS-SURVEY-QUALIFICATION.json](sci002_mgs/SCI-002-MGS-SURVEY-QUALIFICATION.json).

## Reproducible change screen

A conservative descriptive screen was recomputed from the JSONL archive:

- adjacent date events only
- primary AOI only
- EPSG:26919 10 m cells
- at least three points in each event-cell
- median elevation per event-cell
- 22 event pairs
- 1,318 same-cell comparisons
- median delta -0.01795 m
- 5th to 95th percentile -0.25633 m to +0.16895 m
- raw range -0.73016 m to +1.30850 m
- 58.27% of deltas negative

The within-cell median absolute deviation proxy is not a survey error estimate. It reflects local sampling and seabed heterogeneity. It was retained only as a diagnostic.

## Scientific qualification

No qualified seabed-change cells are released. The public schema and recovered metadata do not provide:

- source-specific vertical or horizontal accuracy
- instrument or sensor lineage
- processing lineage
- tidal or water-level correction lineage
- stable track-footprint controls
- an independent error budget or minimum detectable change

The later Camp Ellis events also do not provide a reliable ordered track sequence in the returned records. The data therefore support event segmentation, coverage accounting, and private descriptive screening only. They do not support an interpreted erosion/accretion map, calibration target, forecast input, or production visualization.

The layer metadata has empty description and copyright fields. Public queryability is not treated as redistribution permission. Further public redistribution of the 417,175-point dataset remains halted pending source-specific rights qualification.

## Remaining scientific gate

A qualified seabed-change product requires authoritative survey-level accuracy and processing metadata, defensible vertical consistency, stable-footprint or independently controlled overlap, and rights for the intended derivative use. The current MGS evidence does not pass those gates.
