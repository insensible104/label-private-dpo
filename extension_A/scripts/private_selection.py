"""Exploratory private-validation selection with label-free selector inputs."""
import argparse,json,math,random,csv
from pathlib import Path
import numpy as np
from preference_privacy.runtime import load_rows,write_json

def run_name(e,s,l):return f'eps_{e:g}_rr_{s}_lambda_{l:g}'
def candidates(e,s):return [(run_name(e,s,l),step) for l in [0.,.5,1.] for step in [1250,2500,3750]]
def prepare(suite):
 m=json.loads((suite/'experiment.json').read_text());data=load_rows(Path(m['data_dir'])/'validation.jsonl');by={r['id']:r for r in data};ids=sorted(by)
 out=suite/'selection';out.mkdir(parents=True,exist_ok=True)
 # The preparation client may read true labels to simulate the RR release.
 # The selector below consumes only released labels and canonical model scores.
 permutation=list(range(len(ids)));random.Random(20261110).shuffle(permutation)
 for e in [1.,2.]:
  rho=1/(1+math.exp(e));released=[]
  for rep in range(20):
   rng=random.Random(int.from_bytes(f'validation-rr:{e.hex()}:{rep}'.encode(),'big'))
   released.append([by[i]['label']^int(rng.random()<rho) for i in ids])
  write_json(out/f'rr_validation_eps_{e:g}.json',{'epsilon':e,'ids':ids,'labels':released,'nested_subset_order':permutation})
  for s in [42,43,44]:
   names=[];scores=[]
   for name,step in candidates(e,s):
    r=json.loads((suite/'evaluations/validation'/name/f'checkpoint-{step}.json').read_text());lookup={p['id']:p['canonical_margin_a_minus_b'] for p in r['pairs']}
    if set(lookup)!=set(ids):raise ValueError('Candidate prompt sets differ')
    names.append({'name':name,'step':step});scores.append([lookup[i] for i in ids])
   write_json(out/f'public_predictions_eps_{e:g}_rr_{s}.json',{'epsilon':e,'training_rr_seed':s,'ids':ids,'candidates':names,'canonical_margins':scores})

def select(suite):
 root=suite/'selection';choices=[]
 for e in [1.,2.]:
  release=json.loads((root/f'rr_validation_eps_{e:g}.json').read_text());rho=1/(1+math.exp(e))
  for seed in [42,43,44]:
   public=json.loads((root/f'public_predictions_eps_{e:g}_rr_{seed}.json').read_text());assert public['ids']==release['ids']
   signs=np.sign(np.asarray(public['canonical_margins']));default=2
   for n in [100,250,500]:
    ix=release['nested_subset_order'][:n];radius=math.sqrt(2*math.log(2*(len(signs)-1)/.05)/n)/(1-2*rho)
    for rep,labels in enumerate(release['labels']):
     observed=.5+.5*signs[:,ix]*(1-2*np.asarray(labels)[ix])[None,:]
     accuracies=observed.mean(1);delta=(accuracies-accuracies[default])/(1-2*rho);argmax=int(np.argmax(accuracies));conservative=argmax if delta[argmax]>radius else default
     for rule,index in [('rr_argmax',argmax),('conservative',conservative),('fixed_lambda_0',2),('fixed_lambda_0.5',5),('fixed_lambda_1',8)]:
      choices.append({'epsilon':e,'training_rr_seed':seed,'n_validation':n,'validation_rr_repeat':rep,'rule':rule,'candidate_index':index,**public['candidates'][index],'estimated_difference_vs_default':float(delta[index]),'radius':radius,'used_default':index==default})
 write_json(root/'choices.json',{'scope':'Choices use only canonical predictions, public settings and RR validation labels. No clean accuracy or test labels read by select().','choices':choices})
 print('Saved',len(choices),'selection decisions',flush=True)

def evaluate(suite):
 m=json.loads((suite/'experiment.json').read_text());root=suite/'selection';choices=json.loads((root/'choices.json').read_text())['choices'];truth={r['id']:r['label'] for r in load_rows(Path(m['data_dir'])/'validation.jsonl')};cache={};oracle={};rows=[]
 for e in [1.,2.]:
  released=json.loads((root/f'rr_validation_eps_{e:g}.json').read_text())
  for seed in [42,43,44]:
   p=json.loads((root/f'public_predictions_eps_{e:g}_rr_{seed}.json').read_text());signs=np.sign(p['canonical_margins']);clean=.5+.5*signs*(1-2*np.asarray([truth[i] for i in p['ids']]))[None,:]
   for n in [100,250,500]:oracle[e,seed,n]=int(np.argmax(clean[:,released['nested_subset_order'][:n]].mean(1)))
   test=[]
   for name,step in candidates(e,seed):
    endpoint='adapter' if step==3750 else f'checkpoint-{step}'
    rr=json.loads((suite/'evaluations/test'/name/(endpoint+'.json')).read_text())['pairs'];test.append(float(np.mean([r['correct'] for r in rr])))
   cache[e,seed]=test
 for r in choices:
  e=r['epsilon'];seed=r['training_rr_seed'];values=cache[e,seed];baseline=values[2];best=max(values);clean_choice=oracle[e,seed,r['n_validation']];actual=values[r['candidate_index']]
  rows.append(r|{'selected_test_accuracy':actual,'default_test_accuracy':baseline,'difference_vs_default_points':100*(actual-baseline),'worse_than_default':actual<baseline,'clean_validation_selector_test_accuracy':values[clean_choice],'difference_vs_clean_validation_selector_points':100*(actual-values[clean_choice]),'posthoc_test_regret_points':100*(best-actual)})
 write_json(root/'selection_evaluation.json',{'scope':'Exploratory on a previously used benchmark test set. Twenty validation-RR releases measure noise sensitivity, not independent trained models or independent test datasets. Test hindsight is diagnostic only.','results':rows})
 summaries=[]
 for e in [1.,2.]:
  for n in [100,250,500]:
   for rule in sorted({r['rule'] for r in rows}):
    rr=[r for r in rows if r['epsilon']==e and r['n_validation']==n and r['rule']==rule]
    summaries.append({'epsilon':e,'n_validation':n,'rule':rule,'n_training_rr_seeds':3,'n_validation_rr_repeats':20,'mean_selected_test_accuracy_percent':100*np.mean([r['selected_test_accuracy'] for r in rr]),'mean_difference_vs_default_points':np.mean([r['difference_vs_default_points'] for r in rr]),'worse_than_default_fraction':np.mean([r['worse_than_default'] for r in rr]),'default_fraction':np.mean([r['used_default'] for r in rr]),'mean_difference_vs_clean_validation_selector_points':np.mean([r['difference_vs_clean_validation_selector_points'] for r in rr]),'mean_posthoc_test_regret_points':np.mean([r['posthoc_test_regret_points'] for r in rr])})
 with (root/'selection_summary.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
 print('Selection evaluation complete',flush=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','select','evaluate']);p.add_argument('--suite',required=True);a=p.parse_args();globals()[a.action](Path(a.suite))
if __name__=='__main__':main()
