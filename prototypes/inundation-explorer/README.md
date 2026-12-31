# SacoCast Inundation Explorer

This is a local-only, compact client architecture for Ferry Beach and Camp Ellis.

## Local review

Open index.html from a static file server when one is available. Add ?fixture=1
to load the synthetic fixture. The fixture exercises the controls, grid renderer,
permanent-water exclusion, building overlay and subject-parcel highlight; it is
not a geographic result.

The default terrain-manifest.json is intentionally unavailable. The explorer
fails closed and displays its scientific limitations until a verified terrain
manifest is supplied.

## Data contract

The manifest contains one aligned terrain grid in metres NAVD88 and a same-sized
boolean permanent-water mask. The browser renders screened cells for the selected
surface; it does not maintain 97 separate GeoJSON layers.

The configured scenario contract is 11–15 ft NAVD88 inclusive at half-inch
increments: exactly 97 scenarios.
