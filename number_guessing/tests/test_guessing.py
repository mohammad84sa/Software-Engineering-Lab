import unittest
import random

from guessing import LEVELS, GuessingGame


class NumberGuessTests(unittest.TestCase):
    def test_exact_difficulty_settings(self):
        self.assertEqual([(level.upper, level.attempts) for level in LEVELS.values()],
                         [(20, 7), (50, 6), (100, 5)])

    def test_low_and_high_hints_and_remaining(self):
        g = GuessingGame(LEVELS["medium"], target=25)
        first = g.guess(10)
        second = g.guess(40)
        self.assertEqual((first.outcome, first.remaining), ("low", 5))
        self.assertEqual((second.outcome, second.remaining), ("high", 4))

    def test_correct_guess_ends_game(self):
        g = GuessingGame(LEVELS["easy"], target=15)
        result = g.guess(15)
        self.assertEqual(result.outcome, "correct")
        self.assertEqual(g.state, "won")
        self.assertEqual(g.target, 15)
        self.assertEqual(g.remaining, 6)

    def test_hard_loses_after_exactly_five_guesses(self):
        g = GuessingGame(LEVELS["hard"], target=100)
        for value in (1, 2, 3, 4, 5):
            g.guess(value)
        self.assertEqual((g.state, g.remaining, g.target), ("lost", 0, 100))

    def test_correct_last_guess_is_win(self):
        g = GuessingGame(LEVELS["hard"], target=100)
        for value in (1, 2, 3, 4):
            g.guess(value)
        g.guess(100)
        self.assertEqual((g.state, g.remaining), ("won", 0))

    def test_invalid_inputs_do_not_consume_attempt(self):
        g = GuessingGame(LEVELS["easy"], target=7)
        for value in (0, 21, "7", 7.5, True):
            with self.assertRaises(ValueError):
                g.guess(value)
        self.assertEqual(g.remaining, 7)
        self.assertEqual(g.history, [])

    def test_no_guesses_after_end(self):
        g = GuessingGame(LEVELS["easy"], target=1)
        g.guess(1)
        with self.assertRaises(RuntimeError):
            g.guess(2)

    def test_target_hidden_while_playing(self):
        g = GuessingGame(LEVELS["easy"], target=1)
        with self.assertRaises(RuntimeError):
            _ = g.target

    def test_new_round_resets_attempts(self):
        previous = GuessingGame(LEVELS["medium"], target=20)
        previous.guess(20)
        current = GuessingGame(LEVELS["medium"], target=30)
        self.assertEqual(current.remaining, 6)
        self.assertEqual(current.state, "playing")
        self.assertEqual(current.history, [])

    def test_random_target_in_correct_range(self):
        for level in LEVELS.values():
            for seed in range(10):
                g = GuessingGame(level, rng=random.Random(seed))
                self.assertTrue(1 <= g._target <= level.upper)


if __name__ == "__main__":
    unittest.main()
