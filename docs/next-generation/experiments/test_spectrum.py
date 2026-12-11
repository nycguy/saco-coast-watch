import math,unittest
from spectrum_validation import moments,parse_spectrum_line
class SpectralTests(unittest.TestCase):
 def test_flat_spectrum(self):
  r=moments([(1,.1),(1,.2),(1,.3)])
  self.assertAlmostEqual(r['m0'],.2);self.assertAlmostEqual(r['hm0_m'],4*math.sqrt(.2))
 def test_invalid(self):
  for p in [[(-1,.1),(1,.2),(1,.3)],[(1,.2),(1,.1),(1,.3)],[(1,0),(1,.1),(1,.2)],[(999,.1),(1,.2),(1,.3)]]:
   with self.assertRaises(ValueError):moments(p)
 def test_raw_missing_bin(self):
  with self.assertRaises(ValueError):parse_spectrum_line('2026 12 10 23 50 .2 1 (.1) MM (.2) 1 (.3)')
 def test_raw_signed_negative(self):
  with self.assertRaises(ValueError):parse_spectrum_line('2026 12 10 23 50 .2 -1 (.1) 1 (.2) 1 (.3)')
 def test_zero(self):
  r=moments([(0,.1),(0,.2),(0,.3)]);self.assertEqual(r['hm0_m'],0);self.assertIsNone(r['energy_period_s'])
if __name__=='__main__':unittest.main()
