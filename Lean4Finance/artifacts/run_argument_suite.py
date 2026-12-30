from pathlib import Path
import subprocess,json,sys,time
python=sys.executable
commands=[[python,"-m","unittest","research_pipeline.test_argument_readings"],[python,"-u","-m","research_pipeline.verify_argument_graphs"],[python,"-u","-m","research_pipeline.verify_weighted_case"]]
results=[]
for cmd in commands:
 r=subprocess.run(cmd);results.append({"command":cmd,"exit_code":r.returncode})
 Path("artifacts/argument-suite-status.json").write_text(json.dumps({"results":results,"terminal":r.returncode!=0 or len(results)==len(commands)}))
 if r.returncode:sys.exit(r.returncode)
