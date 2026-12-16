import pytest
from rr_priority import Process, round_robin, priority_aging, metrics


def sample():
    return [Process("P1", 0, 5), Process("P2", 1, 3), Process("P3", 2, 1)]


def test_round_robin_hand_worked_example():
    gantt, fin = round_robin(sample(), quantum=2)
    assert gantt == [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5),
                     ("P1", 5, 7), ("P2", 7, 8), ("P1", 8, 9)]
    m = metrics(fin, gantt)
    by = {r["pid"]: r for r in m["per_process"]}
    assert by["P1"]["completion"] == 9
    assert by["P2"]["completion"] == 8
    assert by["P3"]["completion"] == 5
    assert [by[p]["waiting"] for p in ("P1", "P2", "P3")] == [4, 4, 2]
    assert m["avg_waiting"] == pytest.approx(10 / 3)


def test_round_robin_quantum_larger_than_bursts_is_fcfs():
    gantt, _ = round_robin(sample(), quantum=100)
    assert [g[0] for g in gantt] == ["P1", "P2", "P3"]


def test_round_robin_idle_gap():
    gantt, _ = round_robin([Process("A", 0, 2), Process("B", 10, 2)], quantum=3)
    assert gantt == [("A", 0, 2), ("B", 10, 12)]


def test_round_robin_rejects_bad_quantum():
    with pytest.raises(ValueError):
        round_robin(sample(), 0)


def test_priority_basic_order_without_aging():
    procs = [Process("A", 0, 3, 3), Process("B", 0, 2, 1), Process("C", 0, 1, 2)]
    gantt, _ = priority_aging(procs, aging_interval=0)
    assert [g[0] for g in gantt] == ["B", "C", "A"]


def test_priority_preempts_on_higher_priority_arrival():
    procs = [Process("Low", 0, 4, 5), Process("High", 2, 2, 1)]
    gantt, _ = priority_aging(procs, aging_interval=0)
    assert gantt == [("Low", 0, 2), ("High", 2, 4), ("Low", 4, 6)]


def test_aging_prevents_starvation():
    def workload():
        return [Process("Low", 0, 3, 3)] + [Process(f"H{k}", k * 3, 3, 1) for k in range(6)]

    _, no_age = priority_aging(workload(), aging_interval=0)
    _, aged = priority_aging(workload(), aging_interval=2)
    low_no = next(p for p in no_age if p.pid == "Low").completion
    low_aged = next(p for p in aged if p.pid == "Low").completion
    assert low_aged < low_no


def test_inputs_are_not_mutated():
    procs = sample()
    round_robin(procs, 2)
    priority_aging(procs, 2)
    assert all(p.remaining == p.burst and p.completion == -1 for p in procs)
