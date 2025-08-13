import unittest

from custom_heap import CustomHeap, DaryHeap, MutablePriorityQueue


class TestCustomHeap(unittest.TestCase):
    def test_min_heap_numbers(self):
        h = CustomHeap([5, 3, 8, 1])
        self.assertEqual([h.pop(), h.pop(), h.pop(), h.pop()], [1, 3, 5, 8])
        with self.assertRaises(IndexError):
            h.pop()

    def test_max_heap_numbers(self):
        h = CustomHeap([5, 3, 8, 1], reverse=True)
        self.assertEqual([h.pop(), h.pop(), h.pop(), h.pop()], [8, 5, 3, 1])

    def test_key_function(self):
        items = ["bbb", "a", "cc", "dddd"]
        h = CustomHeap(items, key=len)
        self.assertEqual([h.pop(), h.pop(), h.pop(), h.pop()], ["a", "cc", "bbb", "dddd"])

    def test_comparator(self):
        # comparator: shortest length first; tie-break lexicographically reverse
        def cmp(a: str, b: str) -> int:
            if len(a) != len(b):
                return -1 if len(a) < len(b) else 1
            # reverse lexicographic for ties
            if a == b:
                return 0
            return -1 if a > b else 1

        items = ["bb", "aa", "c", "b", "dddd", "cccc"]
        h = CustomHeap(items, cmp=cmp)
        out = [h.pop() for _ in range(len(items))]
        self.assertEqual(out, ["c", "b", "bb", "aa", "dddd", "cccc"])  # reverse lexicographic for ties across equal lengths

    def test_stability(self):
        pairs = [("a", 1), ("b", 1), ("c", 1)]
        h = CustomHeap(pairs, key=lambda p: p[1], stable=True)
        out = [h.pop() for _ in range(len(pairs))]
        self.assertEqual(out, pairs)


class TestDaryHeap(unittest.TestCase):
    def test_ternary_heap(self):
        h = DaryHeap(d=3)
        for x in [7, 2, 9, 1, 5, 3, 8, 6, 4]:
            h.push(x)
        out = [h.pop() for _ in range(9)]
        self.assertEqual(out, [1, 2, 3, 4, 5, 6, 7, 8, 9])

    def test_dary_reverse_key(self):
        items = ["bbb", "a", "cc", "dddd"]
        h = DaryHeap(d=4, key=len, reverse=True)
        for s in items:
            h.push(s)
        out = [h.pop() for _ in range(len(items))]
        self.assertEqual(out, ["dddd", "bbb", "cc", "a"])


class TestMutablePriorityQueue(unittest.TestCase):
    def test_basic_push_pop(self):
        pq = MutablePriorityQueue()
        pq.push("task1", 5)
        pq.push("task2", 1)
        pq.push("task3", 3)
        self.assertEqual(pq.peek()[0], "task2")
        self.assertEqual(pq.pop()[0], "task2")
        self.assertEqual(pq.pop()[0], "task3")
        self.assertEqual(pq.pop()[0], "task1")
        with self.assertRaises(IndexError):
            pq.pop()

    def test_update_priority(self):
        pq = MutablePriorityQueue()
        pq.push("a", 10)
        pq.push("b", 5)
        pq.push("c", 7)
        pq.update("a", 1)
        self.assertEqual(pq.pop()[0], "a")
        pq.update("b", 100)
        self.assertEqual(pq.pop()[0], "c")
        self.assertEqual(pq.pop()[0], "b")

    def test_remove(self):
        pq = MutablePriorityQueue()
        pq.push("x", 2)
        pq.push("y", 1)
        pq.remove("y")
        self.assertEqual(pq.pop()[0], "x")
        with self.assertRaises(IndexError):
            pq.pop()

    def test_reverse(self):
        pq = MutablePriorityQueue(reverse=True)
        pq.push("a", 1)
        pq.push("b", 2)
        pq.push("c", 3)
        # max-heap semantics
        self.assertEqual([pq.pop()[0], pq.pop()[0], pq.pop()[0]], ["c", "b", "a"])


if __name__ == "__main__":
    unittest.main()