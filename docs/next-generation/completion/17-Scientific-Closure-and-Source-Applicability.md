# Scientific Closure and Source Applicability

## Evidence-backed release boundaries

Direct display of NOAA/NWS/NDBC/USGS values is supportable when source identity, quality, timestamps, units and applicability pass the contract. A source's checksum proves integrity, not physical applicability. “Regional reference,” “offshore observation,” “official point forecast,” “forecast-zone guidance” and “experimental estimate” are separate types.

Portland thresholds remain Minor12.0, Moderate13.0, Major14.0 ft MLLW. Preserve tide-only vs total water. Residual observed-minus-tide is not a uniquely isolated surge. Camp Ellis RR9 cannot be decomposed into tide/surge/setup/runup and is explicitly invalid for long-period swell. No offshore wave height is added to water level.

## Wave validation closure

The acquired NOAA OPeNDAP spectral metadata directly specifies **(meter * meter)/Hz**, frequency **Hz**, and fill value **999**. The experimental parser now rejects999. Original trapezoidal finite-band Hm0 reconstruction matched2,093 same-buoy table timestamps with MAE0.0308723m. Te=m(-1)/m0 is an energy period; dominant/average periods are distinct. Trapezoidal integration of rounded centers differs from NOAA's documented bandwidth sum. Bandwidth definitions were found through indexed official documentation but direct files were blocked403; retain that evidence grade. Do not certify exact NOAA algorithm replication or independent instrument validation.

Buoy depth49m appears in indexed official station/ADCP material, but direct station metadata could not be retained in this cohort. Treat it as provisional for calculations. Even49m is not deep water for every long-period component: L0=gT²/(2pi), so T=8s gives about100m (h/L0≈0.49), T=16s gives about400m (≈0.12). A universal deep-water power formula is not accepted across the spectrum. Finite-depth dispersion/group-velocity integration needs confirmed depth, uncertainty and independent checks. Display height/period/direction now; keep energy flux, runup and shoreline energy interpretation research-only.

Actual coastal and adjacent/offshore NWS grids contain waveHeight/period/period2 but empty directional/swell fields. Native intervals and units are retained. Grid period definitions and coastal-cell physical applicability remain release gates. ANZ154 metadata names Cape Elizabeth to Merrimack River out25NM; CWF text provides a defensible regional forecast alternative with original prose. Neither establishes breaking waves at a selected beach.

## Location profiles and geometry

Maine management reference points/site IDs differentiate Ferry Beach(Saco), Kinney Shores, Bay View, Ocean Park, OOB Central/North and Pine Point. These identify public monitoring locations, not property points or current advisory status. MGS subset contains552 curves from2005–2026:409VEG,103HWL,40WALL. Preserve survey date and proxy type; never treat vegetation line as water surface or wall as natural beach slope. Prototype renders49 latest-per-beach/type source curves as historical geometry. No numerical shoreline normal or local exposure coefficient is approved without smoothing method, land/sea sign, proxy uncertainty and independent geospatial review.

Camp Ellis collector coordinates43.50,-70.37 are hard-coded application metadata, not an authoritative RR9 coordinate. Profiles now keep Camp Ellis coordinates null until independently verified. Do not use those coordinates to draw a local forecast footprint. Hampton RR9 site exists; Hampton/Rye NH expansion remains conditional on separate station, marine, warning and beach-source applicability. Do not project Portland thresholds there as local thresholds.

## Flood mapping and compound flooding

Cornish NWPS metadata: CNHM1/USGS01066000; station gage zero262.92ft NAVD88 and263.48ft NGVD29. Source stage4.56ft means local station level, not Camp Ellis elevation. Adding gage zero is meaningful only for this station, never transferring the resulting water surface downstream. Preserve preliminary flags and datum changes in historic comparisons.

Cornish inundation.enabled=false in retrieved NWPS metadata. This establishes absence at this gauge in this response, not absence of every regional flood map. FEMA NFHL requests failed503; regulatory zones remain link-only until retrieval/terms verified. No Saco Bay event-forecast extent was established. NHC storm-surge maps are conditional tropical products, not year-round nor'easter forecasts. NOAA SLR scenarios, FEMA zones, historical documented extent, official forecast extent and observed flooding must be separate layers/legends. The map prototype intentionally uses historical shoreline data, not invented flood extent.

Advanced modeling requires connected terrain/bathymetry, structures, datum reconciliation, river/coastal boundaries, wave coupling, calibration at the mouth/shore, independent holdout storms and computational budget. SWAN/ADCIRC/SCHISM/Delft3D/GeoClaw are research alternatives, not zero-cost operational commitments. Simple elevation threshold/Portland bathtub property forecasts are rejected. Upstream context is feasible; coincident conditions can be described once both inputs are fresh; quantitative compound flooding is not validated.

Terminology: NWS **National Water Prediction Service** hydrology API and **Nearshore Wave Prediction System** are different products sharing the acronym NWPS. Cornish hydrology retrieval does not validate a nearshore wave domain. No operational GYX nearshore wave-model file/domain integration was established here; regional CWF/native grid display remains the bounded alternative. Existing NHC overlays/alerts remain preserved; failure to retrieve new NHC documentation is not evidence that existing tropical functionality should be removed.

The first-cohort `attention()` truth table is retained as a research fixture, not a calibrated coastal-impact algorithm. It is not selected for the S1/S3 release. The recommended outlook shows native official hazard intervals and transparent overlap of named inputs without a new composite risk rating; existing production adaptive logic is preserved until separately validated changes prove incremental value.
