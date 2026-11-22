"""Cloud-only synthetic throughput check. No shop data or network is read."""
import argparse
from datetime import date
import json
import statistics
import time
from engine import Shop, execute, Result
from engine.vector import frame


def benchmark(rows=500000, repeats=20):
    started = time.perf_counter()
    shop = Shop(dict(
        orders=[dict(order_id=str(i),order_date='2024-03-01',status='completed') for i in range(rows//5)],
        products=[dict(product_id=str(i),name=f'Product {i}',category=f'Category {i%10}',base_unit='unit') for i in range(100)],
        lines=[dict(order_id=str(i//5),product_id=str(i%100),qty=1,qty_base=1,line_amount=10) for i in range(rows)]),
        as_of='2024-03-01')
    frame(shop,'orders'); frame(shop,'lines')
    result = dict(rows=rows,load_seconds=time.perf_counter()-started,queries={})
    for name,spec in dict(
        revenue=dict(measure='revenue'), order_count=dict(measure='order_count'),
        ranking=dict(measure='revenue',group_by=['product'],rank={'k':5},output={'type':'list'})
    ).items():
        spec['period']={'kind':'this_month'}
        execute(shop,spec)
        timings=[]
        for _ in range(repeats):
            start=time.perf_counter(); answer=execute(shop,spec); timings.append(1000*(time.perf_counter()-start))
            if not isinstance(answer,Result): raise RuntimeError(str(answer))
        result['queries'][name]=dict(median_ms=statistics.median(timings),max_ms=max(timings))
    print(json.dumps(result,indent=2))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rows',type=int,default=500000)
    p.add_argument('--repeats',type=int,default=20)
    args=p.parse_args()
    if args.rows<5 or args.repeats<1: p.error('rows>=5 and repeats>=1 required')
    benchmark(args.rows,args.repeats)


if __name__=='__main__': main()
