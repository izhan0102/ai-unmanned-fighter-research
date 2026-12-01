import unittest
from fractions import Fraction
from elapsed_clock_contract_v0_1 import ClockReference,ClockContractError,ingest_elapsed_clock,tick_sequence_sha256


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.reference=ClockReference('example.ulg','a'*64,'b'*64)
        self.declared=dict(unit='us',origin='system_start',representation='uint64_decimal',source_member='example.ulg',source_sha256='a'*64)

    def parse(self,values,declared=None,reference=None):
        return ingest_elapsed_clock(values,declared=self.declared if declared is None else declared,reference=self.reference if reference is None else reference)

    def rejects(self,values,reason,**kwargs):
        with self.assertRaises(ClockContractError) as e:self.parse(values,**kwargs)
        self.assertEqual(e.exception.reason,reason)

    def test_exact_elapsed_and_rate(self):
        series=self.parse(['0','500000','1000000'])
        self.assertEqual(series.elapsed_seconds(),Fraction(1))
        self.assertEqual(series.mean_interval_rate_hz(),Fraction(2))
        self.assertEqual(series.canonical_nanoseconds[-1],1000000000)

    def test_wrong_unit_and_origin_are_not_guessed(self):
        for key,value in [('unit','ns'),('origin','utc'),('representation','datetime_literal')]:
            d=dict(self.declared);d[key]=value
            self.rejects(['1','2'],'conflicting_'+key,declared=d)

    def test_naive_datetime_and_float_forms_rejected(self):
        for value in ['1970-01-01 00:00:01.608920085','1.0','1e6',1.0,True,' 1','01','-1']:
            self.rejects([value],'noncanonical_uint64_text')

    def test_duplicate_backwards_and_reset_rejected_without_sorting(self):
        for values in [['1','1'],['2','1'],['2000000','0']]:self.rejects(values,'nonincreasing_or_reset_clock')

    def test_source_mismatch_and_missing_metadata(self):
        d=dict(self.declared);d['source_sha256']='c'*64
        self.rejects(['1','2'],'conflicting_source_sha256',declared=d)
        d=dict(self.declared);del d['origin']
        self.rejects(['1','2'],'missing_origin',declared=d)

    def test_uint64_boundary_and_exact_large_python_integer(self):
        series=self.parse(['18446744073709551614','18446744073709551615'])
        self.assertEqual(series.first_step_seconds(),Fraction(1,1000000))
        self.assertGreater(series.canonical_nanoseconds[-1],2**64-1)
        self.rejects(['18446744073709551616'],'uint64_overflow')

    def test_empty_and_singleton_have_explicit_limits(self):
        self.rejects([],'empty_series')
        one=self.parse(['0'])
        with self.assertRaises(ClockContractError):one.elapsed_seconds()

    def test_unsupported_reference_and_reference_evidence(self):
        self.rejects(['1','2'],'unsupported_reference_clock',reference=ClockReference('example.ulg','a'*64,'b'*64,unit='ns'))
        self.rejects(['1','2'],'invalid_reference',reference=ClockReference('example.ulg','bad','b'*64))

    def test_bound_source_sequence_detects_changed_values(self):
        reference=ClockReference('example.ulg','a'*64,'b'*64,expected_sequence_sha256=tick_sequence_sha256(['1','2']))
        self.parse(['1','2'],reference=reference)
        self.rejects(['1','3'],'timestamp_payload_mismatch',reference=reference)


if __name__=='__main__':unittest.main()
