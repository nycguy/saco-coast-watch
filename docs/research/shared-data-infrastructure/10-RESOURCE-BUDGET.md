# Resource Budget

## Measured artifacts

| Item | Size |
|---|---:|
| Phase III portable package uploaded to Drive | 652,548 bytes compressed |
| Phase III portable package retrieved from Drive | 652,548 bytes |
| Phase III extracted portable contents | 7,450,400 bytes across 108 files |
| Coastal terrain representative ZIP in scratch | 403 MB compressed, not moved or deleted |
| Coastal terrain portable ZIP in scratch | 21 MB compressed, not moved or deleted |
| Phase III representative ZIP in scratch | 20 MB compressed, not moved or deleted |
| UNE Phase II packages A-I | unavailable; no actual size measured |

The coastal terrain representative ZIP is 422,154,939 bytes with SHA-256 `7d30e329530339e22e6190bb7375610d576a3b8dda87785f2880af7eca1f760c`. The Drive connector rejected a single 422 MB upload because its transfer limit is 104,857,600 bytes. The artifact was therefore split into six 80 MiB-or-smaller chunks, each hash-verified and uploaded to the private `05_TERRAIN` folder. The chunk manifest and reassembly script preserve the original archive hash.

## Reported research archive sizes

The Phase II manifest reports approximately 151 MB of selected UNE content, 408,714,537 bytes of Camp Ellis acquisition data, 106,152,356 bytes of Portland archive data, and 66,973,344 bytes of NDBC data. These are reported manifest values, not independently recovered bytes in this assignment.

## Policy

Preserve originals, source manifests, checksums, qualified outputs, scientific evidence, model configurations, and reproduction scripts. Intermediates may be regenerated but are not deleted by this assignment. Large terrain and model outputs remain in private Drive folders and are transferred as chunked or separately verified packages where needed.

Do not create duplicate raw archives merely to simplify handoff. A package may contain a manifest and derived products while the raw source remains a single private Drive object.

