# Scientific Visualization and Hazard Communication Rules

## Evidence roles

| Role | Visual treatment | Required label |
| --- | --- | --- |
| Actual observation | Solid line/filled point | Observed; station and retrieved time |
| Official forecast | Dashed line/open point | Official Forecast; issuing office, issue/valid time |
| Astronomical prediction | Dotted line or tide color | Astronomical Tide; prediction time and datum |
| Model guidance | Dash-dot line/hollow point | Model Guidance; model/cycle and scope |
| Hypothetical scenario | Neutral patterned fill and badge | Hypothetical Scenario; assumptions |
| Research-only product | Amber research tag and inset | Research Only; maturity and limitations |
| Missing/stale | No line through the gap; gray marker/hatched area | Unavailable or Stale; reason and timestamp |
| Anecdotal report | Distinct note icon and italic/source label | Anecdotal; not a verified observation |

Never blend these into one “confidence” line or score unless a later scientific task defines and validates that score.

## Water and threshold rules

- Portland gauge thresholds remain Minor 12.0 ft, Moderate 13.0 ft and Major 14.0 ft MLLW.
- Thresholds are gauge-specific. They do not establish Saco property elevation, road closure, beach flood depth or inundation extent.
- Show station, unit and datum beside the value or in the same evidence row.
- The observed-minus-tide difference is a residual comparison, not a complete storm-surge measurement.
- Camp Ellis RR9 is an official forecast-point total-water value. Do not invent separate tide, surge, wave setup or runup components when they are not published.
- Do not present model values below a threshold as safe, or missing values as zero.

## Chart rules

- Use a shared time axis and distinguish elapsed forecast hours from upcoming hours.
- Put the source role in the legend and repeat it in the selected-point detail.
- Label the first and last visible times, threshold values and selected point. Avoid relying on hover.
- Provide keyboard left/right selection and a table with time, value, role, unit, datum and quality.
- Use the same fixed windows in briefing and history: past 24h, versus 24h ago, next 24h and next 72h.
- When data are sparse, show gaps and an explanation; do not interpolate without declaring it.
- A chart that cannot load still provides summary text, last known timestamp and table/download state.

## Map rules

- Map layers are grouped by evidence role and applicability: stations, official alerts, cameras, water geometry, terrain/bathymetry and research scenarios.
- A legend names the layer, source, date/vintage, unit/datum and whether it is observed, forecast or modeled.
- A selected feature opens a text-first feature card. The card never requires map hover.
- Road elevation profiles and scenario sliders are allowed only for qualified data with CRS, vertical datum, resolution, coverage and uncertainty disclosed.
- Do not draw floodwater from a threshold exceedance alone. Do not transfer Portland gauge values directly to terrain or properties.
- If base tiles, WebGL or a layer fail, switch to a feature list, coordinate table or static boundary summary and say what failed.

## Hazard language

Use plain language plus a qualifier:

- `Active now`: official product currently valid or observed condition supported.
- `Expected later`: future official product or guidance, not current condition.
- `Recent`: captured fixed-window evidence, not a live alert.
- `Research only`: experimental or hypothetical output, not an official warning.
- `Unavailable`: source did not provide a usable value.
- `Stale`: a prior value exists but exceeds the component freshness policy.

Hazard colors are secondary. Add icon/shape, text and position. Red is not “bad data”; data quality has its own neutral or amber language.

