# WAVE-001 owner report

Date: 2026-12-12 UTC  
Branch: `research/coastal-wave-splashover-science`

## Result

WAVE-001 recovered and reviewed the original NOAA/NWS coastal flood nomogram
publication, qualified representative live wave records, and executed a
dependency-free analytical benchmark suite. The work establishes a reproducible
science path but does not create an operational wave, runup or splashover
forecast.

## Nomogram finding

The 2009 NOAA technical attachment describes a semi-empirical combined water
level and wave-impact display for southwest Maine and the New Hampshire
seacoast. Its published method used ADCIRC/East Atlantic Water Level Forecast
guidance and Wave Watch III nearshore wave guidance. The historical source
describes a local relationship based on storm records and surveyed storms, but
the accessible publication does not provide the fitted coefficients, digitized
calibration rows or an executable warning-line definition. No coefficient was
reconstructed from a figure. This is an important negative finding because a
visual threshold cannot be treated as an official reproducible forecast rule.

## Actual source evidence

The acquisition captured actual records from NERACOOS ERDDAP B01 waves and
meteorology, the two publicly catalogued UNE Spotters, and NDBC 44007. The
qualification product records source hashes, time windows, missingness and
value ranges. The retrieved counts were:

| Source | Rows | Valid target values | Time coverage |
|---|---:|---:|---|
| NERACOOS B01 waves | 1,000 | 1,000 | 2026-11-01 to 2026-12-12 |
| NERACOOS B01 meteorology | 5,990 | 5,990 | 2026-11-01 to 2026-12-12 |
| UNE SPOT-32787C | 3,790 | 1,891 | 2026-11-01 to 2026-12-12 |
| UNE SPOT-32905C | 3,730 | 1,862 | 2026-11-01 to 2026-12-12 |
| NDBC 44007 realtime | 6,428 | 3,088 wave heights | moving realtime window |

These are descriptive comparative inputs only. NDBC 44007 is offshore, B01 is
another offshore/shelf reference, and the Spotters are local but permission-
gated for redistribution. B01's retrieved depth field is zero/unusable and was
not treated as bathymetry.

## Executed numerical benchmarks

The benchmark code solves the linear dispersion relation, evaluates group
velocity, checks energy-flux-like shoaling, applies Snell-law refraction, caps
wave height with a generic depth-limited breaker constraint, and evaluates the
published Stockdon 2-percent runup relationship on synthetic inputs. Results
include a dispersion residual of approximately `1.1e-16`, a 2.0-m synthetic
wave transforming to 2.183 m before any site-specific dissipation, and a
synthetic Stockdon runup value of 1.633 m. Those values are unit-test evidence,
not observations or predictions for Camp Ellis.

Tests also cover malformed inputs, nonphysical directions, conservation-like
behavior in the no-refraction case, breaking limits and deterministic output.

## Model decision

SWAN 41.51 is the preferred future offshore-to-nearshore spectral model once
the bathymetry and boundary gates are met. XBeach is a later, localized
surf-zone/overwash sensitivity candidate where sandy beach geometry and
structure/dune inputs are sufficient. SFINCS is appropriate for future
compound inundation routing, not as the primary wave-transformation solver.
EurOtop 2018 is the structure-specific overtopping method candidate, but it
requires measured crest and structure geometry that this campaign does not
have. The current implementation therefore stops at analytical benchmarks.

## Remaining blockers

- Continuous local bathymetry and common vertical reference remain unresolved
  under SCI-001.
- No independent nearshore wave/runup/splashover observation set is yet
  permission-cleared and spatially matched to Camp Ellis structures.
- The NOAA nomogram's coefficients and calibration data remain unavailable in
  machine-readable form.
- EXPOSURE-001 must qualify structure geometry and crest elevations before any
  EurOtop or XBeach actual-site experiment.
- No actual-site dynamic modeling, calibration, overtopping discharge or
  forecast skill claim is supported.

No production, `main`, schedule, notification, Worker/D1, or deployment state
changed.
