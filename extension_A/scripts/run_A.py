"""Portable A training/inference entrypoint; writes new outputs under runs/."""
import argparse,json,subprocess,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['train','evaluate','generate','all']);p.add_argument('--model',required=True,help='Local base/reference checkpoint');p.add_argument('--models-dir',type=Path,default=ROOT/'runs/models');p.add_argument('--output-root',type=Path,default=ROOT/'runs');p.add_argument('--names',nargs='+');p.add_argument('--device',choices=['cpu','npu','cuda'],default='npu');p.add_argument('--dtype',choices=['float32','bfloat16'],default='bfloat16');a=p.parse_args()
 plan=json.loads((ROOT/'configs/A.json').read_text());jobs=plan['jobs'];data=ROOT.parent/'baseline_study/data/processed'
 if a.names:
  missing=set(a.names)-{j['name'] for j in jobs}
  if missing:p.error('Unknown run names: '+str(sorted(missing)))
  jobs=[j for j in jobs if j['name'] in a.names]
 for j in jobs:
  name=j['name'];modeldir=a.models_dir/name
  commands=[]
  if a.action in ['train','all']:
   commands.append([sys.executable,str(ROOT/'scripts/train_dpo.py'),'--model',a.model,'--train-data',str(ROOT/'data/rr/train_rr_eps_1_seed_42.jsonl'),'--output-dir',str(modeldir),'--group',j.get('group','rr_rdpo'),'--epsilon','1','--rr-seed','42','--seed','20261030','--epochs','3','--batch-size','4','--gradient-accumulation','1','--learning-rate','0.0001','--beta','0.1','--max-length','1536','--save-steps','1250','--lora-r','16','--lora-alpha','32','--device',a.device,'--dtype',a.dtype,'--gradient-checkpointing','--innovation','A','--margin-penalty',str(j['gamma'])])
  if a.action in ['evaluate','all']:
   for ep in ['checkpoint-1250','checkpoint-2500','adapter']:
    commands.append([sys.executable,str(ROOT/'scripts/evaluate.py'),'--model',a.model,'--adapter-dir',str(modeldir/ep),'--eval-data',str(data/'validation.jsonl'),'--output-json',str(a.output_root/'validation'/name/(ep+'.json')),'--device',a.device,'--batch-size','4'])
  if a.action in ['generate','all']:
   commands.append([sys.executable,str(ROOT/'scripts/generate_innovation.py'),'--model',a.model,'--adapter',str(modeldir/'adapter'),'--data',str(data/'validation.jsonl'),'--output',str(a.output_root/'generation'/(name+'.json')),'--device',a.device])
  for command in commands:
   print('Running',command,flush=True)
   env=os.environ.copy();env['PYTHONPATH']=str(ROOT/'src')+os.pathsep+env.get('PYTHONPATH','')
   subprocess.run(command,check=True,cwd=ROOT,env=env)
if __name__=='__main__':main()
