"""Local Telegram Mini App room transport regression tests."""
import asyncio
import os
import unittest
from unittest.mock import patch
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

os.environ.setdefault('BOT_TOKEN', '123456:TEST')
import bot


def fixture():
    return dict(room_id="LOCAL1", creator_id=1, status='playing', phase='waiting_question',
                order=[1, 2, 3], turn_idx=0, turn_seq=7, votes={}, chat=[],
                players={i:dict(name=f'User{i}', role=f'role{i}', desc='desc') for i in [1, 2, 3]})


class ChatSync(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.room = fixture()
        self.stack = [
            patch.dict(bot.rooms, LOCAL1=self.room),
            patch.object(bot, 'verify_telegram_init_data', lambda value: {'id': int(value)} if value else None),
            patch.object(bot, 'get_user_inv', lambda uid: {}),
            patch.object(bot, '_room_changes', {}),
        ]
        for item in self.stack:
            item.start()
            self.addCleanup(item.stop)
        app = web.Application()
        app.router.add_get('/updates', bot.api_room_updates)
        app.router.add_post('/action', bot.api_room_action)
        app.router.add_post('/chat', bot.api_room_chat)
        app.router.add_post('/react', bot.api_room_chat_react)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()

    async def asyncTearDown(self):
        bot.cancel_room_timer(self.room)
        await self.client.close()

    async def wait_update(self, uid):
        r = await self.client.get('/updates?room=LOCAL1&since=0',
                                  headers={'X-Telegram-Init-Data': str(uid)})
        return r.status, await r.json()

    async def test_question(self):
        pending = asyncio.create_task(self.wait_update(2))
        await asyncio.sleep(.03)
        self.assertFalse(pending.done())
        self.assertFalse(bot.get_room_lock('LOCAL1').locked())
        reply = await self.client.post('/action', json=dict(initData='1', room_id='LOCAL1',
            action='ask_question', turn_seq=7, text='Men insonmanmi?'))
        self.assertEqual(reply.status, 200)
        status, data = await asyncio.wait_for(pending, 1)
        self.assertEqual(status, 200)
        room = data['room']
        self.assertEqual(room['phase'], 'voting_question')
        self.assertEqual(room['revision'], (await reply.json())['room']['revision'])
        self.assertIsNone(room['players'][1]['role'])
        self.assertEqual(room['chat'][-1]['kind'], 'question')
        stale = await self.client.post('/action', json=dict(initData='2', room_id='LOCAL1',
            action='vote', vote='yes', turn_seq=6))
        self.assertEqual(stale.status, 409)
        self.assertEqual(self.room['votes'], {})

    async def test_access(self):
        self.assertEqual((await self.wait_update(4))[0], 404)
        self.assertEqual((await self.wait_update(''))[0], 401)
        waiter = asyncio.create_task(self.wait_update(2))
        await asyncio.sleep(.03)
        del self.room['players'][2]
        bot.notify_room(self.room)
        self.assertEqual((await waiter)[0], 404)

    async def test_retry_and_reactions(self):
        for i in range(125):
            bot.add_room_chat(self.room, 1, 'A', str(i))
        self.assertEqual(len({m['id'] for m in self.room['chat']}), 80)
        for _ in range(2):
            res = await self.client.post('/chat', json=dict(initData='1', room_id='LOCAL1',
                text='Salom', client_id='unique'))
            self.assertEqual(res.status, 200)
        self.assertEqual(self.room['chat'][-1]['id'], 126)
        rev = self.room['revision']
        res = await self.client.post('/react', json=dict(initData='2', room_id='LOCAL1',
            message_id=126, emoji='👍'))
        self.assertEqual(res.status, 200)
        self.assertGreater(self.room['revision'], rev)
        self.assertEqual(self.room['chat'][-1]['reactions'], {'2':'👍'})
