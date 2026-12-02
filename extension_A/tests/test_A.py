import math
import torch
import pytest
from preference_privacy.innovation import innovation_loss


def test_regularized_correction_expectation_and_gradient():
 h=torch.tensor([-8.,-2.,0.,.7,9.],dtype=torch.float64,requires_grad=True);rho=1/(1+math.exp(1));gamma=.2
 expected=(1-rho)*innovation_loss(h,rho,1.,'A',penalty=gamma)+rho*innovation_loss(-h,rho,1.,'A',penalty=gamma)
 clean=innovation_loss(h,0.,0.,'A',penalty=gamma)
 assert torch.allclose(expected,clean,atol=1e-12)
 assert torch.allclose(torch.autograd.grad(expected.sum(),h,retain_graph=True)[0],torch.autograd.grad(clean.sum(),h)[0],atol=1e-12)


def test_scalar_lower_bound_and_tail_gradient():
 rho=.269;gamma=.2;c=rho/(1-2*rho);h=torch.linspace(-1000,1000,10001,dtype=torch.float64,requires_grad=True)
 loss=innovation_loss(h,rho,1.,'A',penalty=gamma)
 assert float(loss.min())>=-c*c/(2*gamma)-1e-10
 g=torch.autograd.grad(loss.sum(),h)[0];assert g[-1]>0 and g[0]<0


def test_negative_penalty_rejected():
 with pytest.raises(ValueError):innovation_loss(torch.tensor([1.]),.2,1.,'A',penalty=-1)
