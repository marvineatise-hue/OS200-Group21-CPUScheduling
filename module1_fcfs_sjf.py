"""
MODULE 1 - CPU Scheduling: FCFS, SJF (non-preemptive) and SRTF (preemptive SJF)
Module owner: <Atise Marvin Elipklim> (<225IT02000158>)

Time is in whole units. Tie-breaking rules (stated so results are reproducible):
  FCFS : earliest arrival first, then order in the input file.
  SJF  : shortest burst first, then earliest arrival, then input order.
  SRTF : shortest remaining time first; on a tie the running process keeps
         the CPU (no needless switch), then earliest arrival, then input order.
CPU idle time is shown as 'IDLE' in the Gantt chart.
"""
import argparse
from dataclasses import dataclass

from process_loader import load_processes


@dataclass
class Result:
    algorithm: str
    gantt: list      # [(pid or 'IDLE', start, end), ...]
    metrics: dict    # pid -> {arrival, burst, start, completion, turnaround, waiting, response}
    log: list        # step-by-step text trace

    @property
    def total_time(self):
        return self.gantt[-1][2]

    def avg(self, key):
        return sum(m[key] for m in self.metrics.values()) / len(self.metrics)

    @property
    def cpu_utilization(self):
        busy = sum(e - s for p, s, e in self.gantt if p != "IDLE")
        return 100.0 * busy / self.total_time

    @property
    def throughput(self):
        return len(self.metrics) / self.total_time

    @property
    def context_switches(self):
        """Number of times the CPU changes from one process to a different one."""
        runs = [p for p, _, _ in self.gantt if p != "IDLE"]
        return sum(1 for a, b in zip(runs, runs[1:]) if a != b)


# ---------------------------------------------------------------- helpers
def _merge(timeline):
    """Merge consecutive equal entries [(pid, s, e)] into one block."""
    out = []
    for pid, s, e in timeline:
        if out and out[-1][0] == pid and out[-1][2] == s:
            out[-1] = (pid, out[-1][1], e)
        else:
            out.append((pid, s, e))
    return out


def _finish(name, procs, gantt):
    metrics = {}
    for p in procs:
        segs = [(s, e) for pid, s, e in gantt if pid == p.pid]
        start, completion = segs[0][0], segs[-1][1]
        tat = completion - p.arrival
        metrics[p.pid] = dict(arrival=p.arrival, burst=p.burst, start=start,
                              completion=completion, turnaround=tat,
                              waiting=tat - p.burst, response=start - p.arrival)
    return Result(name, gantt, metrics, _build_log(procs, gantt, metrics))


def _build_log(procs, gantt, metrics):
    ev = []  # (time, priority, text)
    for p in procs:
        ev.append((p.arrival, 1, f"t={p.arrival}: {p.pid} arrives (burst {p.burst})"))
    seen = set()
    for pid, s, e in gantt:
        if pid == "IDLE":
            ev.append((s, 2, f"t={s}: CPU idle until t={e} (no process ready)"))
            continue
        tag = "starts" if pid not in seen else "resumes"
        seen.add(pid)
        ev.append((s, 2, f"t={s}: {pid} {tag} running until t={e}"))
        if metrics[pid]["completion"] == e:
            ev.append((e, 0, f"t={e}: {pid} finishes "
                             f"(turnaround {metrics[pid]['turnaround']}, waiting {metrics[pid]['waiting']})"))
        else:
            ev.append((e, 0, f"t={e}: {pid} preempted (shorter remaining time arrived)"))
    return [t for _, _, t in sorted(ev, key=lambda x: (x[0], x[1]))]


# ---------------------------------------------------------------- algorithms
def fcfs(procs):
    order = sorted(range(len(procs)), key=lambda i: (procs[i].arrival, i))
    t, gantt = 0, []
    for i in order:
        p = procs[i]
        if t < p.arrival:
            gantt.append(("IDLE", t, p.arrival))
            t = p.arrival
        gantt.append((p.pid, t, t + p.burst))
        t += p.burst
    return _finish("FCFS", procs, gantt)


