import unittest
from hp33120a.simulator import Device
from hp33120a.protocol import execute
from generator_app import create_app

class FrequencyOnly(unittest.TestCase):
    def setUp(self):
        self.dev = Device()
        self.dev.values.update({'OUTP:LOAD?':'9.9E+37','VOLT:OFFS?':'0.75','VOLT?':'2','FUNC:SHAP?':'TRI'})
        self.data = dict(settings={'frequency':2350}, confirm_output_change=True)

    def test_preserve(self):
        before = self.dev.values.copy()
        execute(self.dev,'apply',self.data)
        self.assertEqual(self.dev.writes,['FREQ 2350'])
        before['FREQ?']='2350'
        self.assertEqual(before,self.dev.values)

    def test_limit(self):
        self.data['settings']['frequency']=200000
        with self.assertRaises(ValueError): execute(self.dev,'apply',self.data)
        self.assertFalse(self.dev.writes)

    def test_stale(self):
        self.data['expected_token']='stale'
        with self.assertRaises(RuntimeError): execute(self.dev,'apply',self.data)
        self.assertFalse(self.dev.writes)

    def test_web(self):
        c=create_app(simulated=True).test_client()
        r=c.post('/api/control/generator/apply',json=self.data,headers={'Origin':'http://localhost'})
        self.assertEqual(r.status_code,200,r.data)
        self.assertEqual(r.get_json()['configuration']['frequency'],2350)
