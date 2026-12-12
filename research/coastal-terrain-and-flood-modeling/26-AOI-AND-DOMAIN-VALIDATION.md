# Phase III AOI and Domain Validation

## Result

Phase III now keeps three separate geographic products:

| Product | Area | Status |
|---|---:|---|
| Land exposure analysis area | 0.629685 km² | Preserved from Phase II and suitable for land reporting |
| Primary land-and-water pilot AOI | 2.446639 km² | Provisional research geometry |
| Extended computational domain | 113.581003 km² | Analysis extent only, not a fully covered model domain |

All horizontal geometry uses EPSG:26919. The GeoJSON products contain no implied vertical datum.

## Coverage audit

The native 1 m terrain collar is 2,541 by 2,888 cells, or 7.338408 km². It covers:

- 100.000% of the land exposure area.
- 98.878% of the primary land-and-water polygon, largely because the water portion is an interim geometry rather than a surveyed bathymetric footprint.
- 6.461% of the extended computational domain.

The previous 10 m terrain is broader, but it still does not cover the entire 113.581 km² computational extent. The domain must not be represented as complete terrain or bathymetry coverage.

## Geometry qualification

The land exposure area is a preserved Phase II product bounded by Pond Avenue, Landing Road, the mapped shoreline and the river-side closure. The primary AOI uses the Phase II coastline and a provisional 1,000 m offshore construction plus a river-side buffer. The computational domain is a 5,000 m analytical buffer around the primary AOI.

This is an explicit improvement over using one shoreline-only polygon for all purposes. It is not yet an authoritative hydrodynamic boundary. The offshore portion is not a true normal shoreline offset everywhere, and the river buffer is not a surveyed two-bank channel polygon. A future qualified model domain requires authoritative water polygons, both riverbanks, explicit forcing boundaries, and a coverage mask for terrain and bathymetry.

## Reproduction

Run from this directory:

```bash
python scripts/build_phase3_domains.py
```

The script writes the three versioned GeoJSON products, metadata and the nested-domain reference map. The earlier Phase II land geometry is retained as `processed/aoi/saco-pilot-01-phase2-land-aoi.geojson`.

## Scientific release gate

The geometry is M4/M5 research material: actual source geometry and actual terrain overlap are documented, but the water polygons and hydrodynamic boundaries are not release-qualified. Do not use the computational domain as evidence that a complete 5 km offshore model can be run.
