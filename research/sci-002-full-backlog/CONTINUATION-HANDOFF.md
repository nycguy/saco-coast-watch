# SCI-002 Continuation Handoff

This is a sanitized, research-only incremental handoff for ENG-009. It follows
privacy remediation at the prior checkpoint and does not publish provider
storage identifiers, signed transfer URLs, credentials, or restricted raw
bytes.

## Qualified progress

- Independent NDBC benchmark reconciliation validated 95 January storm-window
  records, a prior qualified January profile count of 1,485, the two reported
  maxima of 6.9816198349 m and 6.6402997971 m, and the expected NDBC units.
  Record-level QC1/QC3 and variable missingness remain unresolved because raw
  NetCDF/profile bytes could not be materialized through the available routes.
- Independent building geometry recomputation queried 446 public features,
  found 361 exact-AOI intersections, 0 invalid source geometries, and
  52,084.818599 m2 of union area in EPSG:26919. Source VA_Score attributes
  were preserved as source attributes only. Scenario polygons were not
  regenerated from compact counts.
- Independent terrain/alignment sampling recovered the existing archive and
  confirms Eagle Avenue 2.680 m / 8.792651 ft NAVD88 and Island View Avenue
  2.900 m / 9.514436 ft NAVD88. The geometric +/-3 m land-candidate corridor
  is a screening proxy, not pavement evidence. Island View Street has a 0.170
  m difference between the independent centerline minimum and the published
  low-point derivative, which remains a derivative-selection discrepancy.
  No classified LAS/LAZ/COPC point cloud was present, so no pavement-versus-
  ground point-class conclusion is claimed.
- Bathymetry and spatial-validation qualification found 287 NOAA ENC depth
  polygons, 1,498 native NOAA sounding values, 72.043% primary-AOI USGS 3DHP
  waterbody coverage, and 121.657 km of domain-clipped flowlines. The common
  vertical-reference, continuous model-ready bathymetry, independent spatial
  validation, and dynamic-model gates remain closed. Six validation leads are
  catalogued without qualified geometry.

## Authorized inquiry review

The available mailbox record was checked for replies to previously authorized
agency/UNE inquiries. No substantive agency or UNE response was available for
use in this continuation. One prior USGS delivery failure was confirmed. No
new message was sent, and the sensor-zero, bathymetry, rights and spatial
validation gates therefore remain open.

## Reproduction

The continuation tests pass with Python `unittest` and compile checks. The
package-wide suite passes 23 tests, and the continuation suite passes 8 tests.
The immutable artifact list and SHA-256 values are in
`results/continuation/manifest.json`.

## Restrictions and next queue

These products are research-only and not production inputs. Preserve native
datums, source permissions, unknown versus zero, and explicit uncertainty.
Do not infer flood extent, damage, road closure, pavement certification,
forecast skill, or safety decisions. Do not retry the blocked NDBC transfer,
the prior bathymetry 403 route, or unmaterialized validation geometry without
materially new evidence. Review previously authorized agency responses only;
no new correspondence was sent.
