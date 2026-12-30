"""آزمون‌های ساده برای بررسی حرکت خودکار و منطق مسیر‌یابی بازی SNAKE."""

import random
import unittest

from snake import COLS, ROWS, SnakeGame


def make_game(seed: int = 7) -> SnakeGame:
    """یک نمونه سبک از بازی بدون باز کردن پنجره گرافیکی می‌سازد."""
    game = SnakeGame.__new__(SnakeGame)
    game.rng = random.Random(seed)
    game.state = "PLAYING"
    game.mode = "CLASSIC"
    game.auto_play = True
    game.snake = [(COLS // 2 - i, ROWS // 2) for i in range(4)]
    game.direction = (1, 0)
    game.next_direction = (1, 0)
    game.turn_locked = False
    game.grow_pending = 0
    game.apples = 0
    game.score = 0
    game.apples_since_bonus = 0
    game.bonus_pos = None
    game.bonus_time = 0.0
    game.food = None
    game.food = game.random_free_cell()
    game.auto_path = []
    game.auto_target = "FOOD"
    game.auto_strategy = "SEEK FOOD"
    game.message = ""
    game.message_timer = 0.0
    game.new_record = False
    game.particles = []
    game.sound_on = False
    game.play_sound = lambda _effect: None
    game.add_particles = lambda *_args, **_kwargs: None

    def finish(reason: str, won: bool = False) -> None:
        """وضعیت پایان بازی را برای آزمون ثبت می‌کند."""
        game.state = "WON" if won else "GAME_OVER"
        game.message = reason

    game.finish = finish
    return game


class AutomaticControlTests(unittest.TestCase):
    """رفتار مسیر‌یابی و تعویض کنترل دستی/خودکار را بررسی می‌کند."""

    def test_finds_a_path_to_food_without_reversing(self) -> None:
        game = make_game()
        head_x, head_y = game.snake[0]
        game.food = (head_x + 8, head_y - 4)
        game.auto_drive()
        self.assertTrue(game.auto_path)
        self.assertEqual(game.auto_target, "FOOD")
        self.assertNotEqual(game.next_direction, (-game.direction[0], -game.direction[1]))
        self.assertEqual(game.auto_path[-1], game.food)

    def test_prioritizes_reachable_timed_bonus(self) -> None:
        game = make_game()
        head_x, head_y = game.snake[0]
        game.bonus_pos = (head_x + 4, head_y + 2)
        game.bonus_time = 7.0
        game.food = (head_x + 8, head_y)
        game.auto_drive()
        self.assertEqual(game.auto_target, "BONUS")
        self.assertEqual(game.auto_path[-1], game.bonus_pos)

    def test_manual_input_disables_automatic_control(self) -> None:
        game = make_game()
        game.turn_locked = True
        game.try_turn((0, -1))
        self.assertFalse(game.auto_play)
        self.assertEqual(game.next_direction, (0, -1))

    def test_automatic_control_survives_long_deterministic_run(self) -> None:
        game = make_game(seed=12)
        moves = 0
        while game.state == "PLAYING" and moves < 600:
            game.auto_drive()
            game.advance_snake()
            moves += 1
        self.assertEqual(game.state, "PLAYING")
        self.assertGreater(game.apples, 10)
        self.assertGreaterEqual(len(game.snake), 14)


if __name__ == "__main__":
    unittest.main(verbosity=2)
