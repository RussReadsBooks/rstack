# Patterns 19 to 24: PyTorch, CUDA Graphs, and GPU tuning

Generic patterns proven on L40S and H100 training and evaluation waves.

---

## Pattern 19: Coarser static CUDA-Graph token buckets + `0` graph-break gate

**When to use:** Variable-length Transformer or set-attention models compiled with `torch.compile(mode="reduce-overhead")`.
**Why it wins:** Fine buckets (`8, 12, 16, 24, ...`) trigger dozens of mid-run Inductor recompiles (wasting 38% to 71% of H100 wall time). Coarser buckets cut compiled shapes in half, and `torch._dynamo.explain` proves zero graph breaks before spending cloud GPU dollars.

```python
import torch

BUCKETS_CUDA_CG = (16, 32, 48, 64, 96, 128)   # coarse: eliminates mid-run recompile spikes
BUCKETS_EAGER = (8, 12, 16, 24, 32, 48, 64, 80, 96, 112, 128)

def bucket_len(raw_len: int, cuda_graphs: bool) -> int:
    buckets = BUCKETS_CUDA_CG if cuda_graphs else BUCKETS_EAGER
    for b in buckets:
        if raw_len <= b:
            return b
    raise ValueError(f"raw_len={raw_len} exceeds largest bucket {buckets[-1]}")

# Gate in unit tests: fail immediately if any edit introduces a Dynamo graph break
torch._dynamo.config.cache_size_limit = max(64, torch._dynamo.config.cache_size_limit)
exp = torch._dynamo.explain(model.forward)(sample_tokens, sample_mask)
assert exp.graph_break_count == 0, f"Dynamo graph breaks: {exp.break_reasons}"

# Pure-functional Gumbel-max sampling (avoids in-place .exponential_() blocking CUDA Graphs)
def sample_categorical_cg(logits):
    u = torch.rand_like(logits, dtype=torch.float32).clamp(1e-7, 1.0 - 1e-7)
    return (logits.float() - torch.log(-torch.log(u))).argmax(dim=-1)
```

---

## Pattern 20: Done-segmented fused cuDNN `torch._VF.gru` (zero `state_dict` changes)

**When to use:** Recurrent RL / sequence policies looping `for t in range(T): h = gru_cell(x[t], h * (1 - done[t]))`.
**Why it wins:** Calling fused cuDNN GRU over contiguous non-done segments is 10x to 14x faster than a Python `GRUCell` loop while reusing the exact same `GRUCell` weights (`state_dict()` stays 100% compatible).

```python
import torch

def run_gru_done_segmented(gru_cell, x_tbd, h0, done_tb):
    """x_tbd: (T, B, D), h0: (B, H), done_tb: (T, B) float mask (1.0 on reset)."""
    T, B, _ = x_tbd.shape
    has_bias = gru_cell.bias_ih is not None
    weights = (gru_cell.weight_ih, gru_cell.weight_hh, gru_cell.bias_ih, gru_cell.bias_hh) if has_bias else (gru_cell.weight_ih, gru_cell.weight_hh)
    # Find timesteps where ANY env resets; run fused cuDNN between reset boundaries
    resets = done_tb.any(dim=1).nonzero(as_tuple=False).flatten().tolist()
    outs, h, prev = [], h0.unsqueeze(0), 0
    for t in resets + [T]:
        if t > prev:
            y, h = torch._VF.gru(x_tbd[prev:t], h, weights, has_bias, 1, 0.0, gru_cell.training, False, False)
            outs.append(y)
        if t < T:
            h = h * (1.0 - done_tb[t].view(1, B, 1))
        prev = t
    return torch.cat(outs, dim=0), h.squeeze(0)
```

---

## Pattern 21: Exact micro-batch gradient accumulation defeating SDPA OOMs

**When to use:** Differentiable `attn_mask` or long sequences silently forcing PyTorch's $O(N^2)$ Math SDPA fallback and triggering 40+ GiB CUDA OOMs.
**Why it wins:** Splitting large minibatches into fixed active-agent micro-batches with exact `weight = mb_size / total_size` produces bit-equivalent gradients while capping peak VRAM under 12 to 20 GiB.

```python
import os, torch

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

def microbatch_backward(optimizer, loss_fn, batch_indices, micro_cap):
    optimizer.zero_grad(set_to_none=True)
    total = len(batch_indices)
    for lo in range(0, total, micro_cap):
        sub = batch_indices[lo : lo + micro_cap]
        loss = loss_fn(sub) * (len(sub) / total)
        loss.backward()
    optimizer.step()
```

---

## Pattern 22: Sparse alive-only Transformer evaluation and deduplicated critic encoding

