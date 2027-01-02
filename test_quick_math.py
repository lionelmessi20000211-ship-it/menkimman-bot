import time
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import parse_qs

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from night_drive import Arcade
from quick_math import question, replay


class MathServer(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        def verify(raw):
            uid = int(parse_qs(raw)['uid'][0])
            return dict(id=uid, full_name='Player '+str(uid))
        self.bot = SimpleNamespace(send_message=AsyncMock(return_value=SimpleNamespace(message_id=12)))
        self.club = Arcade(self.bot,verify,AsyncMock(return_value=(True,'',{})),':memory:')
        self.club.username = 'testbot'
        self.club.member = AsyncMock(return_value=True)

        app=web.Application()
        self.club.install(app)
        self.math=self.club.math
        self.client=TestClient(TestServer(app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def api(self,uid,action,**kwargs):
        res=await self.client.post('/api/math',json=dict(action=action,auth=f'uid={uid}&auth_date={int(time.time())}',**kwargs))
        return await res.json()

    async def test_group_and_account(self):
        await self.club.command(SimpleNamespace(text="/race math",chat=SimpleNamespace(id=-10,type="group")))
        link=self.bot.send_message.call_args.kwargs['reply_markup'].inline_keyboard[0][0].url
        token=link.split('mathg_')[1]
        start=await self.api(1,'start',group=token)
        key=start['run']
        answers=[[question(start['seed'],i)[0],500] for i in range(24)]
        async def finish(uid):
            return await self.api(uid,'finish',run=key,answers=answers,score=99999,group=token)
        self.assertIn('error',await finish(2))
        self.assertIn('error',await finish(1))
        _,*rest=self.math.runs[key]
        self.math.runs[key]=(time.monotonic()-14,*rest)
        result=await finish(1)
        score=replay(start['seed'],answers)[0]
        self.assertEqual(result['score'],score)
        self.assertEqual((await finish(1))['score'],score)
        self.assertEqual((await self.api(1,'info'))['best'],score)
        self.assertEqual((await self.api(2,'board',local=True,group=token))['top'],[['Player 1',score]])
        self.assertEqual(self.club.records.best(0,'jump',1),0)
        self.assertEqual(self.club.records.best(-11,'math',1),0)
        self.club.member.return_value=False
        self.assertIn('error',await self.api(2,'board',group=token))

    def test_rules(self):
        for seed in range(50):
            n,limit=question(seed,0)
            for item in [[n,limit],[n,0],[True,300],[n%3+1,400]]:
                with self.assertRaises(ValueError):
                    replay(seed,[item])
            self.assertGreater(replay(seed,[[n,200]])[0],replay(seed,[[n,1200]])[0])

    async def duel(self, uid, mode, code=None):
        ws = await self.client.ws_connect('/api/math/duel')
        self.addAsyncCleanup(ws.close)
        await ws.send_json(dict(auth=f'uid={uid}&auth_date={int(time.time())}',mode=mode,code=code))
        return ws, await ws.receive_json(timeout=3)

    async def test_private_duel(self):
        a, lobby = await self.duel(1, 'create')
        code = lobby['code']
        self.assertEqual((await self.duel(1, 'join', code))[1]['kind'], 'error')
        b, data = await self.duel(2, 'join', code)
        self.assertEqual(len(data['names']), 2)
        self.assertEqual((await self.duel(3, 'join', code))[1]['kind'], 'error')
        await a.receive_json(timeout=2)
        await b.close()
        self.assertEqual((await a.receive_json(timeout=2))['kind'], 'left')

    async def test_shared_question(self):
        from unittest.mock import patch
        with patch('math_duel.COUNTDOWN', .01), patch('math_duel.time_limit', return_value=.25), patch('math_duel.LIVES', 1):
            a, _ = await self.duel(1, 'find')
            b, _ = await self.duel(2, 'find')
            await a.receive_json(timeout=2)
            for ws in [a,b]:
                await ws.send_json(dict(kind='ready'))
            for kind in ['lobby','countdown','ask']:
                data = [await w.receive_json(timeout=2) for w in (a,b)]
                self.assertEqual([d['kind'] for d in data], [kind,kind])
            self.assertEqual(data[0]['text'],data[1]['text'])
            import re
            target = sum(map(int,re.findall(r'[+-]?\d+',data[0]['text'].replace('−','-'))))
            for index,value in [(9,target%3+1),(0,target),(0,target%3+1)]:
                await a.send_json(dict(kind='answer',round=index,value=value))
            for ws in (a,b):
                result = await ws.receive_json(timeout=2)
                self.assertTrue(result['final'])
                self.assertEqual(result['scores'],[20,0])

    def test_duel_points(self):
        from math_duel import awards
        self.assertEqual(awards({0:(1,220),1:(1,210)},1),[10,20])
        self.assertEqual(awards({0:(1,200),1:(1,200)},1),[20,20])
        self.assertEqual(awards({0:(3,200),1:(1,210)},1),[0,20])
        self.assertEqual(awards({},2),[0,0])

    def test_lives_and_tie(self):
        from math_duel import winner, time_limit
        self.assertIsNone(winner([480,470],[1,2]))
        self.assertEqual(winner([500,490],[1,2]),0)
        self.assertEqual(winner([220,20],[0,1]),1)
        self.assertEqual(winner([30,20],[0,0]),0)
        self.assertIsNone(winner([30,30],[0,0]))
        self.assertIsNone(winner([500,500],[1,1]))
        self.assertLess(time_limit(50),time_limit(0))

    async def test_group_menu(self):
        for chat in [-10,-10,-15]:
            await self.club.command(SimpleNamespace(text="/start@bot drive",
                chat=SimpleNamespace(id=chat,type="supergroup")))
            buttons=self.bot.send_message.call_args.kwargs["reply_markup"].inline_keyboard
            self.assertEqual(len(buttons),4)
            for (row,table,prefix) in zip(buttons,["boards","jump_boards","math_boards","city_boards"],["ndg_","njg_","mathg_","cityg_"]):
                token=row[0].url.split("?startapp="+prefix)[1]
                self.assertEqual(self.club.records.db.execute(
                    f"SELECT chat FROM {table} WHERE token=?", (token,)).fetchone()[0],chat)
