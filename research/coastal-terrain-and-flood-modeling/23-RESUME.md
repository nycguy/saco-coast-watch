# Resume instructions

Resume on `research/coastal-terrain-and-flood-modeling` from the latest pushed
checkpoint. First inspect `git status`, the branch SHA, `PROJECT_STATE.json`,
and this directory's acquisition manifest. Do not assume raw files are still
present in the workspace.

Phase III added `25-PHASE-III-OWNER-REPORT.md` through
`42-PHASE-III-RESUME.md`, three explicit domain products, the independent
connectivity review and a synthetic numerical benchmark. Read those records
before repeating Phase II work.

Phase II completed the Pilot 01 AOI, native 1 m terrain collar, native road
profiles, source-separated static connectivity, six-inch scenario products,
resolution sensitivity case and isolated geographic viewer. Re-run the
following if the raw files have been restored:

```bash
python scripts/build_saco_pilot_aoi.py
python scripts/build_native_pilot_terrain.py
python scripts/road_profiles_pilot01_native.py
python scripts/native_connectivity_pilot01.py
PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
```

Next executable work:

1. Verify the full 2022 South Central Maine tile set covering Camp Ellis,
   Ferry Beach, OOB, Pine Point and Scarborough.
2. Obtain tile-level acquisition dates and accuracy metadata.
3. Acquire the UNE pre/post-storm survey package through an authorized,
   permission-reviewed path.
4. Replace placeholder source-class uncertainty with qualified cellwise
   uncertainty and expand 1/5/10/20 m sensitivity outputs.
5. Query municipal/state structure and drainage sources; preserve unavailable
   states rather than inventing geometry.
6. Build a georeferenced January 2024 validation register.
8. Cross-check the Pilot 01 shoreline and river mask against 3DHP and NOAA
   ENC features, including jetties and breakwaters.
9. Implement a bounded SFINCS fixture only after datum and forcing contracts
   are explicit.
10. Do not treat the current 5 km buffer as a qualified dynamic model domain.

Before any release-sized checkpoint, run the research tests and the repository's
required validation command. Keep all outputs isolated from production.
