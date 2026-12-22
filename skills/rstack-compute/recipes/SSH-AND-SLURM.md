# Running on your own SSH machines or a Slurm cluster

You do not need a cloud account to scale past your laptop. If you own a second machine on your network (such as a Mac Mini or a Linux GPU workstation in `~/.ssh/config`) or have access to a university/lab Slurm cluster, use these copy-pasteable recipes.

Run `python3 <skill>/tools/doctor.py --check-accounts` to see which SSH hosts and Slurm commands are already available.

---

## 1. Offload to one SSH machine (detached with `tmux`)

Sync your worktree cleanly with `rsync`, launch detached inside `tmux` so laptop sleep never kills the run, and pull back only the small roll-up outputs:

```bash
HOST=my-workstation   # entry in ~/.ssh/config
REMOTE_DIR=~/compute-runs/$(basename "$PWD")

# 1. Sync code (skip .git, caches, and venvs)
rsync -az --delete --exclude .git --exclude .venv --exclude .cache ./ "$HOST:$REMOTE_DIR/"

# 2. Launch detached inside tmux with pinned math threads
ssh "$HOST" "tmux new-session -d -s rstack-run \
  'cd $REMOTE_DIR && PYTHONUNBUFFERED=1 OMP_NUM_THREADS=1 uv run python run_sweep.py --workers 16 > run.log 2>&1'"

# 3. Check progress anytime
ssh "$HOST" "tail -n 20 $REMOTE_DIR/run.log"

# 4. Pull small results back when done
rsync -az "$HOST:$REMOTE_DIR/results/" ./results/
```

---

## 2. Fan out across multiple SSH machines with GNU `parallel`

When you have two or more machines on LAN (e.g., a Mac Studio + Mac Mini + Linux box), GNU `parallel` handles the work queue, retries, and resume log automatically:

```bash
# hosts.txt: one entry per line (e.g. "16/mac-studio", "8/mac-mini", ":")
parallel --sshloginfile hosts.txt \
  --workdir ~/compute-runs/myproj \
  --joblog run.log --resume-failed --retries 2 \
  --halt soon,fail=20% \
  "OMP_NUM_THREADS=1 uv run python handler.py {}" :::: tasks.txt
```

---

## 3. University / lab Slurm cluster (`sbatch --array`)

Submit one array job with content-addressed caching (`tools/cache.py`) so resubmitting after preemption skips completed units automatically:

```bash
#!/usr/bin/env bash
#SBATCH --job-name=rstack-compute
#SBATCH --array=0-999%100          # 1,000 tasks, at most 100 running at once
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=01:00:00
#SBATCH --output=logs/slurm-%A_%a.out

set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
uv run python worker.py --task-index "$SLURM_ARRAY_TASK_ID"
```

Submit with `sbatch job.sbatch` and monitor with `squeue -u "$USER"`.
