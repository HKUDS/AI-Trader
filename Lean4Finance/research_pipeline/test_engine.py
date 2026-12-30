import copy
from fractions import Fraction
import json
import unittest
from .store import Store, PROJECT
from .generate_engine import generate, validate_reading
from .verify_engine import compare_reference


class EngineTests(unittest.TestCase):
    def test_generated_targets_cover_all_protocol_and_source_steps(self):
        s=Store()
        try:
            m=generate(s,check=True);protocol=json.loads((PROJECT/'research_v2/engine_protocol.json').read_text())
            self.assertEqual({c['id'] for c in m['cases']},{c['id'] for c in protocol['cases']})
            _,reading=validate_reading(s)
            self.assertEqual({n['id'] for n in m['source_steps']},{n['id'] for n in reading['steps']})
        finally:s.close()

    def test_reference_detects_timing_error_and_domain_bypass(self):
        s=Store()
        try:_,reading=validate_reading(s)
        finally:s.close()
        protocol=json.loads((PROJECT/'research_v2/engine_protocol.json').read_text());actual={}
        for c in protocol['cases']:
            r=Fraction(c['rate'])
            if c['kind'].endswith('_rejection'):actual[c['id']]=None
            elif c['kind']=='npv':actual[c['id']]=sum((Fraction(v)/(1+r)**i for i,v in enumerate(c['cashflows'])),Fraction(0))
            else:
                g=Fraction(c['growth']);actual[c['id']]=Fraction(c['last_cash'])*(1+g)/(r-g)
        for step in reading['steps']:
            if isinstance(step.get('expected'),dict):actual[step['id']]=Fraction(step['expected']['numerator'],step['expected']['denominator'])
        # This test uses local exact values to exercise the comparator. The
        # actual evidence run separately requires outputs from the Lean process.
        shifted=copy.deepcopy(actual);shifted['immediate']=Fraction(100)/Fraction('1.08')
        result=compare_reference(protocol,reading,shifted)
        self.assertFalse(result['all_agree']);self.assertFalse(next(r for r in result['numerical_comparisons'] if r['id']=='immediate')['agrees'])
        bypass=copy.deepcopy(actual);bypass['invalid_rate_minus_one']=Fraction(0)
        with self.assertRaisesRegex(ValueError,'Domain rejection'):compare_reference(protocol,reading,bypass)


if __name__=='__main__':unittest.main()
