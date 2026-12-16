import unittest, bot_locale, language
class BotLocaleTests(unittest.TestCase):
    def test_private_and_group(self):
        d={}; language.set_language(d, 1, 'ru', lambda d:None)
        self.assertEqual(bot_locale.locale(d,1,'private'),'ru')
        self.assertEqual(bot_locale.locale(d,1,'group'),'uz')
        self.assertEqual(bot_locale.locale(d,2,'private'),'uz')
    def test_catalog(self):
        for lang in ('en','ru','uz-Cyrl'):
            self.assertEqual(len(bot_locale.LABELS[lang]),7)
            self.assertIn('@menkimman1oyini',bot_locale.START[lang])
            for n in ('41','23','7'):
                self.assertIn(n,bot_locale.guide(lang,'original',41,23,7))
        self.assertEqual(bot_locale.guide('uz','original',41,23,7),'original')
    def test_panel_catalog(self):
        for lang, labels in bot_locale.PANEL_LABELS.items():
            self.assertEqual(len(labels), len(bot_locale.PANEL_UZ))
            for original, translated in zip(bot_locale.PANEL_UZ, labels):
                self.assertEqual(bot_locale.panel(lang, original), translated)
                self.assertEqual(bot_locale.panel('uz', original), original)
            self.assertEqual(bot_locale.panel(lang, '<custom>'), '<custom>')
    def test_panel_builders(self):
        import ast, pathlib, asyncio
        from types import SimpleNamespace
        tree = ast.parse(pathlib.Path(__file__).with_name('bot.py').read_text())
        names = {'build_profil_text','build_shop_text','build_bonus_text','build_top_text'}
        async def display(uid): return 'Player &amp; Name'
        data = {'trophies':{'1':8},'diamonds':{'1':99},'scores':{'1':3},'wins':{'1':2},'games_played':{'1':4},'sub_bonus_claimed':['1'],'last_daily':{'1':100}}
        ns = dict(bot_locale=bot_locale,stats_data=data,resolve_display_name=display,get_active_title_label=lambda u:'Custom title',get_user_inv=lambda u:{'hints':2},save_stats=lambda d:None,esc=lambda s:s,HINT_COST=5,REROLL_COST=10,DOUBLE_COST=20,SUB_BONUS_DIAMONDS=3,DAILY_BONUS_DIAMONDS=2,DAILY_COOLDOWN_SEC=86400,time=SimpleNamespace(time=lambda:100))
        exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.AsyncFunctionDef) and n.name in names],type_ignores=[]),'bot.py','exec'),ns)
        for lang in language.LANGUAGES:
            for name,label in [('build_profil_text','Profil va Balans'),('build_shop_text','Olmos Do‘koni'),('build_bonus_text','Bepul Olmos Markazi'),('build_top_text','Reyting (TOP-10 — Kuboklar bo‘yicha)')]:
                args=(lang,) if name=='build_top_text' else (1,lang)
                result=asyncio.run(ns[name](*args))
                self.assertIn(bot_locale.panel(lang,label),result)
                self.assertIn('99',result)
                self.assertNotIn('{bot_locale',result)
                if name=='build_bonus_text': self.assertIn(bot_locale.panel(lang,'Olingan'),result)
    def test_notices(self):
        for key, entry in bot_locale.NOTICE.items():
            self.assertEqual(set(entry), set(language.LANGUAGES))
            for lang in entry:
                result = bot_locale.notice(lang,key,cost=123,title='Custom {title}',amount=456,hrs=7,mins=8)
                self.assertTrue(result)
                if key=='funds': self.assertIn('123',result)
                if key in ('sub','daily'): self.assertIn('456',result)
                if key in ('activate','title'): self.assertIn('Custom {title}',result)
            self.assertEqual(bot_locale.notice('invalid',key,cost=1,title='X',amount=1,hrs=1,mins=1),bot_locale.notice('uz',key,cost=1,title='X',amount=1,hrs=1,mins=1))
    def test_private_game_messages(self):
        data = {}
        for lang in language.LANGUAGES:
            language.set_language(data, 1, lang, lambda d: None)
            for key in bot_locale.GAME_MESSAGES:
                result = bot_locale.game_message(data, 1, key, group='A &amp; B', name='Player', role='Role', desc='Description', others='Other role')
                self.assertTrue(result)
                if key != 'guess': self.assertIn('A &amp; B', result)
                if key == 'roles': self.assertIn('Other role', result)
                if key == 'changed': self.assertIn('Description', result)
        self.assertEqual(bot_locale.game_message({}, 2, 'guess'), bot_locale.GAME_MESSAGES['guess'][0])
