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
