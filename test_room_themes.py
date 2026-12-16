import unittest
from room_themes import normalize_theme, THEMES
class ThemeTests(unittest.TestCase):
    def test_allowed(self):
        for theme in THEMES: self.assertEqual(normalize_theme(theme), theme)
    def test_invalid(self):
        for theme in (None, [], {}, '<script>', 'unknown'): self.assertEqual(normalize_theme(theme), 'default')
