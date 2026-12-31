# Municipal building overlay upgrade

Implementation branch: `implementation/municipal-building-overlay`

Baseline: public inundation review branch `inundation-review-public` at commit
`0a0540a2059ffc0d8661dee56d0c089f60605fe8`.

## Selected display source

The map keeps the public Maine ESCB building footprints as the active display
and automatic fallback. They are rendered with a translucent gold fill and
dark outline in a dedicated pane above parcels and inundation polygons. This
makes buildings visible on both the Esri aerial and street basemap while
keeping parcel boundaries dashed and visually lighter.

The Saco AxisGIS image export is probed once at startup. A blank, blocked, or
failed export cannot affect the map; the status message explains that ESCB is
active. If a future public export contains visible pixels, the image is added
as an optional municipal overlay while ESCB remains available in the layer
control.

## AxisGIS / ArcGIS inspection

Service and item:

- AxisGIS viewer: <https://www.axisgis.com/SacoME>
- Public MapServer: <https://utility.arcgis.com/usrsvcs/servers/e06a64b153ee4cf28048e6b35159bf1f/rest/services/SacoME/SacoMEAnnotation/MapServer>
- ArcGIS Online item: `e06a64b153ee4cf28048e6b35159bf1f`, title `SacoMEAnnotation`, public Map Service, owner `SacoAssessing`.

Verified service metadata:

- ArcGIS Server 11.5; dynamic layers supported.
- Service CRS Web Mercator `wkid:102100` / latest WKID 3857.
- PNG32/PNG24/PNG/JPG and other standard export formats supported; maximum image dimensions 4096 x 4096.
- Map, Query, and Data capabilities advertised; tile export is not allowed.
- Copyright/access information: CAI Technologies. No explicit license text was present in the public item metadata.
- Layer 13 (`Building`) is an `Annotation SubLayer`, has `geometryType:null`, belongs to the `Tax Map Text - No Ortho` group, and has an effective minimum scale of 1:3109.
- Layer 27 (`Building`) is an `Annotation SubLayer`, has `geometryType:null`, belongs to the `Tax Map Text - Ortho` group, and has an effective minimum scale of 1:3109.
- Neither layer exposes feature fields or label configuration as a building-footprint feature layer.

Transparent public export tests used `format=png32`, `transparent=true`,
`imageSR=3857`, `bboxSR=3857`, and `f=image`, including:

```text
.../MapServer/export?...&layers=show:27&...&transparent=true&f=image
```

The full Ferry Beach/Camp Ellis view, narrower representative views around
both coastal communities, `layers=show:13`, `layers=show:27`, the related
group layer, and default export were tested. The returned images contained no
visible building footprints or outlines. The same result occurred below the
effective scale restriction. Therefore layers 13 and 27 were not selected as
the building display source.

The CGIS Saco parcel viewer was also inspected. Its public configuration exposes
the parcel FeatureServer as the only operational GIS layer; the attractive
building shapes visible when zoomed in are supplied by its OpenStreetMap-backed
basemap, not by a separate Saco building layer. This is useful for visual
comparison, but it is not evidence of an authoritative municipal building
dataset.

## Representation comparison

The existing public ESCB export contains 1,255 building polygons in the
review extent (`-70.410,43.459,-70.368,43.495`), with bounds approximately
`-70.41025,-70.37542,43.45849,43.49512`. Public Saco parcel data contains
1,282 parcel polygons, with bounds approximately
`-70.41329,-70.37940,43.46215,43.49946`.

Visual checks used the Ferry Beach and Camp Ellis coastal clusters, the
intervening low-land neighborhood, aerial imagery, and the street basemap.
ESCB footprints are detailed enough to distinguish individual structures and
show acceptable alignment with the aerial roof/building pattern at the review
map scale. Parcel boundaries provide useful lot context but do not coincide
with building edges, so the new fill/outline treatment keeps the two layers
distinct. No systematic offset was apparent in the representative coastal
views. Neither ESCB properties nor the tested municipal annotation layers
provided a reliable publication date, so apparent currency is not independently
established and should be treated as preliminary.

