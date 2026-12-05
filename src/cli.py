"""Run identical public market paths through baseline and adaptive agents."""
import argparse,json,platform,time,os
from .agent import MarketMaker
from .exchange import Exchange
from .market import generate,read_events
from .model import Config

def compare(events):
    engines={'adaptive':Exchange(MarketMaker(Config(),True)), 'baseline':Exchange(MarketMaker(Config(),False))}
    timings={k:[] for k in engines}
    start=time.perf_counter()
    for e in events:
        for k,engine in engines.items():
            t=time.perf_counter_ns();engine.step(e);timings[k].append(time.perf_counter_ns()-t)
    elapsed=time.perf_counter()-start
    result={}
    for k,engine in engines.items():
        values=sorted(timings[k]); n=len(values)
        def pct(p): return round(values[min(n-1,int(p*(n-1)))]/1000,3) if n else 0
        result[k]={**engine.report(),'step_latency_us':{'p50':pct(.5),'p95':pct(.95),'p99':pct(.99)}}
    n=result['adaptive']['events']
    return {'elapsed_seconds':round(elapsed,6),'paired_events_per_second':round(n/elapsed,2) if elapsed else 0,**result}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['demo','benchmark','replay'])
    p.add_argument('--count',type=int,default=100000);p.add_argument('--seed',type=int,default=42)
    p.add_argument('--scenario',choices=['mixed','calm','toxic','volatile'],default='mixed');p.add_argument('--input');p.add_argument('--output')
    a=p.parse_args()
    if a.count<1: p.error('count must be positive')
    if a.command=='replay' and not a.input: p.error('--input required for replay')
    n=1000 if a.command=='demo' else a.count
    result=compare(read_events(a.input) if a.command=='replay' else generate(n,a.seed,a.scenario))
    result.update({'seed':a.seed if a.command!='replay' else None,'scenario':a.scenario if a.command!='replay' else 'replay',
       'environment':{'python':platform.python_version(),'os':platform.platform(),'machine':platform.machine(),'logical_cpus':os.cpu_count(),'workers':1},
       'scope':'Synthetic/replayed ticks, integer accounting, immediate matching, no queue/latency/network/market impact; latency includes validation and settlement.'})
    s=json.dumps(result,indent=2);print(s)
    if a.output:
        with open(a.output,'w',encoding='utf-8') as f:f.write(s+'\n')
if __name__=='__main__': main()
