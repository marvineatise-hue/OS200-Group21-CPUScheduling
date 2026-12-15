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
