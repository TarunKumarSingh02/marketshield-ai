import unittest
from dataclasses import replace
from tempfile import TemporaryDirectory
from pathlib import Path
from src.model import Config,Event,Quote
from src.agent import MarketMaker
from src.exchange import Exchange
from src.market import generate,read_events
from src.cli import compare

class EngineTests(unittest.TestCase):
    def setUp(self): self.x=Exchange(MarketMaker(Config(),False))
    def test_buy_accounting(self):
        self.x.step(Event(0,100,-1,3,2,101))
        self.assertEqual((self.x.inventory,self.x.cash,self.x.fees,self.x.report()['pnl_ticks']),(2,-196,2,6))
    def test_sell_accounting(self):
        self.x.step(Event(0,100,1,3,2,99))
        self.assertEqual((self.x.inventory,self.x.cash,self.x.report()['pnl_ticks']),(-2,204,6))
    def test_roundtrip(self):
        self.x.step(Event(0,100,-1,3,2,100));self.x.step(Event(1,100,1,3,2,100))
        self.assertEqual((self.x.inventory,self.x.cash),(0,8))
    def test_no_cross_no_fill(self):
        self.x.step(Event(0,100,1,2,4,100)); self.assertEqual(self.x.fills,0)
    def test_partial_fill(self):
        self.x.step(Event(0,100,-1,3,1,100));self.assertEqual(self.x.inventory,1)
    def test_no_trade(self):
        self.x.step(Event(0,100,0,9,0,100));self.assertEqual(self.x.units,0)
    def test_duplicate_is_atomic(self):
        e=Event(0,100,-1,3,2,100);self.x.step(e);before=self.x.report()
        with self.assertRaises(ValueError): self.x.step(e)
        self.assertEqual(before,self.x.report())
    def test_out_of_order(self):
        with self.assertRaises(ValueError):self.x.step(Event(1,100,-1,3,2,100))
        self.assertEqual(self.x.last_seq,-1)
    def test_discontinuous_mid(self):
        self.x.step(Event(0,100,0,0,0,101))
        with self.assertRaises(ValueError):self.x.step(Event(1,100,0,0,0,100))
    def test_invalid_event(self):
        base=Event(0,100,-1,3,2,100)
        for e in [replace(base,side=2),replace(base,volume=-1),replace(base,mid=1),replace(base,side=0),replace(base,reach=True),replace(base,seq=0.0)]:
            with self.assertRaises(ValueError): self.x.step(e)
        self.assertEqual(self.x.last_seq,-1)
    def test_inventory_cap(self):
        for i in range(100):self.x.step(Event(i,100,-1,100,999,100))
        self.assertEqual(self.x.inventory,20);self.assertEqual(self.x.fills,10)
    def test_negative_inventory_cap(self):
        for i in range(100):self.x.step(Event(i,100,1,100,999,100))
        self.assertEqual(self.x.inventory,-20)
    def test_no_lookahead(self):
        a,b=Exchange(MarketMaker(Config())),Exchange(MarketMaker(Config()))
        a.step(Event(0,100,-1,20,2,101));b.step(Event(0,100,-1,20,2,90))
        self.assertEqual((a.inventory,a.cash),(b.inventory,b.cash))
    def test_invalid_quote_rejected(self):
        self.x.agent.quote=lambda *args:Quote(101,102,2,2)
        with self.assertRaises(ValueError):self.x.step(Event(0,100,1,3,2,100))
        self.assertEqual(self.x.last_seq,-1)
    def test_fee_and_markout(self):
        self.x.step(Event(0,100,1,3,2,110))
        r=self.x.report();self.assertEqual(r['next_event_markout_ticks'],-20);self.assertEqual(r['spread_capture_ticks'],6)
        self.assertEqual(r['adverse_fill_unit_fraction'],1.0)
    def test_low_mid(self):
        self.x.step(Event(0,2,-1,100,2,2));self.assertEqual(self.x.fills,0)
    def test_bad_config(self):
        for kwargs in [{'inventory_limit':0},{'fee':-1},{'order_size':True}]:
            with self.assertRaises(ValueError):Config(**kwargs)
    def test_defense_reduce_only(self):
        a=MarketMaker(Config());a.volatility=4
        self.assertEqual((a.quote(100,0).bid_size,a.quote(100,0).ask_size),(0,0))
        self.assertEqual((a.quote(100,3).bid_size,a.quote(100,3).ask_size),(0,2))
        self.assertEqual((a.quote(100,-3).bid_size,a.quote(100,-3).ask_size),(2,0))
    def test_replay_duplicate_key(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'e.jsonl';p.write_text('{"seq":0,"seq":1}',encoding='utf-8')
            with self.assertRaises(ValueError):list(read_events(p))
    def test_seeded_determinism(self):
        self.assertEqual(list(generate(100,9)),list(generate(100,9)))
        self.assertNotEqual(list(generate(100,9)),list(generate(100,10)))
    def test_adversarial_random_invariants(self):
        for scenario in ('mixed','calm','toxic','volatile'):
            for seed in (11,91):
                x=Exchange(MarketMaker(Config()))
                for e in generate(3000,seed,scenario):
                    x.step(e);self.assertLessEqual(abs(x.inventory),20)
                    self.assertEqual(x.report()['pnl_ticks'],x.cash+x.inventory*e.next_mid)
                self.assertLessEqual(x.fills,3000)
    def test_comparison_same_workload(self):
        r=compare(generate(1000,91));self.assertEqual(r['adaptive']['events'],r['baseline']['events'])
    def test_empty_report(self):self.assertEqual(self.x.report()['pnl_ticks'],0)
if __name__=='__main__':unittest.main()
