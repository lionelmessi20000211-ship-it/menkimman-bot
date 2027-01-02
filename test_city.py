import time
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

from city import City, finished, slide
from night_drive import Records


class Rules(unittest.TestCase):
    def test_pairs_once(self):
        cells, gain, paths = slide([2,2,4,4]+[0]*12, 'L')
        self.assertEqual(cells[:4], [4,8,0,0])
        self.assertEqual(gain, 12)
        self.assertEqual(len(paths), 4)
        self.assertEqual(slide([2,2,2,2]+[0]*12,'R')[0][:4],[0,0,4,4])
        self.assertEqual(slide([2,2,4,0]+[0]*12,'L')[0][:4],[4,4,0,0])

    def test_vertical_and_end(self):
        cells = [2,0,0,0]*4
        self.assertEqual(slide(cells,'D')[0][::4],[0,0,4,4])
        self.assertEqual(slide(cells,'U')[0][::4],[4,4,0,0])
        self.assertTrue(finished([2,4,2,4,4,2,4,2]*2))
        self.assertFalse(finished([2,4,2,4]*4))


class Server(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.club=SimpleNamespace(records=Records(':memory:'),
            verify=lambda raw:dict(id=1,full_name="Aziz"),link=AsyncMock(return_value="https://t.me/example"),
            eligible=AsyncMock(return_value=(True,'',{})),member=AsyncMock(return_value=True))
        self.addCleanup(self.club.records.db.close)
        app=web.Application()
        City(self.club).install(app)
        self.client=TestClient(TestServer(app))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def api(self,action,**fields):
        r=await self.client.post('/api/city',json=dict(auth=f"auth_date={int(time.time())}",action=action,**fields))
        return await r.json()

    async def test_save_and_retry(self):
        start=await self.api('open')
        game=await self.api('move',rev=start['rev'],dir='L',score=100000)
        self.assertEqual(game['score'],4)
        stale=await self.api('move',rev=start['rev'],dir='L')
        self.assertEqual(stale['cells'],game['cells'])
        self.assertEqual((await self.api('open'))['cells'],game['cells'])
        reset=await self.api('restart',rev=game['rev'])
        self.assertEqual((reset['score'],reset['best']),(0,4))

    async def test_membership(self):
        self.club.records.db.execute("INSERT INTO city_boards VALUES(-2,'test',0)")
        self.club.member.return_value=False
        self.assertIn('error',await self.api('open',group='test'))
        self.club.eligible.return_value=(False,'',{})
        self.assertIn('error',await self.api('move',rev=1,dir='R'))

    async def test_fast_moves(self):
        start = await self.api('open')
        cells, score, rev = start['cells'], 0, start['rev']
        draws = start['draws'][:]
        for direction in 'LUDDRULR':
            moved, points, _ = slide(cells, direction)
            if moved == cells:
                continue
            draw = draws.pop(0)
            empty = [i for i,n in enumerate(moved) if not n]
            moved[(empty[(draw // 10) % len(empty)])] = 4 if draw % 10 == 0 else 2
            cells, score, rev = moved, score + points, rev + 1
        result = await self.api('move', rev=start['rev'], moves='LUDDRULR', score=99999)
        self.assertEqual((result['cells'],result['score'],result['rev']), (cells,score,rev))
        self.assertEqual(result['draws'][:len(draws)], draws)
        replay = await self.api('move', rev=start['rev'], moves='LUDDRULR')
        self.assertEqual((replay['cells'],replay['draws']), (cells,result['draws']))
        for invalid in ['L'*33, 'UD!', [], '']:
            self.assertIn('error', await self.api('move', rev=rev, moves=invalid))
