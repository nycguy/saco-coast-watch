import unittest,contracts
class ContractTests(unittest.TestCase):
 def test_pages(self):
  self.assertEqual(contracts.safe_next('https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?cursor=x'),'https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?cursor=x')
  for u in ['http://api.waterdata.usgs.gov/ogcapi/','https://evil.example/ogcapi/','https://api.waterdata.usgs.gov.evil.example/ogcapi/']:
   with self.assertRaises(ValueError):contracts.safe_next(u)
 def test_missing_measurement(self):
  r={'status':'unavailable','value':None,'reason':'source failed','variable':'water_level','unit':'ft','vertical_datum':'MLLW','kind':'observation','valid_at':None,'issued_at':None,'geographic_id':'8418150'}
  self.assertEqual(contracts.measurement(r,'2026-01-01T00:00:00Z')['status'],'unavailable')
  with self.assertRaises(ValueError):contracts.measurement({**r,'status':'available'},'2026-01-01T00:00:00Z')
 def test_naive_time(self):
  with self.assertRaises(ValueError):contracts.timestamp('2026-01-01T00:00:00')
 def test_forecast_pairs(self):
  r={'product_id':'forecastA','run_id':'runA','issued_at':'2026-01-01T00:00:00Z','first_captured_at':'2026-01-01T00:10:00Z','capture_kind':'realtime','variable':'water_level','geographic_id':'8418150','unit':'ft','vertical_datum':'MLLW','points':[{'valid_at':'2026-01-01T06:00:00Z','value':12.1}]}
  o={**{k:r[k] for k in ['variable','geographic_id','unit','vertical_datum']},'valid_at':'2026-01-01T06:00:00Z','value':12.0,'status':'available'}
  args=([r,r],[o],6,'2026-01-01T00:00:00Z','2026-01-02T00:00:00Z')
  self.assertEqual(len(contracts.fixed_lead_pairs(*args)),1)
  self.assertEqual(contracts.fixed_lead_pairs([{**r,'capture_kind':'retrospective_archive'}],[o],*args[2:]),[])
  self.assertEqual(contracts.fixed_lead_pairs([r],[{**o,'vertical_datum':'NAVD88'}],*args[2:]),[])
  self.assertEqual(contracts.fixed_lead_pairs([r],[o],12,*args[3:]),[])
  self.assertEqual(contracts.fixed_lead_pairs([{**r,'first_captured_at':'2026-01-02T00:00:00Z'}],[o],*args[2:]),[])
if __name__=='__main__':unittest.main()
