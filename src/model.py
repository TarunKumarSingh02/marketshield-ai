"""Integer tick accounting and public market messages."""
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Config:
    inventory_limit: int = 20
    order_size: int = 2
    half_spread: int = 3
    fee: int = 1
    def __post_init__(self):
        if any(type(x) is not int for x in (self.inventory_limit,self.order_size,self.half_spread,self.fee)):
            raise ValueError('config values must be integers')
        if min(self.inventory_limit,self.order_size,self.half_spread) < 1 or self.fee < 0:
            raise ValueError('invalid config')

@dataclass(frozen=True, slots=True)
class Quote:
    bid: int
    ask: int
    bid_size: int
    ask_size: int

@dataclass(frozen=True, slots=True)
class Event:
    seq: int
    mid: int
    side: int  # +1 aggressive buyer, -1 aggressive seller, 0 no trade
    reach: int # limit distance from mid (ticks)
    volume: int
    next_mid: int # revealed only after quoting/filling
    def validate(self):
        if any(type(x) is not int for x in (self.seq,self.mid,self.side,self.reach,self.volume,self.next_mid)):
            raise ValueError('event fields must be integers')
        if self.seq < 0 or min(self.mid,self.next_mid)<2 or self.side not in (-1,0,1) or min(self.reach,self.volume)<0:
            raise ValueError('invalid market event')
        if self.side == 0 and self.volume != 0:
            raise ValueError('no-trade event cannot carry volume')
