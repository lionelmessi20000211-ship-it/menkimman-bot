import unittest
from night_drive import Driver, Match, Records


def player(i):
    return Driver(dict(id=i, full_name=f"Player {i}"), i % 5)


class NightDriveTests(unittest.TestCase):
    def test_personal_bests_by_group_and_mode(self):
        db = Records(":memory:")
        self.addCleanup(db.db.close)
        p = player(1)
        for group, score in [(-1, 300), (-2, 200), (-1, 100)]:
            p.score = score
            db.save(group, "solo", p)
        self.assertEqual(db.best(-2, "solo", 1), 200)
        self.assertEqual(db.top(-1, "solo"), [("Player 1", 300)])
        self.assertEqual(db.top(0, "solo"), [("Player 1", 300)])
        self.assertFalse(db.top(0, "race"))

    def test_track(self):
        m = Match("solo")
        m.rng.seed(13)
        for i in range(500):
            prev = m.last_safe
            m.generate()
            self.assertLessEqual(abs(m.last_safe - prev), 1)
            for x, k, origin in m.rows[i][1]:
                if k in (
                    "car",
                    "van",
                    "truck",
                    "wreck",
                    "barrier",
                    "cone",
                    "train",
                    "oil",
                    "hole",
                ):
                    self.assertNotIn(m.last_safe, (x, origin))

    def test_host_and_limits(self):
        for mode, limit in [("race", 6), ("survival", 8)]:
            m = Match(mode)
            m.join(player(1))
            m.start(1)
            self.assertEqual(m.phase, "wait")
            for i in range(2, limit + 1):
                m.join(player(i))
            with self.assertRaises(ValueError):
                m.join(player(9))
            m.start(2)
            self.assertEqual(m.phase, "wait")
            m.start(1)
            self.assertEqual(m.phase, "count")
            for _ in range(65):
                m.tick()
            self.assertEqual(m.phase, "run")

    def test_effects(self):
        p = player(1)
        p.effect("shield")
        p.hit()
        self.assertEqual(p.hp, 3)
        p.timers.clear()
        p.hit()
        p.hit()
        self.assertEqual(p.hp, 2)
        p.effect("repair")
        self.assertEqual(p.hp, 3)
        m = Match("solo")
        p.effect("double")
        p.effect("nitro")
        m.advance(p)
        self.assertGreater(p.speed, 60)
        self.assertAlmostEqual(p.score, p.d * 4)
        p.effect("slow")
        m.advance(p)
        self.assertLess(p.speed, 60)

    def test_survival(self):
        m = Match("survival")
        a, b, c = map(player, [1, 2, 3])
        for p in (a, b, c):
            m.join(p)
        m.phase = "run"
        for k in ["fog", "bolt", "oil"]:
            a.effect(k)
            m.use(a)
        self.assertIn("fog", b.timers)
        self.assertIn("bolt", b.timers)
        self.assertEqual(len(m.spills), 1)
        c.hp = 0
        m.tick()
        self.assertNotEqual(m.snapshot(3)["view"], 3)
        self.assertEqual(m.phase, "run")
        b.hp = 0
        m.tick()
        self.assertEqual(m.phase, "end")
        self.assertIs(m.order()[0], a)

    def test_solo_pause_and_finish(self):
        m = Match("solo")
        p = player(1)
        m.join(p)
        m.start(1)
        for _ in range(30):
            m.tick()
        d = p.d
        m.paused = True
        m.tick()
        self.assertEqual(d, p.d)
        m.paused = False
        m.rng.seed(7)
        for _ in range(5000):
            m.tick()
            if m.phase == "end":
                break
        self.assertEqual(p.hp, 0)
        self.assertEqual(m.phase, "end")


class SoloReplayTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from night_drive import Arcade
        self.arcade = Arcade(None, None, None, ":memory:")
        self.addCleanup(self.arcade.records.db.close)
        self.match = Match("solo")
        self.match.rng.seed(13)
        self.driver = player(1)
        self.match.join(self.driver)

    async def stream(self, actions):
        from types import SimpleNamespace
        from night_drive import WSMsgType

        class Socket:
            frames = []

            async def send_json(self, frame, **kwargs):
                self.frames.append(frame)

            async def __aiter__(self):
                for action in actions:
                    yield SimpleNamespace(type=WSMsgType.TEXT, data=action)

        ws = Socket()
        await self.arcade.solo_stream(ws, self.match, self.driver)
        return ws.frames

    async def test_preload_and_replay(self):
        frames = await self.stream(["hold", "11001"])
        self.assertEqual(len(frames[0]["rows"]), 48)
        self.assertTrue(frames[1]["local"])
        self.assertAlmostEqual(self.driver.d, 5 * 60 / 3.6 * 0.05)
        self.assertEqual(self.driver.lane, 1)

    async def test_reject_points(self):
        with self.assertRaises(ValueError):
            await self.stream(['{"score":99999}'])

    async def test_reject_impossible_turn(self):
        with self.assertRaises(ValueError):
            await self.stream(["02"])

    async def test_reject_accelerated_replay(self):
        with self.assertRaises(ValueError):
            await self.stream(["1" * 20])
