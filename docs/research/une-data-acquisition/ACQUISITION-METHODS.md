# Acquisition methods

## UNE Box shared folder

Tested successfully. The public Box shared-folder HTML exposes a browser-readable manifest with folder IDs, file IDs, names, sizes, and pagination. The acquisition script uses the public shared-file download route:

`https://une.app.box.com/index.php?rm=box_download_shared_file&shared_name=6gm2pq078kwrdsxzy94zenltzu4gppmy&file_id=f_{FILE_ID}`

The request is an unauthenticated HTTPS GET. Box redirects to a temporary public download host. The script does not save or require the resolved temporary URL, cookies, credentials, or session tokens. It uses `.part` files, byte limits, retries, SHA-256 hashing, and an acquisition result manifest. It supports station, file-name, folder-ID, page, and maximum-file bounds.

The root browser inventory was observed directly in Box. A complete all-pages automated enumeration was slower than the representative acquisition window, so the authoritative root totals in the handoff are the direct Box UI totals captured during inspection. The script is suitable for a controlled full inventory or incremental station backfill, but should be run with a persistent manifest and a conservative delay.

## UNE portal

Tested successfully for public page access. It exposes current station cards, station-specific pages, chart downloads, source attribution, and a link to the Box complete records. The exact network data feed used by the chart application was not required for the successful Box acquisition and was not treated as discovered until it is independently verified.

## USGS Water Data OGC API

Tested successfully. Base collection:

`https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items`

The request uses `f=json`, `monitoring_location_id`, `parameter_code`, an ISO-8601 `time` interval, `skipGeometry=true`, and `limit=50000`. The API returns GeoJSON and a `next` link with a cursor. The script follows that link until exhausted, then writes one yearly JSON chunk and a manifest. A one-year chunk is bounded and resumable at the file level.

## NOAA CO-OPS

Tested successfully. The public `datagetter` API was used with `product=water_level` and `product=predictions`, station `8418150`, `datum=MLLW`, `time_zone=gmt`, `units=english`, `format=json`, and the bounded January 8-16, 2024 interval. Six-minute output was returned for both series.

## NCEI/NDBC

Tested successfully through the official NCEI archive. The NCEI THREDDS catalog identifies the January 2024 file `NDBC_44007_202401_D6_v00.nc`. The official HTTPS data path was:

`https://www.ncei.noaa.gov/data/oceans/ndbc/cmanwx/2024/01/NDBC_44007_202401_D6_v00.nc`

The file is netCDF-4 classic and was profiled with `netCDF4`. The direct NDBC historical website file route returned an explicit CloudFront 403 in the cloud browser, so the NCEI archive is the preferred reproducible source for historical work.

## Not yet tested to completion

Student Drifters, WebCOOS historical imagery, Great Pond, UNE363, RaspberryShake, Fathom, and the full raw Spotter backup require separate bounded acquisitions. They are documented in the registry as inventory-only or source-pointer records where no station-specific file was acquired in this run.
