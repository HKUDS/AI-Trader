import sys
sys.path.insert(0,'.')
from native import *
import library as lib
try:
 c=remote("import ResearchCore\n#check ResearchCore.ForecastRules.compound_band_incompatible_with_bounds\n#check ResearchCore.EPS.compute_sound\n#check ResearchCore.FinancialOntology.missing_basis\n",library_key=lib.active())
 (BASE/'logs/trylib.json').write_text(js(c))
 print(str(c)[:1100]);assert c['result']['compiled']
except Exception as e:
 (BASE/'logs/trylib.err').write_text(str(e));raise
