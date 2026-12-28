# Networks

The branch of [rstack-compute](SKILL.md) for moving data. Read it when a job moves more than a few gigabytes, whether up to rented machines, down to this one, or between workers and storage. The network is the bottleneck of more first runs than the compute is, and it fails in ways compute does not.

## 1. Start the transfer, and measure it as it runs

A network speed you assumed is a guess, and waiting to measure it wastes the minute the measurement takes. So start the real transfer at once and let its first minute be the **burst test**:

1. **Start the transfer in the first minute**, beside everything else, step 1 of the skill starts. Use a parallel transfer tool at 8 streams, a sound guess on most links.
2. **Read its throughput after a minute**, from the tool's progress or the heartbeat's network rate.
3. **Try other stream counts on the live transfer.** Change the stream count between files, at 4 and at 16, so no file in mid-upload is restarted. Most tools restart a large file from its beginning. Each count gives its throughput within a minute.
4. **Keep the stream count that measured fastest**, and correct the plan's staging time from it.

When a later transfer will be needed but has nothing to send yet, such as a download the workers will make, run the same test now with about 1 GB, so the number is ready when the plan needs it. A separate test beside a live transfer shares its link and measures both too low, so test on the live transfer whenever there is one.

Three results are possible, and each points somewhere different:

| The burst test shows | The bottleneck is | Do |
|---|---|---|
| More streams, more throughput | Each stream is limited, by distance or by the server | Raise the stream count until the throughput stops rising |
| The same throughput at every stream count | The link itself | More streams will not help. Send fewer bytes, as step 3 says |
| Less throughput with more streams | The server throttles | Use the stream count that measured fastest |

Then estimate the staging time from the measurement, not from the speed the connection advertises:

```
staging time = the bytes still to move ÷ the measured throughput
```

Put it in the plan lines. 50 GB at 4 MB/s is 3.5 hours, and the same at 100 MB/s is under ten minutes.

Done when the transfer is running at the fastest stream count measured, and the plan's staging time comes from that measurement.

## 2. Move the computation to the data

The fastest transfer is the one that never crosses this machine's connection.

- **Data already online goes straight to the account.** Download it from a rented machine into the account's storage, never through this machine. Inside a provider's network, a transfer is often ten times faster than over a home or office connection.
- **Match the region.** A public dataset on AWS lives in one region, often `us-east-1` or `us-west-2`. Put the account's storage and its workers in that region. Moving data between regions is slower and carries an egress fee. Check where a bucket is with `aws s3api get-bucket-location`.
- **Results stay beside the workers.** The roll-up runs there, and only its small output comes back to the user.
- **Large machines have more network.** A provider gives a larger instance type more bandwidth, from about one gigabit a second on the smallest to a hundred on the largest. A few large machines that each read the input once beat many small ones that each read it.

Done when no large transfer passes through this machine without a reason.

## 3. When the data must leave this machine

When the data starts on this machine and the measured upload is slow, send fewer bytes:

- **Send only what the tasks read.** When a task reads a slice of a large file, such as a few variables or one region, cut that slice on this machine and send it alone.
- **Pack small files.** Each file costs a request, and a million small files can take longer than their bytes. Pack them into archives of about a gigabyte, such as tar or Zarr shards, before sending.
- **Send only what changed.** Name each file by the hash of its content and send only the names the storage lacks. The Modal recipe does this.
- **Compress what compresses.** Compress text, CSV and raw arrays with `zstd`, using several threads. Leave already-compressed formats alone, such as NetCDF-4, HDF5 with compression, Parquet, PNG and video.
- **Send the first tasks' data first,** so workers can start before the upload ends.
- **Use parallel transfer tools:** `s5cmd` or `aws s3 cp` with more concurrent requests for S3, `rclone --transfers 16` for most storage, and `vol.batch_upload()` for a Modal Volume.
- **Multiplex repeated SSH/git ops & inline tiny deltas:** Enable SSH `ControlMaster` multiplexing (`2.85x` faster repeated git/SSH ops) and inline tiny deltas (`<= 48 KB`, e.g., base64 over an existing exec call) instead of paying a 1–2 s separate file-upload round trip.

Done when the plan uses the fastest of these that the numbers support.

## 4. Transfers fail, so make them resumable

A long transfer will meet a dropped connection, a sleeping laptop, a changed Wi-Fi network or a server that stops answering.

- **Resume, never restart.** Use multipart uploads, which resume from the last finished part. `rclone` and `s5cmd` skip files already sent. `curl -C -` resumes a download.
- **Verify by checksum** at the end, against the source. A transfer that reports success can still be short.
- **Retry with backoff.** Wait, try again, and double the wait each time, with a random part, so many workers do not retry together.
- **Run long transfers from a rented machine,** or keep this machine awake with `caffeinate`. A transfer started from a laptop stops when the lid closes.
- **Watch the rate.** `guard.py run` reports the network speed in its heartbeat. A transfer whose rate falls to zero for a minute has stalled. Restart it, and it resumes from where it stopped.

Done when an interrupted transfer would resume where it stopped and finish with a checksum match.

## 5. Watch the network during the run

Workers can be network-bound too, and the telemetry shows it as low utilization with a busy network.

| The telemetry shows | Cause | Do |
|---|---|---|
| Loading takes more of a task's time than computing | Every task reads its input over the network | Copy the input to each machine's own disk once, or keep it in memory between tasks |
| Throughput stops rising as workers are added | Every worker reads from one source, such as one storage prefix or one server | Spread the data across prefixes, or give each machine its own copy |
| Errors such as "SlowDown", 503 or 429 | The storage or an API is limiting the request rate | Retry with backoff, spread keys across prefixes, and batch small writes into larger ones |
| The heartbeat's network rate falls while workers wait | A transfer has stalled | Restart it, so it resumes |

Record the measured throughputs, the stream count that worked best and the region of each data source in the accounts' runbook. The next run then plans from numbers.
