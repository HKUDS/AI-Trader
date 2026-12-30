"""Authored after reading the 16 frozen public company-research bodies.

These are same-agent first-reading specifications, not independent gold labels.
No value is silently inherited from a previous report. A quote is required for
each selected input; zero/unchanged and approximate wording stay explicit.
"""

def margin(period, quote, revenue, profit, **kw):
    return dict(kind='margin_revision',period=period,quote=quote,revenue_pct=revenue,profit_pct=profit,**kw)
def target(quote, old, new):return dict(kind='target_revision',quote=quote,old=old,new=new)
def wacc(quote, old, new):return dict(kind='wacc_change',quote=quote,old=old,new=new)
def discount(quote, current, reference, reported):return dict(kind='valuation_discount',quote=quote,current=current,reference=reference,reported=reported)
def revenue(period,quote,delta):return dict(kind='revenue_revision',period=period,quote=quote,delta_pct=delta)
def growth(period,quote,old,new,role):return dict(kind='growth_assumption_revision',period=period,quote=quote,old=old,new=new,role=role)

SPECS=[
 dict(id='psr-51bd260a8b2e',note='Revenue/PATMI upgrades follow data-centre demand and lower OPEX. Downgrade reflects recent share-price performance despite a higher target. Management guidance, analyst forecasts and realised results are different roles.',risks=['Gaming and ProViz contraction','Inventory/normalisation basis','Target timing vs rating'],models=[
  margin('FY24e','We increase our FY24e revenue/PATMI by 30%/52%','30','52'),
  target('increased target price of US$440.00 (prev. US$315.00)','315','440')]),
 dict(id='psr-ef67454c35cd',note='Strong data-centre demand supports revised forecasts; capacity expansion is prospective. Gaming YoY recovery and automotive QoQ decline use distinct periods and markets.',risks=['ProViz decline','China automotive demand','Future supply expansion'],models=[
  margin('FY24e','We increase our FY24e revenue/PATMI by 35%/69%','35','69'),
  target('increased target price of US$645.00 (prev. US$440.00)','440','645')]),
 dict(id='psr-a62f0a57fc24',note='Company guidance excludes substantial China impact while analyst revenue/PATMI revisions are FY24e forecasts. The sidebar value is kept distinct from the prose target; its discrepancy is not silently fixed.',risks=['China export controls','Long-term regional revenue visibility','Sidebar/prose target mismatch'],models=[
  margin('FY24e','We raised our FY24e revenue/PATMI by 13%/27%','13','27'),
  target('raised target price of US$685 (prev. US$645)','645','685')]),
 dict(id='psr-833ec09ca83b',note='Forecast revision and valuation roll-forward coexist. China constraints and high-end supply are explicit risks. Gross margin, EBITDA margin and PATMI margin must not be merged.',risks=['China GPU competition','Supply constraints','Forward valuation year rolled'],models=[
  margin('FY25e','We raise our FY25e revenue/PATMI by 29%/35%','29','35'),
  target('raised target price of US$970 (prev. US$685)','685','970')]),
 dict(id='psr-9ed0841615d9',note='14%/38% revisions refer to two revenue years, not revenue and PATMI. Sequential supply ramp is an assumption. Sidebar140 versus prose1400 needs split/version review. Nil negatives does not mean no investment risk.',risks=['Assumed sequential supply ramp','Share split / website version basis','Product-transition expectations'],models=[
  revenue('FY25e','We raise our FY25e/FY26e revenue by 14%/38%','14'),
  revenue('FY26e','We raise our FY25e/FY26e revenue by 14%/38%','38'),
  target('raised target price of US$1400 (prev. US$970)','970','1400')]),
 dict(id='psr-42f13d8c52a6',note='The 9% revision applies to both FY25e and FY26e revenues. Margin assumptions are stated unchanged, but no explicit PATMI revision is given; do not manufacture one.',risks=['Timing of supply-demand equilibrium','Unspecified unchanged margin definition'],models=[
  revenue('FY25e','We raise our FY25e/FY26e revenue by 9%','9'),
  revenue('FY26e','We raise our FY25e/FY26e revenue by 9%','9'),
  target('raised target price of US$155 (prev. US$140)','140','155')]),
 dict(id='psr-0ce9c438973e',note='Revenue/PATMI revisions imply a higher PATMI/revenue ratio at positive baseline margin, while the narrative lowers unspecified margins and mentions tax changes. This is not automatically a contradiction with gross-margin guidance.',risks=['Blackwell initial margins','Tax assumptions','Gross vs PATMI margin mapping'],models=[
  margin('FY26e','raised our FY26e revenue/PATMI by 5%/7%','5','7'),
  target('higher target price of US$160 (prev. US$155)','155','160')]),
 dict(id='psr-6bca51b9ae4c',note='CES product-performance and automotive growth assertions have different denominators and horizons. Unchanged target is explicit; no absolute prior revenue or PATMI level is disclosed here.',risks=['Materiality in FY25e/FY26e','Performance multiple vs revenue growth'],models=[
  dict(kind='unchanged_target',quote='unchanged TP of US$160',value='160')]),
 dict(id='psr-a6414dbbc2d6',note='Revenue rises but PATMI is cut. Discount rate also increases due to tariff uncertainty. Gaming recovery and Blackwell margin path are forecasts, not realised facts.',risks=['Tariffs and retaliation','Gaming supply','Ramp margins'],models=[
  margin('FY26e','adjusted our FY26e revenue/PATMI by 5%/-3%','5','-3'),
  target('lower target price of US$130 (prev. US$160)','160','130'),
  wacc('raised our WACC to 7.9% (prev. 6.8%)','6.8','7.9')]),
 dict(id='psr-4efd12b8a7ff',note='PATMI cut is approximate and caused by an inventory write-down; revenue unchanged is in a separate sentence. Lower WACC can coexist with a higher target; contribution amounts are not separately disclosed.',risks=['H20 inventory/export controls','Adjusted vs reported PATMI','Approximate revision'],models=[
  margin('FY26e','We lower our FY26e PATMI by ~3%','0','-3',extra_quote='FY26e revenue is unchanged.',approximate=True),
  target('higher target price of US$145 (prev. US$130)','130','145'),
  wacc('lower our WACC to 7.5% (prev. 7.9%)','7.9','7.5')]),
 dict(id='psr-a403d3c6e067',note='Same report family as PSR25. FY27e forecast changes are not FY26e realised growth. Optional H20 sales explain a scenario, not unconditional revenue. H20 denominator not provided.',risks=['China licensing','H20 scenario denominator','Same-family duplicate'],models=[
  margin('FY27e','We raise our FY27e revenue/PATMI by 24%/31%','24','31'),
  target('higher target price of US$185 (prev. US$145)','145','185')]),
 dict(id='psr-97a098b2da17',note='Cumulative chip-revenue visibility and the remaining horizon are distinct scopes. Investment commitments to counterparties cannot be directly treated as NVIDIA revenue; the less-than10% claim needs a revenue bridge.',risks=['Circular financing','Gross investment vs sales recognition','China optional upside'],models=[
  margin('FY26e','raised our FY26e revenue/PATMI forecasts by 4%/10%','4','10'),
  target('higher TP of US$200 (prev. US$185)','185','200')]),
 dict(id='psr-22e09fd66e9b',note='Higher target includes model roll-forward, differing revenue/PATMI revisions and lower terminal growth. The headline PE discount is evaluated under explicit displayed-value/rounding conventions, with peer-period matching unresolved.',risks=['Growth beyond2027','Model roll-forward','Peer valuation period/basis'],models=[
  margin('FY27e','increasing our FY27e revenue/PATMI by 12%/4%','12','4'),
  target('DCF-derived TP to US$220 (prev. US$200)','200','220'),
  dict(kind='terminal_growth_change',quote='reduced our growth rate assumption to 4.2% (prev. 4.5%)',old='4.5',new='4.2'),
  discount('one-year forward PE of 24x, a 13% discount to peers’ average of 28x','24','28','13')]),
 dict(id='psr-a678231475c6',note='Hyperscale and ACIE are newly described customer groupings; do not equate them with statutory reporting segments without evidence. FY27e upgrades and a higher WACC both occur.',risks=['Consolidated segment visibility','ACIE growth assumptions','Incremental Vera CPU revenue definition'],models=[
  margin('FY27e','raised our FY27e revenue/PATMI by 11%/17%','11','17'),
  target('higher target price of US$285 (prev. US$220)','220','285'),
  wacc('increased our WACC assumptions to 7.9% (prev. 7.5%)','7.5','7.9')]),
 dict(id='psr-2738337cf82a',note='11% applies jointly to revenue and PATMI for FY27e. FY28e growth-rate assumption rises43%->53%; a forecast-level change requires a fixed FY27e base, not merely subtraction of the two percentages.',risks=['Supply capacity','Memory-cost margins','Peer valuation convention'],models=[
  margin('FY27e','raised our FY27e revenue and PATMI by 11%','11','11'),
  target('higher TP of US$300 (prev. US$285)','285','300'),
  wacc('raised our WACC to 8.4% from 7.9%','7.9','8.4'),
  growth('FY28e','raised our FY28e revenue growth assumptions to +53% YoY (prev. 43% YoY)','43','53','analyst_forecast'),
  discount('FY27e P/E of 24x, a 32% discount to peers’ average of 35x','24','35','32')]),
 dict(id='psr-66e204c2ef4c',note='Management guidance and analyst FY28e growth are separate estimates. WACC rises while target falls. Unchanged growth-rate assumptions near the valuation paragraph may refer to a different horizon from FY28e; preserve that ambiguity.',risks=['Leadership and business strategy','Customer capital / readiness','Growth-horizon ambiguity'],models=[
  target('lower TP of US$225 (prev. US$300)','300','225'),
  wacc('raised our WACC to 10% from 8.4%','8.4','10'),
  growth('FY28e','raised its FY28e revenue growth guidance to about 75% YoY (prev. 70% YoY)','70','75','management_guidance'),
  growth('FY28e','raised our FY28e revenue to +65% YoY (prev. +53%)','53','65','analyst_forecast'),
  discount('FY28e P/E of 13.6x, a 24% discount to the S&P500’s 18x forward P/E','13.6','18','24')]),
]
