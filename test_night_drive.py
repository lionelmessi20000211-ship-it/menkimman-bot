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


class ChallengeTests(unittest.TestCase):
    def setUp(self):
        self.p = player(1)
        self.m = Match("solo", -10)
        self.m.challenge = True
        self.m.join(self.p)
        self.m.phase = "run"

    def test_account_and_group_ghost(self):
        db = Records(":memory:")
        self.addCleanup(db.db.close)
        self.p.score = 400
        self.p.trace = [[50, 1, 100]]
        db.save(-10, "solo", self.p)
        second_device = player(1)
        second_device.score = 80
        db.save(-10, "solo", second_device)
        self.assertEqual(db.best(0, "solo", 1), 400)
        self.assertIsNone(db.rival(-10, 1))
        self.assertIsNone(db.rival(-11, 2))
        self.assertEqual(db.rival(-10, 2)["trace"], self.p.trace)
        second_device.score = 500
        db.save(0, "solo", second_device)
        self.assertEqual(db.best(0, "solo", 1), 500)
        self.assertEqual(db.best(-10, "solo", 1), 400)

    def test_combo_and_crash(self):
        self.p.x = .6
        for _ in range(4):
            self.m.challenge_row(self.p, [[0,"car",0]])
        self.assertEqual(self.p.score, 15*(2+3+5+10))
        self.m.challenge_row(self.p, [[1,"crate",1]])
        self.assertEqual((self.p.combo,self.p.hp),(0,2))

    def test_powers(self):
        for k in ("nitro","shield","slow","ghost","wave"):
            p = player(2)
            self.m.challenge_row(p, [[1,k,1]])
            self.assertEqual(p.item, k)
            self.assertFalse(p.timers)
            p.activate = True
            self.m.advance(p)
            self.assertIn(k,p.timers)
            self.assertEqual(p.item,"")
            if k in ("shield","ghost","wave"):
                self.m.challenge_row(p, [[1,"barrier",1]])
                self.assertEqual(p.hp,3)

    def test_last_chance(self):
        self.p.hp = 1
        for _ in range(239):
            self.m.advance(self.p)
        self.assertEqual(self.p.hp,1)
        self.m.advance(self.p)
        self.assertEqual(self.p.hp,2)
        self.p.hp = 1
        for _ in range(240):
            self.m.advance(self.p)
        self.assertEqual(self.p.hp,1)

    def test_bonus_reserve_and_duration(self):
        p = self.p
        for kind in ("nitro", "ghost", "slow"):
            self.m.challenge_row(p, [[1,kind,1]])
        self.assertEqual((p.item,p.reserve),("nitro","ghost"))
        p.activate = True
        self.m.advance(p)
        self.assertEqual((p.item,p.reserve),("ghost",""))
        self.assertEqual(p.timers["nitro"],5)
        p.activate = True
        self.m.advance(p)
        self.assertEqual(p.timers["ghost"],7)

    def test_score_without_manoeuvres(self):
        for _ in range(1200):
            self.m.advance(self.p)
        self.assertAlmostEqual(self.p.score, 2*self.p.d)

    def test_opening_and_safe_path(self):
        self.m.rng.seed(11)
        for i in range(500):
            prev = self.m.last_safe
            self.m.generate()
            self.assertLessEqual(abs(self.m.last_safe-prev),1)
            for x,k,origin in self.m.rows[i][1]:
                if k not in ("shield","wave","ghost","slow","nitro","repair","double"):
                    self.assertNotIn(self.m.last_safe,(x,origin))
        self.assertEqual(self.m.rows[0][1][-1][1],"nitro")


class ConnectionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        import time
        from types import SimpleNamespace
        from aiohttp import web
        from aiohttp.test_utils import TestClient, TestServer
        from night_drive import Arcade
        from urllib.parse import parse_qs

        async def eligible(uid):
            return (True, "", {})

        def verify(raw):
            uid = int(parse_qs(raw)["uid"][0])
            return {"id": uid, "full_name": f"Member {uid}"}

        self.now = int(time.time())
        self.game = Arcade(SimpleNamespace(), verify, eligible, ":memory:")
        self.game.username = "testbot"
        app = web.Application()
        self.game.install(app)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def connect(self, uid, **params):
        ws = await self.client.ws_connect("/api/drive/ws")
        data = dict(auth=f"uid={uid}&auth_date={self.now}", mode="solo",
                    local=True, version=5, car=1)
        await ws.send_json({**data, **params})
        return ws

    async def wait_for(self, ws, phase):
        import asyncio
        async def read():
            while True:
                data = await ws.receive_json()
                if data.get("phase") == phase or "error" in data:
                    return data
        return await asyncio.wait_for(read(), 4)

    async def test_restore_verified_position_only_once(self):
        ws = await self.connect(1)
        rows = (await self.wait_for(ws, "track"))["rows"]
        code = (await self.wait_for(ws, "run"))["code"]
        await ws.send_str("1100")
        await ws.close()
        other = await self.connect(2, resume=code)
        self.assertIn("error", await other.receive_json())
        await other.close()
        restored = await self.connect(1, resume=code)
        self.assertEqual(rows, (await self.wait_for(restored, "track"))["rows"])
        state = await self.wait_for(restored, "run")
        self.assertEqual(state["checkpoint"]["steps"], 4)
        self.assertEqual(state["checkpoint"]["lane"], 0)
        self.assertGreater(state["checkpoint"]["points"], 0)
        await restored.send_str("leave")
        await restored.close()
        self.assertNotIn(1, self.game.recovery)

    async def test_host_disconnect_during_countdown(self):
        host = await self.connect(1, mode="race")
        code = (await self.wait_for(host, "wait"))["code"]
        guest = await self.connect(2, join=code)
        await self.wait_for(guest, "wait")
        await host.send_str("start")
        await self.wait_for(guest, "count")
        await host.close()
        state = await self.wait_for(guest, "wait")
        self.assertTrue(state["host"])
        self.assertEqual(len(state["players"]), 1)
        await guest.close()
        self.assertNotIn(code, self.game.rooms)

    async def test_expired_lobby_no_winner(self):
        host = await self.connect(1, mode="survival")
        code = (await self.wait_for(host, "wait"))["code"]
        self.game.rooms[code].age = 901
        self.assertTrue((await self.wait_for(host, "end"))["expired"])
        await host.close()

    async def test_storage_failure_not_reported_as_saved(self):
        import sqlite3
        from unittest.mock import patch
        m = Match("race")
        p = player(3)
        m.join(p)
        p.d = 50
        with patch.object(self.game.records, "save", side_effect=sqlite3.OperationalError("busy")):
            with self.assertLogs(level="ERROR"):
                self.game.record(m, p)
        self.assertFalse(m.snapshot(3)["saved"])
        self.game.record(m, p)
        self.assertTrue(m.snapshot(3)["saved"])

    async def test_full_rooms_and_isolation(self):
        for mode, limit in [("race",6), ("survival",8)]:
            first = await self.connect(1,mode=mode)
            code = (await self.wait_for(first,"wait"))["code"]
            clients = [first]
            for uid in range(2,limit+1):
                client = await self.connect(uid,join=code)
                clients.append(client)
                state = await self.wait_for(client, "wait")
                self.assertEqual(len(state["players"]), uid)
                self.assertFalse(state["host"])
            rejected = await self.connect(99,join=code)
            self.assertIn("error",await rejected.receive_json())
            await rejected.close()
            await first.send_str("start")
            for client in clients:
                state = await self.wait_for(client,"count")
                self.assertEqual(len(state["players"]), limit)
            for client in clients:
                await client.close()
            self.assertNotIn(code, self.game.rooms)
            self.assertFalse(self.game.live)

    async def test_consecutive_opposite_turns(self):
        host = await self.connect(1,mode="race")
        code = (await self.wait_for(host,"wait"))["code"]
        guest = await self.connect(2,join=code)
        await self.wait_for(guest,"wait")
        room = self.game.rooms[code]
        room.phase = "run"
        await host.send_str("L")
        await host.send_str("R")
        await self.wait_for(host,"run")
        self.assertEqual(room.players[1].lane,1)
        await guest.close()
        await host.close()

class FourLaneTests(unittest.TestCase):
    def test_four_lane_waves(self):
        for mode in ('solo','rush','race','survival'):
            m=Match(mode)
            m.width=4
            m.rng.seed(9)
            seen=set()
            for i in range(400):
                before=m.last_safe
                m.generate()
                self.assertEqual(abs(m.last_safe-before),1)
                obstacles=[x for x,k,_ in m.rows[i][1] if k in ('car','van','truck','oncoming')]
                self.assertNotIn(m.last_safe,obstacles)
                seen.update(obstacles)
            self.assertEqual(seen,{0,1,2,3})

    def test_rush_clock_and_score(self):
        m=Match('rush')
        p=player(4)
        m.width=p.width=4
        m.join(p)
        m.challenge=True
        m.phase='run'
        p.steer(1)
        p.steer(1)
        self.assertEqual(p.lane,3)
        m.challenge_row(p,[[1,'coin',1]])
        self.assertEqual(p.score,40)
        m.challenge_row(p,[[1,'shield',1]])
        m.challenge_row(p,[[1,'car',1]])
        self.assertEqual(p.penalty,0)
        p.timers.clear()
        m.challenge_row(p,[[1,'car',1]])
        self.assertEqual(p.penalty,60)
        self.assertEqual(p.hp,3)
        while m.phase=='run' and p.steps<1201:
            m.tick()
        self.assertEqual(p.steps+p.penalty,1200)
        db=Records(':memory:')
        self.addCleanup(db.db.close)
        db.save(0,'rush',p)
        self.assertEqual(db.best(0,'rush',4),int(p.score))
        self.assertEqual(db.best(0,'solo',4),0)

class AutomaticBonusTests(unittest.TestCase):
    def test_immediate_effects_and_expiry(self):
        m = Match("solo")
        m.width, m.challenge, m.auto_bonus = 4, True, True
        for kind, seconds in (("nitro",5),("shield",30),("slow",8),("ghost",7),("wave",3)):
            p = player(1)
            m.challenge_row(p, [[2,kind,2]])
            self.assertNotIn(kind,p.timers)
            m.challenge_row(p, [[1,kind,1]])
            self.assertEqual(p.timers[kind],seconds)
            self.assertEqual((p.item,p.reserve),("",""))
            for _ in range(20*seconds+1):
                m.advance(p)
            self.assertNotIn(kind,p.timers)

    def test_spacing(self):
        for mode in ("solo","rush","race","survival"):
            m = Match(mode)
            m.width, m.auto_bonus = 4, True
            rows = []
            for i in range(120):
                m.generate()
                if any(k in ("nitro","slow","ghost","wave","shield","repair","bolt","attack","fog") for _,k,_ in m.rows[i][1]):
                    rows.append(i)
            self.assertGreaterEqual(len(rows), 9)
            self.assertEqual(set(b-a for a,b in zip(rows,rows[1:])), {12 if mode=="rush" else 9})

    def test_survival_automatic(self):
        m = Match("survival")
        a,b=player(1),player(2)
        m.join(a)
        m.join(b)
        m.phase,m.auto_bonus = "run",True
        m.rows[0] = [0,[[1,"bolt",1]]]
        m.advance(a)
        self.assertEqual(a.item,"")
        self.assertEqual(b.timers["bolt"],2)
