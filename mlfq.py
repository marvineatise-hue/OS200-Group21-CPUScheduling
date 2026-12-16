"""Multilevel Feedback Queue (MLFQ) scheduler with context-switch cost.

Rules
 1. A new process enters the top queue, Q0 (highest priority).
 2. The CPU always serves the highest non-empty queue, round robin within it.
 3. A process that uses its whole quantum moves down one queue.
    (In the bottom queue it goes to the back of that queue.)
 4. An arrival in a higher queue preempts a lower one. The preempted process
    goes to the FRONT of its queue and keeps the quantum it already used.
 5. Optional boost: every `boost` time units, everything returns to Q0.
 6. Changing directly from one process to another costs `switch_cost` units.
    No cost for the first dispatch, after idle time, or if the same process
    continues. Once a switch starts, the chosen process runs at least 1 unit.
"""
from collections import deque

from common import CS, IDLE, add_tick, compute_metrics, validate


def mlfq(processes, quanta=(2, 4, 8), switch_cost=0, boost=0):
    """Return (timeline, per-process rows, summary). All times are integers."""
    validate(processes)
    if not quanta or any(q <= 0 for q in quanta):
        raise ValueError("Every time quantum must be greater than 0.")
    if switch_cost < 0 or boost < 0:
        raise ValueError("switch_cost and boost cannot be negative.")

    # sorted() is stable: processes arriving together keep their input order
    pending = deque(sorted(processes, key=lambda p: p.arrival))
    queues = [deque() for _ in quanta]
    remaining = {p.pid: p.burst for p in processes}
    used = {p.pid: 0 for p in processes}     # quantum used at current level
    timeline = []
    time = 0
    running, level = None, 0
    last_pid = None                          # process that ran last (None = idle)
    next_boost = boost
    unfinished = len(processes)

    def admit():
        while pending and pending[0].arrival <= time:
            queues[0].append(pending.popleft().pid)

    while unfinished:
        admit()

        if boost and time >= next_boost:
            for lower in queues[1:]:
                while lower:
                    pid = lower.popleft()
                    used[pid] = 0
                    queues[0].append(pid)
            if running:
                level, used[running] = 0, 0
            while next_boost <= time:
                next_boost += boost

        # Preempt if something is waiting in a higher queue
        if running and any(queues[i] for i in range(level)):
            queues[level].appendleft(running)
            running = None

        if running is None:
            level = next((i for i, q in enumerate(queues) if q), None)
            if level is None:
                add_tick(timeline, IDLE, time)
                time += 1
                level, last_pid = 0, None
                continue
            running = queues[level].popleft()
            if last_pid is not None and last_pid != running:
                for _ in range(switch_cost):
                    add_tick(timeline, CS, time)
                    time += 1
                    admit()

        # Run the process for one time unit
        add_tick(timeline, running, time, level)
        time += 1
        remaining[running] -= 1
        used[running] += 1
        last_pid = running
        admit()                              # arrivals queue before a demotion

        if remaining[running] == 0:
            unfinished -= 1
            running = None
        elif used[running] == quanta[level]:
            used[running] = 0
            level = min(level + 1, len(quanta) - 1)
            queues[level].append(running)
            running = None

    rows, summary = compute_metrics(processes, timeline)
    return timeline, rows, summary
