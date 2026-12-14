"""Shared pieces that every scheduling module in the team project can use."""
from dataclasses import dataclass

IDLE = "IDLE"   # CPU has nothing to run
CS = "CS"       # CPU is busy switching between processes


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int


def validate(processes):
    if not processes:
        raise ValueError("Give at least one process.")
    seen = set()
    for p in processes:
        if p.pid in (IDLE, CS) or p.pid in seen:
            raise ValueError(f"Process ID '{p.pid}' is reserved or repeated.")
        if p.arrival < 0 or p.burst <= 0:
            raise ValueError(f"{p.pid}: arrival must be >= 0 and burst > 0.")
        seen.add(p.pid)


def add_tick(timeline, label, time, level=None):
    """Record one time unit, merging it with the previous block if identical."""
    if timeline and timeline[-1][0] == label and timeline[-1][3] == level:
        name, start, _, lvl = timeline[-1]
        timeline[-1] = (name, start, time + 1, lvl)
    else:
        timeline.append((label, time, time + 1, level))


def compute_metrics(processes, timeline):
    """Work out all measurements from a timeline of (label, start, end, level)."""
    rows = []
    for p in processes:
        blocks = [b for b in timeline if b[0] == p.pid]
        first, completion = blocks[0][1], blocks[-1][2]
        turnaround = completion - p.arrival
        rows.append({
            "pid": p.pid, "arrival": p.arrival, "burst": p.burst,
            "completion": completion,
            "turnaround": turnaround,
            "waiting": turnaround - p.burst,
            "response": first - p.arrival,
        })

    n = len(rows)
    total_time = timeline[-1][2]
    switch_time = sum(e - s for name, s, e, _ in timeline if name == CS)
    switches = 0
    for prev, cur in zip(timeline, timeline[1:]):
        # A switch is a change straight from one process to another,
        # with or without a CS block in between.
        if cur[0] == CS:
            switches += 1
        elif prev[0] not in (CS, IDLE) and cur[0] not in (IDLE, prev[0]):
            switches += 1

    summary = {
        "avg_waiting": sum(r["waiting"] for r in rows) / n,
        "avg_turnaround": sum(r["turnaround"] for r in rows) / n,
        "avg_response": sum(r["response"] for r in rows) / n,
        "context_switches": switches,
        "switch_time": switch_time,
        "cpu_utilization": 100 * sum(p.burst for p in processes) / total_time,
        "throughput": n / total_time,
        "total_time": total_time,
    }
    return rows, summary


def gantt(timeline, width=80):
    """Text Gantt chart, wrapped so long runs stay readable."""
    lines, top, bottom = [], "|", ""
    for label, start, end, level in timeline:
        name = label if level is None else f"{label}(Q{level})"
        cell = name.center(max(len(name) + 2, (end - start) * 2))
        if len(top) + len(cell) + 1 > width and top != "|":
            lines += [top, bottom + str(start), ""]
            top, bottom = "|", ""
        bottom += str(start).ljust(len(cell) + 1)
        top += cell + "|"
    lines += [top, bottom + str(timeline[-1][2])]
    return "\n".join(lines)
