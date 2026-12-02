"""Rebuild numerical summaries and figures without loading model weights."""
from pathlib import Path
import argparse,json,subprocess,sys,os
B=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--suite',default=str(B/'runs/main19'));p.add_argument('--rerun-selection',action='store_true');a=p.parse_args();S=Path(a.suite).resolve()
env=dict(os.environ,PYTHONPATH=str(B/'src'),MPLCONFIGDIR=str(B/'runs/plot-cache'))
m=json.loads((S/'experiment.json').read_text());m['data_dir']=str(B/'data/processed');(S/'experiment.json').write_text(json.dumps(m,indent=2)+'\n')
def run(script,args):subprocess.run([sys.executable,str(B/'scripts'/script),*map(str,args)],cwd=B,env=env,check=True)
for split in ['validation','test']:run('summarize_main19.py',['--suite',S,'--split',split,'--output-dir',S/('summary_'+split)])
if a.rerun_selection:
 for action in ['prepare','select']:run('private_selection.py',[action,'--suite',S])
run('private_selection.py',['evaluate','--suite',S]);run('plot_results.py',['--suite',S])
print('Analysis reconstruction complete. No model weights loaded.')
