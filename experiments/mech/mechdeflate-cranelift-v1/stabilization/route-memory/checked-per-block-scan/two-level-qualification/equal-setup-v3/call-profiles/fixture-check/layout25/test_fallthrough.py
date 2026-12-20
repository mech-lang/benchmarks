"""Control-flow tests independent of the workload and instruction addresses."""
import unittest
import fallthrough as ft


class FallthroughTests(unittest.TestCase):
    def test_exit_shared_with_preheader(self):
        # Two entries join at the loop exit. A separate block enters the
        # loop. Its jump-only backedge is threaded by the profile.
        layout = dict(order=[0, 4, 8, 12, 16, 24, 28], literal_offset=32, thread_jumps=True)
        code = {0: (12, 4), 4: (), 8: (), 12: None, 16: None, 20: (4, 24),
                24: (16,), 28: ()}
        edges = ft.graph(code, layout)
        new, moves = ft.improve(layout, edges)
        self.assertEqual(moves, [dict(chain=[12, 16], before=4)])
        self.assertEqual([i for i in new['order'] if i in edges], [0, 12, 16, 4, 8, 28])
        self.assertEqual(ft.graph(code, new), edges)
        self.assertEqual(ft.improve(new, edges), (new, []))
        self.assertEqual(layout['order'], [0, 4, 8, 12, 16, 24, 28])

    def test_exit_jump_is_threaded_too(self):
        layout = dict(order=[0, 4, 8, 12, 16, 24, 28], literal_offset=32, thread_jumps=True)
        code = {0: (12, 4), 4: (8,), 8: (), 12: None, 16: None, 20: (4, 24),
                24: (16,), 28: ()}
        edges = ft.graph(code, layout)
        new, moves = ft.improve(layout, edges)
        self.assertEqual(moves, [dict(chain=[12, 16], before=8)])
        self.assertEqual([i for i in new['order'] if i in edges], [0, 12, 16, 8, 28])
        self.assertEqual(ft.graph(code, new), edges)

    def test_zero_gain_and_entry_stay_in_place(self):
        layout = dict(order=[0, 4, 8, 12])
        edges = {0: (4,), 4: (), 8: (4, 8), 12: ()}
        self.assertEqual(ft.improve(layout, edges), (layout, []))
        edges = {0: (4,), 4: (), 8: (0, 8), 12: ()}
        self.assertEqual(ft.improve(layout, edges), (layout, []))

    def test_mismatched_layout_is_rejected(self):
        code = {0: (4, 8), 4: (), 8: ()}
        for order in [[0, 4], [0, 4, 4, 8], [4, 0, 8], [0, 4, 12]]:
            with self.assertRaises(ValueError):
                ft.graph(code, dict(order=order, literal_offset=12))

    def test_cycle_is_preserved(self):
        code = {0: (4,), 4: (8,), 8: (4,)}
        layout = dict(order=[0, 4, 8], literal_offset=12, thread_jumps=True)
        self.assertEqual(ft.graph(code, layout), code)
        self.assertEqual(ft.improve(layout, code), (layout, []))

    def test_multiple_predecessors_and_disconnected_region(self):
        layout = dict(order=[0, 4, 8, 12, 16, 20])
        edges = {0: (4, 12), 4: (8,), 8: (), 12: (4, 16), 16: (16, 4), 20: ()}
        new, moves = ft.improve(layout, edges)
        self.assertEqual(len(moves), 1)
        self.assertEqual(new['order'], [0, 12, 16, 4, 8, 20])
        self.assertEqual(ft.extra_jumps(new['order'], edges), 0)


if __name__ == '__main__':
    unittest.main()
