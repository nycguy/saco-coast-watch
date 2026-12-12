# Data Handoff and Recovery Register

## Recovery outcome

The DATA-003 owner report and private manifest were reviewed. Eligible NOAA Portland, USGS Camp Ellis, and NDBC 44007 chunks were independently retrieved from the authorized private Drive handoff, reassembled, checksum-verified, and processed outside Git. The raw archives remain outside GitHub. UNE packages remain private and were not read, copied, or published pending reuse authorization.

| Package | SHA-256 | Current state |
|---|---|---|
| A UNE metadata and documentation | `71390085968d3c4045d9d37dfc8e28bcea9cb0debe7670b2e67050f38c736d6e` | inaccessible; hash preserved |
| B UNE wave observations | `b3e8bc73f0c08cf7ac32ed2ea67d3d3fab58d05f69be95dc2d42ee3275fe3113` | inaccessible; hash preserved |
| C UNE weather and radar | `2de0cd82a49c74ef00f27989c0955f3f98d86197dc4d9988cb0719ac458eeafd` | inaccessible; hash preserved |
| D UNE marsh and BlueSonde | `093c11f630c7ec117f552df79505e2c41eedea271a24fe8245f957f2da6d471b` | inaccessible; hash preserved |
| E USGS Camp Ellis archive | `ee1c70f8f5a2995597a04da3e84785055de6851e84f87662a3c057d8bf3452d7` | independently recovered and verified outside Git; native data integrated |
| F NOAA Portland archive | `692bac8b369e1a0853112103bee0d0cbb522e14643f43b8d0c1480e6f26ff69b` | independently recovered and verified outside Git; full data integrated |
| G NDBC historical archive | `49294e65fe3cf1628bfcc3bb85eea9e008ee2f47daa503a3f2b498ee33ba20e8` | independently recovered and verified outside Git; eligible records integrated |
| H analyses and event catalog | `9ec3255b00af41786425e93172f43261d0d7d98c2afa9a9d453582a7adabfd8f` | private analysis reviewed; public-safe derived catalog rebuilt independently |
| I software, tests, schemas, records | `04a51407d5bf30644b81fb0332f8f65bacaad3c6326f3c411fe5a394d73e7e10` | source branch/docs available; package itself inaccessible |

## Research counts retained as reported, not reasserted as integrated

The recovered public-safe build contains 932,420 unique USGS timestamps, 937,688 NOAA observations, 921,179 qualified NOAA rows, 942,480 predictions, 43 NDBC files, 19,983 eligible NDBC wave records, and 98/54 Portland detector/cluster results. UNE file counts and all restricted raw records remain private handoff facts and are not published.

## Sustainable handoff

Future Work sessions should deliver a package manifest, checksum, access classification, license/republication decision, and a compact derived export through an authorized shared Library location. Codex should verify the manifest before integrating. Raw archives should remain outside GitHub and outside routine mobile publication.
