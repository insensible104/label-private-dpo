from pathlib import Path
import os,sys,subprocess,json,concurrent.futures
from preference_privacy.rr import generate_rr
B=Path(__file__).resolve().parents[1];data=B/'data/smoke/train.jsonl';noise=generate_rr(data,B/'data/smoke/rr',1.,42)
def work(args):
 device,group=args;out=B/'runs/smoke_npu'/group;log=B/'runs/smoke_npu'/(group+'.log');log.parent.mkdir(parents=True,exist_ok=True)
 cmd=[sys.executable,str(B/'scripts/train_dpo.py'),'--model',str(B/'models/base'),'--train-data',str(data if group=='dpo' else noise),'--output-dir',str(out),'--group',group,'--device','npu','--dtype','bfloat16','--batch-size','4','--max-steps','8','--save-steps','4','--gradient-checkpointing']
 if group!='dpo':cmd+=['--epsilon','1','--rr-seed','42']
 if group=='partial':cmd+=['--correction','.5']
 env=dict(os.environ,ASCEND_RT_VISIBLE_DEVICES=str(device))
 with log.open('w') as f:subprocess.run(cmd,cwd=B,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 return {'group':group,'device':device,'metrics':json.loads((out/'train_metrics.json').read_text())}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:results=list(ex.map(work,zip([12,13,14,15],['dpo','partial','rr_rdpo','forward'])))
(B/'runs/smoke_npu/results.json').write_text(json.dumps(results,indent=2)+'\n')
print('FOUR NPU SMOKE RUNS COMPLETE',flush=True)
