import importlib.util
import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock, AsyncMock, patch
import league
import spectator
import upgrade


class RoomTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        spec=importlib.util.spec_from_file_location("room_test_instance",Path(__file__).with_name("bot.py"))
        b=self.b=importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules,{key:MagicMock() for key in ('aiogram','aiogram.types','aiogram.filters')}),patch('builtins.open',side_effect=FileNotFoundError):
            sys.modules["aiogram"].Dispatcher.return_value.callback_query.side_effect = lambda *a,**kw: lambda fn: fn
            spec.loader.exec_module(b)
        b.save_stats=MagicMock()
        b.record_user=MagicMock()
        b.verify_telegram_init_data=lambda s: dict(id=int(s),full_name='P'+s,username='')
        b.ensure_player_eligibility=AsyncMock(return_value=(True,True,{}))
        b.bot.get_me=AsyncMock(return_value=MagicMock(username='test'))
        self.rid=b.create_group_webapp_room(1,'P1','',None,'Test',gender='male')
        self.r=b.rooms[self.rid]

    async def asyncTearDown(self):
        for r in self.b.rooms.values():
            for key in ('timer_task','lobby_timer_task'):
                if r.get(key):
                    r[key].cancel()

    async def call(self,i,action,rid=None,expect=True,**kw):
        req=MagicMock()
        body=dict(initData=str(i),room_id=rid or self.rid,action=action,**kw)
        req.json=AsyncMock(return_value=body)
        fn=getattr(self.b,'api_room_'+action) if action in ('start','create','join','chat','chat_react') else self.b.api_room_action
        res=json.loads((await fn(req)).text)
        self.assertEqual(res['ok'],expect,res.get('error'))
        return res.get('room')

    async def begin(self,n=3):
        for i in range(2,n+1):
            await self.call(i,'join',gender='male')
        await self.call(1,'start')
        return self.r['order']

    async def test_explicit_gender(self):
        await self.call(2,'join',expect=False)
        await self.call(2,'join',expect=False,gender='other')
        await self.call(2,'create',expect=False)
        self.assertNotIn(2,self.r['players'])
        await self.call(2,'join',gender='female')
        await self.call(2,'join',gender='male')
        self.assertEqual(self.r['players'][2]['gender'],'female')
        await self.call(3,'set_gender',expect=False,gender='male')
        await self.call(2,'set_gender',expect=False,gender='invalid')
        await self.call(2,'set_gender',gender='male')
        self.assertEqual(self.r['players'][2]['gender'],'male')
        await self.call(1,'set_gender',gender='female')
        await self.call(1,'start')
        await self.call(1,'set_gender',expect=False,gender='male')
        await self.call(1,'join')
        self.assertEqual(self.r['players'][1]['gender'],'female')
        await self.call(1,'end_room')
        await self.call(2,'rematch')
        r=await self.call(1,'rematch')
        self.assertEqual({p['uid']:p['gender'] for p in r['players']},{1:'female',2:'male'})

    def callback(self,user,action):
        cb=MagicMock()
        cb.answer=AsyncMock()
        cb.message.edit_text=AsyncMock()
        cb.message.chat.id=-100
        cb.message.chat.title='Sinov'
        cb.from_user.id=user
        cb.from_user.username='test'
        cb.from_user.full_name='Ali'
        cb.data=action
        return cb

    async def test_group_creator_choice(self):
        b=self.b
        b.is_group_admin=AsyncMock(return_value=True)
        for handler,action in [(b.on_webapp_mode,'webapp_mode:random'),(b.on_webapp_pool,'webapp_pool:movies')]:
            cb=self.callback(3,action)
            await handler(cb)
            cb.message.edit_text.assert_awaited_once()
            self.assertFalse(b.active_room(3))
        await b.on_creator_gender(self.callback(4,'web_gender:3:movies:female'))
        self.assertFalse(b.active_room(4))
        await b.on_creator_gender(self.callback(3,'web_gender:3:movies:female'))
        r=b.rooms[b.active_room(3)]
        self.assertEqual(r['mode'],'movies')
        self.assertEqual(r['players'][3]['gender'],'female')

    async def test_classic_lobby(self):
        b=self.b
        b.check_bot_in_group=AsyncMock(return_value=True)
        b.has_started_bot=lambda uid: True
        b.check_channel_subscribed=AsyncMock(return_value=True)
        b.bot.send_message=AsyncMock()
        b.games[-100]={'players':{},'status':'lobby','mode':'random'}
        await b.on_join(self.callback(2,'join_game:male'))
        await b.on_join(self.callback(2,'join_game:female'))
        b.games[-100]['status']='playing'
        await b.on_join(self.callback(2,'join_game:male'))
        b.bot.send_message.assert_awaited_once()
        self.assertEqual(b.games[-100]['players'][2]['gender'],'female')

    async def test_cancel(self):
        await self.call(2,'join',gender='male')
        await self.call(2,'end_room',expect=False)
        await self.call(1,'end_room')
        self.assertEqual(self.r['status'],'cancelled')
        self.assertFalse(self.b.active_room(2))

    async def test_exclusive(self):
        rid=self.b.create_group_webapp_room(3,'P3','',None,'X',gender='male')
        await self.call(1,'join',rid,False,gender='male')
        await self.call(1,'create',expect=False)
        await self.call(2,'join',gender='male')
        await self.call(1,'leave')
        self.assertEqual(self.r['creator_id'],2)
        await self.call(1,'join',rid,gender='male')

    async def test_owner_disconnect_grace(self):
        await self.call(2,'join',gender='male')
        with patch.object(self.b.time,'time',side_effect=[100,189,191,191]):
            self.b.track_owner(self.r,1)
            self.b.track_owner(self.r,2)
            self.assertEqual(self.r['creator_id'],1)
            self.b.track_owner(self.r,2)
            self.assertEqual(self.r['creator_id'],2)
            self.assertTrue(self.b.member(self.r,1))

    async def test_owner_departure(self):
        await self.begin()
        await self.call(1,'leave')
        self.assertNotEqual(self.r['creator_id'],1)
        self.assertFalse(self.b.active_room(1))
        await self.call(1,'chat',expect=False,text='bye')
        await self.call(2,'leave')
        self.assertEqual(self.r['status'],'finished')

    async def test_hint_and_reroll(self):
        a,b,c=await self.begin()
        inv=self.b.get_user_inv(str(a))
        inv.update(hints=2,rerolls=2)
        await self.call(a,'use_hint')
        await self.call(a,'use_hint',expect=False)
        self.assertEqual(inv['hints'],1)
        await self.call(a,'ask_question',text='Men odammanmi?')
        await self.call(a,'use_reroll',expect=False)
        await self.call(b,'vote',vote='yes')
        await self.call(c,'vote',vote='no')
        self.r['role_pool']=[(p['role'],'','general') for p in self.r['players'].values()]
        await self.call(a,'use_reroll',expect=False)
        self.assertEqual(inv['rerolls'],2)
        self.r['role_pool'].append(('Unique test role','desc','general'))
        await self.call(a,'use_reroll')
        self.assertEqual(inv['rerolls'],1)
        self.assertIsNone(self.r['players'][a]['hint'])

    async def test_reply(self):
        a,b,c=await self.begin()
        room=await self.call(a,'chat',text='Hello')
        mid=room['chat'][-1]['id']
        for _ in range(2):
            room=await self.call(b,'chat',text='Hi',reply_to=mid,client_id='a')
        self.assertEqual(room['chat'][-1]['reply']['text'],'Hello')
        self.assertEqual(room['chat'][-1]['id'],mid+1)
        await self.call(b,'typing',on=True)
        self.assertGreater(self.r['typing'][str(b)],0)

    async def test_vote_leave(self):
        a,b,c=await self.begin()
        await self.call(a,'ask_question',text='Q')
        room=await self.call(b,'vote',vote='yes')
        self.assertEqual([p['uid'] for p in room['players'] if p['voted']],[b])
        await self.call(c,'leave')
        self.assertEqual(self.r['phase'],'waiting_question')
        self.assertEqual(self.b.room_current_uid(self.r),b)

    async def test_results_and_replay(self):
        a,b=await self.begin(2)
        r=await self.call(a,'ask_question',text='X')
        await self.call(b,'chat_react',message_id=r['chat'][-1]['id'],emoji='😂')
        await self.call(b,'vote',vote='yes')
        await self.call(b,'submit_guess',text='Y')
        r=await self.call(a,'vote',vote='win')
        self.assertEqual(r['status'],'finished')
        self.assertEqual(r['highlight']['count'],1)
        self.assertTrue(all(p['role'] for p in r['players']))
        self.assertEqual(r['players'][0]['questions'],1)
        self.assertEqual(r['players'][1]['place'],1)
        first=await self.call(a,'rematch')
        second=await self.call(b,'rematch')
        self.assertEqual(first['room_id'],second['room_id'])
        self.assertEqual(second['status'],'playing')
        self.assertIsNone(next(p for p in second['players'] if p['is_self'])['role'])
        self.assertFalse(any(p['questions'] for p in second['players']))

