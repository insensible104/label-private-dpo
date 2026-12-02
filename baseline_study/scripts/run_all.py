"""Run main19, six forward baselines and exploratory private model selection."""
from pathlib import Path
import os,sys,json,time,threading,queue,subprocess,re,concurrent.futures,traceback,shutil
from preference_privacy.runtime import write_json
from preference_privacy.experiment import read_json
from run_main19 import training_command
B=Path(__file__).resolve().parents[1];S=B/'runs/main19';PY=sys.executable
started=time.monotonic();lock=threading.RLock();state={'stage':'starting','trained':0,'total_training':25,'jobs':{},'test_jobs_completed':0,'generation_completed':0}
def save():
 with lock:
  state['elapsed_seconds']=round(time.monotonic()-started,1);write_json(B/'PROGRESS.json',state)
  (B/'STATUS.md').write_text('# Senior experiment execution\n\n'+f"Stage: {state['stage']}\n\nTraining: {state['trained']}/25; final/intermediate test jobs: {state['test_jobs_completed']}/61; generation: {state['generation_completed']}/8.\n\n"+'\n'.join(f"- {name}: {r['stage']}" for name,r in state['jobs'].items())+'\n')
def call(command,label,device=None):
 env=dict(os.environ,PYTHONPATH=str(B/'src'),TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
 if device is not None:env['ASCEND_RT_VISIBLE_DEVICES']=str(device)
 p=S/'logs'/(label+'.log');p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w') as f:subprocess.run(list(map(str,command)),cwd=B,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
def script(name,args,label=None,device=None):call([PY,B/'scripts'/name,*args],label or name,device)
def idle_devices():
 text=subprocess.check_output(['npu-smi','info'],text=True);devices=[]
 for line in text.splitlines():
  chip=re.search(r'^\|\s*[01]\s+(\d+)\s*\|',line);mem=re.search(r'(\d+)\s*/\s*65536',line)
  if chip and mem and int(mem[1])<6000:devices.append(int(chip[1]))
 if not devices:raise RuntimeError('No idle NPU available')
 return devices[:4]
def parallel(items,fn,devices):
 q=queue.Queue()
 for d in devices:q.put(d)
 errors=[]
 def work(item):
  d=q.get()
  try:fn(item,d)
  except Exception:
   errors.append(traceback.format_exc())
   with lock:state.setdefault('errors',[]).append(errors[-1])
   save()
  finally:q.put(d)
 with concurrent.futures.ThreadPoolExecutor(max_workers=len(devices)) as ex:
  list(ex.map(work,items))
 if errors:raise RuntimeError('\n'.join(errors))
def evaluation(name,endpoint,split,device):
 out=S/'evaluations'/split/name/(endpoint+'.json')
 script('evaluate.py',['--adapter-dir',S/'models'/name/endpoint,'--eval-data',B/'data/processed'/(split+'.jsonl'),'--output-json',out,'--device','npu','--batch-size','4'],f'{name}_{split}_{endpoint}',device)
def main():
 state['stage']='preparing';save()
 script('audit_tokens.py',['--model',B/'models/base','--data',*[B/'data/processed'/(s+'.jsonl') for s in ('train','validation','test')],'--output-json',B/'runs/token_audit.json'],'token_audit')
 script('run_main19.py',['plan','--suite',S,'--model',B/'models/base','--dtype','bfloat16'],'plan')
 m=read_json(S/'experiment.json');jobs=m['jobs'];extra=[]
 for e in m['config']['epsilons']:
  for seed in m['config']['rr_seeds']:
   base=next(j for j in jobs if j['epsilon']==e and j['rr_seed']==seed)
   extra.append({'name':f'forward_eps_{e:g}_rr_{seed}','group':'forward','epsilon':e,'rr_seed':seed,'correction':0.,'data':base['data']})
 write_json(S/'forward_extension.json',{'jobs':extra,'objective':'forward RR-observed-label likelihood; separately reported from main19'})
 devices=idle_devices();state.update(stage='training_and_validation',devices=devices);save()
 def train(job,dev):
  name=job['name'];t=time.monotonic()
  with lock:state['jobs'][name]={'stage':'training','device':dev}
  save();call(training_command(m,job,S,'npu'),name+'_train',dev)
  metrics=read_json(S/'models'/name/'train_metrics.json')
  with lock:state['trained']+=1;state['jobs'][name].update(stage='checkpoint_validation',training_seconds=metrics['elapsed_seconds'])
  save()
  for endpoint in ['checkpoint-1250','checkpoint-2500','checkpoint-3750','adapter']:evaluation(name,endpoint,'validation',dev)
  with lock:state['jobs'][name].update(stage='training_and_validation_complete',seconds=round(time.monotonic()-t,1))
  save()
 parallel(jobs+extra,train,devices)
 state['stage']='validation_summary_and_private_selection';save()
 script('summarize_main19.py',['--suite',S,'--split','validation','--output-dir',S/'summary_validation'],'summary_validation')
 for action in ['prepare','select']:script('private_selection.py',[action,'--suite',S],'selection_'+action)
 # Choices are saved before evaluating this suite on the previously used test set.
 test=[(j['name'],'adapter') for j in jobs+extra]
 for j in jobs:
  if j['epsilon'] is not None:
   test.extend((j['name'],f'checkpoint-{step}') for step in [1250,2500])
 assert len(test)==61
 state['stage']='test_evaluation';save()
 def test_job(item,dev):
  evaluation(*item,'test',dev)
  with lock:state['test_jobs_completed']+=1
  save()
 parallel(test,test_job,devices)
 script('summarize_main19.py',['--suite',S,'--split','test','--output-dir',S/'summary_test'],'summary_test')
 script('private_selection.py',['evaluate','--suite',S],'selection_evaluation')
 state['stage']='response_generation';save()
 def generate(name,dev):
  script('generate_main19.py',['--suite',S,'--name',name,'--device','npu','--output-json',S/'generation'/(name+'.json')],'generation_'+name,dev)
  with lock:state['generation_completed']+=1
  save()
 names=m['config']['generation']['names'];parallel(names,generate,devices)
 state['stage']='figures_and_results';save()
 script('plot_results.py',['--suite',S],'plot_results')
 state.update(stage='computational_experiments_complete')
 save();print('ALL COMPUTATIONAL EXPERIMENTS COMPLETE',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  state.update(stage='failed',error=traceback.format_exc());save();raise
