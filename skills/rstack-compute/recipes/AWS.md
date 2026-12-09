# Launching on AWS

The recipe for a job that rents from AWS.

**None of these snippets has been run as part of this skill.** Some come from a fleet that ran real jobs on AWS, and the rest follow AWS's documentation. Prove them with a small launch first: ten tasks on two machines, with one task made to fail and one machine terminated by hand. Lines marked `unproven` are the likeliest to need a fix.

## Choose how to run the job

The skill's rule is never to hand-write what an established tool does. For a job of many like tasks on AWS, that tool is AWS Batch, so use a Batch array job unless it does not fit.

| | AWS Batch array job | Your own fleet: an S3 work queue and EC2 Fleet |
|---|---|---|
| Code to maintain | A job definition, and a few lines to submit | The worker loop, the driver's looks, the launch and the user-data script |
| Retries | Batch retries a task whose machine AWS took back | The driver frees orphaned tasks itself |
| Startup time | About one to three minutes more, while Batch schedules | The machine's own startup time only |
| Use it for | Most jobs | Very short tasks, work each machine must do once before its first task (such as copying a large input to its own disk), and backup attempts |

On your own fleet, the simplest work queue is Amazon SQS. A message a worker receives is hidden from the others for the visibility timeout, and the worker deletes it when the task is done. When the worker dies, the message reappears and another worker takes it, so orphaned tasks need no code. Set the visibility timeout above the longest task, up to 12 hours. The S3 work queue below needs no other service, shows each task's state in four prefixes, and allows backup attempts.

## An AWS Batch array job

Write three kinds of resource once per account:

- **Two compute environments**, managed and of EC2 type, with `min_vcpus = 0` so they shrink to no machines when the work runs out. One is on-demand (type `EC2`, allocation strategy `BEST_FIT_PROGRESSIVE`). The other is spot (type `SPOT`, `SPOT_PRICE_CAPACITY_OPTIMIZED`). Give each several instance types, such as `c7i`, `c6i`, `m7i` and `c7a`, and one subnet in each availability zone. Set each `max_vcpus` at or under that pool's account limit.
- **A Batch job queue** that lists the on-demand environment first and the spot one second. Batch places tasks on the first until it reaches its `max_vcpus`, and the rest go to spot. That is REMOTE.md's split: on-demand for the work the answer waits on, spot for extra workers.
- **A job definition.** Each task asks for one core (two vCPUs on most instance types) and runs one math thread, and Batch packs as many tasks onto each machine as fit.

```hcl
resource "aws_batch_job_definition" "task" {
  name                  = "rstack-compute-task"
  type                  = "container"
  platform_capabilities = ["EC2"]
  propagate_tags        = true
  timeout { attempt_duration_seconds = 3600 }   # five times the task's expected seconds
  retry_strategy {
    attempts = 3
    evaluate_on_exit {                          # AWS took the machine back: try again (unproven)
      on_status_reason = "Host EC2*"
      action           = "RETRY"
    }
    evaluate_on_exit {                          # anything else is recorded as failed
      on_reason = "*"
      action    = "EXIT"
    }
  }
  container_properties = jsonencode({
    image                = var.image            # <registry>/<repository>@sha256:<digest>
    command              = ["python", "-m", "child"]
    jobRoleArn           = var.job_role_arn     # reads and writes <bucket>, and nothing more
    resourceRequirements = [{ type = "VCPU", value = "2" }, { type = "MEMORY", value = "8192" }]
    environment = [for v in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"] :
                   { name = v, value = "1" }]
  })
}
```

Submit the job as one array, one index per task. An array holds 2 to 10,000 tasks, so for a larger scope raise the chunk size or submit several arrays.

```python
boto3.client("batch").submit_job(
    jobName=f"{JOB}-{run}", jobQueue="<job-queue>", jobDefinition="rstack-compute-task",
    arrayProperties={"size": len(tasks)},
    containerOverrides={"environment": [{"name": "RUN", "value": run}, {"name": "BUCKET", "value": "<bucket>"}]},
    tags={"Project": JOB, "rstack-compute:run": run}, propagateTags=True)
```

