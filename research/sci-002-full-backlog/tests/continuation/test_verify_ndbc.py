import json
import tempfile
import unittest
from pathlib import Path

import verify_ndbc


HERE = Path(__file__).resolve().parent


class NdbcVerificationTests(unittest.TestCase):
    def test_summary_reconciliation(self):
        data = json.loads((HERE / "../../results/continuation/ndbc/benchmark-input.json").resolve().read_text())
        result = verify_ndbc.validate_summary(data)
        self.assertEqual(result["storm_window_record_count"], 95)
        self.assertAlmostEqual(result["highest_significant_wave_height_m"], 6.9816198349)
        self.assertFalse(result["record_level_qc_recomputed"])

    def test_record_level_tabular_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "records.csv"
            path.write_text(
                "time,WVHT,DPD,APD,MWD,QC1,QC3\n"
                "2024-01-10T11:10:00Z,6.98,12.12,10.1,240,1,3\n"
                "2024-01-10T11:16:00Z,MM,MM,MM,MM,,\n"
            )
            result = verify_ndbc.inspect_tabular_records(path)
            self.assertEqual(result["record_count"], 2)
            self.assertEqual(result["qc1_count"], 1)
            self.assertEqual(result["qc3_count"], 1)
            self.assertEqual(result["finite_value_counts"]["WVHT"], 1)


if __name__ == "__main__":
    unittest.main()
