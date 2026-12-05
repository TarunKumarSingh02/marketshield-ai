"""Seeded synthetic market with latent alternating regimes, not exposed to agents."""
import random
import json
from .model import Event

def generate(count,seed=42,scenario='mixed'):
    if type(count) is not int or count<0 or scenario not in ('mixed','calm','toxic','volatile'):
        raise ValueError('invalid workload')
    rng=random.Random(seed)
    mid=100_000
    regime=0
    direction=1
    for seq in range(count):
        if rng.random()<0.015:
            regime=rng.randrange(3)
            direction=rng.choice((-1,1))
        active = {'mixed':regime,'calm':0,'toxic':1,'volatile':2}[scenario]
        informed = rng.random() < (0.08,0.66,0.28)[active]
        side=direction if informed and rng.random()<0.85 else rng.choice((-1,1))
        if rng.random()<0.12:
            side=0
        volume=rng.randint(1,4) if side else 0
        # Aggressive limits: noise is shallow; informed flow reaches deeper.
        reach=rng.randint(5,13) if informed else rng.randint(1,8)
        if informed and side:
            move=side*rng.randint(3,10)
        else:
            move=rng.choice((-1,0,0,0,1))*(3 if active==2 else 1)
        next_mid=max(2,mid+move)
        yield Event(seq,mid,side,reach,volume,next_mid)
        mid=next_mid

def read_events(path):
    with open(path,encoding='utf-8') as f:
        for line in f:
            if line.strip():
                def unique(pairs):
                    result={}
                    for k,v in pairs:
                        if k in result: raise ValueError('duplicate JSON key')
                        result[k]=v
                    return result
                yield Event(**json.loads(line,object_pairs_hook=unique))