Each container executes the task at its index. A task that raises exits nonzero, and the retry strategy decides what happens next:

```python
# child.py
import json, os, boto3
from handler import handler                      # writes each unit's result under its cache key
s3, run, bucket = boto3.client("s3"), os.environ["RUN"], os.environ["BUCKET"]
tasks = json.loads(s3.get_object(Bucket=bucket, Key=f"{run}/tasks.json")["Body"].read())
task = tasks[int(os.environ["AWS_BATCH_JOB_ARRAY_INDEX"])]
telemetry = handler(task)
s3.put_object(Bucket=bucket, Key=f"{run}/done/{task['id']}.json", Body=json.dumps(telemetry).encode())
```

`describe_jobs` on the array's ID returns `arrayProperties.statusSummary`, a count of the tasks in each state.

## Your own fleet

### The work queue in S3

The driver writes `<run>/tasks.json`, the scope cut into tasks with string IDs. A worker takes a task by creating its lease, an object S3 refuses to create when it already exists, so two workers never take the same task. Leases are spread over 256 prefixes, because S3 limits requests per prefix to about 3,500 writes a second. Each worker starts at a random place, and jumps to another when it finds a task taken.

```python
# lease_queue.py
import json, random, time, zlib
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
s3 = boto3.client("s3", config=Config(retries={"mode": "adaptive", "max_attempts": 10}))  # backs off on SlowDown

def lease(bucket, run, tid):
    """True when this worker created the lease."""
    key = f"{run}/leases/{zlib.crc32(tid.encode()) % 256:02x}/{tid}"
    try:
        s3.put_object(Bucket=bucket, Key=key, Body=b"", IfNoneMatch="*")
        return True
    except ClientError as e:
        if e.response["Error"]["Code"] in ("PreconditionFailed", "ConditionalRequestConflict"):
            return False
        raise

def execute(bucket, run, task, handler):
    try:
        key, body = f"{run}/done/{task['id']}.json", handler(task)   # the handler returns its telemetry
    except Exception as e:                                           # recorded, and the worker goes on
        key, body = f"{run}/failed/{task['id']}.json", {"error": repr(e)}
    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(body).encode())

def work(bucket, run, handler, idle_timeout=600):
    read = lambda name: json.loads(s3.get_object(Bucket=bucket, Key=f"{run}/{name}")["Body"].read())
    tasks = read("tasks.json")
    by_id = {t["id"]: t for t in tasks}
    cursor, misses = random.randrange(len(tasks)), 0
    while misses < 8:                                   # take tasks until most are taken
        if lease(bucket, run, tasks[cursor]["id"]):
            execute(bucket, run, tasks[cursor], handler)
            cursor, misses = (cursor + 1) % len(tasks), 0
        else:                                           # another worker is here, so jump
            cursor, misses = random.randrange(len(tasks)), misses + 1
    idle_since = time.time()
    while time.time() - idle_since < idle_timeout:      # then take what the driver frees
        time.sleep(random.uniform(20, 40))              # jitter, so workers do not poll in step
        try:
            state = read("state.json")
        except s3.exceptions.NoSuchKey:
            continue
        if state["finished"]:
            return
        for tid in random.sample(state["free"], len(state["free"])):
            if lease(bucket, run, tid):
                execute(bucket, run, by_id[tid], handler)
                idle_since = time.time()
```

Every 30 to 60 seconds the driver takes a look. It lists `leases/`, `done/` and `failed/` once each, and writes `<run>/state.json` with two fields. `free` holds every task with neither a result nor a lease. `finished` is true once `done/` and `failed/` together cover the scope. One listing by the driver stands in for one by every worker, which at thousands of workers would pass S3's request limits.

