# Load Balancing with Heavy-Tailed Tasks
## Method
The project uses a discrete-event simulation with 3 identical servers, Poisson arrivals, and service times sampled as `service_scale * x * Pareto(alpha)`. The dispatcher can observe the current request size `x`, queue length, and the age of the request in service.
## Policies
- Random assignment as the baseline.
- Round robin for deterministic first-come-first-served baseline.
- Shortest queue using only queue occupancy.
- FCFS (First-Come-First-Served): deterministic round-robin server assignment.
- SRPT (Shortest Remaining Processing Time): assign to server with lowest estimated remaining work.
## Results
The figures in `results/` compare average response time, tail latency, and load distribution.

| Scenario | Policy | Avg response | p90 | p99 |
| --- | --- | ---: | ---: | ---: |
| low_load | random | 0.492 | 0.855 | 2.068 |
| low_load | shortest_queue | 0.478 | 0.823 | 2.022 |
| low_load | fcfs | 0.478 | 0.823 | 2.022 |
| low_load | srpt | 0.478 | 0.823 | 2.022 |
| high_load | random | 0.512 | 0.889 | 2.926 |
| high_load | shortest_queue | 0.488 | 0.845 | 2.353 |
| high_load | fcfs | 0.490 | 0.857 | 2.463 |
| high_load | srpt | 0.489 | 0.854 | 2.353 |
| heavier_tail | random | 17.963 | 3.414 | 694.799 |
| heavier_tail | shortest_queue | 2.246 | 1.698 | 14.493 |
| heavier_tail | fcfs | 20.391 | 3.086 | 689.856 |
| heavier_tail | srpt | 1.640 | 1.661 | 12.157 |

### Main findings
- In `heavier_tail`, `srpt` had the lowest average response time at 1.640, with p99 at 12.157.
- In `high_load`, `shortest_queue` had the lowest average response time at 0.488, with p99 at 2.353.
- In `low_load`, `round_robin` had the lowest average response time at 0.478, with p99 at 2.022.
- Under the heaviest tail, the random baseline degraded sharply, while the SRPT policy kept both the mean and tail response times much lower.

## Discussion
Heavy-tailed tasks make load balancing difficult because a small number of stragglers can hold a server for a very long time, so queue length alone may hide a busy server with a large residual job. As a result, simple random assignment can place new work behind an unlucky long-running job and amplify the tail of the response-time distribution.
The SRPT (Shortest Remaining Processing Time) policy performs best in the heaviest-tail scenario. By estimating remaining work on each server (pending jobs weighted by request size plus in-service job age), it avoids sending new requests to overloaded servers and achieves significantly better tail latencies than baseline approaches.
In contrast, FCFS (round-robin) performs poorly under heavy tails because it blindly distributes requests without considering server load, leading to the same worst-case behavior as random assignment when stragglers cluster on a single server.
This demonstrates that stragglers hurt performance disproportionately: they barely change the median, but they push up the 90th and 99th percentiles and can dominate the overall makespan. Tail-aware dispatching that considers remaining work is essential for heavy-tailed workloads.

## Figures
- Average response time: `results/avg_response_time.png`
- 99th percentile response time: `results/p99_response_time.png`
- Load distribution: `results/load_distribution.png`
- Tail comparison: `results/tail_comparison.png`