def sjf(procs):
    """Non-preemptive Shortest Job First."""
    left = list(range(len(procs)))
    t, gantt = 0, []
    while left:
        ready = [i for i in left if procs[i].arrival <= t]
        if not ready:
            nxt = min(procs[i].arrival for i in left)
            gantt.append(("IDLE", t, nxt))
            t = nxt
            continue
        i = min(ready, key=lambda k: (procs[k].burst, procs[k].arrival, k))
        gantt.append((procs[i].pid, t, t + procs[i].burst))
        t += procs[i].burst
        left.remove(i)
    return _finish("SJF", procs, gantt)


def srtf(procs):
    """Preemptive SJF = Shortest Remaining Time First (checked every time unit)."""
    rem = {i: p.burst for i, p in enumerate(procs)}
    t, current, timeline = 0, None, []
    while rem:
        ready = [i for i in rem if procs[i].arrival <= t]
        if not ready:
            nxt = min(procs[i].arrival for i in rem)
            timeline.append(("IDLE", t, nxt))
            t, current = nxt, None
            continue
        current = min(ready, key=lambda k: (rem[k], 0 if k == current else 1,
                                            procs[k].arrival, k))
        timeline.append((procs[current].pid, t, t + 1))
        t += 1
        rem[current] -= 1
        if rem[current] == 0:
            del rem[current]
            current = None
    return _finish("SRTF", procs, _merge(timeline))


ALGORITHMS = {"fcfs": fcfs, "sjf": sjf, "srtf": srtf}


def run_all(procs):
    """Run every Module 1 algorithm on the SAME input (used by the comparison table)."""
    return [fcfs(procs), sjf(procs), srtf(procs)]


def summary_rows(results):
    """One row per algorithm - hand this to the shared comparison table."""
    return [dict(algorithm=r.algorithm, avg_waiting=round(r.avg("waiting"), 2),
                 avg_turnaround=round(r.avg("turnaround"), 2),
                 avg_response=round(r.avg("response"), 2),
                 cpu_utilization=round(r.cpu_utilization, 1),
                 throughput=round(r.throughput, 3),
                 context_switches=r.context_switches) for r in results]


# ---------------------------------------------------------------- output
def gantt_text(r):
    """Text Gantt chart: blocks on top, time marks underneath."""
    top, bottom = "|", str(r.gantt[0][1])
    for pid, s, e in r.gantt:
        w = max(len(pid) + 2, min(e - s, 8) + 1)
        top += pid.center(w) + "|"
        bottom = bottom.ljust(len(top) - 1) + str(e)
    return top + "\n" + bottom


def print_result(r, show_log=True):
    print(f"\n=== {r.algorithm} ===")
    if show_log:
        print("Step by step:")
        for line in r.log:
            print("  " + line)
    print("Gantt chart:")
    print(gantt_text(r))
    print(f"\n{'PID':<6}{'Arr':>5}{'Burst':>7}{'Start':>7}{'Compl':>7}{'TAT':>6}{'Wait':>6}{'Resp':>6}")
    for pid, m in r.metrics.items():
        print(f"{pid:<6}{m['arrival']:>5}{m['burst']:>7}{m['start']:>7}{m['completion']:>7}"
              f"{m['turnaround']:>6}{m['waiting']:>6}{m['response']:>6}")
    print(f"Average waiting = {r.avg('waiting'):.2f} | average turnaround = {r.avg('turnaround'):.2f} "
          f"| average response = {r.avg('response'):.2f}")
    print(f"CPU utilization = {r.cpu_utilization:.1f}% | throughput = {r.throughput:.3f} proc/unit "
          f"| context switches = {r.context_switches}")


