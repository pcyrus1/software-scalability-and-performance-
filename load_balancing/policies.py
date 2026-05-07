from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .simulation import Request, ServerSnapshot


@dataclass
class PolicyContext:
    random_state: object | None = None


def random_policy(request: Request, servers: Sequence[ServerSnapshot], current_time: float, context: PolicyContext | None = None) -> int:
    rng = context.random_state if context and context.random_state is not None else None
    if rng is None:
        import numpy as np

        rng = np.random.default_rng()
    return int(rng.integers(0, len(servers)))


def round_robin_policy(request: Request, servers: Sequence[ServerSnapshot], current_time: float, context: PolicyContext | None = None) -> int:
    if context is None:
        context = PolicyContext()
    index = getattr(context, "_rr_index", 0)
    chosen = index % len(servers)
    context._rr_index = index + 1
    return int(chosen)


def shortest_queue_policy(request: Request, servers: Sequence[ServerSnapshot], current_time: float, context: PolicyContext | None = None) -> int:
    scores = [snapshot.pending_count + (1 if snapshot.is_busy else 0) for snapshot in servers]
    return int(min(range(len(scores)), key=scores.__getitem__))


def fcfs_policy(request: Request, servers: Sequence[ServerSnapshot], current_time: float, context: PolicyContext | None = None) -> int:
    """First-Come-First-Served: assign in round-robin order to servers."""
    if context is None:
        context = PolicyContext()
    index = getattr(context, "_fcfs_index", 0)
    chosen = index % len(servers)
    context._fcfs_index = index + 1
    return int(chosen)


def srpt_policy(request: Request, servers: Sequence[ServerSnapshot], current_time: float, context: PolicyContext | None = None) -> int:
    """Shortest Remaining Processing Time: assign to server with lowest estimated remaining work."""
    x = request.x
    scores = []
    for snapshot in servers:
        # Estimate total remaining work on server: pending jobs + in-service job
        # Weight pending jobs by request size, and in-service age as proxy for remaining time
        pending_work = snapshot.pending_count * x
        in_service_remaining = snapshot.in_service_age if snapshot.is_busy else 0.0
        total_work = pending_work + in_service_remaining
        scores.append(total_work)
    return int(min(range(len(scores)), key=scores.__getitem__))
