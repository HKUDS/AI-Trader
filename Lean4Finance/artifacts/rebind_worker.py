import subprocess,json,pathlib
steps=[]
for module in ['research_pipeline.verify_engine','research_pipeline.verify_phillip']:
 p=subprocess.run([__import__('sys').executable,'-u','-m',module])
 steps.append({'module':module,'exit_code':p.returncode})
 pathlib.Path('artifacts/rebind-results.json').write_text(json.dumps(steps))
 if p.returncode:break
