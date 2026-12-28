# The math behind compute cost

`rstack-compute` does not minimize cloud spend. It minimizes **total cost**: the value of your wall-clock time plus the cloud bill. Every pricing decision in [tools/price.py](tools/price.py), [REMOTE.md](REMOTE.md), and [LOCAL.md](LOCAL.md) comes from the equations below.

---

## 1. Every term defined

| Symbol | Name | Plain-English meaning | Units |
| --- | --- | --- | --- |
| $N$ | **Scope (units)** | Total independent pieces of work the user asked for (trials, scenes, parameter points, epochs). Only the user changes $N$. | units |
| $t_1$ | **Single-unit time** | Measured seconds one unit takes on one worker core (note: a modern local core is often ~3.5x faster than a cloud vCPU, so $t_{1,\text{local}} \neq t_{1,\text{cloud}}$). | s / unit |
| $W$ | **Total work** | Total worker-seconds of pure computing: $W = N \cdot t_1$. | worker-s |
| $V_{\text{time}}$ | **Value of time** | What one hour of waiting costs you or your team (default `$300/hr` unless your rule sets another number). At `$300/hr`, one minute of waiting costs `$5`. | $/hr |
| $c_{\text{hr}}$ | **Worker price** | Cloud price per worker-hour (cores + memory + GPU). Local machine is `$0/hr`. | $/worker-hr |
| $L_{\text{account}}$ | **Account limit** | Maximum concurrent workers (cores, containers, or GPUs) the cloud account allows at once. | workers |
| $R_{\text{launch}}$ | **Launch rate** | How fast the provider starts new workers (e.g., ~3 containers/s per Modal app, multiplied by `APPS`). | workers / s |
| $P$ | **Parallelism** | Number of workers actually computing at peak. | workers |
| $T_{\text{stage}}$ | **Staging time** | Time to build the container image and upload input data (whichever finishes later; `0` when cached/warm). | s |
| $T_{\text{fan-out}}$ | **Fan-out time** | Time on the driver to hash keys, drop cache hits, and dispatch tasks into the queue. | s |
| $T_{\text{startup}}$ | **Startup time** | Median seconds from requesting a worker to its first task computing (cold boot + imports). | s |
| $T_{\text{tail}}$ | **Longest task (tail)** | Wall time added by the slowest remaining task at the end of the run (stragglers, large units, efficiency cores). | s |
| $T_{\text{roll-up}}$ | **Roll-up time** | Time to gather results and write the final table, checkpoint, or figure. | s |

---

## 2. The six core equations

### Equation 1: Total cost (the objective function)

$$\text{Total Cost} = \left(\frac{T_{\text{wall}}}{3600} \cdot V_{\text{time}}\right) + \text{Spend}$$

- A machine that is **2x faster at 2x the hourly price** spends the **same cloud dollars** and **cuts your wait in half**, so it strictly wins on total cost.
- Adding parallelism **costs nothing extra** in pure compute dollars (`2x` workers for `0.5x` time = identical worker-hours) up to the launch-rate ceiling below.

### Equation 2: Wall-clock time anatomy

$$T_{\text{wall}} = \underbrace{T_{\text{stage}} + T_{\text{fan-out}} + T_{\text{startup}}}_{\text{before work starts}} + \underbrace{\frac{P}{2 \, R_{\text{launch}}}}_{\text{ramp-up loss}} + \underbrace{\frac{W}{P}}_{\text{steady compute}} + \underbrace{T_{\text{tail}} + T_{\text{roll-up}}}_{\text{after queue empties}}$$

Why the ramp-up term is $\frac{P}{2 \, R_{\text{launch}}}$: workers arrive steadily at rate $R_{\text{launch}}$, so reaching $P$ workers takes $T_{\text{ramp}} = P / R_{\text{launch}}$ seconds. During that ramp, average parallelism is $\frac{P}{2}$, so half of that ramp time is lost compared to starting all $P$ workers instantaneously.

### Equation 3: Useful parallelism ceiling (why the square root appears)

If you ask for too many workers, the last workers arrive *after* the work queue is already empty. Minimizing the two $P$-dependent terms in Equation 2:

$$\frac{d}{dP}\left(\frac{P}{2 \, R_{\text{launch}}} + \frac{W}{P}\right) = \frac{1}{2 \, R_{\text{launch}}} - \frac{W}{P^2} = 0 \quad \Longrightarrow \quad P_{\text{useful}} = \sqrt{2 \, W \, R_{\text{launch}}}$$

