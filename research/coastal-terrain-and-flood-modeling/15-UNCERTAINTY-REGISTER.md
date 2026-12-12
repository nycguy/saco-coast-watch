# Uncertainty register

| ID | Uncertainty | Consequence | Treatment |
|---|---|---|---|
| U-001 | NAVD88, MLLW and Camp Ellis native gage reference are not reconciled | Gauge-to-terrain mapping could be materially wrong | Keep native references separate; no operational conversion. |
| U-002 | 2022–2023 NOAA topobathy spans multiple missions | Surface date is not one event-time terrain | Preserve tile/migration dates; use dated terrain for reconstruction. |
| U-003 | 2020 DEM and 2014 USACE tiles are different products | Seams and change can be confused | Keep source codes and separate source surfaces. |
| U-004 | NOAA water clarity and bathymetry gaps | Connectivity may be missing or misclassified | Preserve NoData; add alternative source/seed scenarios. |
| U-005 | E911 centerline is not road-surface geometry | Profile values may not represent pavement low point | Add road-surface/driveway geometry and QA before release. |
| U-006 | Structures and drainage are incomplete | Static paths may overstate or understate connection | Explicit barrier/open/unknown scenarios; no invented infrastructure. |
| U-007 | Historical reports lack survey coordinates and exact times | Cannot validate depths or extents directly | Use as impact evidence, not high-water marks. |
| U-008 | Static model excludes wave and momentum processes | January storm impact may be underrepresented | Pair with XBeach/SWAN and dynamic model research. |
| U-009 | Source-resolution downsampling affects saddles and depressions | Thresholds change with grid resolution | Run 1/5/10/20 m sensitivity before release. |
