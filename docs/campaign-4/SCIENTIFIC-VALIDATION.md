# Scientific Validation

## Reproduced calculations

- Portland station is `8418150`; its vertical reference is MLLW.
- Thresholds are equality-inclusive: minor 12.0 ft, moderate 13.0 ft, major 14.0 ft.
- The detector uses only qualified source rows, retains observed/predicted role distinctions, uses the nominal 30-minute retained cadence, and terminates an episode at an unsupported gap. It does not interpolate crossings.
- The recovered eligible archives contain 937,688 unique Portland observations, 921,179 qualified observations, 942,480 predictions, 932,420 unique Camp Ellis timestamps, 19,983 eligible NDBC wave records, 98 threshold episodes, and 54 descriptive clusters.
- Independent January 2024 calculations reproduce Portland peaks of 13.834 ft at 13:42 UTC and 14.572 ft at 17:06 UTC; predictions of 9.884 ft and 11.202 ft; Camp Ellis native peaks of 8.53 ft and 9.43 ft; and NDBC significant wave-height maxima of 6.98162 m and 6.64030 m. The complete method and archive hashes are in `evidence/ENG-005-FULL-HISTORICAL-VALIDATION.md`.

## Datum and role review

Portland observed and astronomical values are MLLW. Camp Ellis remains a native USGS gage measurement reference; its values are not subtracted from Portland MLLW. Terrain and bathymetry are not treated as interchangeable with either gauge reference. Contract tests reject unlabeled datums, unsupported cross-datum subtraction, incompatible units, and unsupported measured/modelled operations.

## Local, offshore, and impact evidence

Offshore significant wave height is not presented as breaking surf or local runup. The current bounded event library has incomplete wave, river, and impact coverage; missing evidence remains missing. Threshold exceedance is not described as a storm and is not treated as evidence of damage. Existing impact fields are evidence-linked context only.

## Limitations and unresolved review items

- The full recovered NOAA archive supports descriptive temporal analysis but not trend, return-period, or annual-causality claims.
- NDBC cmanwx coverage is partial; missing months remain unavailable, not zero.
- UNE redistribution rights remain unresolved; adapters stay fixture/access-blocked.
- No authoritative Camp Ellis-to-Portland datum relationship was available.
- Forecast verification requires archived issued forecasts and independent forecast-observation pairs; no accuracy claim is made.
- Saco Pilot 01 terrain, AOI, road, connectivity, and inundation products were not fabricated while the terrain Work session remains incomplete.
- Browser validation is emulated Chromium at specified viewports; no physical iPhone or assistive-technology session was performed.