Asking for more than $P_{\text{useful}}$ workers wastes startup dollars without finishing sooner. The parallelism `rstack-compute` launches is therefore:

$$P = \min\Big(0.9 \, L_{\text{account}},\;\; P_{\text{useful}},\;\; N_{\text{tasks}}\Big)$$

### Equation 4: Cloud spend

$$\text{Spend} = \left(\frac{W + P \cdot (T_{\text{startup}} + T_{\text{scaledown}})}{3600}\right) \cdot c_{\text{hr}}$$

Setting `scaledown_window=10` (instead of a 5-minute default) keeps the $T_{\text{scaledown}}$ waste term near zero.

### Equation 5: Speedup and parallel efficiency (retrospective)

$$\text{Speedup} = \frac{W}{T_{\text{wall}}}, \qquad \text{Parallel Efficiency} = \frac{\text{Speedup}}{P} = \frac{W}{P \cdot T_{\text{wall}}}$$

Every second between the ideal time $W / P$ and actual $T_{\text{wall}}$ is **parallel overhead** (staging, ramp-up, serial fraction, stragglers, or retries). Naming the largest term tells the orchestrator what to fix next.

### Equation 6: Local vs. cloud crossover

Let $\alpha = t_{1,\text{cloud}} / t_{1,\text{local}}$ be the per-core speed ratio (typically $\alpha \approx 3.5$ comparing an Apple Silicon core against a cloud vCPU). Local beats cloud whenever:

$$\frac{W_{\text{local}}}{P_{\text{local}}} \le T_{\text{stage}} + T_{\text{startup}} + \frac{P_{\text{cloud}}}{2 R_{\text{launch}}} + \frac{\alpha \, W_{\text{local}}}{P_{\text{cloud}}} + \alpha \, t_{1,\text{local}}$$

Two practical rules of thumb on multi-core laptops ($P_{\text{local}} \ge 8$, $\alpha \approx 3.5$; always confirm with `tools/price.py` for your actual core counts and speeds):
1. **Coarse serial jobs ($N \le 8$):** If a job cannot split past 8 tasks, $P_{\text{cloud}} \le 8$, so each cloud vCPU runs $\sim 3.5\times$ slower than a modern laptop core and local typically finishes **faster at `$0`**.
2. **Short jobs ($N < 40$ and $T_{\text{wall,local}} < 2\text{ min}$):** Local typically finishes before cloud staging and cold-start overhead finish booting.

---

## 3. Worked examples (computed with `tools/price.py`)

### Example A: Coarse 8-task job (`60 s`/unit local, `$300/hr`)

```bash
python3 skills/rstack-compute/tools/price.py --units 8 --unit-s 60 --local-cores 14 --cloud-workers 8 --cloud-rate-hr 0.047
```

- **Local (8 cores):** `60.0 s`, `$0.00` spend -> **Total cost `$5.00`**
- **Cloud (8 vCPUs, 3.5x slower/core):** `7.3 min`, `$0.02` spend -> **Total cost `$36.51`**
- **Winner:** **Local** (`7.3x` faster and `$31.51` cheaper in total cost).

### Example B: 2,000-unit Monte Carlo sweep (`25 s`/unit local, `65 s`/unit cloud, `$300/hr`)

```bash
python3 skills/rstack-compute/tools/price.py --units 2000 --unit-s 25 --local-cores 12 \
  --cloud-workers 200 --cloud-unit-s 65 --cloud-rate-hr 0.047 --launch-rate 6.0
```

- **Local (12 cores):** `69.6 min`, `$0.00` spend -> **Total cost `$347.92`**
- **Cloud (200 workers, `P_useful = 1,248`):** `12.5 min`, `$1.70` spend -> **Total cost `$64.09`** (Bottleneck: `account_limit`)
- **Winner:** **Cloud** (`5.6x` faster wall time for `$1.70` of cloud spend, saving `$283.83` in total cost).

### Example C: Fast GPU vs. cheaper GPU at the account limit

Suppose a training wave takes `97 min` on 5x L40S (`$26` cloud -> `$511` total cost at `$300/hr`) vs. `27.6 min` on 10x H100 (`$14.10` cloud -> `$152` total cost). Even when a faster GPU costs more per hour, finishing `3.5x` sooner cuts total cost by `$359` and often cuts cloud dollars too.
