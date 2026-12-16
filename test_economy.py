import unittest
from datetime import datetime, timezone
import economy
class EconomyTest(unittest.TestCase):
    def test_baseline_and_deltas(self):
        d={'diamonds':{'1':50}}; prev=economy.balances(d)
        prev=economy.capture(d,prev); d['diamonds']['1']=55
        prev=economy.capture(d,prev,'win'); d['diamonds']['1']=45
        prev=economy.capture(d,prev,'hint'); economy.capture(d,prev)
        r=economy.report(d)['periods']['daily']; self.assertEqual((r['issued'],r['spent'],r['changes']),(5,10,2))
    def test_periods(self):
        d={'diamonds':{'1':1000}}; economy.capture(d,{},now=datetime(2026,12,1,tzinfo=timezone.utc))
        r=economy.report(d,datetime(2026,12,16,tzinfo=timezone.utc))['periods']; self.assertEqual(r['daily']['issued'],0); self.assertEqual(r['monthly']['large_changes'],1)
    def test_transaction_details(self):
        d={'diamonds':{'1':20}}; prev=economy.balances(d)
        d['diamonds']['1']=1020; prev=economy.capture(d,prev,'reward')
        d['diamonds']['1']=1010; prev=economy.capture(d,prev,'hint')
        economy.capture(d,prev)
        rows=economy.transactions(d)
        self.assertEqual(len(rows),2)
        self.assertEqual((rows[0]['before'],rows[0]['after'],rows[0]['delta']),(1020,1010,-10))
        self.assertEqual(len(economy.transactions(d,True)),1)
        self.assertNotEqual(rows[0]['id'],rows[1]['id'])
