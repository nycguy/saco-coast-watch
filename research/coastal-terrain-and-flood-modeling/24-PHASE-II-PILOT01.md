# Phase II: Saco Pilot 01

## Result

Phase II created a reproducible Pilot 01 research mask and processed actual
native 1 m terrain, road profiles, low-point features and source-separated
static connectivity scenarios. The work remains isolated from production.

## AOI

Files:

- `processed/aoi/saco-pilot-01-primary-aoi.geojson`
- `processed/aoi/saco-pilot-01-computational-domain.geojson`
- `processed/aoi/saco-pilot-01-aoi-metadata.json`
- `charts/saco-pilot-01-aoi-reference.png`

The primary geometry is approximately 0.630 km². It follows actual Maine E911
Pond Avenue and Landing Road geometry, the Maine Coastline service's Atlantic
shoreline component, and a Saco River shoreline component. Three short closure
connectors are stored implicitly in the construction method and explicitly
described in the metadata. They are constructed research edges, not surveyed
boundaries or hydraulic walls. Bay Avenue is retained as an interior reference
only.

The extended computational domain is a 5,000 m metric buffer and is
approximately 98.18 km². It is intentionally larger than the primary mask so
that connectivity is evaluated in a surrounding collar before clipping to the
pilot. It is not an impermeable physical boundary.

## Native terrain

`build_native_pilot_terrain.py` reprojects the USGS 2020 DEM and NOAA
2022–2023 topobathymetry onto an explicit EPSG:26919 one-meter grid. NOAA cells
take precedence where valid and USGS fills remaining valid cells. The output
is 2,541 by 2,888 cells, with 7,338,408 valid cells and no edge replication.

Outputs include:

- `processed/native/saco-pilot-01-terrain-1m-collar.tif`
- `processed/native/saco-pilot-01-source-code-1m-collar.tif`
- `processed/native/saco-pilot-01-water-candidate-1m-collar.tif`
- `processed/native/saco-pilot-01-land-candidate-1m-collar.tif`
- `processed/native/saco-pilot-01-primary-mask-1m.tif`
- `processed/native/saco-pilot-01-uncertainty-1m-collar.tif`
- `processed/native/saco-pilot-01-terrain-1m-metadata.json`

The source-class uncertainty values are sensitivity placeholders, not new
survey accuracy claims. The NOAA <=0 m NAVD88 water candidate is not itself a
complete audited land/water classification.

## Roads

The actual Pilot 01 E911 extract contains 78 source features. After
intersection with the primary mask, the native 1 m processor generated 81
profile segments representing 30 named roads and 7,206 m of centerline
length. It identified 145 local terrain-minimum candidates.

Outputs:

- `processed/roads/road-profiles-pilot01-native-1m.json`
- `processed/roads/road-profiles-pilot01-native-1m.csv`
- `processed/roads/road-low-points-pilot01-native-1m.geojson`
- `processed/roads/road-profiles-pilot01-native-1m-summary.json`

The profile JSON contains native sample series suitable for the isolated
browser prototype. The results are centerline terrain observations. They do
not resolve road crowns, curbs, pavement elevations, driveways, or access
closures.

## Connectivity

`native_connectivity_pilot01.py` uses a 4-neighbor connected-component
algorithm over the native 1 m collar. Atlantic and river seed corridors are
constructed from the Maine coastline source and the Saco River shoreline
source, intersected with NOAA topobathy candidate water cells. A combined
source result is also produced.

Fifteen exact six-inch water-level increments are generated:

```text
0.0000, 0.1524, 0.3048, ... , 1.9812, 2.1336 m NAVD88
```

Outputs are clipped to the primary AOI and encode valid false as 0, connected
as 1, and outside-AOI/unknown as 255. Separate ocean, river, combined,
disconnected-land and combined static-depth products are written for every
scenario. A first-connected six-inch index is also written for each source
family.

The initial run produced 1,602,618 ocean seed cells and 271,134 river seed
cells. At 0.0000 m NAVD88, 5,011 m² of primary-AOI land was ocean-connected;
at 2.1336 m NAVD88, combined connected land was 117,261 m² and disconnected
low land was 17,912 m². These are terrain-derived hypothetical results, not
event observations or operational predictions.

Resolution sensitivity products compare 1 m, 5 m, 10 m and 20 m grids at a
1.0 m NAVD88 hypothetical level. Coarse-grid values use average raster
resampling and are sensitivity cases, not replacement terrain observations.

## Prototype

`prototype/index.html` now loads the actual AOI, E911 road features, native
low-point GeoJSON, native profile series and six-inch scenario summary. It
provides:

- an interactive canvas map with AOI, roads and low points;
- click coordinate reporting in EPSG:26919;
- six-inch scenario slider with feet-first NAVD88 display;
- ocean, river, combined and disconnected area metrics;
- searchable native 1 m road profiles;
- an interactive road profile chart;
- mobile-responsive layout and explicit research disclaimers.

It remains an isolated research artifact and is not deployed.

## Scientific limitations

- The primary AOI is a computational research mask, not a legal shoreline or
  parcel boundary.
- E911 centerlines are not pavement surveys.
- The source-class uncertainty layer does not replace a formal error budget.
- Static connectivity does not simulate waves, setup, runup, overtopping,
  rainfall, river discharge, drainage, culverts, tide gates, bridges or
  structure permeability.
- Native 1 m terrain does not imply 1 m vertical accuracy.
- The Camp Ellis NAVD88-to-MLLW workflow remains a separate forcing problem.
- No property-specific output or operational warning is authorized.
