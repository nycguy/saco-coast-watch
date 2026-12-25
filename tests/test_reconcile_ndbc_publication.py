import unittest
from scripts.reconcile_ndbc_publication import compare, audit

RAW = """#YY MM DD hh mm WDIR WSPD GST WVHT DPD APD MWD PRES ATMP WTMP
2026 12 25 12 30 230 4.0 6.0 MM MM MM MM 997.7 9.5 8.3
2026 12 25 12 20 230 4.0 6.0 4.0 12 7.8 166 997.7 9.5 8.3
"""
STATION={'observed_at':'2026-12-25T12:30:00Z','speed_mph':8.9,'gust_mph':13.4,'direction_deg':230,'air_temp_f':49.1,'wave_observed_at':'2026-12-25T12:20:00Z','wave_height_ft':13.1}

class NdbcPublicationReconciliationTests(unittest.TestCase):
    def test_exact_timestamp_and_wave_timestamp(self):
        self.assertEqual(compare(STATION,RAW),[])
    def test_wrong_speed_conversion_is_detected(self):
        self.assertTrue(any('speed_mph' in e for e in compare(dict(STATION,speed_mph=14.4),RAW)))
    def test_wrong_wave_conversion_is_detected(self):
        self.assertTrue(any('wave_height_ft' in e for e in compare(dict(STATION,wave_height_ft=4),RAW)))
    def test_missing_source_timestamp_is_not_a_match(self):
        self.assertTrue(compare(dict(STATION,observed_at='2026-12-25T13:30:00Z'),RAW))
    def test_source_failure_is_inconclusive_not_a_fabricated_match(self):
        self.assertEqual(audit({'stations':{'44007':STATION}},lambda _: (_ for _ in ()).throw(OSError())),[])

if __name__=='__main__': unittest.main()