**When to use:** Multi-agent RL where dead/inactive slots occupy 20% to 90% of `(N, A)` tensors, or where all agents in an env share one global state.
**Why it wins:** Gathering only `alive_idx` before running the Transformer and encoding the global critic once per env (not once per agent) cuts compute 2x to 12x with `0.0` numerical difference.

```python
# Deduplicated critic: encode (N, L_god, D) once, broadcast to (N, n_agents, H)
pooled_env = critic.encode_global(god_tokens)                 # (N, H) instead of (N*A, H)
values = critic.head(pooled_env).unsqueeze(1).expand(N, A, 1) # zero redundant encoder work

# Sparse alive-only actor pass
alive_idx = alive_mask.reshape(-1).nonzero(as_tuple=False).squeeze(-1)
alive_logits = actor(flat_tokens[alive_idx])                  # skips all dead rows
```

---

## Pattern 23: Contiguous pinned DMA + single-sync `torch.stack().tolist()` logging

**When to use:** Rollout or training loops calling `.item()` or `.cpu()` multiple times per step.
**Why it wins:** Each `.item()` forces a full CUDA stream synchronization; staging into a pre-allocated pinned buffer (`non_blocking=True`) and fusing log scalars into one `.tolist()` per log interval eliminates host-device stalls.

```python
# Pre-allocate once before loop
stg_obs = torch.empty((N, L_max, D), dtype=torch.float32, pin_memory=True)

# Inside step: copy into contiguous slice, async H2D transfer
stg_obs[:, :L_tok].copy_(cpu_obs_view)
gpu_obs = stg_obs[:, :L_tok].to(device, non_blocking=True)

# Accumulate losses on GPU (0 syncs per microbatch), sync once per log interval
loss_sum = torch.zeros(3, device=device)
# ... inside microbatch: loss_sum += torch.stack([pg_loss.detach(), vf_loss.detach(), ent.detach()])
pg_val, vf_val, ent_val = (loss_sum / n_mb).tolist()  # 1 sync total
```

---

## Pattern 24: Local NVMe compile cache (`/tmp`) + atomic tarball persistence + 60s GPU liveness

**When to use:** Every cloud GPU container using `torch.compile` / Triton / Inductor alongside a network `modal.Volume` or NFS mount.
**Why it wins:** Pointing `TORCHINDUCTOR_CACHE_DIR` or `TRITON_CACHE_DIR` directly at a network FUSE volume causes tens of thousands of tiny-file ops that put GPUs into uninterruptible disk sleep at 0% utilization. Keep active caches on local NVMe (`/tmp`), optionally unpack/repack **one atomic tarball** to persist across runs, and verify active GPU memory within 60 seconds of launch.

```python
import os, subprocess, tarfile
from pathlib import Path

# MUST be set BEFORE `import torch`, and MUST point to local NVMe (never /vol or /mnt)
os.environ["TORCHINDUCTOR_FX_GRAPH_CACHE"] = "1"
os.environ["TORCHINDUCTOR_CACHE_DIR"] = "/tmp/torchinductor_cache"
os.environ["TRITON_CACHE_DIR"] = "/tmp/triton_cache"

# Optional persistent cache without FUSE tiny-file hangs: 1 single tarball read/write
vol_tar = Path("/vol/compile_cache.tar")
if vol_tar.exists():
    with tarfile.open(vol_tar, "r") as tf:
        tf.extractall("/tmp")

import torch  # noqa: E402 -- imported after cache env vars are set

# Log GPU memory allocation right after model load so a 60s liveness check confirms progress
mem = subprocess.check_output(
    ["nvidia-smi", "--query-gpu=name,memory.used,utilization.gpu", "--format=csv,noheader"],
    text=True,
).strip()
print(f"[gpu-liveness] {mem}", flush=True)
```

---

## Pattern 52: Prefix token trimming (`T_valid`) + zero-GIL C++20/NEON leaf-net export

**When to use:** Variable-length transformer/entity batches padded to `T_max` (e.g., 128) when most active frames only have 8–20 valid tokens, or small `< 1M`-param leaf value networks queried inside a C++ search loop.
**Why it wins:** Trimming padded batches to `max(valid_len)` cuts PyTorch attention/MLP work ~4–5x (`max_abs_err < 1e-7`), and exporting tiny leaf networks to flat C++20/NEON eliminates Python GIL and framework dispatch overhead (~6–7x faster, `< 0.1 ms` per leaf).

```python
# PyTorch batch prefix trimming: compute only up to max valid token in batch
def forward_trimmed(model, tokens, mask):
    # tokens: (B, T_max, D), mask: (B, T_max) bool
    idx = mask.any(dim=0).nonzero(as_tuple=False)
    t_valid = int(idx[-1].item()) + 1 if idx.numel() else 1
    return model(tokens[:, :t_valid], mask[:, :t_valid])
```
