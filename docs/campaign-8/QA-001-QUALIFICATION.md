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
all 27 manifest hash checks, exact AOI-version assertions, the Extension II,
published Extension III and qualified Extension IV scientific gate assertions,
the roadway QC consumer suite, and isolated PWA/notification qualification.
The repaired road CSV now matches its manifest. The current engineering run
passed the final deterministic 386-test Python suite and 273 Node/Worker controls. The isolated legacy
harness now reaches the real remote-tile assertion (18 requested, 0 loaded,
blank fraction 0.9871) instead of accidentally testing a stale candidate
server. This closes the engineering reproducibility, Extension IV consumer,
PWA contract, roadway consumer and qualified Extension V/VI consumer scopes;
it does not close physical-device, HTTPS-owner, scientific maturity, OPS-001,
NOTIFY-004/005 or production gates. Optional webcam dependency isolation is
covered by focused collector, history-continuity and workflow-contract tests.

The Extension VII continuation added exact compact-artifact hash/byte checks,
historical station-role and coverage regressions, NDBC QC and zero-pair
forecast-gate checks, hypothetical network semantics, exact-AOI building
unknown/absence controls and terrain uncertainty null-field controls. The full
deterministic suite passed 390 Python and 273 Node/Worker tests. Extension VII,
V/VI, roadway-QC and research browser smoke passed at 390/1440 CSS px. No
Extension VIII handoff was qualified or silently substituted.
