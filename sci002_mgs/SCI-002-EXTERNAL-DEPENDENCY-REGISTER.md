# SCI-002 External Dependency Register, Execution Extension III

As of 2026-12-12 16:30 EST (2026-12-12T21:30:00Z). This is an actionable research register, not authorization to contact an agency. No new correspondence was sent.

## Responses and prior inquiries

| Dependency | Prior action | Current response state | Scientific consequence | Next action |
|---|---|---|---|---|
| USGS Camp Ellis vertical control | Inquiry to jcyr@usgs.gov on 2026-12-12 08:57 EST | No reply located | Current sensor-zero continuity and uncertainty remain open | Await reply; if approved, request station leveling/sensor-history records, survey dates, monument IDs, and uncertainty |
| USGS DOI address | Inquiry to mwtreece@usgs.gov on 2026-12-12 08:41 EST | Bounced with DOI 550 RecipientNotFound | No evidence obtained from this address | Owner approval required before rerouting to a verified USGS contact |
| NOAA Camp Ellis benchmarks | Inquiry to tide.predictions@noaa.gov on 2026-12-12 08:41 EST | No reply located | NOAA benchmark context is documented, but current sensor-zero tie remains open | Await reply; request original benchmark sheets, leveling/control lineage and current station relationship |
| USACE Saco River survey | Inquiry to ehydrosupport@usace.army.mil on 2026-12-12 08:41 EST | No reply located | 2021 survey metadata is available; machine-readable continuous coverage remains unresolved | Await reply; request public XYZ/DGN/metadata route and survey vertical-control details |
| UNE monitoring permissions | Inquiry to wkochtitzky@une.edu on 2026-12-12 08:41 EST | No reply located | UNE reuse, redistribution and automated acquisition remain gated | Keep private; do not publish or activate |
| USGS/FEMA 2018 HWM products | Public STN API route reviewed | HTTP 403 access denied in this environment | Original HWM geometry not yet materialized | Use public FEV/ScienceBase/ArcGIS alternatives; do not infer extent from station peaks |

## Prepared, unsent inquiries for owner approval

1. MGS: request the numeric source-survey accuracy statement, RTK/base-control and vertical-control documentation, tide/water-level correction treatment, stable-footprint guidance, survey-by-survey processing notes, and written terms for redistribution of raw points and derived rasters.
2. USGS: request the Camp Ellis station monument and sensor-zero history for 432742070225401, all datum/leveling records, radar installation changes, datum uncertainty, and whether a current tie to NOAA 8418606 or Portland 8418150 exists.
3. NOAA CO-OPS: request the original 8418606 benchmark/control packet, mark occupation and leveling history, and the authoritative relationship between the current sensor reference and published tidal benchmarks.
4. USACE: request the public download index for machine-readable Saco River survey files, survey metadata, RTK/base-station control, tide reduction, sounding uncertainty, and the exact spatial limits of the 2021 condition survey.
5. USGS/FEMA: request a permission-cleared public route for the January/March 2018 HWM geometries and event inundation layers, including source IDs, surveyed elevations, vertical uncertainty, and any reuse restrictions.

## Release decisions

- No new agency correspondence was sent.
- No MGS point-level change cell was qualified.
- No Camp Ellis value was converted to Portland MLLW.
- No continuous bathymetry or dynamic model input surface was fabricated.
- No HWM geometry was copied from the blocked STN service.
- No UNE data was redistributed.
- Forecast-skill eligibility remains zero pairs.