- **Orphaned tasks.** A lease older than five times the median task time, with no result, belongs to a machine that is gone. The driver reads its age from the `LastModified` the listing returns and deletes it. The task then appears in `free`.
- **Backup attempts.** When `free` is empty and workers are idle, the driver deletes the lease of each task still in flight, once. An idle worker takes it, and the handler is idempotent, so the first result to land is kept.

### One worker per core

The user-data script passes the number of cores and sets the thread variables to 1. Each worker also pins its math libraries with `threadpoolctl`, in case a library ignores the variables:

```python
# worker.py: python -m worker <run> <cores>
import multiprocessing as mp, os, sys
from threadpoolctl import threadpool_limits
from lease_queue import work
from handler import handler

def one(bucket, run):
    with threadpool_limits(limits=1):
        work(bucket, run, handler)

if __name__ == "__main__":
    run, cores = sys.argv[1], int(sys.argv[2])
    procs = [mp.get_context("spawn").Process(target=one, args=(os.environ["BUCKET"], run)) for _ in range(cores)]
    for w in procs: w.start()
    for w in procs: w.join()
```

### The launch template and the user-data script

The template is written once, here in OpenTofu. Each launch sets the instance type.

```hcl
resource "aws_launch_template" "fleet" {
  name                                 = "rstack-compute-cpu"
  image_id                             = var.machine_image          # needs Docker and the AWS CLI
  instance_initiated_shutdown_behavior = "terminate"                # a machine that powers off is gone
  iam_instance_profile { name = var.instance_profile }              # the workers' own role: no borrowed credentials
  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 2          # lets a container on the machine reach the role's credentials
    instance_metadata_tags      = "enabled"  # the script reads this launch's settings from its tags
  }
  tag_specifications {                       # EC2 Fleet tags the machines, and this tags their disks (unproven)
    resource_type = "volume"
    tags          = { Project = var.job }
  }
  user_data = base64encode(file("user-data.sh"))
}
```

The script is the same for every launch. What varies travels in the tags, and the region comes from the instance metadata. Tag keys read this way cannot contain spaces or slashes.

```bash
#!/usr/bin/env bash
set -Eeuo pipefail
# Every exit powers the machine off. An ERR trap can miss an unbound variable, and EXIT cannot.
trap 'rc=$?; if [ $rc -eq 0 ]; then shutdown -h now "work done";
      else shutdown -h +10 "user-data failed with code $rc"; fi' EXIT

imds=http://169.254.169.254/latest
token=$(curl -sf -X PUT "$imds/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
meta() { curl -sf -H "X-aws-ec2-metadata-token: $token" "$imds/meta-data/$1"; }

minutes=$(meta tags/instance/rstack-compute:max-minutes)      # whole minutes
shutdown -h "+$minutes" "timeout reached"               # the timeout, set before any work

region=$(meta placement/region)
run=$(meta tags/instance/rstack-compute:run)
bucket=$(meta tags/instance/rstack-compute:bucket)
image=$(meta tags/instance/rstack-compute:image)              # <registry>/<repository>@sha256:<digest>
cores=$(lscpu -p=CORE | grep -v '^#' | sort -u | wc -l)

aws ecr get-login-password --region "$region" | docker login --username AWS --password-stdin "${image%%/*}"
docker run --rm -e BUCKET="$bucket" -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e MKL_NUM_THREADS=1 \
  "$image" python -m worker "$run" "$cores"
```

### The launch

One EC2 Fleet call of type `instant` launches every machine. It spreads them over several instance types and subnets, and it launches what capacity allows, where a single `run_instances` call refuses the whole fleet when one instance type runs short.

