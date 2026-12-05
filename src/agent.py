"""Causal, bounded-state market maker; sees public past only."""
from .model import Config, Quote

class MarketMaker:
    def __init__(self, config: Config, adaptive=True):
        self.config = config
        self.adaptive = adaptive
        self.flow = 0.0
        self.volatility = 0.0
        self.adverse = 0.0

    def quote(self, mid: int, inventory: int) -> Quote:
        c = self.config
        if type(mid) is not int or mid < 2 or type(inventory) is not int or abs(inventory)>c.inventory_limit:
            raise ValueError('invalid quote state')
        base = max(c.half_spread, c.fee + 1)
        bid_size = min(c.order_size,c.inventory_limit-inventory)
        ask_size = min(c.order_size,c.inventory_limit+inventory)
        bid_dist = ask_dist = base
        if self.adaptive:
            # High volatility/informed flow: stop adding inventory; unwind existing risk.
            widen = min(20, round(2.4*self.volatility + 0.4*self.adverse))
            directional = min(10, round(10*abs(self.flow)))
            skew = round(6*inventory/c.inventory_limit)
            bid_dist = max(1,base+widen+skew+(directional if self.flow<0 else 0))
            ask_dist = max(1,base+widen-skew+(directional if self.flow>0 else 0))
            soft_limit = max(c.order_size, c.inventory_limit//4)
            if inventory>=soft_limit: bid_size=0
            if inventory<=-soft_limit: ask_size=0
            if self.volatility>1.45 or abs(self.flow)>0.45:
                bid_size = min(bid_size,max(0,-inventory))
                ask_size = min(ask_size,max(0,inventory))
            # Reduce existing inventory promptly rather than hold through a trend.
            if inventory>0: ask_dist=min(ask_dist,max(1,base-abs(inventory)//2))
            if inventory<0: bid_dist=min(bid_dist,max(1,base-abs(inventory)//2))
        # Don't expose quotes at nonpositive prices.
        return Quote(max(1,mid-bid_dist),mid+ask_dist,bid_size if bid_dist<mid else 0,ask_size)

    def observe(self, side: int, move: int, fill_side: int = 0):
        # Exponential moving averages: constant memory and no current-event lookahead.
        self.flow = 0.92*self.flow + 0.08*side
        self.volatility = 0.95*self.volatility + 0.05*abs(move)
        # fill_side is +1 for our buy, -1 for our sell.
        if fill_side:
            self.adverse = 0.90*self.adverse + 0.10*max(0,-fill_side*move)
        else:
            self.adverse *= 0.995
