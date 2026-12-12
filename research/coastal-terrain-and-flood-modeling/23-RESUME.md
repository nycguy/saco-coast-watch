# Resume instructions

Resume on `research/coastal-terrain-and-flood-modeling` from the latest pushed
checkpoint. First inspect `git status`, the branch SHA, `PROJECT_STATE.json`,
and this directory's acquisition manifest. Do not assume raw files are still
present in the workspace.

Next executable work:

1. Verify the full 2022 South Central Maine tile set covering Camp Ellis,
   Ferry Beach, OOB, Pine Point and Scarborough.
2. Obtain tile-level acquisition dates and accuracy metadata.
3. Acquire the UNE pre/post-storm survey package through an authorized,
   permission-reviewed path.
4. Add cellwise terrain uncertainty and 1/5/10/20 m sensitivity outputs.
5. Query municipal/state structure and drainage sources; preserve unavailable
   states rather than inventing geometry.
6. Build a georeferenced January 2024 validation register.
7. Implement a bounded SFINCS fixture only after datum and forcing contracts
   are explicit.

Before any release-sized checkpoint, run the research tests and the repository's
required validation command. Keep all outputs isolated from production.
