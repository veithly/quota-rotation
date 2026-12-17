import itertools
import random
import unittest
from collections import Counter

from quota_rotation import rotation


class RotationTests(unittest.TestCase):
    def check(self, rows, slots):
        expected = [Counter(row) for row in rows]
        observed = [Counter() for _ in rows]
        runs = rotation(rows, slots)
        self.assertEqual(sum(n for n, _ in runs), slots)
        for n, assignment in runs:
            self.assertGreater(n, 0)
            self.assertEqual(len(assignment), len(rows))
            self.assertEqual(len(set(assignment)), len(rows))
            for row, assigned in zip(observed, assignment):
                row[assigned] += n
        self.assertEqual(observed, expected)
        self.assertEqual(rows, expected)
        self.assertEqual(rotation(iter(rows), slots), runs)
        return runs

    def test_example(self):
        self.check([{'blue': 3, 'red': 1}, {'red': 3, 'green': 1}], 4)
        self.check([{None: 3, 'red': 0}, {('station', 1): 3}], 3)
        self.assertEqual(self.check([], 3), [(3, ())])

    def test_large_counts(self):
        z = 10**100
        self.assertEqual(len(self.check([{1:z, 2:z}, {1:z, 2:z}], 2*z)), 2)

    def test_errors(self):
        for rows, n in [([], 0), ([], True), ([{}], 1), ([{0: 1.0}], 1),
                        ([{0: 1}, {0: 1}], 1), ([{1: -1, 2: 3}], 2),
                        ([{1: True}], 1), ([{1: 20}], 2)]:
            with self.assertRaises(ValueError):
                rotation(rows, n)
        with self.assertRaises(TypeError):
            rotation([[3]], 3)

    def test_exhaustive(self):
        values = [dict(enumerate(row)) for row in itertools.product(range(5), repeat=3)
                  if sum(row) == 4]
        for left, right in itertools.product(values, repeat=2):
            if all(left[j] + right[j] <= 4 for j in range(3)):
                self.check([left, right], 4)
            else:
                with self.assertRaises(ValueError):
                    rotation([left, right], 4)

    def test_random_reconstruction(self):
        gen = random.Random(739)
        for _ in range(300):
            stations = gen.randint(1, 15)
            workers = gen.randint(1, stations)
            slots = gen.randint(1, 28)
            rows = [Counter() for _ in range(workers)]
            for _ in range(slots):
                for row, station in zip(rows, gen.sample(range(stations), workers)):
                    row[station] += 1
            self.check(rows, slots)


if __name__ == '__main__':
    unittest.main()
