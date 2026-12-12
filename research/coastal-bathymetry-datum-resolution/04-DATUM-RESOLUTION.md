# SCI-001 datum-resolution record

## Native source frames

The new NOAA W00449 and H12726 products are compound CRS BAGs with NAD83 /
UTM zone 19 horizontal coordinates and MLLW depth vertical axes. The raw BAG
metadata and uncertainty bands are preserved. They are not NAVD88 terrain
rasters.

The Camp Ellis USGS series is a separate time-series product. USGS publishes
parameter 00065 as `Gage height, feet [Feet above NAVD88, radar]`. The site
file reports altitude 0 ft, NAVD88, with 4.3 ft accuracy and a DEM method.
Neither field establishes the radar sensor zero.

## NOAA CO-OPS context

The current NOAA CO-OPS API response for station 8418606 lists MLLW as 4.06
ft above Camp Ellis station datum and identifies Portland 8418150 as the
control station. It also returns six displayed Camp Ellis benchmarks. Their
current API records have no published elevation and are not marked verified.
This is useful tidal-datum context but not a direct sensor-to-NAVD88 control
tie.

The NOAA VDatum samples retained from GIS-004 remain modelled crosswalks. They
return approximately 1.515-1.522 m for MLLW zero in NAVD88 and about 0.117 m
reported uncertainty at valid points. A VDatum modelled zero-to-zero value is
not proof that the USGS radar sensor's operational zero is physically tied to
the input frame.

## Decision

No MLLW-to-NAVD88 conversion was performed. No Camp Ellis-to-Portland
conversion was performed. No Portland flood threshold was applied to Camp
Ellis or to terrain. The source families remain separate:

| Product family | Native reference | Allowed use in SCI-001 |
|---|---|---|
| W00449/H12726 BAGs | MLLW depth | Source-specific bathymetric coverage, uncertainty and relative morphology |
| Phase III/IV land terrain | NAVD88 / Geoid18 metadata context | Source-specific land terrain research |
| USGS Camp Ellis | Native gage height, published as NAVD88 radar | Timing, native event ranks and anomaly research only |
| Portland CO-OPS | ft MLLW | Portland water-level thresholds and reference context only |
| NOAA VDatum | Modelled crosswalk | Uncertainty-labelled sensitivity evidence only |

The vertical datum gate remains closed until a direct Camp Ellis sensor zero
(sensor-zero) tie,
tie, survey control record or other authoritative documentation is found and
validated against independent control. A future transformation must preserve
source frame, target frame, epoch, coordinates, model version and uncertainty
with every result.
