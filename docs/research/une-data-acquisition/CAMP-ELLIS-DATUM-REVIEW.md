# Camp Ellis measurement-reference review

## Result

The official USGS station page identifies parameter `00065` as **Gage height,
feet [Feet above NAVD88, radar]** and identifies the site altitude datum as
NAVD88. The historical records themselves report native gage height in feet,
with station and parameter metadata preserved in every raw chunk.

The research product therefore records the source label, but does not treat it
as a verified transformation to Portland MLLW. A site-altitude datum and a
sensor measurement reference are not sufficient by themselves to derive a
Camp Ellis-to-Portland conversion. No MLLW threshold is transferred to Camp
Ellis, and Portland and Camp Ellis values are never numerically subtracted.

Authoritative references:

- USGS monitoring location: <https://waterdata.usgs.gov/monitoring-location/USGS-432742070225401>
- USGS continuous record: <https://waterdata.usgs.gov/me/nwis/uv/?site_no=432742070225401>
- NOAA VDatum information: <https://vdatum.noaa.gov/>

## Historical archive reconciliation

The reacquired USGS archive contains 932,430 raw features from 2016 through
December 2026. There are 932,420 unique timestamps, leaving 10 duplicate
timestamps at overlapping chunk boundaries. The analysis preserves the raw
count and duplicate count, then uses one source row per timestamp for the
normalized time series. The qualified subset contains 916,855 unique
timestamps with `approval_status=Approved` and no source qualifier.

The archive is suitable for native-level timing, relative changes, event
ranks, standardized anomalies and within-station percentiles. It is not yet a
defensible basis for a Camp Ellis MLLW threshold or an absolute Portland-to-
Camp-Ellis elevation relationship.
