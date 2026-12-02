import json,importlib.util
from pathlib import Path
import pytest

def test_selection_only_needs_released_labels_and_public_scores(tmp_path):
 path=Path(__file__).resolve().parents[1]/'scripts/private_selection.py';spec=importlib.util.spec_from_file_location('selector',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 s=tmp_path/'selection';s.mkdir();ids=[str(i) for i in range(500)]
 for eps in [1.,2.]:
  (s/f'rr_validation_eps_{eps:g}.json').write_text(json.dumps({'ids':ids,'labels':[[i%2 for i in range(500)] for _ in range(20)],'nested_subset_order':list(range(500))}))
  for seed in [42,43,44]:
   (s/f'public_predictions_eps_{eps:g}_rr_{seed}.json').write_text(json.dumps({'ids':ids,'candidates':[{'name':n,'step':step} for n,step in module.candidates(eps,seed)],'canonical_margins':[[1.]*500 for _ in range(9)]}))
 module.select(tmp_path)
 choices=json.loads((s/'choices.json').read_text())['choices'];assert len(choices)==1800
 # Equal candidate predictions: deterministic tie ordering, conservative fallback.
 assert all(r['candidate_index']==0 for r in choices if r['rule']=='rr_argmax')
 assert all(r['candidate_index']==2 for r in choices if r['rule']=='conservative')
 assert not (tmp_path/'data').exists() and not (tmp_path/'evaluations').exists()
