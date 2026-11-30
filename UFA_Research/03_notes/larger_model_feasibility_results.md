# Observed 4B-model feasibility attempts

Date: 30 November 2026. The pinned Q4_K_M model downloaded successfully and matched the published full-file SHA-256. The weights are local under `.local_runtime`; the repository contains acquisition metadata rather than the large artifact.

| Unrelated feasibility attempt | Default repacking | Repacking disabled |
|---|---:|---:|
| Startup, seconds | 7.267 | 2.254 |
| Two-token reply request, seconds | 1.015 | 0.874 |
| Process peak working set, bytes | 4,954,947,584 | 3,191,508,992 |
| System available before, bytes | 4,401,823,744 | 5,361,283,072 |
| System available after, bytes | 460,349,440 | 2,368,536,576 |
| Fixed 1 GiB continuation threshold met | No | Yes |

Both requests returned `ready`; neither contained a task example. The first attempt ended without a task pass because it failed the predeclared memory threshold. I retained its logs and wrote a separate v0.2 protocol before trying the runtime's supported `--no-repack` flag. The second attempt passed and permitted the separately logged task run.

These are sequential snapshots on a shared computer. Available memory differed before the attempts; file caching, background use and other OS behaviour were uncontrolled. I do not attribute all observed differences to repacking or infer absence of paging. The two-token requests are not representative task latencies. A continuation threshold is a chosen experiment-management rule, not a certified operating requirement.

The full comparison uses the no-repack flag only for the larger model and must disclose this runtime difference. Model tuning, embedded template and quantisation also differ, so this cannot isolate a parameter-count effect. Full results, if completed, are reported in Part 10 rather than inferred from this feasibility check.
