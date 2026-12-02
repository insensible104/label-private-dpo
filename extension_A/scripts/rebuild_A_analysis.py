"""Recompute A summaries from raw saved margins and generation strings on CPU."""
from pathlib import Path
import json,csv,re,statistics
from preference_privacy.metrics import margin_summary,paired_difference
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent/'baseline_study/runs/main19'

def load(p):return json.loads(p.read_text())
def generation_metrics(p):
 rs=load(p)['responses'];reps=[]
 for r in rs:
  w=re.findall(r'\b\w+\b',r['response'].lower());gs=[tuple(w[i:i+4]) for i in range(max(0,len(w)-3))]
  reps.append(1-len(set(gs))/len(gs) if gs else 0.)
 return {'n_generation':len(rs),'mean_generated_tokens':statistics.mean(r['generated_tokens'] for r in rs),'cap_percent':100*statistics.mean(r['generated_tokens']==256 for r in rs),'mean_whitespace_percent':100*statistics.mean(sum(c.isspace() for c in r['response'])/max(1,len(r['response'])) for r in rs),'mean_repeated_word_fourgram_fraction':statistics.mean(reps)}

def main():
 out=ROOT/'analysis';out.mkdir(exist_ok=True);names=['clean_dpo','eps_1_rr_42_lambda_0','eps_1_rr_42_lambda_1','A_gamma_0.05','A_gamma_0.2','A_gamma_0.8','A_control_rr_dpo_gamma_0.2'];rows=[];pairs={};trajectory=[]
 for name in names:
  is_A=name.startswith('A_');folder=ROOT/'results/validation'/name if is_A else BASE/'evaluations/validation'/name
  pairs[name]=load(folder/'adapter.json')['pairs'];m=margin_summary(pairs[name]);g=generation_metrics((ROOT/'results/generation' if is_A else ROOT/'results/baseline_generation')/(name+'.json'))
  rows.append({'name':name,'validation_accuracy_percent':100*m['preference_accuracy_ties_half'],'mean_margin':m['mean_margin'],'mean_absolute_margin':m['mean_absolute_margin'],**g})
  for epoch,ep in [(1,'checkpoint-1250'),(2,'checkpoint-2500'),(3,'adapter')]:
   mm=margin_summary(load(folder/(ep+'.json'))['pairs']);trajectory.append({'name':name,'epoch':epoch,'accuracy_percent':100*mm['preference_accuracy_ties_half'],'mean_absolute_margin':mm['mean_absolute_margin']})
 for filename,rr in [('A_summary.csv',rows),('A_trajectory.csv',trajectory)]:
  with (out/filename).open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
 comps={name:paired_difference(pairs['A_gamma_0.2'],pairs[name]) for name in ['clean_dpo','eps_1_rr_42_lambda_0','eps_1_rr_42_lambda_1','A_control_rr_dpo_gamma_0.2']}
 (out/'A_paired_validation.json').write_text(json.dumps({'scope':'Descriptive fixed-model validation intervals; gamma selected after viewing validation; not adjusted for selection or multiplicity and excluding RR/training variability.','paired_A_gamma_0.2':comps},indent=2)+'\n')
 (out/'A_summary.json').write_text(json.dumps({'scope':'One epsilon/RR/training seed; validation only. No A test evaluation or stable superiority claim.','rows':rows},indent=2)+'\n')
 print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
