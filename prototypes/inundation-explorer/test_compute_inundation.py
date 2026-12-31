"""Synthetic regression tests for connected inundation. No real flood extent is inferred."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
try:
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin
    HAS_GIS_DEPS = True
except ModuleNotFoundError:
    HAS_GIS_DEPS = False
class ConnectedInundationTests(unittest.TestCase):
    @unittest.skipUnless(HAS_GIS_DEPS, "rasterio is optional and is not installed in this checkout")
    def test_isolated_depression_excluded(self):
        script = Path(__file__).with_name("compute_inundation.py")
        with tempfile.TemporaryDirectory() as d:
            dem = Path(d) / "synthetic.tif"
            out = Path(d) / "out.geojson"
            z = np.full((5, 7), 8.0, dtype="float32")
            z[1:4, 1:3] = 3.0
            z[2, 5] = 2.0  # isolated low cell must not flood
            with rasterio.open(dem, "w", driver="GTiff", height=5, width=7,
                                count=1, dtype="float32", crs="EPSG:6348",
                                transform=from_origin(400000, 4800000, 1, 1),
                                nodata=-9999) as ds:
                ds.write(z, 1)
            from rasterio.warp import transform
            lon, lat = transform("EPSG:6348", "EPSG:4326",
                                 [400001.5], [4799998.5])
            subprocess.run([sys.executable, str(script), "--dem", str(dem),
                            "--seed-lon", str(lon[0]), "--seed-lat", str(lat[0]),
                            "--level-ft", "13.5", "--mode", "connected", "--output", str(out)],
                           check=True, capture_output=True, text=True)
            data = json.loads(out.read_text())
            self.assertEqual(data["metadata"]["wet_cell_count"], 6)
            self.assertEqual(len(data["features"]), 1)
if __name__ == "__main__":
    unittest.main()
