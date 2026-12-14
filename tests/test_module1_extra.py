"""Extra unit tests for Module 1: SJF idle gap and SRTF on the convoy input.
Module owner: <Atise Marvin Elipklim> (<225IT02000158>)
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from process_loader import Process, load_processes   # noqa: E402
from module1_fcfs_sjf import sjf, srtf                # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


class TestExtra(unittest.TestCase):
    def test_sjf_idle_gap(self):
        r = sjf([Process("A", 0, 2), Process("B", 5, 3)])
        self.assertEqual(r.gantt, [("A", 0, 2), ("IDLE", 2, 5), ("B", 5, 8)])

    def test_srtf_convoy_hand_worked(self):
        # P1 0/24, P2 1/3, P3 2/3, P4 3/2, P5 4/5
        # P1 runs 0-1, then P2 1-4, P4 4-6, P3 6-9, P5 9-14, P1 finishes 14-37
        r = srtf(load_processes(os.path.join(DATA, "test3_convoy.json")))
        self.assertEqual(r.gantt, [("P1", 0, 1), ("P2", 1, 4), ("P4", 4, 6),
                                   ("P3", 6, 9), ("P5", 9, 14), ("P1", 14, 37)])
        waits = [r.metrics[p]["waiting"] for p in ("P1", "P2", "P3", "P4", "P5")]
        self.assertEqual(waits, [13, 0, 4, 1, 5])
        self.assertAlmostEqual(r.avg("waiting"), 4.6)   # 23/5


if __name__ == "__main__":
    unittest.main()