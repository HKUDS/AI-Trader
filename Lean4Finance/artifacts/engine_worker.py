import subprocess,json,pathlib
steps=[]
for module in ['research_pipeline.verify_engine','research_pipeline.verify_structure']:
    p=subprocess.run([__import__('sys').executable,'-u','-m',module])
    steps.append({'module':module,'exit_code':p.returncode})
    pathlib.Path('artifacts/engine-worker-result.json').write_text(json.dumps(steps))
    if p.returncode:break
