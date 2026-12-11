> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Targeted Research Follow-Up

## River acquisition succeeded after correcting the query

USGS OGC endpoint with explicit datetime bounds returned 192 records:96 discharge and96 gage-height observations for December10,2026. Latest observed time23:45 UTC; discharge3010 ft³/s and gage height4.56 ft, both provisional. Metadata confirms **Saco River at Cornish, Maine**, coordinates approximately43.8081,-70.7817. Stage datum must be obtained from station metadata before any elevation comparison; it is not Portland MLLW. The API self links identify canonical ogcapi/v1 even though requested v0 redirects/aliases. Use canonical v1 in proposed production design. One successful request does not prove sustained publication latency; request pagination/time-filter/rate-limit tests remain required. Upstream display is now conditionally feasible; compound predictions remain unvalidated.

## Actual NWS coastal grid contains partial wave guidance

The authoritative points response resolves GYX/70,49. Its forecast-grid response has19 waveHeight intervals (meters),34 wavePeriod intervals (seconds),20 wavePeriod2 intervals, but zero waveDirection, primary/secondary swell height/direction and windWaveHeight values. Actual polygon spans roughly-70.3902 to-70.3555 and43.4682 to43.4933. Height samples include0 and0.3048m; do not relabel coarse or zero grid values as precise local breaking conditions. Determine official field definitions and cell marine applicability before selecting this connector. This is a better near-term candidate than declaring wave forecasts unavailable after a failed NOMADS request, but it does not satisfy the required full directional/partition forecast.

ANZ154 metadata confirms Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out25NM. Preserve this regional zone extent and compare exact polygon coverage rather than assigning all neighboring shorelines identical local conditions. CWFGYX Wave Detail remains a useful text alternative. NOMADS dated wave directory returned403 and no forecast grid files were downloaded.

## Actual wave spectra support an energy-period experiment

Reconstructed finite-band moments with trapezoidal integration from 44007 density bins; Hm0=4√m0 compared at2,093 exact timestamps with NDBC published heights. Mean absolute difference0.0308723m. Latest spectrum23:50 UTC: Hm0≈0.4173m vs published0.4m, Te≈5.0627s, Tm02≈3.7628s vs table average period3.8s. This supports numerical consistency of the parser/integration with rounded buoy data. It is **not independent instrument validation**, not nearshore transformation, and not a calibrated impact index. Frequency bounds/edge treatment and spectral-unit documentation still need explicit review. Deep-water energy flux is not released because applicability/depth has not been established.

## UI and engineering follow-up

Prototype initial320px check failed on select minimum width. CSS now constrains control widths/min-width and the original failure log is retained. Four-width/ten-scenario final smoke outputs and screenshots are in evidence. Existing repository validation uses isolated Playwright1.60.0 and its bundled Chromium148.0.7778.96; initial unpinned1.62 run is not the final pinned evidence.

Framework release v1.0.0 resolves50e35ece6acbe0fd640d250a6dd18691b263b03f. Current4d4b7f0 differs only PROJECT_STATE and two operational documents; skill source unchanged. No research/scientific/security/product-specific skill exists in the approved v1 skill set; apply standards and direct scientific evidence rather than inventing skill coverage.
