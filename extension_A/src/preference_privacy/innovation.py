"""Independent, editable A/B/C extensions to the existing RR objectives."""
import math
import torch
from .objective import partial_loss


def correction_schedule(progress, warmup_fraction):
    if not 0 <= warmup_fraction < 1:
        raise ValueError('warmup fraction must be in [0,1)')
    if not math.isfinite(progress):
        raise ValueError('progress must be finite')
    return min(1., max(0., (progress-warmup_fraction)/(1-warmup_fraction)))


def innovation_loss(margin, rho, correction, variant='none', penalty=0., cap=2., progress=0., warmup=.5):
    if variant == 'A':
        if not math.isfinite(penalty) or penalty < 0:
            raise ValueError('penalty must be nonnegative and finite')
        return partial_loss(margin,rho,correction)+.5*penalty*margin.square()
    if variant == 'B':
        if not math.isfinite(cap) or cap <= 0:
            raise ValueError('score cap must be positive and finite')
        return partial_loss(cap*torch.tanh(margin/cap),rho,correction)
    if variant == 'C':
        return partial_loss(margin,rho,correction*correction_schedule(progress,warmup))
    if variant == 'none':
        return partial_loss(margin,rho,correction)
    raise ValueError('unknown innovation variant')
