# Coastal intelligence research, 2026-11-30

## Implemented, verified source: NWS Gray RR9 at Camp Ellis

**Machine endpoint tested:** `https://api.weather.gov/products/types/RR9/locations/GYX/latest`
**Historical text archive:** `https://mesonet.agron.iastate.edu/wx/afos/p.php?pil=RR9GYX`
**Human product:** `https://forecast.weather.gov/product.php?issuedby=GYX&product=RR9&site=GYX`

At retrieval on 2026-11-30, the NWS response identified itself as **"TOTAL WATER
LEVEL FORECAST"**, issued by KGYX. Its header says that all water levels are in
feet above **Mean Lower Low Water (MLLW)**. The Camp Ellis block is named
`CAMP_ELLIS_SPLASHOVER`; the NWS coastal-page configuration calls the mapped
point **"Camp Ellis ME - Wave Runup Site"**, gives it coordinates 43.50, -70.37,
and marks it forecast-only.

The parsed SHEF line uses `HMIFEZ/DIH1` and carries 72 values in six 12-value
rows. `DHhh` supplies the UTC start hour and `DIH1` supplies an hourly increment.
Recent products were issued at approximately three-hour intervals, but that is an
observed publication pattern, not a published service-level commitment. SacoCast
marks the snapshot unavailable after four hours rather than carrying it forward as
current.

The official product expressly says:

1. its tables are **not valid for long-period swell events**; and
2. wave action at this location can cause flood impacts before established flood
   category water levels are reached.

The feed does **not** publish a component breakdown. It does not establish which
part of the total is astronomical tide, surge, wave setup, or runup. Therefore
SacoCast preserves the official label, datum, values, issue time, and limitations.
It does not call the values observed conditions, standalone wave-runup heights,
seawall splashover elevations, or property flood depths. It also never adds buoy
wave height to the RR9 total, avoiding double counting.

## NWS impact-matrix status

NWS's Eastern Region coastal page identifies Camp Ellis, Kennebunk Beach, Wells
Beach, York Beach, and Hampton Beach as wave-runup forecast points. RR9 itself
states that its defined flood-impact water and wave-height levels are under the
coastal page's Local Resources tab. The retrieved public page and its published
configuration identify the points, but did not expose a machine-readable Camp
Ellis threshold matrix or a definition tying an RR9 value and a specified
nearshore-wave input to an impact class.

**Safety decision:** no unofficial matrix, impact category, splashover prediction,
or wave-runup threshold is published in SacoCast. The RR9 forecast is useful and
is now displayed with its official caveats; the matrix visualization remains
blocked pending a citable NWS Gray source.

Specific questions ready for NWS Gray, if owner authorization is later given:

1. What exactly does `HMIFEZ` represent in RR9 at the four GYX wave-runup sites?
2. Does the Camp Ellis RR9 total include a wave-runup estimate, and if so which
   statistic and method? If not, what is included and excluded?
3. What nearshore-wave forecast point, wave statistic, period range, datum, and
   water-level input define each Camp Ellis matrix cell?
4. What are the matrix's validated ranges and current operational status?
5. Is there a citable, machine-readable source for the matrix and its historical
   verification?

## USGS Total Water Level and Coastal Change forecast

USGS describes its TWL as shoreline water elevation combining tide, surge, and
wave runup. Its six-day forecast uses NOAA water and wave predictions together
with a USGS wave-runup model and local beach elevation/slope observations. It can
provide dune-collision, overwash, and inundation probabilities for mapped sandy
beach forecast sites. Those regimes must not be transferred to seawalls, jetties,
or unprofiled shoreline segments.

USGS states that its API supports current and historical site-level data in JSON,
XML, and CSV. The viewer/API host was blocked from this execution environment,
so coverage and exact endpoint contracts for Camp Ellis, Ferry Beach, Bay View,
Kinney Shores, Ocean Park, Old Orchard Beach, and Pine Point have **not** been
verified. No USGS-derived assessment is in the product yet.

