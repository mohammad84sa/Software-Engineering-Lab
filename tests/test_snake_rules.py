"""Exercise the original game logic without opening a Tk window."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "SNAKE_Python_exercise_03"))
from test_snake import make_game
from snake import COLS


class GameRules(unittest.TestCase):
    def setUp(self):
        self.game = make_game()
        self.game.food = (0, 0)

    def test_apple_adds_ten_points_and_one_cell(self):
        game = self.game
        x, y = game.snake[0]
        game.food = (x + 1, y)
        length = len(game.snake)
        game.advance_snake()
        self.assertEqual((game.score, len(game.snake)), (10, length + 1))
        self.assertNotIn(game.food, game.snake)

    def test_wall(self):
        self.game.snake = [(COLS - 1, 3), (COLS - 2, 3)]
        self.game.advance_snake()
        self.assertEqual(self.game.state, "GAME_OVER")

    def test_body(self):
        self.game.snake = [(1, 1), (1, 2), (2, 2), (2, 1), (3, 1)]
        self.game.advance_snake()
        self.assertEqual(self.game.state, "GAME_OVER")

    def test_vacated_tail_is_safe(self):
        self.game.snake = [(1, 1), (1, 2), (2, 2), (2, 1)]
        self.game.advance_snake()
        self.assertEqual(self.game.state, "PLAYING")
        self.assertEqual(self.game.snake[0], (2, 1))
