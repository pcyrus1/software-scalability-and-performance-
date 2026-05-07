# smoke_test.py
from load_balancing.simulation import generate_workload, run_simulation
from load_balancing.policies import age_aware_policy

work = generate_workload(
    request_count=20000,
    arrival_rate=0.2,
    alpha=1.5,
    x_low=0.5,
    x_high=1.5,
    service_scale=0.2,
    seed=42,
)
result = run_simulation(work, lambda req, snaps, t: age_aware_policy(req, snaps, t), policy_name="age_aware")
print("requests:", result.request_count)
print("avg response:", result.average_response_time)
print("p99:", result.p99)