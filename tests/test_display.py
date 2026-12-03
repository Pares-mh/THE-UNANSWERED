from unittest import TestCase
from unittest.mock import Mock, patch

from game.display import Display


class DisplayTest(TestCase):
    def test_native_fullscreen_letterboxes_and_maps_pointer_to_game(self):
        display = Display.__new__(Display)
        surface = Mock()
        surface.get_size.return_value = (1440, 900)
        with patch("game.display.pg.display.get_surface", return_value=surface):
            self.assertEqual(Display.viewport((1440, 900)), (0, 45, 1440, 810))
            self.assertIsNone(display.game_point((720, 20)))
            self.assertEqual(display.game_point((720, 450)), (640, 360))
            self.assertEqual(display.game_point((1439, 854)), (1279, 719))
            surface.get_size.return_value = (960, 540)
            self.assertEqual(display.game_point((480, 270)), (640, 360))
