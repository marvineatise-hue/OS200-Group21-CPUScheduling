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


if __name__ == "__main__":
    unittest.main()