## Geographic applicability

Saco Bay is not one uniform shoreline. Maine Geological Survey describes Camp
Ellis as affected by the Saco River north jetty, wave focusing related to offshore
bathymetry, and reflected wave energy. MGS beach mapping covers Camp Ellis,
Ferry, Bayview, and Kinney Shores, while Maine coastal mapping reports repeated
topo-bathymetric surveys at Camp Ellis/Saco, Pine Point, Ferry, and Western
beaches. These are important candidate profile sources, not an operational
shoreline-impact model on their own.

The current product consequently makes only one geographic claim for RR9: the
NWS Camp Ellis forecast point. It does not infer Ferry Beach dune erosion,
Old Orchard/Pine Point flooding, or continuous coverage elsewhere in the bay.

## Source inventory and adoption status

| Source | Role | Status | Product treatment |
| --- | --- | --- | --- |
| NWS GYX RR9 | Camp Ellis forecast-point total water | Implemented and API-tested | Official, hourly ft MLLW; no derived hazard class |
| NOAA CO-OPS 8418150 | Portland observations and tide predictions | Existing | Regional gauge reference, not beach/property level |
| NOAA GoMOFS/OFS | Available regional modeled water | Existing | Labeled model guidance, separate from RR9 |
| NDBC 44007 | Offshore wave height, period, direction | Existing | Observation/context only, not local surf or runup |
| NWS Surf Zone Forecast | Coastal York surf/rip context | Existing | Official area forecast, not a Camp Ellis observation |
| NWS alerts | Official watches/warnings/advisories | Existing | Official text and polygons, not inundation footprints |
| USGS TWL&CC | Sandy-beach TWL/coastal-change probabilities | Discovery blocker | No ingestion until local coverage/API contract is verified |
| MGS beach mapping and topo-bathymetry | Profiles, change context, validation evidence | Research candidate | Not yet an operational feed |
| NWPS / STOFS | Candidate nearshore wave and surge guidance | Research candidate | Not yet adopted; requires point, datum, and latency validation |

## Primary sources

- NWS Gray RR9 API, product text, and current/historical product URLs above,
  retrieved 2026-11-30.
- NWS Eastern Region Coastal Flood page:
  `https://www.weather.gov/erh/coastalflood?wfo=gyx`.
- NWS coastal-page configuration:
  `https://www.weather.gov/source/erh/js/erhcoast/coastalOfficeConfig.js?v=1.0`.
- USGS, *DYOD: New API available for total water level and coastal change
  forecasts*: `https://www.usgs.gov/centers/spcmsc/news/dyod-download-your-own-data-new-api-available-total-water-level-and-coastal`.
- USGS, *TWL&CC Forecast Viewer*: `https://www.usgs.gov/data/total-water-level-and-coastal-change-forecast-viewer`.
- Maine Geological Survey, *Coastal Erosion FAQ: Camp Ellis*:
  `https://www.maine.gov/DACF/mgs/hazards/erosion/campellis.htm`.
- Maine Geological Survey, *Beach Mapping Shoreline Change FAQ*:
  `https://mobile.maine.gov/dacf/mgs/hazards/beach_mapping/faq.htm`.

## Validation plan before beach-specific hazard publication

1. Obtain a citable NWS Camp Ellis matrix or retain RR9 as an unclassified
   official point forecast.
2. Enumerate USGS forecast points and confirm each lies on a sandy-profiled
   segment before showing collision, overwash, or inundation probabilities.
3. Normalize every adopted elevation to its stated datum. Never subtract or add
   values across MLLW, NAVD88, or unknown local datums without an authoritative
   conversion.
4. Use captured forecasts only for retrospective validation. Compare January
   2024, December 2022, March 2018, 2026-11-30, ordinary high tides, and
   high-wave/no-local-impact cases against independent reports and imagery.
5. Publish false-positive, false-negative, timing, and coverage limitations with
   every derived beach-specific hazard method.
