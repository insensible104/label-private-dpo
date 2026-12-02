import json,math
import torch
from preference_privacy.objective import forward_loss
from preference_privacy.experiment import main19_jobs

def test_matrix_and_paired_groups():
 jobs=main19_jobs({'epsilons':[1.,2.],'rr_seeds':[42,43,44],'corrections':[0.,.5,1.]})
 assert len(jobs)==19
 for e in [1.,2.]:
  for seed in [42,43,44]:assert len([j for j in jobs if j['epsilon']==e and j['rr_seed']==seed])==3

def test_forward_likelihood_and_extreme_gradients():
 for rho in [0.,.1192,.2689]:
  z=torch.tensor([-100.,-3.,0.,3.,100.],dtype=torch.float64,requires_grad=True)
  loss=forward_loss(z,rho)
  expected=-torch.log(rho+(1-2*rho)*torch.sigmoid(z))
  assert torch.allclose(loss,expected,atol=1e-12)
  assert torch.isfinite(torch.autograd.grad(loss.sum(),z)[0]).all()
  if rho:assert (loss>=-math.log1p(-rho)-1e-12).all() and (loss<=-math.log(rho)+1e-12).all()