```python
tags = [{"Key": "Project", "Value": JOB}, {"Key": "rstack-compute:run", "Value": run},
        {"Key": "rstack-compute:bucket", "Value": "<bucket>"}, {"Key": "rstack-compute:image", "Value": IMAGE},
        {"Key": "rstack-compute:max-minutes", "Value": str(round(max_hours * 60))}]
cores = {"c7i.24xlarge": 48, "c6i.24xlarge": 48, "m7i.24xlarge": 48, "c7a.24xlarge": 96}
r = boto3.client("ec2").create_fleet(
    Type="instant",
    LaunchTemplateConfigs=[{
        "LaunchTemplateSpecification": {"LaunchTemplateName": "rstack-compute-cpu", "Version": "$Latest"},
        "Overrides": [{"InstanceType": t, "SubnetId": s, "WeightedCapacity": float(n)}
                      for t, n in cores.items() for s in ["<subnet-a>", "<subnet-b>", "<subnet-c>"]]}],
    TargetCapacitySpecification={"TotalTargetCapacity": on_demand + spot, "OnDemandTargetCapacity": on_demand,
                                 "SpotTargetCapacity": spot, "DefaultTargetCapacityType": "on-demand"},
    OnDemandOptions={"AllocationStrategy": "lowest-price"},
    SpotOptions={"AllocationStrategy": "price-capacity-optimized"},
    TagSpecifications=[{"ResourceType": "instance", "Tags": tags}, {"ResourceType": "fleet", "Tags": tags}])  # unproven
launched = [i for group in r["Instances"] for i in group["InstanceIds"]]   # r["Errors"] says why the rest did not
```

`WeightedCapacity` gives each instance type its cores, so `on_demand` and `spot` count workers. Most instance types have two vCPUs per core, and AMD ones such as `c7a` have one. A shortfall is not a failure: read `r["Errors"]`, and launch the missing capacity a minute later or on other instance types.

## Long units and spot notices

When a unit runs longer than about ten minutes, a machine taken back loses real work. Have the handler checkpoint each such unit to `<bucket>/<run>/checkpoints/<cache key>` every five minutes, and resume from the checkpoint on any attempt that finds one. Batch's retry strategy and the S3 work queue both start that attempt.

AWS posts a notice about two minutes before it takes back a spot machine. Treat it as "checkpoint now": save, stop taking tasks, and on your own fleet delete the task's lease so another worker takes it at once. Treat a SIGTERM the same way.

```python
import urllib.error, urllib.request
IMDS = "http://169.254.169.254/latest"

def spot_notice():
    """True once AWS has scheduled this machine to be taken back. Call it every five seconds."""
    req = lambda path, **kw: urllib.request.urlopen(urllib.request.Request(f"{IMDS}/{path}", **kw), timeout=2)
    token = req("api/token", method="PUT", headers={"X-aws-ec2-metadata-token-ttl-seconds": "300"}).read().decode()
    try:
        req("meta-data/spot/instance-action", headers={"X-aws-ec2-metadata-token": token})
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:                        # no notice yet
            return False
        raise
```

Under Batch, a container reaches the instance metadata only when the machine's hop limit allows it. Check it in the small launch (unproven).

## The guardrails

- **Timeout.** Batch stops an attempt at `attempt_duration_seconds`. On your own fleet, each machine schedules its own shutdown before any work, at the minutes in its tag, whatever it is doing.
- **Idle timeout.** Batch shrinks a compute environment toward `min_vcpus` when the queue is empty. On your own fleet, a worker exits after `idle_timeout` with nothing to take, and the script powers the machine off when its workers have exited. A script that fails powers the machine off after ten minutes.
- **Memory limit.** Batch stops a container past its `MEMORY`. On your own fleet, add `--memory` to `docker run` at the workers' total. Either way the stop shows as exit code 137.
- **Spend alert.** An AWS Budget on the `Project` tag, with alerts. It informs, and it does not stop work.
- **Tags.** `Project` on everything, and the run on every machine, so the spend breaks down by job and a later session can find what was left.
- **Teardown.** Under Batch, call `terminate_job` on the array, which stops its tasks, and let the compute environments shrink. On your own fleet, list the machines still running under the run's tag with `describe_instances`, and terminate them.

## What the fleet measured

On 100 small machines, the fleet this recipe came from took about 45 seconds from the launch call to the first task from a prepared machine image, and about 95 seconds from a stock one. Batch adds its scheduling time on top. Record what this account gives in the accounts' runbook.
