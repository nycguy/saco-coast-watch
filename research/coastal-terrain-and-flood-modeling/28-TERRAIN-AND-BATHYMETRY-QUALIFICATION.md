# Phase III Terrain and Bathymetry Qualification

## Actual terrain

The native land terrain product is a 1 m collar in EPSG:26919 with 2,541 by 2,888 cells and 7,338,408 valid cells. Source precedence is NOAA 2022-2023 topobathymetry where populated, then the USGS 2020 South Coastal Maine 1 m DEM, with no edge replication. The product retains source-code and uncertainty rasters and does not fill depressions automatically.

The USGS and NOAA source metadata are preserved in `03-TERRAIN-METADATA.json`, `metadata/`, and the acquisition manifests. The source products have different survey periods and source characteristics. A single accuracy value must not be assigned to the mosaic without source-specific qualification.

## Actual bathymetry

The acquired NOAA BAG files `W00587_MB_4m_MLLW_1of2.bag` and `W00589_MB_4m_MLLW_1of2.bag` are authoritative regional products with 4 m grids and MLLW depth references. Their surveyed footprints do not intersect either the current Pilot 01 primary AOI or the 5 km computational domain. They remain regional context and are not used as local Saco Pilot 01 bathymetry.

Maine Geological Survey nearshore extracts include actual Camp Ellis survey points. 970 Camp Ellis points fall inside the current primary AOI and 2,000 fall inside the extended analytical domain. These points are not a continuous bathymetric surface and do not justify filling unsurveyed seabed gaps.

## Qualification decision

The land terrain is suitable for native-resolution terrain susceptibility and connectivity research within its actual footprint. The current land-to-seabed mosaic is not qualified for dynamic Saco Bay modeling because local continuous bathymetry, compatible vertical references and complete domain coverage are not yet available.

The principal coverage defect is quantitative: only 6.461% of the 113.581 km² computational domain overlaps the native 1 m terrain collar. The balance is uncovered by that product. This is a data-coverage limitation, not a NoData value that can safely be interpreted as dry land.

## Reproduction and next acquisition

Use the existing bounded acquisition scripts and manifests. The next acquisition should target an authoritative waterbody polygon and a local, continuous, datum-qualified nearshore and estuarine bathymetric surface. Any new source must retain survey date, vertical reference, uncertainty, footprint and checksum before it enters a model mosaic.
