import unittest

from scripts.validate_impact_002 import OBS, PROTOCOL, validate


class Impact002ContractTests(unittest.TestCase):
    def test_contract_passes(self):
        self.assertEqual(validate(), [])

    def test_inputs_exist(self):
        self.assertTrue(OBS.exists())
        self.assertTrue(PROTOCOL.exists())

    def test_held_out_partition_is_distinct(self):
        import json

        protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
        self.assertTrue(set(protocol["partitions"]["calibration_candidate"]).isdisjoint(
            protocol["partitions"]["held_out_validation_candidate"]
        ))


if __name__ == "__main__":
    unittest.main()
