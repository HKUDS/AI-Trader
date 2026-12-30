from audit import *
report=ROOT/'research_v2/MUS_12_SOURCE_REVIEW.md'
s=report.read_text();assert [int(n) for n in re.findall(r'^### (\d+) · K',s,re.M)]==list(range(1,13))
for rel in re.findall(r'\]\((\.\.[^)]+)\)',s):assert (report.parent/rel).resolve().is_file(),rel
rows=(BASE/'review12/checks.txt').read_text().splitlines()[:12]
assert [int(r.split()[3]) for r in rows]==[6,4,6,4,4,4,6,3,8,9,8,12]
assert (BASE/'review12/extra.txt').read_text().count(' sat')==6
print('QA OK',report,sha(report))
