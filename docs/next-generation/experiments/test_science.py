import unittest, science
class ScienceTests(unittest.TestCase):
 def test_direction(self):
  self.assertEqual(science.onshore(10,90,90),10)
  self.assertAlmostEqual(science.onshore(10,0,90),0)
  self.assertEqual(science.onshore(10,270,90),-10)
 def test_missing(self):
  self.assertIsNone(science.onshore(None,90,90));self.assertIsNone(science.wave_power(.4,None))
  self.assertEqual(science.attention(None,False),'Insufficient Data')
 def test_flux_scaling(self):
  self.assertAlmostEqual(science.wave_power(2,8)/science.wave_power(1,8),4)
  self.assertIsNone(science.wave_power(-1,8))
 def test_metrics(self):
  self.assertEqual(science.metrics([])['mae'],None)
  self.assertEqual(science.metrics([(3,1),(1,3)])['bias'],0)
  self.assertEqual(science.metrics([(3,1),(1,3)])['rmse'],2)
 def test_contract(self):
  f={'station':'8418150','datum':'MLLW','units':'ft','variable':'water','issued_at':'2026-12-10T00:00:00Z','valid_at':'2026-12-11T00:00:00Z'}
  self.assertEqual(science.compare_contract(f,f),24)
  with self.assertRaises(ValueError):science.compare_contract(f,{**f,'datum':'NAVD88'})
  with self.assertRaises(ValueError):science.compare_contract({**f,'issued_at':f['valid_at']},f)
if __name__=='__main__':unittest.main()
