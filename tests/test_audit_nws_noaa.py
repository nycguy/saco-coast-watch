import unittest
from scripts.audit_nws_noaa import NWS,NOAA,nws_observation,portland_level,run,wind_mph,temperature_f

class IndependentSourceAuditTests(unittest.TestCase):
    def test_kpwm_units_and_nulls(self):
        self.assertAlmostEqual(wind_mph({'value':36,'unitCode':'wmoUnit:km_h-1'}),22.36936,places=4)
        self.assertAlmostEqual(wind_mph({'value':10,'unitCode':'wmoUnit:m_s-1'}),22.36936,places=4)
        self.assertIsNone(wind_mph({'value':36,'unitCode':'unknown'}))
        self.assertIsNone(wind_mph({'value':None,'unitCode':'wmoUnit:km_h-1'}))
        self.assertEqual(temperature_f({'value':0,'unitCode':'wmoUnit:degC'}),32)
        self.assertEqual(temperature_f({'value':50,'unitCode':'wmoUnit:degF'}),50)
        self.assertIsNone(temperature_f({'value':20,'unitCode':'unknown'}))
        p=nws_observation({'properties':{'timestamp':'2026-12-25T13:00:00Z','windSpeed':{'value':36,'unitCode':'wmoUnit:km_h-1'}}})
        self.assertAlmostEqual(p['wind_mph'],22.36936,places=4)
        self.assertIsNone(p['gust_mph'])
    def test_portland_threshold_boundaries_and_mllw(self):
        self.assertIn('datum=MLLW',NOAA)
        self.assertIn('station=8418150',NOAA)
        self.assertIn('KPWM',NWS)
        for value,stage in [(11.99,'Below minor'),(12,'Minor'),(12.99,'Minor'),(13,'Moderate'),(13.99,'Moderate'),(14,'Major')]:
            result=portland_level({'metadata':{'id':'8418150'},'data':[{'t':'2026-12-25 13:00','v':str(value)}]})
            self.assertEqual(result['stage'],stage)
            self.assertEqual(result['datum'],'MLLW')
        with self.assertRaises(ValueError):portland_level({'metadata':{'id':'wrong'},'data':[{'t':'x','v':'12'}]})
    def test_source_outage_inconclusive_not_successful_observation(self):
        self.assertEqual(run(lambda _: (_ for _ in ()).throw(OSError('offline'))),[])
    def test_malformed_source_fails(self):
        self.assertEqual(len(run(lambda _: {})),2)

if __name__=='__main__':unittest.main()