def print_comparison(results):
    rows = summary_rows(results)
    print("\n=== COMPARISON (same input) ===")
    print(f"{'Algorithm':<11}{'AvgWait':>9}{'AvgTAT':>9}{'AvgResp':>9}{'CPU%':>8}{'Thru':>8}{'CtxSw':>7}")
    for x in rows:
        print(f"{x['algorithm']:<11}{x['avg_waiting']:>9}{x['avg_turnaround']:>9}{x['avg_response']:>9}"
              f"{x['cpu_utilization']:>8}{x['throughput']:>8}{x['context_switches']:>7}")
    best = min(rows, key=lambda x: x["avg_waiting"])
    print(f"Lowest average waiting time: {best['algorithm']}")


def plot_gantt(results, save=None, show=True):
    """Matplotlib Gantt chart, one row per algorithm, same time axis."""
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    pids = sorted({p for r in results for p, _, _ in r.gantt if p != "IDLE"})
    cmap = plt.get_cmap("tab20")
    color = {p: cmap(i % 20) for i, p in enumerate(pids)}
    color["IDLE"] = "#dddddd"
    fig, axes = plt.subplots(len(results), 1, figsize=(11, 2.0 * len(results) + 1), sharex=True)
    if len(results) == 1:
        axes = [axes]
    for ax, r in zip(axes, results):
        for pid, s, e in r.gantt:
            ax.barh(0, e - s, left=s, color=color[pid], edgecolor="black")
            ax.text((s + e) / 2, 0, pid, ha="center", va="center", fontsize=9)
        ax.set_yticks([])
        ax.set_ylabel(r.algorithm, rotation=0, labelpad=30, va="center")
        ax.set_xticks(sorted({s for _, s, _ in r.gantt} | {r.total_time}))
        ax.set_title(f"avg wait {r.avg('waiting'):.2f} | avg TAT {r.avg('turnaround'):.2f}",
                     fontsize=9, loc="right")
    axes[-1].set_xlabel("Time")
    fig.suptitle("Module 1 - FCFS vs SJF vs SRTF")
    fig.tight_layout()
    if save:
        fig.savefig(save, dpi=150)
    if show:
        plt.show()


# ---------------------------------------------------------------- CLI
def apply_overrides(procs, overrides):
    """--set P2.burst=10  (LIVE CHANGE of a parameter without editing the file)."""
    for o in overrides or []:
        try:
            target, value = o.split("=")
            pid, field = target.split(".")
            p = next(x for x in procs if x.pid == pid)
            if field not in ("burst", "arrival"):
                raise ValueError
            setattr(p, field, int(value))
            if p.burst <= 0 or p.arrival < 0:
                raise ValueError
        except (ValueError, StopIteration):
            raise SystemExit(f"Bad --set '{o}'. Use PID.burst=N or PID.arrival=N (e.g. P2.burst=10)")
    return procs


def main(argv=None):
    ap = argparse.ArgumentParser(description="Module 1: FCFS / SJF / SRTF simulator")
    ap.add_argument("--file", required=True, help="CSV or JSON process list")
    ap.add_argument("--algo", default="all", choices=["all", *ALGORITHMS])
    ap.add_argument("--set", action="append", metavar="PID.field=N",
                    help="override a value, e.g. --set P2.burst=10 (repeatable)")
    ap.add_argument("--plot", action="store_true", help="show Gantt chart window")
    ap.add_argument("--save", help="save Gantt chart image to this path")
    ap.add_argument("--no-log", action="store_true", help="hide step-by-step trace")
    a = ap.parse_args(argv)

    procs = apply_overrides(load_processes(a.file), a.set)
    results = run_all(procs) if a.algo == "all" else [ALGORITHMS[a.algo](procs)]
    for r in results:
        print_result(r, show_log=not a.no_log)
    if len(results) > 1:
        print_comparison(results)
    if a.plot or a.save:
        plot_gantt(results, save=a.save, show=a.plot)


if __name__ == "__main__":
    main()
