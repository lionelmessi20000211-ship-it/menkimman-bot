import unittest
import bot_locale, language
class GameAlertsTest(unittest.TestCase):
    def test_all_languages(self):
        for key, values in bot_locale.GAME_ALERTS.items():
            self.assertEqual(len(set(values)), 4)
            for i, lang in enumerate(('uz','uz-Cyrl','ru','en')):
                data = {}
                language.set_language(data, 1, lang, lambda d: None)
                self.assertEqual(bot_locale.game_alert(data, 1, key), values[i])
            self.assertEqual(bot_locale.game_alert({}, 1, key), values[0])
