"""Single-writer simulator: quote, match once, settle, reveal, update."""
from .model import Config, Event
from .agent import MarketMaker

class Exchange:
    def __init__(self, agent: MarketMaker):
        self.agent = agent
        self.config = agent.config
        self.cash = self.inventory = self.fills = self.units = self.fees = 0
        self.last_seq = -1
        self.last_mid = None
        self.peak = self.drawdown = self.max_inventory = 0
        self.markout = 0
        self.toxic_units = 0
        self.spread_capture = 0

    def step(self, e: Event):
        e.validate()
        if e.seq != self.last_seq+1 or (self.last_mid is not None and e.mid!=self.last_mid):
            raise ValueError('duplicate, out-of-order or discontinuous event')
        q = self.agent.quote(e.mid,self.inventory)
        c = self.config
        if (any(type(x) is not int for x in (q.bid,q.ask,q.bid_size,q.ask_size)) or not 0<q.bid<e.mid<q.ask
            or not 0<=q.bid_size<=min(c.order_size,c.inventory_limit-self.inventory)
            or not 0<=q.ask_size<=min(c.order_size,c.inventory_limit+self.inventory)):
            raise ValueError('quote violates risk limits')
        qty = side = price = 0
        if e.side==1 and e.mid+e.reach>=q.ask:
            qty,side,price=min(e.volume,q.ask_size),-1,q.ask
        elif e.side==-1 and e.mid-e.reach<=q.bid:
            qty,side,price=min(e.volume,q.bid_size),1,q.bid
        if qty:
            fee = c.fee*qty
            self.inventory += side*qty
            self.cash -= side*qty*price+fee
            self.fees += fee
            self.fills += 1
            self.units += qty
            self.spread_capture += side*(e.mid-price)*qty
            self.markout += side*(e.next_mid-e.mid)*qty
            self.toxic_units += qty if side*(e.next_mid-e.mid)<0 else 0
        equity = self.cash+self.inventory*e.next_mid
        self.peak=max(self.peak,equity)
        self.drawdown=max(self.drawdown,self.peak-equity)
        self.max_inventory=max(self.max_inventory,abs(self.inventory))
        self.last_seq,self.last_mid=e.seq,e.next_mid
        self.agent.observe(e.side,e.next_mid-e.mid,side if qty else 0)
        return equity

    def report(self):
        mid=self.last_mid or 0
        equity=self.cash+self.inventory*mid
        # Conservative liquidation proxy: crossing configured half-spread and paying fees.
        exit_cost=abs(self.inventory)*(self.config.half_spread+self.config.fee)
        return {'events':self.last_seq+1,'pnl_ticks':equity,'liquidation_adjusted_pnl_ticks':equity-exit_cost,
                'cash_ticks':self.cash,'inventory':self.inventory,'max_abs_inventory':self.max_inventory,
                'fills':self.fills,'units':self.units,'fees_ticks':self.fees,'max_drawdown_ticks':self.drawdown,
                'spread_capture_ticks':self.spread_capture,'next_event_markout_ticks':self.markout,
                'adverse_fill_unit_fraction':round(self.toxic_units/self.units,6) if self.units else 0.0}
