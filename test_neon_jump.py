import math
import time
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import parse_qs

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from night_drive import Arcade
from neon_jump import NeonJump, platform, replay


class JumpRules(unittest.TestCase):
    def test_bounce_and_combo(self):
        self.assertEqual(replay(2,[610])[0],2)
        self.assertEqual(replay(2,[1830])[0],2)
        self.assertEqual(replay(2,[610,605,601])[0],7)
        self.assertEqual(replay(1,[460])[0],1)
        for bad in [-1,True,900,0,1.2,"12"]:
            with self.assertRaises(ValueError):
                replay(1,[bad])

    def test_moving_targets_and_crumbling_pillar(self):
        for seed in (3, 1429, 892347):
            taps, offset = [], 0
            for i in range(120):
                y,_,_,_,fragile = platform(seed,i)
                ny,r,amp,phase,_ = platform(seed,i+1)
                period = max(810,1220-i*9)
                land = (1+math.sqrt(1+(ny-y)/176))/2
                dx = 192+amp*math.sin(phase+land*3.4)
                ms = round((land-(dx-offset)/384)*period)
                if fragile:
                    with self.assertRaises(ValueError):
                        replay(seed,taps+[ms+period*3])
                taps.append(ms)
                offset=(offset+384*(land-ms/period)-dx)*.24
            self.assertEqual(replay(seed,taps)[0],280)


class JumpServer(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        def verify(raw):
            uid = int(parse_qs(raw)['uid'][0])
            return dict(id=uid, full_name='Player '+str(uid))
        self.bot = SimpleNamespace(send_message=AsyncMock(return_value=SimpleNamespace(message_id=12)))
        self.club = Arcade(self.bot,verify,AsyncMock(return_value=(True,'',{})),':memory:')
        self.club.username = 'testbot'
        self.club.member = AsyncMock(return_value=True)
        self.jump=NeonJump(self.club)
        app=web.Application()
        self.club.install(app)
        self.jump.install(app)
        self.client=TestClient(TestServer(app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def api(self,uid,action,**kwargs):
        res=await self.client.post('/api/jump',json=dict(action=action,auth=f'uid={uid}&auth_date={int(time.time())}',**kwargs))
        return await res.json()

    async def test_group_and_account(self):
        await self.jump.card(-10,True)
        link=self.bot.send_message.call_args.kwargs['reply_markup'].inline_keyboard[0][0].url
        token=link.split('njg_')[1]
        start=await self.api(1,'start',group=token)
        key=start['run']
        self.assertIn('error',await self.api(2,'finish',run=key,taps=[610],group=token))
        self.assertIn('error',await self.api(1,'finish',run=key,taps=[610],group=token))
        _,*rest=self.jump.runs[key]
        self.jump.runs[key]=(time.monotonic()-4,*rest)
        result=await self.api(1,'finish',run=key,taps=[610],score=999,group=token)
        self.assertEqual(result['score'],2)
        self.assertEqual((await self.api(1,'finish',run=key,taps=[610,605],group=token))['score'],2)
        self.assertEqual((await self.api(1,'info'))['best'],2)
        self.assertEqual((await self.api(2,'board',local=True,group=token))['top'],[['Player 1',2]])
        self.assertEqual(self.club.records.best(0,'solo',1),0)
        self.assertEqual(self.club.records.best(-11,'jump',1),0)
        self.club.member.return_value=False
        self.assertIn('error',await self.api(2,'board',group=token))
