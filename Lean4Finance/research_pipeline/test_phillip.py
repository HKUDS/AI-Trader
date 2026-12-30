import copy
import unittest
from .interpret_phillip import validate_model_bindings
from .phillip_specs import SPECS
from .generate_phillip import generate
from .store import Store


class PhillipTests(unittest.TestCase):
    def test_attainment_is_not_a_forecast_revision(self):
        m={'kind':'margin_revision','period':'FY24e','quote':'2Q24 revenue/PATMI at 54%/63% of our FY24e forecasts.','revenue_pct':'54','profit_pct':'63'}
        with self.assertRaisesRegex(ValueError,'grammar'):validate_model_bindings(m)

    def test_value_order_sign_and_period_binding(self):
        m=copy.deepcopy(SPECS[0]['models'][0]);m['revenue_pct']='52';m['profit_pct']='30'
        with self.assertRaisesRegex(ValueError,'order/sign'):validate_model_bindings(m)
        m=copy.deepcopy(SPECS[8]['models'][0]);m['profit_pct']='3'
        with self.assertRaisesRegex(ValueError,'order/sign'):validate_model_bindings(m)
        m=copy.deepcopy(SPECS[4]['models'][0]);m['delta_pct']='38'
        with self.assertRaisesRegex(ValueError,'wrong fiscal year'):validate_model_bindings(m)

    def test_guidance_cannot_be_relabelled_as_analyst_forecast(self):
        m=copy.deepcopy(SPECS[-1]['models'][2]);m['role']='analyst_forecast'
        with self.assertRaisesRegex(ValueError,'roles mixed'):validate_model_bindings(m)

    def test_full_authored_batch_regenerates_exactly(self):
        s=Store()
        try:
            m=generate(s,check=True);self.assertEqual(m['source_count'],len(SPECS));self.assertEqual(m['model_count'],sum(len(s['models']) for s in SPECS))
        finally:s.close()

if __name__=='__main__':unittest.main()
