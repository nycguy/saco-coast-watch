# SCI-001 test and verification record

## Deterministic tests

Command:

```text
python3 -m unittest discover -s research/coastal-bathymetry-datum-resolution/tests -v
```

Result: **3 passed**.

The tests verify required raw evidence presence, the explicit non-passing
continuous-coverage gate, and the prohibition on a silent MLLW-to-NAVD88 or
Camp Ellis sensor-zero conversion.

## Source-file checks

- `gdalinfo` succeeded for W00449 and H12726.
- Both BAG files contain elevation/depth and uncertainty bands.
- Both files use native MLLW vertical metadata.
- Both files emit the known non-fatal GDAL warning that BAG `cornerPoints`
  are not fully consistent with declared resolution. The warning is retained
  as a limitation and did not cause the files to be silently altered.
- Raw byte counts and SHA-256 values are recorded in the coverage audit and
  private handoff manifest.

## Scientific gate checks

- W00449 valid cells are present in the primary AOI but cover only 2.696% of
  its area.
- H12726 valid cells do not intersect the primary AOI.
- The approximate two-source domain union covers only 21.927% of the
  computational domain.
- No source is interpolated across NoData, and no datum conversion is applied.
