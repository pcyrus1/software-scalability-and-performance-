from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import heapq
from typing import Deque, Iterable, List, Optional

import numpy as np


@dataclass(slots=True)
class RequestSpec:
    request_id: int
    arrival_time: float
    x: float
    service_time: float


@dataclass(slots=True)
class Request:
    request_id: int
    arrival_time: float
    x: float
    service_time: float
    start_time: Optional[float] = None
    completion_time: Optional[float] = None


@dataclass(slots=True)
class ServerSnapshot:
    server_id: int
    pending_count: int
    in_service_age: float
    is_busy: bool


@dataclass(slots=True)
class SimulationResult:
    policy_name: str
    request_count: int
    completion_times: List[float]
    response_times: List[float]
    server_completed_counts: List[int]
    server_busy_times: List[float]
    makespan: float

    @property
    def average_response_time(self) -> float:
        return float(np.mean(self.response_times)) if self.response_times else 0.0

    @property
    def p50(self) -> float:
        return float(np.percentile(self.response_times, 50)) if self.response_times else 0.0

    @property
    def p90(self) -> float:
        return float(np.percentile(self.response_times, 90)) if self.response_times else 0.0

    @property
    def p99(self) -> float:
        return float(np.percentile(self.response_times, 99)) if self.response_times else 0.0

    @property
    def utilizations(self) -> List[float]:
        if self.makespan <= 0:
            return [0.0 for _ in self.server_busy_times]
        return [busy / self.makespan for busy in self.server_busy_times]


@dataclass
class _ServerState:
    server_id: int
    queue: Deque[Request] = field(default_factory=deque)
    busy_time: float = 0.0
    completed: int = 0

    def snapshot(self, current_time: float) -> ServerSnapshot:
        if not self.queue:
            return ServerSnapshot(self.server_id, 0, 0.0, False)
        in_service = self.queue[0]
        age = 0.0 if in_service.start_time is None else max(0.0, current_time - in_service.start_time)
        pending = max(0, len(self.queue) - 1)
        return ServerSnapshot(self.server_id, pending, age, True)

    def is_idle(self) -> bool:
        return not self.queue


def generate_workload(
    request_count: int,
    arrival_rate: float,
    alpha: float,
    x_low: float,
    x_high: float,
    service_scale: float,
    seed: int,
) -> List[RequestSpec]:
    rng = np.random.default_rng(seed)
    arrival_times: List[float] = []
    current_time = 0.0
    for _ in range(request_count):
        current_time += float(rng.exponential(1.0 / arrival_rate))
        arrival_times.append(current_time)

    xs = rng.uniform(x_low, x_high, size=request_count)
    multipliers = rng.pareto(alpha, size=request_count) + 1.0
    service_times = service_scale * xs * multipliers

    return [
        RequestSpec(i, float(arrival_times[i]), float(xs[i]), float(service_times[i]))
        for i in range(request_count)
    ]


def run_simulation(
    workload: Iterable[RequestSpec],
    policy,
    policy_name: str,
    server_count: int = 3,
) -> SimulationResult:
    servers = [_ServerState(server_id=i) for i in range(server_count)]
    event_queue: List[tuple[float, int, int]] = []
    event_seq = 0
    responses: List[float] = []
    completion_times: List[float] = []

    def start_next(server: _ServerState, now: float) -> None:
        nonlocal event_seq
        if not server.queue:
            return
        request = server.queue[0]
        if request.start_time is None:
            request.start_time = now
        completion_time = now + request.service_time
        request.completion_time = completion_time
        heapq.heappush(event_queue, (completion_time, event_seq, server.server_id))
        event_seq += 1

    workload_list = list(workload)
    arrival_index = 0
    current_time = 0.0

    while arrival_index < len(workload_list) or event_queue:
        next_arrival_time = workload_list[arrival_index].arrival_time if arrival_index < len(workload_list) else float("inf")
        next_completion_time = event_queue[0][0] if event_queue else float("inf")

        if next_arrival_time <= next_completion_time:
            current_time = next_arrival_time
            while event_queue and event_queue[0][0] <= current_time:
                completion_time, _, server_id = heapq.heappop(event_queue)
                current_time = completion_time
                server = servers[server_id]
                if not server.queue:
                    continue
                finished = server.queue.popleft()
                server.completed += 1
                server.busy_time += finished.service_time
                completion_times.append(completion_time)
                responses.append(completion_time - finished.arrival_time)
                start_next(server, current_time)

            request_spec = workload_list[arrival_index]
            request = Request(
                request_id=request_spec.request_id,
                arrival_time=request_spec.arrival_time,
                x=request_spec.x,
                service_time=request_spec.service_time,
            )
            snapshots = [server.snapshot(current_time) for server in servers]
            chosen_server_id = int(policy(request, snapshots, current_time))
            chosen_server = servers[chosen_server_id]
            was_idle = chosen_server.is_idle()
            chosen_server.queue.append(request)
            if was_idle:
                start_next(chosen_server, current_time)
            arrival_index += 1
        else:
            completion_time, _, server_id = heapq.heappop(event_queue)
            current_time = completion_time
            server = servers[server_id]
            if not server.queue:
                continue
            finished = server.queue.popleft()
            server.completed += 1
            server.busy_time += finished.service_time
            completion_times.append(completion_time)
            responses.append(completion_time - finished.arrival_time)
            start_next(server, current_time)

    makespan = completion_times[-1] if completion_times else 0.0
    return SimulationResult(
        policy_name=policy_name,
        request_count=len(workload_list),
        completion_times=completion_times,
        response_times=responses,
        server_completed_counts=[server.completed for server in servers],
        server_busy_times=[server.busy_time for server in servers],
        makespan=makespan,
    )
