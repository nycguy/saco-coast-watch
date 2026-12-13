# ENG-009 QA-001 qualification

The independent QA boundary is preserved from ENG-008 and extended with a
version-aware Campaign VIII qualifier. The assembled candidate is checked for
immutable dataset hashes, exact task/campaign identity, the SCI-002 checkpoint,
research fixture non-observation status, private URL absence, HTTPS-only review
input, and legacy route preservation.

The older full-dist QA findings remain individually visible: they apply to the
legacy artifact contract and are not silently relabelled as candidate-green.
The online-first PWA decision keeps offline-data caching non-applicable. The
legacy root and EastCast routes remain intact and are tested separately from
the isolated candidate.

Targeted continuation QA added the upstream GIS-005 product suite (3 tests),
all 27 manifest hash checks, exact AOI-version assertions, the Extension II
and published Extension III scientific gate assertions, and the roadway QC
consumer suite. The repaired road CSV now matches its manifest. The current
engineering run passed 364 Python tests and 272 Node/Worker controls. This
closes the engineering reproducibility discrepancy and roadway consumer scope;
it does not close physical-device, HTTPS-owner, scientific maturity, or
production gates.
