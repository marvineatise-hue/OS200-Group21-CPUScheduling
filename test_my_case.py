import unittest

from common import Process
from mlfq import mlfq


class MyCaseTest(unittest.TestCase):
    def test_two_processes_arrive_together(self):
        processes = [Process("A", 0, 3), Process("B", 0, 2)]
        timeline, rows, summary = mlfq(processes, (2, 4, 8), switch_cost=1)
        self.assertEqual([r["completion"] for r in rows], [7, 5])
        self.assertEqual([r["waiting"] for r in rows], [4, 3])
        self.assertEqual(summary["context_switches"], 2)

    def test_single_queue_acts_like_round_robin(self):
        processes = [Process("A", 0, 3), Process("B", 0, 3)]
        timeline, rows, summary = mlfq(processes, (1,), switch_cost=0)
        self.assertEqual([r["completion"] for r in rows], [5, 6])
        self.assertEqual(summary["context_switches"], 5)


if __name__ == "__main__":
    unittest.main()
