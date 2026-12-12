# SCI-001 Private Handoff Record

This record describes the access-controlled handoff of the actual newly
acquired evidence package. Provider identifiers are kept in the private Drive
manifest, not in this public repository.

## Complete archive

| Field | Value |
|---|---|
| Archive | `SCI-001-evidence-20261212.tar` |
| Bytes | 120,053,760 |
| SHA-256 | `1e71c6bb2616ee2f79353fba3688aaab352109aa11297b6d923329f8cccd0aa4` |
| Private manifest | `SCI-001-DRIVE-MANIFEST.json` |
| Parent repository | Private SacoCast Research Data / `06_BATHYMETRY` |

## Ordered chunks

All chunks are at or below the qualified 20 MiB limit of 20,971,520 bytes.

| Part | Bytes | SHA-256 |
|---:|---:|---|
| 000 | 20,971,520 | `b4326df5e2c6f78e1f0ed021f2f3e274e2a8aee6dd110c6c8549716b489dbcda` |
| 001 | 20,971,520 | `d545ce3373ce10771886bdb6f01a20152094f06677e8192f71cc0b4440cc833b` |
| 002 | 20,971,520 | `54f85ed74ce6fa7fb03389d5af74b5281c2adc263b920cb62e7634e5aae3ba1d` |
| 003 | 20,971,520 | `25467d0ecfdf80f330ddf981a1d6a2e5d80d49ffc3b65ed4f6130641133cc7d3` |
| 004 | 20,971,520 | `27f1c14ce5d8167eb08e8f9247dcf06da8b0dfcd7332f5192bacf069d3f9511a` |
| 005 | 15,196,160 | `9dd0c5b90b29e3fae07a8935400f07042f635c9db66f1561cd734bfc9f5014c3` |

## Verification

- Six of six chunks were retrieved independently from Drive.
- Six of six retrieved byte counts and SHA-256 values matched the manifest.
- Reassembly produced 120,053,760 bytes and the complete archive SHA-256
  matched the original.
- The reassembled tar passed integrity listing with 26 entries.
- The private manifest itself was retrieved again from Drive; its 2,455 bytes
  and SHA-256 `341b27e988363421665dd7ce7824b0969420cccca04fe6c300ce6917aa766f4f`
  matched the local manifest.

The handoff preserves the actual W00449 and H12726 BAGs, their NCEI metadata,
source retrieval records, datum evidence, and the reproducibility inputs used
by the published coverage audit. No production application data or code was
changed.
