from audit import *
import proof
chase()
assert read(R/'final-freeze.json')['items']==proof.statements()==read(R/'freeze.json')['items']
proof.verify()
