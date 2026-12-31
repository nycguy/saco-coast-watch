# ISSUE-034 S6 durable terrain delivery

This branch contains derived public terrain assets from NOAA NGS Coastal Maine collection 10423, artifact 18341739176, and analytical evidence for ISSUE-034-S6. The source DEM is NAVD88 / Geoid18 context, native 25 cm, and remains unchanged in the retained Actions artifact. Tile files are gzip-compressed signed int16 centimetres with `-32768` nodata. Microsoft US Building Footprints and USGS NHD Waterbody Large Scale are included for their stated analytical roles.

These are static screening products, not a flood forecast, pavement survey, floor elevation, drainage survey or emergency decision tool. See `analysis/terrain-quality-report.json`, `analysis/road-surface-analysis.json`, and `analysis/building-adjacent-analysis.json`.