class LeagueTests(unittest.TestCase):
    def test_week(self):
        data={}
        for _ in range(10):
            upgrade.participation(data,1,True)
            league.played(data,1,True)
        self.assertIn('eclipse',data['extras']['1']['owned'])
        league.claim(data,1,'wins',None,MagicMock())
        with self.assertRaises(ValueError):
            league.claim(data,1,'wins',None,MagicMock())
        self.assertEqual(league.panel(data,1)['tournament'][0]['wins'],10)
        with patch('league.today',return_value=date(2040,1,1)):
            self.assertFalse(league.panel(data,1)['ranking'])

    def test_streak_and_birthday(self):
        data={}
        with patch('league.today',return_value=date(2026,2,28)):
            league.visit(data,1,MagicMock())
            league.claim(data,1,'birthday','02-29',MagicMock())
            league.claim(data,1,'gift',None,MagicMock())
            with self.assertRaises(ValueError):
                league.claim(data,1,'gift',None,MagicMock())
        with patch('league.today',return_value=date(2026,3,1)):
            league.visit(data,1,MagicMock())
            league.visit(data,1,MagicMock())
            league.claim(data,1,'visit',None,MagicMock())
            self.assertEqual(data['diamonds']['1'],12)

    def test_tied_champions(self):
        data={}
        with patch('league.today',return_value=date(2026,12,27)):
            for uid in [1,2,3]:
                league.played(data,uid,uid != 3)
        with patch('league.today',return_value=date(2026,12,28)):
            for uid in [1,2,3]:
                league.visit(data,uid,MagicMock())
                self.assertEqual(league.profile(data,uid).get("titles",0),int(uid!=3))
                self.assertFalse(league.panel(data,uid)["tournament"])
            self.assertEqual(len(league.panel(data,1)["ranking"]),2)

    def test_spectator_projection(self):
        r=dict(room_id="AB",status="playing",phase="voting_guess",order=[1,2],turn_idx=0,
               votes={2:"win"},players={1:dict(name="Alice",role="SECRET"),2:dict(name="Bob")},
               chat=[dict(kind="guess",text="SECRET",reply={"text":"SECRET"})])
        data=spectator.live(r,10)
        self.assertTrue(data["players"][1]["voted"])
        self.assertTrue(data["players"][0]["turn"])
        self.assertNotIn("SECRET",str(data))
