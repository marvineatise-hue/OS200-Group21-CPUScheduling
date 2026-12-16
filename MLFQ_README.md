# Member 3: MLFQ and Context-Switch Cost

Python 3.8+, no extra packages.

    python run_mlfq.py                                   # built-in sample
    python run_mlfq.py --file processes.csv --cs 2       # your own processes
    python run_mlfq.py --quanta 4,8,16 --boost 20        # change settings
    python -m unittest -v                                # tests

## Rules
1. New processes enter Q0, the highest-priority queue.
2. The CPU serves the highest non-empty queue, round robin within it.
3. Using a full quantum moves a process down one queue.
4. A higher-queue arrival preempts a lower one. The preempted process returns
   to the front of its queue and keeps its used quantum.
5. Optional priority boost moves every process back to Q0 to limit starvation.

## Context-switch cost (team must agree on this)
- Charged when the CPU changes directly from one process to another.
- Not charged for the first dispatch, after idle time, or when the same
  process continues.
- Once a switch starts, the chosen process runs at least 1 time unit.

## Measurements
- Turnaround = completion - arrival
- Waiting = turnaround - burst (includes time lost to switches)
- Response = first time on the CPU - arrival
- CPU utilization = total burst / total time, counted from time 0
- Throughput = processes / total time

## Using it in the combined simulator
    from common import Process, gantt
    from mlfq import mlfq
    timeline, rows, summary = mlfq(processes, quanta=(2, 4, 8), switch_cost=1)

A timeline is a list of (label, start, end, queue_level). Other algorithms can
return the same shape (queue_level = None) and reuse compute_metrics() and
gantt() for their charts and the comparison table.

## Limits
Times are whole numbers. There is no I/O blocking, so processes are CPU-only.


## Example runs

    python run_mlfq.py --file processes_large.csv
    python run_mlfq.py --file processes_large.csv --cs 0
    python compare.py --file processes_large.csv --cs 1

With six processes and switch cost 1, the average waiting time is 23.67.
With switch cost 0 it is 14.33, so switching costs about 9 extra time units
of waiting per process on this input.
