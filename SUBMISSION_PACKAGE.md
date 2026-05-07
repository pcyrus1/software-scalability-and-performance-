# Submission Package

## Project Summary

This project studies dispatching policies for 3 identical servers under heavy-tailed task durations. The simulator models Poisson arrivals, request sizes `x`, and processing times of the form `service_scale * x * Pareto(alpha)`.

## What Was Implemented

- A discrete-event simulation for request assignment and completion tracking.
- Five dispatching policies: random, round robin, shortest queue, age-aware, and workload-aware.
- A benchmark runner that evaluates low-load, high-load, and heavier-tail scenarios.
- Output generation for tables and plots in the `results/` directory.
- A written report in [REPORT.md](REPORT.md).

## Main Result

Heavy-tailed workloads make random assignment perform poorly because a single straggler can block a server for a long time. The age-aware policy gives the best overall performance in the heaviest-tail case because it avoids placing new requests behind already long-running jobs.

## Deliverables

- Source code in the `load_balancing/` package.
- Generated figures in `results/`.
- Summary table in `results/summary.csv`.
- Report in [REPORT.md](REPORT.md).

## How to Reproduce

Run:

```bash
C:/Users/Lenovo/AppData/Local/Programs/Python/Python313/python.exe -m load_balancing.experiments
```

The command regenerates the plots, CSV, and report.
