# Phase III Vertical Datum Evidence

## Finding

The USGS Camp Ellis series is published with the parameter label `Gage height, feet [Feet above NAVD88, radar]`. The station metadata also contains a separate site-altitude field reported as 0 ft with a 4.3 ft DEM accuracy. The site-altitude field does not establish the radar sensor zero or prove a surveyed tie between the measurement reference and NAVD88.

The defensible contract is therefore:

1. Preserve Camp Ellis values in their native published reference and label them exactly as reported.
2. Do not silently convert Camp Ellis values to Portland MLLW or apply Portland thresholds to Camp Ellis.
3. Treat Camp Ellis values as NAVD88-reported radar gage heights with unresolved sensor-reference uncertainty.
4. Keep all static terrain scenarios explicitly hypothetical NAVD88 scenarios.

## Evidence reviewed

- USGS station `432742070225401` description and time-series metadata.
- NOAA historical tidal station `8418606` metadata and benchmark relationship.
- NOAA VDatum service coverage and a cross-check at Camp Ellis.
- NOAA Portland station `8418150` datum and threshold conventions.
- Phase II UNE acquisition and datum review records.

The NOAA Camp Ellis tidal station was a historical local tidal station. Its published relationships include local tidal datums, but those relationships do not by themselves make the USGS radar record directly interchangeable with NAVD88 terrain. The VDatum cross-check returned approximately MLLW to NAVD88 = -1.522 m with approximately 0.117 m modeled uncertainty for the queried location. This is useful as an uncertainty-labeled cross-check, not a proof of the USGS sensor datum.

## Required implementation rule

Portland minor, moderate and major thresholds remain 12, 13 and 14 ft MLLW at Portland only. A Portland MLLW value must never be compared directly with a NAVD88 terrain cell. If a future transformation is used, the source grid, epoch, location, uncertainty and native measurement reference must be stored with every result.

## Remaining dependency

The missing evidence is a direct authoritative tie from the Camp Ellis radar measurement reference to a surveyed vertical datum, including sensor-history changes. Until that evidence is found, the research branch must not produce a calibrated Camp Ellis-to-terrain water-surface transformation or an operational local threshold.
