"""NVIDIA company business/earnings notes, including their original trade context."""
SPECS=[{'id': 'psr-1c896873b1ab',
  'type': 'fundamental_and_technical_trade',
  'note': 'Gaming/AI/automotive thesis is combined with chart patterns and a valuation comparison. Mobileye '
          'purchase value/sales and NVIDIA consolidated sales multiple have different business scopes. '
          'Inline citation words are preserved.',
  'risks': ['Future business expectations', 'Gaming margin pressure', 'Cross-company valuation basis'],
  'scenarios': [('bullish',
                 'Expect the long term uptrend to resume next for price to retest the 120.00 resistance '
                 'area.',
                 'Predictive chart interpretation; not deductively guaranteed.')],
  'horizon': None},
 {'id': 'psr-483a679045a0',
  'type': 'earnings_highlights',
  'note': '1Q19 EPS and revenue exceed quoted consensus. Crypto-specific revenue is a component of total '
          'sales. The text calls some shares profit contributors; do not silently reinterpret those labels '
          'as revenue or use unmatched accounting definitions.',
  'risks': ['Crypto demand', 'Profit-versus-sales label', 'EPS accounting basis unspecified'],
  'scenarios': [('crypto_decline',
                 'expected it to fall to about USD100mn',
                 'Management expectation as reported; approximate future amount.'),
                ('growth_offset',
                 'we believe that the fall in crypto related revenue to be immaterial',
                 'Materiality judgment requires margins/other growth; not implied solely by a component '
                 'share.')],
  'horizon': None}]
