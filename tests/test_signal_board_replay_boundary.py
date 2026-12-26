import unittest
from pathlib import Path


ROOT=Path(__file__).resolve().parents[1]


class SignalBoardReplayBoundaryTests(unittest.TestCase):
    def test_replay_fixtures_remain_test_only(self):
        fixture=ROOT/'tests'/'fixtures'/'signal_board_replay.json'
        artifact=ROOT/'dist'
        self.assertTrue(fixture.is_file())
        self.assertFalse((artifact/'tests'/'fixtures'/'signal_board_replay.json').exists())
        self.assertNotIn('signal_board_replay', (ROOT/'index.html').read_text())
        self.assertNotIn('signal_board_replay', (ROOT/'js'/'signal-board.js').read_text())


if __name__=='__main__':
    unittest.main()
