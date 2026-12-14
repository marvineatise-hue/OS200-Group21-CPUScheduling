"""Shared input loader (CSV or JSON). Shared work: agree with teammates who commits it.
Module 1 owner: <Atise Marvin Elipklim> (<225IT02000158>)
"""
import csv
import json
from dataclasses import dataclass


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0   # used by Module 2 (Priority); ignored by Module 1


def _build(rows, source):
    procs, seen = [], set()
    for i, r in enumerate(rows, start=1):
        try:
            p = Process(str(r["pid"]).strip(), int(r["arrival"]), int(r["burst"]),
                        int(r.get("priority", 0) or 0))
        except (KeyError, ValueError, TypeError) as e:
            raise ValueError(f"{source}: bad row {i}: {r} ({e})")
        if p.pid in seen:
            raise ValueError(f"{source}: duplicate pid {p.pid}")
        if p.arrival < 0 or p.burst <= 0:
            raise ValueError(f"{source}: {p.pid} needs arrival >= 0 and burst > 0")
        seen.add(p.pid)
        procs.append(p)
    if not procs:
        raise ValueError(f"{source}: no processes found")
    return procs


def load_processes(path):
    """CSV columns: pid,arrival,burst[,priority]  |  JSON: list of such objects."""
    if path.lower().endswith(".json"):
        with open(path) as f:
            data = json.load(f)
        rows = data["processes"] if isinstance(data, dict) else data
    else:
        with open(path, newline="") as f:
            rows = list(csv.DictReader(f))
    return _build(rows, path)
