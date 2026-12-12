# Data Handoff and Recovery Register

## Recovery outcome

The accessible repository contained compact bounded event products and the research source branches, but not the nine persistent raw/analysis packages described by Phase II. Searches of the available Drive library for package names and exact package identifiers returned no matching package files. No restricted raw data was uploaded or recreated. The implementation therefore uses the existing qualified repository subset and records the handoff hashes below for a future authorized recovery.

| Package | SHA-256 | Current state |
|---|---|---|
| A UNE metadata and documentation | `71390085968d3c4045d9d37dfc8e28bcea9cb0debe7670b2e67050f38c736d6e` | inaccessible; hash preserved |
| B UNE wave observations | `b3e8bc73f0c08cf7ac32ed2ea67d3d3fab58d05f69be95dc2d42ee3275fe3113` | inaccessible; hash preserved |
| C UNE weather and radar | `2de0cd82a49c74ef00f27989c0955f3f98d86197dc4d9988cb0719ac458eeafd` | inaccessible; hash preserved |
| D UNE marsh and BlueSonde | `093c11f630c7ec117f552df79505e2c41eedea271a24fe8245f957f2da6d471b` | inaccessible; hash preserved |
| E USGS Camp Ellis archive | `ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7` | inaccessible; bounded app sample available |
| F NOAA Portland archive | `692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b` | inaccessible; bounded app sample available |
| G NDBC historical archive | `49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8` | inaccessible; no public integration |
| H analyses and event catalog | `9ec3255b00af41786425e93172f43261d0d7d98c2afa9a9d453582a7adabfd8f` | inaccessible; bounded catalog independently derived |
| I software, tests, schemas, records | `04a51407d5bf30644b81fb0332f8f65bacaad3c6326f3c411fe5a394d73e7e10` | source branch/docs available; package itself inaccessible |

## Research counts retained as reported, not reasserted as integrated

The handoff reports 2,499 selected UNE files, 1,052,460 CSV rows, 932,420 unique USGS timestamps, 937,688 NOAA observations, 942,480 predictions, 43 NDBC monthly files, and 98/54 Portland detector/group results. These remain research handoff facts. The Campaign IV catalog reports only the independently inspectable bounded subset: 768 qualified rows and 10 episodes.

## Sustainable handoff

Future Work sessions should deliver a package manifest, checksum, access classification, license/republication decision, and a compact derived export through an authorized shared Library location. Codex should verify the manifest before integrating. Raw archives should remain outside GitHub and outside routine mobile publication.
