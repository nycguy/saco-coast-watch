# Owner summary

## Result

The assignment produced a bounded, actual-data terrain and connectivity
prototype for a 10 km by 10 km Saco Bay research extent. It acquired and
verified public 1 m land terrain, 1 m NOAA topobathymetry, 2014 NOAA/USACE
coastal tiles, MGS nearshore survey points, NOAA offshore BAG context, and
Maine E911 road centerlines. It generated 10 m source-preserving terrain,
road elevation profiles, a minimax coastal-connectivity threshold surface, and
five static NAVD88 scenario outputs.

The work remains M5 for actual data populated and M4/M5 for the modeling
prototype. It is not M6 or higher because datum reconciliation, infrastructure
representation, historical spatial validation and dynamic calibration remain
incomplete.

## Actual acquisitions

- USGS 2020 South Coastal Maine 1 m DEM: bounded 9,006 m by 10,000 m crop,
  EPSG:26919, NAVD88, acquired from a public COG through a bounded remote
  window request.
- NOAA NGS 2022–2023 Coastal Maine topobathy: four 1 m GeoTIFF tiles from
  `block03_01`, EPSG:6348, NAVD88/Geoid18 metadata context.
- NOAA/USACE 2014: six 1 m Saco River and Scarborough River bare-earth tiles,
  with source NoData preserved.
- MGS NSS: bounded GeoJSON point extracts for Camp Ellis, Saco, Old Orchard
  Beach, Pine Point and Scarborough Marsh, each limited to the public service
  transfer maximum of 2,000 records per request.
- Maine E911: bounded road-centerline GeoJSON plus a 232-feature focus extract.
- NOAA NCEI: W00587 4 m MLLW BAG at 12 NM east of Saco Bay and W00589 4 m
  MLLW BAG for a broader Gulf of Maine context. W00589 is not local Saco Bay
  coverage and is not merged into the local terrain.

## Actual derived results

- 10 m unconditioned and connectivity-surface GeoTIFFs covering EPSG:6348
  x=385000–395000, y=4810000–4820000.
- Source-code raster: USGS 2020 land source, NOAA 2022–2023 source, or NoData.
- 1,410 road profiles from the first bounded public road extract, then a
  156-profile focus set covering named Saco, Biddeford and Old Orchard Beach
  roads including Camp Ellis Avenue, Ferry Road, Ocean Park Road, East/West
  Grand Avenue, Hills Beach Road and Fortunes Rocks Road.
- Example minimum terrain samples: Camp Ellis Avenue 2.44 m NAVD88;
  Ferry Road 2.29 m; Hills Beach Road 2.15 m; Fortunes Rocks Road 2.56 m;
  West Grand Avenue 0.20 m; East Grand Avenue 3.44 m. These are centerline
  terrain samples, not surveyed road surfaces.
- Five static connected-inundation scenarios from 0.0 through 2.0 m NAVD88.
  The water source is an explicit NOAA-topobathy seed heuristic, not a local
  gauge transformation.

## Important interpretation

The prototype demonstrates how to distinguish connected coastal low terrain
from disconnected low terrain and how to expose road low points. It does not
establish when a road floods, whether a road is inaccessible, whether a
building is flooded, or how waves, seawalls, culverts, drainage, rainfall,
river discharge, sediment deposition or wave overtopping change the result.

## Recommended next step

Codex should first implement a qualified read-only terrain/elevation product
using the acquisition manifest and actual source contracts. The next gate is a
multi-event historical validation package with compatible terrain dates and
georeferenced evidence. Only after that should SFINCS be prototyped for a
small Camp Ellis or estuary domain. No property-specific warning should be
released before independent calibration and validation.
