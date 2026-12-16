"""Unit tests for Module 1 (FCFS, SJF, SRTF). Run:  python -m unittest discover -s tests -v
Module owner: <Atise Marvin Elipklim> (<225IT02000158>)
Expected values are worked BY HAND (classic textbook example: P1 0/8, P2 1/4, P3 2/9, P4 3/5).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from process_loader import Process, load_processes          # noqa: E402
from module1_fcfs_sjf import fcfs, sjf, srtf, run_all        # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def classic():
    return [Process("P1", 0, 8), Process("P2", 1, 4), Process("P3", 2, 9), Process("P4", 3, 5)]


class TestFCFS(unittest.TestCase):
    def test_classic(self):
        r = fcfs(classic())
        self.assertEqual(r.gantt, [("P1", 0, 8), ("P2", 8, 12), ("P3", 12, 21), ("P4", 21, 26)])
        self.assertEqual([r.metrics[p]["waiting"] for p in ("P1", "P2", "P3", "P4")], [0, 7, 10, 18])
        self.assertAlmostEqual(r.avg("waiting"), 8.75)        # 35/4
        self.assertAlmostEqual(r.avg("turnaround"), 15.25)    # (8+11+19+23)/4

    def test_idle_gap(self):
        r = fcfs([Process("A", 0, 2), Process("B", 5, 3)])
        self.assertEqual(r.gantt, [("A", 0, 2), ("IDLE", 2, 5), ("B", 5, 8)])
        self.assertAlmostEqual(r.cpu_utilization, 62.5)       # 5 busy / 8

    def test_starts_with_idle(self):
        r = fcfs([Process("A", 3, 2)])
        self.assertEqual(r.gantt, [("IDLE", 0, 3), ("A", 3, 5)])
        self.assertEqual(r.metrics["A"]["waiting"], 0)


class TestSJF(unittest.TestCase):
    def test_classic(self):
        r = sjf(classic())
        self.assertEqual(r.gantt, [("P1", 0, 8), ("P2", 8, 12), ("P4", 12, 17), ("P3", 17, 26)])
        self.assertEqual([r.metrics[p]["waiting"] for p in ("P1", "P2", "P3", "P4")], [0, 7, 15, 9])
        self.assertAlmostEqual(r.avg("waiting"), 7.75)        # 31/4

    def test_tie_on_burst_uses_arrival(self):
        r = sjf([Process("A", 0, 5), Process("B", 2, 3), Process("C", 1, 3)])
        self.assertEqual([g[0] for g in r.gantt], ["A", "C", "B"])   # C arrived before B


class TestSRTF(unittest.TestCase):
    def test_classic(self):
        r = srtf(classic())
        self.assertEqual(r.gantt, [("P1", 0, 1), ("P2", 1, 5), ("P4", 5, 10),
                                   ("P1", 10, 17), ("P3", 17, 26)])
        self.assertEqual([r.metrics[p]["waiting"] for p in ("P1", "P2", "P3", "P4")], [9, 0, 15, 2])
        self.assertAlmostEqual(r.avg("waiting"), 6.5)         # 26/4
        self.assertAlmostEqual(r.avg("turnaround"), 13.0)     # (17+4+24+7)/4
        self.assertEqual(r.metrics["P2"]["response"], 0)

    def test_tie_keeps_running_process(self):
        # B arrives with remaining time equal to A's remaining time -> A must not be preempted
        r = srtf([Process("A", 0, 4), Process("B", 2, 2)])
        self.assertEqual(r.gantt, [("A", 0, 4), ("B", 4, 6)])

    def test_idle_gap(self):
        r = srtf([Process("A", 0, 2), Process("B", 5, 3)])
        self.assertEqual(r.gantt, [("A", 0, 2), ("IDLE", 2, 5), ("B", 5, 8)])


class TestProperties(unittest.TestCase):
    def test_srtf_never_worse_waiting_than_sjf_and_fcfs(self):
        for name in ("test1_classic.csv", "test2_edge_idle_ties.csv", "test3_convoy.json"):
            procs = load_processes(os.path.join(DATA, name))
            f, j, s = run_all(procs)
            self.assertLessEqual(s.avg("waiting"), j.avg("waiting") + 1e-9, name)
            self.assertLessEqual(s.avg("waiting"), f.avg("waiting") + 1e-9, name)

    def test_every_process_gets_exactly_its_burst(self):
        procs = load_processes(os.path.join(DATA, "test3_convoy.json"))
        for r in run_all(procs):
            for p in procs:
                ran = sum(e - s for pid, s, e in r.gantt if pid == p.pid)
                self.assertEqual(ran, p.burst, f"{r.algorithm} {p.pid}")
                m = r.metrics[p.pid]
                self.assertEqual(m["turnaround"], m["waiting"] + p.burst)

    def test_edge_file_hand_worked(self):
        r = srtf(load_processes(os.path.join(DATA, "test2_edge_idle_ties.csv")))
        # hand worked: P1 0-1, P3 1-2, P1 2-4, P2 4-7, idle 7-20, P6 20-21, P4 21-23, P5 23-25
        self.assertEqual(r.gantt, [("P1", 0, 1), ("P3", 1, 2), ("P1", 2, 4), ("P2", 4, 7),
                                   ("IDLE", 7, 20), ("P6", 20, 21), ("P4", 21, 23), ("P5", 23, 25)])
        self.assertAlmostEqual(r.avg("waiting"), 8 / 6)       # 1+3+0+1+3+0 = 8


class TestLoader(unittest.TestCase):
    def test_rejects_bad_input(self):
        from process_loader import _build
        with self.assertRaises(ValueError):
            _build([{"pid": "A", "arrival": 0, "burst": 0}], "x")          # zero burst
        with self.assertRaises(ValueError):
            _build([{"pid": "A", "arrival": 0, "burst": 1},
                    {"pid": "A", "arrival": 1, "burst": 1}], "x")          # duplicate pid


if __name__ == "__main__":
    unittest.main()
