import torch
from transformers import Trainer
from .objective import partial_loss, preference_margin, forward_loss
from .innovation import innovation_loss, correction_schedule


class PreferenceTrainer(Trainer):
    def __init__(self, *args, beta=0.1, rho=0.0, correction=0.0, loss_family="partial", innovation="none", margin_penalty=0., score_cap=2., correction_warmup=.5, **kwargs):
        super().__init__(*args, **kwargs)
        self.beta, self.rho, self.correction = beta, rho, correction
        self.loss_family = loss_family
        self.innovation, self.margin_penalty = innovation, margin_penalty
        self.score_cap, self.correction_warmup = score_cap, correction_warmup
        self._last_diag_step = -1
        # Our batch mean is over pairs, not Trainer's language-model token count.
        self.model_accepts_loss_kwargs = False

    def compute_loss(
        self, model, inputs, return_outputs=False, num_items_in_batch=None
    ):
        unwrapped = self.accelerator.unwrap_model(model)
        # Single-process training only; no silently incorrect DDP forward bypass.
        if self.args.world_size != 1:
            raise ValueError(
                "Distributed training is not supported; launch independent single-device runs"
            )
        margin = preference_margin(unwrapped, inputs, self.beta)
        progress = self.state.global_step / max(1, self.state.max_steps-1)
        loss = (forward_loss(margin,self.rho) if self.loss_family=="forward" else innovation_loss(
            margin,self.rho,self.correction,self.innovation,self.margin_penalty,
            self.score_cap,progress,self.correction_warmup)).mean()
        if self.state.global_step % 10 == 0 and self.state.global_step != self._last_diag_step:
            self.log({"mean_abs_training_margin":float(margin.detach().abs().mean()),
                      "correction_strength":self.correction*(correction_schedule(progress,self.correction_warmup) if self.innovation=="C" else 1.),
                      "progress_fraction":progress})
            self._last_diag_step = self.state.global_step
        if not torch.isfinite(loss):
            raise FloatingPointError(
                "Nonfinite preference loss; inspect margins and precision"
            )
        return (loss, {"margins": margin}) if return_outputs else loss
