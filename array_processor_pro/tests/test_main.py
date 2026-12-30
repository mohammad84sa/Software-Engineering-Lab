import unittest

from main import generate_array, sliding_averages


class ArrayProcessorTests(unittest.TestCase):
    def test_creates_exactly_100_values(self):
        self.assertEqual(len(generate_array()), 100)

    def test_generated_values_are_inclusive_range(self):
        values = generate_array()
        self.assertTrue(all(1 <= value <= 100 for value in values))

    def test_sliding_windows_overlap(self):
        self.assertEqual(sliding_averages([10, 20, 30, 40]), [20.0, 30.0])

    def test_exactly_one_window(self):
        self.assertEqual(sliding_averages([3, 6, 9]), [6.0])

    def test_less_than_window_returns_empty(self):
        self.assertEqual(sliding_averages([5, 8]), [])

    def test_seed_reproduces_array(self):
        self.assertEqual(generate_array(seed=123), generate_array(seed=123))

    def test_invalid_window_is_rejected(self):
        with self.assertRaises(ValueError):
            sliding_averages([1, 2, 3], 0)

    def test_invalid_range_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_array(minimum=20, maximum=10)


if __name__ == "__main__":
    unittest.main()
