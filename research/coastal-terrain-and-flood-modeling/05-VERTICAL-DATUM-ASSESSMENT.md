# Vertical datum assessment

## Current evidence

The acquired USGS South Coastal Maine 2020 DEM and NOAA NGS 2022–2023
topobathy tiles are meter-based UTM products with NAVD88/Geoid18 metadata
context. The MGS point service exposes an `Elev_m_NAVD` attribute. The NOAA
NCEI W00587 and W00589 BAG products are WGS84 UTM Zone 19 with MLLW depth.
Portland station 8418150 observations in the UNE research handoff are in ft
MLLW. USGS Camp Ellis station values remain native gage-height feet, and the
gage-height measurement reference has not been established as MLLW.

## Prohibited operation

Do not subtract a Portland 14.0 ft MLLW threshold from a NAVD88 terrain cell.
Do not treat a Camp Ellis native gage height as NAVD88 or MLLW. Do not add a
single local offset inferred from one storm.

## Defensible workflow

1. Keep terrain rasters labeled NAVD88/Geoid18 and preserve their acquisition
   dates.
2. Keep Portland observations and predictions labeled station 8418150, ft
   MLLW, with native timestamp and quality metadata.
3. Keep Camp Ellis observations labeled station
   `432742070225401`, native gage-height ft, with no operational conversion.
4. Keep MLLW BAG bathymetry in its own product family and do not blend it into
   NAVD88 surfaces.
5. Evaluate NOAA VDatum only after confirming coverage, transformation grid,
   epoch, source vertical datum and uncertainty for the exact locations. The
   transformation must be reproducible and independently checked against a
   local control point or compatible survey.
6. Until that evidence exists, use explicitly labeled local NAVD88 hypothetical
   scenarios and prohibit gauge-to-terrain operational mapping.

## Remaining dependency

The key unresolved scientific dependency is the local relationship between
Portland MLLW, Camp Ellis native gage height, local tidal surfaces and NAVD88
terrain. The research prototype does not force a conversion. This is the
correct result, not an incomplete unit conversion.

## Phase III evidence conclusion

The USGS station parameter label is `Feet above NAVD88, radar`. The station
site-altitude and DEM-accuracy fields are separate metadata and do not
establish the radar sensor-zero tie. NOAA 8418606 provides historical local
tidal-datum context, and a VDatum query provides an uncertainty-labeled
cross-check, but neither independently proves that the USGS measurement
reference can be transformed directly into a terrain-model water surface.
Preserve the reported Camp Ellis reference and keep terrain scenarios
hypothetical NAVD88 values until direct control evidence is acquired.
