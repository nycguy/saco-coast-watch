# Scientific validation register

## Accepted and bounded

- NOAA CO-OPS Portland observations, predictions and OFS guidance retain gauge,
  datum, issuance and valid-time identities.
- NWS Gray Camp Ellis RR9 is point-specific total water in ft MLLW.
- NDBC 44007 provides offshore significant wave height, period and direction.
- NWS Gray ANZ154 CWF provides native named regional marine periods.
- Maine Geological Survey supports qualitative Camp Ellis and shoreline context.
- USGS Cornish data is suitable only as explicitly qualified upstream context.

## WP2 source validation

- The canonical USGS OGC API v1 bounded query was read-only validated with
  `monitoring_location_id=USGS-01066000`, an explicit UTC interval and a
  capped page size. The response contained 15-minute GeoJSON observations for
  parameter `00060` discharge in ft^3/s and `00065` stage in ft.
- The adapter requires the exact Cornish station identity, bounded timestamps,
  native units, finite values, allowlisted HTTPS pagination, and explicit
  retrieval freshness. It preserves provisional/estimated qualifiers and
  deduplicates exact repeated records while rejecting conflicting duplicates.
- Stage is labeled `station_gage_datum`; it is not MLLW. Discharge and stage
  are upstream observations, not Camp Ellis total water, estuary conditions,
  flood depth, runup, beach impact or a composite score.
- The recovered NWPS Cornish response was tested as not current because its
  forecast carries `-999` and `fcst_not_current`; the adapter displays that as
  unavailable rather than zero or a forecast.
- This is a development adapter over a pre-collected snapshot. Repeated
  acquisition latency, source availability over multiple cycles, and a
  production publication decision remain open gates.

## Not yet validated for operational use

- Beach breaking-wave heights or local wave transformation.
- Beach-specific runup, setup, exposure or inundation scores.
- Regional-to-property transfer.
- Quantitative compound flooding.
- Unverified USGS TWL/NWPS/WaveWatch III operational products.
- Current Maine beach advisory status from the rejected geographically wrong
  service.
- Extended camera retention without rights evidence.

## WP3 historical-library validation

- The recovered library contains April 2007, October 2012, March 2018 and
  December 2022 coastal dossiers. Portland observations retain station `8418150`
  and MLLW identity; records without a same-station observation remain
  non-comparable rather than receiving a derived value.
- Evidence roles remain separate: observed gauge data, official regional
  reports, archived forecasts, reconstructions, news and anecdotes cannot be
  silently combined. Source hashes are retained where recovered; missing hashes
  are explicitly marked not retained.
- Search is local over event name, locations, hazards and evidence role. It
  does not track visitors. Regional narratives are not relabeled as beach
  measurements, and Portland comparisons are not Saco beach-depth forecasts.

## Required method

Every new value must retain source role, geographic applicability, units, datum,
issue/valid/retrieved times, freshness and missing-data state. Derived values
must disclose their formula and limitations. Official guidance, observation,
model guidance, historical record, reconstruction and anecdotal report cannot
be silently combined.
