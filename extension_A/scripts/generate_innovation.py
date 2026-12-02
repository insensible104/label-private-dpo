"""Actual validation-prompt generations for exploratory pilot diagnostics."""
import argparse,json,random,time,re,statistics
from pathlib import Path
from preference_privacy.runtime import load_rows,write_json,register_device
from preference_privacy.encoding import parse_hh_prompt


def main():
    p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--adapter');p.add_argument('--data',required=True);p.add_argument('--output',required=True);p.add_argument('--n',type=int,default=100);p.add_argument('--device',default='npu');a=p.parse_args()
    register_device(a.device)
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from peft import PeftModel
    rows=random.Random(20261110).sample(sorted(load_rows(a.data),key=lambda r:r['id']),a.n)
    tok=AutoTokenizer.from_pretrained(a.model);tok.pad_token=tok.pad_token or tok.eos_token
    model=AutoModelForCausalLM.from_pretrained(a.model,torch_dtype=torch.float32,attn_implementation='eager')
    if a.adapter:model=PeftModel.from_pretrained(model,a.adapter)
    model.to(a.device).eval();outputs=[];start=time.monotonic()
    with torch.no_grad():
        for i,r in enumerate(rows):
            ids=tok.apply_chat_template(parse_hh_prompt(r['prompt']),tokenize=True,add_generation_prompt=True)[-1536:]
            x=torch.tensor([ids],device=a.device)
            z=model.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=256,do_sample=False,pad_token_id=tok.pad_token_id,eos_token_id=tok.eos_token_id,use_cache=True)
            text=tok.decode(z[0,len(ids):],skip_special_tokens=True);words=re.findall(r'\b\w+\b',text.lower());grams=[tuple(words[j:j+4]) for j in range(max(0,len(words)-3))]
            outputs.append({'id':r['id'],'prompt':r['prompt'],'response':text,'generated_tokens':int(z.shape[1]-len(ids)),
             'whitespace_fraction':sum(c.isspace() for c in text)/max(1,len(text)),
             'repeated_word_fourgram_fraction':1-len(set(grams))/len(grams) if grams else 0.})
            print(f'Generated {i+1}/{len(rows)}',flush=True)
    write_json(a.output,{'scope':'Validation-prompt diagnostic. Same 100 prompts across pilot models; not a human quality score.','settings':{'dtype':'float32','decoding':'greedy','max_tokens':256,'prompt_seed':20261110,'data':a.data},'responses':outputs,
     'summary':{'n':len(outputs),'mean_tokens':statistics.mean(r['generated_tokens'] for r in outputs),'cap_percent':100*statistics.mean(r['generated_tokens']==256 for r in outputs),
      'mean_whitespace_percent':100*statistics.mean(r['whitespace_fraction'] for r in outputs),'over90_whitespace_count':sum(r['whitespace_fraction']>.9 for r in outputs),'mean_repeated_fourgram_fraction':statistics.mean(r['repeated_word_fourgram_fraction'] for r in outputs)},'elapsed_seconds':time.monotonic()-start})
if __name__=='__main__':main()