For a reproducible comparison, the public Overpass endpoint
<https://overpass.private.coffee/api/interpreter> was queried for
`way[building]` over the review extent and the returned OpenStreetMap geometry
was saved as `buildings-osm.geojson`. The snapshot contains 104 building ways,
versus 1,255 ESCB building polygons. By coastal sub-area, the centroid counts
were:

- Camp Ellis: OSM 71 versus ESCB 497 (about 14% as many OSM features).
- Ferry Beach: OSM 24 versus ESCB 573 (about 4% as many OSM features).

Where OSM features exist, their nearest ESCB building-centroid distance had a
median of about 8 m across the full extent and about 6 m in Camp Ellis; the
90th-percentile distances were about 148 m and 143 m respectively. This
indicates generally useful alignment for mapped structures, but severe
incompleteness compared with ESCB, especially around Ferry Beach. OSM geometry
was therefore added only as an optional orange comparison layer, off by
default; ESCB remains the default display and fallback. The layer carries the
required OpenStreetMap contributors / ODbL attribution. The public query did
not provide a reliable authoritative update timestamp, so currency is not
independently established.

## Secondary vector research

- ArcGIS Online public search for `SacoME` found the public `SacoMEAnnotation`
  Map Service above and a public `sacoms4_sec` Feature Service item
  (`5513c0351d0d4f6492b71d71614e283e`) at
  <https://utility.arcgis.com/usrsvcs/servers/5513c0351d0d4f6492b71d71614e283e/rest/services/sacoms4/FeatureServer>.
  Direct public REST access to that service returned HTTP 403, so no building
  layer or polygon acquisition path was verified.
- Searches for `Saco building footprints`, `owner:SacoME`, and the Axis item
  organization returned no authoritative public Saco building feature service.
  Unrelated search results were excluded.
- The CAI catalog lead
  `https://gisserver3.axisgis.com/arcgis/rest/services/SacoME` and direct
  MapServer/FeatureServer variants returned ArcGIS error 499, `Token
  Required`. The public utility MapServer above is the usable display
  endpoint, but it exposes annotation-only building groups.
- Saco's public planning GIS page links residents to the AxisGIS parcel viewer
  and does not publish a municipal building-footprint download. The Maine Hub
  `Saco Data Request` record exists at
  <https://maine.hub.arcgis.com/datasets/5fc5a0852a44461689b4439666c027a>,
  but the public page required sign-in or reported that the dataset was not
  available. No public building polygon endpoint was verified there.

Vector acquisition is consequently unresolved and does not block this display
upgrade. The implementation uses only the already-public ESCB and parcel
downloads plus a guarded public AxisGIS image probe.

## Served-browser evidence

- Desktop screenshot: `municipal-building-overlay-screenshot.jpg`.
- Mobile screenshot: `municipal-building-overlay-mobile.jpg`.
- Published review screenshot: `municipal-building-overlay-published.jpg`.
- Local served test: `http://localhost:8765/index.html`.
- Browser observed the AxisGIS blank-export status and active ESCB fallback.
- Browser observed separate layer-control toggles for buildings and parcels;
  building geometry count was 1,255 and parcel geometry count was 1,282.
- Browser observed the optional `Buildings (OpenStreetMap; incomplete)` toggle;
  enabling it loaded 104 orange OSM building polygons without displacing the
  1,255 active ESCB footprints. OSM stayed off by default in the served map.
- Water elevation controls updated the active inundation geometry without
  removing the building or parcel controls.
- Headless Chromium at 390 x 844 CSS pixels reported no horizontal overflow;
  the mobile map remained usable and the elevation selector/status loaded.

The isolated branch is available at
<https://github.com/nycguy/saco-coast-watch/tree/implementation/municipal-building-overlay>.
The verified rendered HTTPS review is served from the immutable implementation
commit through the free static preview wrapper at
<https://raw.githack.com/nycguy/saco-coast-watch/affb58e/index.html>.
The rolling branch preview may remain cached temporarily.
The raw branch source remains available at
<https://raw.githubusercontent.com/nycguy/saco-coast-watch/implementation/municipal-building-overlay/index.html>.

The original public review branch remains unchanged for rollback. This branch
does not modify the production SacoCast application, DEM development branch,
terrain processing files, or the terrain payload.
