import math
import time
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import parse_qs

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from night_drive import Arcade
from neon_jump import platform, replay


class JumpRules(unittest.TestCase):
    def test_edges(self):
        for ms,score in [(350,1),(510,2),(680,1)]:
            self.assertEqual(replay(2,[[ms,ms,ms+520]])[0],score)
        for bad in [-1,True,900,0,1.2,"12",[600,610,1120],[510,510,650],[900,900,1420]]:
            with self.assertRaises(ValueError):
                replay(1,[bad])

    def test_position_and_bonus(self):
        for seed in (3,1429,892347):
            taps=[]
            land=offset=kind=0
            seen=set()
            for j in range(1,121):
                gap,k,r,phase=platform(seed,j)
                release=land+1000
                shift=21*math.sin(3*((release+520)/1000)+phase) if k==4 else 0
                if kind==3:
                    offset+=11
                boost=kind==5
                ms=round((gap+shift-offset-70-16*boost)*(790 if boost else 1040)/235)
                if kind==2:
                    with self.assertRaises(ValueError):
                        replay(seed,taps+[[land+2200,ms,land+2720]])
                land=release+520
                taps.append([release,ms,land])
                offset+=70+235*ms/(790 if boost else 1040)+16*boost-gap
                kind=k
                seen.add(k)
            self.assertEqual(len(seen),7)
            self.assertGreater(replay(seed,taps)[0],300)
        self.assertEqual(replay(3,[[510,510,1030]])[0],2)


class JumpServer(unittest.IsolatedAsyncioTestCase):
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
        self.jump=self.club.jump
        self.client=TestClient(TestServer(app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def api(self,uid,action,**kwargs):
        res=await self.client.post('/api/jump',json=dict(action=action,auth=f'uid={uid}&auth_date={int(time.time())}',**kwargs))
        return await res.json()

    async def test_group_and_account(self):
        await self.club.command(SimpleNamespace(text="/race jump",chat=SimpleNamespace(id=-10,type="group")))
        link=self.bot.send_message.call_args.kwargs['reply_markup'].inline_keyboard[0][0].url
        token=link.split('njg_')[1]
        start=await self.api(1,'start',group=token)
        key=start['run']
        self.assertIn('error',await self.api(2,'finish',run=key,taps=[[510,510,1030]],group=token))
        self.assertIn('error',await self.api(1,'finish',run=key,taps=[[510,510,1030]],group=token))
        _,*rest=self.jump.runs[key]
        self.jump.runs[key]=(time.monotonic()-4,*rest)
        result=await self.api(1,'finish',run=key,taps=[[510,510,1030]],score=999,group=token)
        self.assertEqual(result['score'],2)
        self.assertEqual((await self.api(1,'finish',run=key,taps=[[510,510,1030]],group=token))['score'],2)
        self.assertEqual((await self.api(1,'info'))['best'],2)
        self.assertEqual((await self.api(2,'board',local=True,group=token))['top'],[['Player 1',2]])
        self.assertEqual(self.club.records.best(0,'solo',1),0)
        self.assertEqual(self.club.records.best(-11,'jump',1),0)
        self.club.member.return_value=False
        self.assertIn('error',await self.api(2,'board',group=token))
