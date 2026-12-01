import json
import unittest
from copy import deepcopy
from span_evidence_checker_v0_1 import inspect_evidence, attach_first_matching_evidence, quantity


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.text='Create a survey metadata record for ALPHA: duration 91 seconds; requested height 12 feet AGL.'
        self.output={'status':'record','record':{'site_id':'ALPHA','duration_s':91,'height_m':3.6576,'height_reference':'AGL'},'reason_codes':[]}
        self.raw=json.dumps(self.output)
        self.cert=attach_first_matching_evidence(self.text,self.raw)

    def test_rational_conversion(self):
        self.assertEqual(str(quantity('12 feet')[1]),'2286/625')
        self.assertEqual(quantity('1.25 minutes')[1],75)

    def test_consistent_literal(self):
        self.assertEqual(inspect_evidence(self.text,self.raw,self.cert)['decision'],'evidence_consistent')

    def test_fabricated_offset(self):
        self.cert['site_id']=[-1,4]
        self.assertEqual(inspect_evidence(self.text,self.raw,self.cert)['decision'],'reject')

    def test_unconverted_value(self):
        self.output['record']['height_m']=12
        self.assertEqual(inspect_evidence(self.text,json.dumps(self.output),self.cert)['decision'],'reject')

    def test_wrong_dimension(self):
        self.cert['duration']=self.cert['height']
        self.assertEqual(inspect_evidence(self.text,self.raw,self.cert)['decision'],'reject')

    def test_partial_number(self):
        text=self.text.replace('91 seconds','191 seconds')
        cert=attach_first_matching_evidence(text,json.dumps({**self.output,'record':{**self.output['record'],'duration_s':191}}))
        cert['duration'][0]+=1
        self.assertEqual(inspect_evidence(text,self.raw,cert)['decision'],'reject')

    def test_negative_literal_cannot_be_cut(self):
        text=self.text.replace('91 seconds','-91 seconds')
        cert=attach_first_matching_evidence(text,self.raw)
        self.assertEqual(inspect_evidence(text,self.raw,cert)['decision'],'reject')

    def test_duplicates_rejected(self):
        self.assertEqual(inspect_evidence(self.text,'{"status":"record","status":"record"}',self.cert)['decision'],'reject')

    def test_nonrecord_outside_mechanism(self):
        raw=json.dumps({'status':'no_record','record':None,'reason_codes':['explicit_no_record']})
        self.assertEqual(inspect_evidence(self.text,raw,None)['decision'],'unresolved')


if __name__=='__main__':unittest.main()
