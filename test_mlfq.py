import unittest

from common import CS, IDLE, Process as P
from mlfq import mlfq


def blocks(timeline):
    return [(name, start, end) for name, start, end, _ in timeline]


class MLFQTests(unittest.TestCase):
    def test_single_process_moves_down_queues(self):
        t, rows, s = mlfq([P("A", 0, 7)], (2, 4, 8), switch_cost=3)
        self.assertEqual([(b[1], b[2], b[3]) for b in t],
                         [(0, 2, 0), (2, 6, 1), (6, 7, 2)])
        self.assertEqual(rows[0]["waiting"], 0)
        self.assertEqual(s["context_switches"], 0)

    def test_two_processes_without_switch_cost(self):
        t, rows, s = mlfq([P("A", 0, 5), P("B", 0, 3)], (2, 4))
        self.assertEqual(blocks(t), [("A", 0, 2), ("B", 2, 4),
                                     ("A", 4, 7), ("B", 7, 8)])
        self.assertEqual([r["waiting"] for r in rows], [2, 5])
        self.assertEqual(s["context_switches"], 3)

    def test_switch_cost_is_added(self):
        t, rows, s = mlfq([P("A", 0, 5), P("B", 0, 3)], (2, 4), switch_cost=1)
        self.assertEqual(blocks(t), [("A", 0, 2), (CS, 2, 3), ("B", 3, 5),
                                     (CS, 5, 6), ("A", 6, 9), (CS, 9, 10),
                                     ("B", 10, 11)])
        self.assertEqual([r["completion"] for r in rows], [9, 11])
        self.assertEqual((s["context_switches"], s["switch_time"]), (3, 3))
        self.assertAlmostEqual(s["cpu_utilization"], 100 * 8 / 11)

    def test_new_arrival_preempts_lower_queue(self):
        t, _, _ = mlfq([P("A", 0, 8), P("B", 3, 2)], (2, 4, 8))
        self.assertEqual(blocks(t)[:4], [("A", 0, 2), ("A", 2, 3),
                                         ("B", 3, 5), ("A", 5, 8)])
        # A had used 1 of its 4 units in Q1, so only 3 remain before demotion
        self.assertEqual(t[3][3], 1)

    def test_idle_gap_has_no_switch_cost(self):
        t, _, s = mlfq([P("A", 0, 1), P("B", 4, 1)], switch_cost=2)
        self.assertEqual(blocks(t), [("A", 0, 1), (IDLE, 1, 4), ("B", 4, 5)])
        self.assertEqual(s["context_switches"], 0)

    def test_one_queue_behaves_like_round_robin(self):
        t, _, _ = mlfq([P("A", 0, 4), P("B", 2, 2)], (2,))
        self.assertEqual(blocks(t), [("A", 0, 2), ("B", 2, 4), ("A", 4, 6)])

    def test_boost_returns_processes_to_top(self):
        t, _, _ = mlfq([P("A", 0, 10)], (2, 4, 8), boost=5)
        self.assertEqual([b[3] for b in t if b[1] == 5], [0])

    def test_large_switch_cost_still_finishes(self):
        procs = [P("A", 0, 6), P("B", 1, 4), P("C", 2, 3)]
        t, _, _ = mlfq(procs, (1, 2), switch_cost=5)
        for p in procs:
            self.assertEqual(sum(e - s for n, s, e, _ in t if n == p.pid), p.burst)

    def test_bad_input_rejected(self):
        for bad in ([], [P("A", 0, 0)], [P("A", -1, 2)],
                    [P("A", 0, 1), P("A", 1, 1)]):
            with self.assertRaises(ValueError):
                mlfq(bad)
        with self.assertRaises(ValueError):
            mlfq([P("A", 0, 1)], quanta=(0,))


if __name__ == "__main__":
    unittest.main()
