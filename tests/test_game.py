import json
import os
import tempfile
import unittest
from pathlib import Path

import config

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from FlappyBird import Game


class GameTests(unittest.TestCase):
    def create_game(self, data_dir=None):
        temporary = tempfile.TemporaryDirectory() if data_dir is None else None
        if temporary is not None:
            self.addCleanup(temporary.cleanup)
            data_dir = Path(temporary.name)
        game = Game(data_dir=data_dir)
        self.addCleanup(game.close)
        return game

    def test_pause_resume_restores_ready_state(self):
        game = self.create_game()
        game._start_ready()

        game._pause(automatic=True)
        game._resume()

        self.assertEqual(game.state, Game.READY)
        self.assertEqual(game.bird.velocity, 0)

    def test_pipe_gaps_remain_within_bounds_and_reachable_steps(self):
        game = self.create_game()
        for _ in range(12):
            game._spawn_pipe()

        centers = [pipe.gap_center for pipe in game.pipes]
        gap = game._current_gap()
        self.assertTrue(
            all(center - gap / 2 >= config.PIPE_TOP_MARGIN for center in centers)
        )
        self.assertTrue(
            all(center + gap / 2 <= game.floor.y - config.PIPE_BOTTOM_MARGIN
                for center in centers)
        )
        self.assertTrue(
            all(abs(right - left) <= gap * 0.38 + 1
                for left, right in zip(centers, centers[1:]))
        )

    def test_corrupted_save_uses_safe_defaults(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        data_dir = Path(temporary.name)
        (data_dir / "save.json").write_text("{broken", encoding="utf-8")
        game = self.create_game(data_dir)

        self.assertEqual(game.high_score, 0)
        self.assertFalse(game.muted)
        self.assertGreater(game.notice_timer, 0)

    def test_save_round_trip_and_all_screens_render(self):
        game = self.create_game()
        game.high_score = 17
        game.muted = True
        game._save_data()
        saved = json.loads((game.data_dir / "save.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, {"high_score": 17, "muted": True})

        game._draw()
        game._start_ready()
        game._draw()
        game._flap_or_start()
        game._draw()
        game._pause()
        game._draw()
        game._end_game()
        game.game_over_timer = 1
        game._draw()


if __name__ == "__main__":
    unittest.main()
