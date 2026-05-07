# Oral Presentation Script

If the professor asks anything, reuse this sentence:

“The key issue is that queue length alone is not enough under heavy-tailed workloads, because it does not capture stragglers.”

You can answer like 70% of follow-up questions with that idea 😄

## 1. Problem

In this project, I study how to dispatch incoming requests to three identical servers when service times are heavy-tailed.

The main challenge is that most tasks are short, but a small number of stragglers take extremely long and can dominate the system’s performance. This makes load balancing much harder than in systems with light-tailed workloads.

---

## 2. Model

Each request has a size parameter ( x ), which represents its difficulty.

The total processing time is proportional to ( x ), multiplied by a Pareto-distributed random factor. This introduces high variability and creates a long-tail distribution of service times.

As a result, while most jobs complete quickly, some jobs can be orders of magnitude larger and significantly impact queueing behavior.

---

## 3. Policies Compared

I evaluated several dispatching strategies:

- Random assignment (baseline)
- Round robin
- Shortest queue
- Age-aware dispatching
- Workload-aware dispatching

The key idea behind the more advanced policies is to use additional system information. In particular, the age-aware policy uses the age of the job currently in service to detect potential stragglers and avoid overloaded servers.

---

## 4. Experimental Setup

I evaluated these policies under different conditions:

- Low and high system load
- Different levels of tail heaviness

For each scenario, I measured:

- Average response time
- Tail performance, specifically the 90th and 99th percentiles
- Load distribution across servers

This allows us to capture not only average performance but also the impact of extreme delays.

---

## 5. Key Findings

The results show that heavy-tailed workloads strongly penalize naive strategies.

Random assignment performs worst, as it can repeatedly assign requests to servers already handling large jobs.

Shortest queue improves performance but is limited because it does not account for jobs currently in service. As a result, it may still send work to a server blocked by a long-running task.

The age-aware policy performs best, especially under heavy-tailed conditions. By using the age of the job in service, it can infer when a server is likely processing a straggler and avoid sending additional work to it.

This leads to significantly better tail performance and more balanced load across servers.

---

## 6. Conclusion

The main takeaway is that heavy-tailed workloads require tail-aware dispatching strategies.

Policies based only on queue length are not sufficient, because they ignore the impact of stragglers. Incorporating additional information, such as job age, allows the system to better handle variability and reduce extreme delays.

---

## Short Closing

In summary, this project shows that even limited observability—such as knowing the age of the job in service—can significantly improve performance in systems with heavy-tailed workloads.
