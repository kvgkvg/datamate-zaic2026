"""Offline end-to-end proof: synthetic canon, canned LLM, train-only learning."""
import asyncio
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from engine import Shop, execute, Result, Unanswerable
from engine.measures import evaluate
from engine.period import Period, resolve
from datetime import date
from pipeline.run import run
from pipeline.bootstrap import bootstrap, shape
from pipeline.calibrate import calibrate, apply
from pipeline.common import read, write, repair
from pipeline.prompt import Retriever, build_messages, summarize, rule_sections
from pipeline.vote import vote, decide, equivalent


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = self.root/'data'; self.canon = self.root/'canon'; self.profiles = self.root/'profiles'
        self.profiles.mkdir()
        self.train = [dict(id='t1',business_id='a',question='Doanh thu?',as_of_date='2024-03-10'),
                      dict(id='t2',business_id='a',question='Khái niệm thiếu?',as_of_date='2024-03-10'),
                      dict(id='t3',business_id='b',question='Bao nhiêu đơn?',as_of_date='2024-03-10')]
        public = [dict(id='p1',business_id='a',question='Doanh thu?',as_of_date='2024-03-01')]
        rulebook = '## 2. Thời gian\nTuần bắt đầu thứ Hai.\n## 6. Theo ngành\n### Nhà thuốc\nPHARMACY_ONLY\n### Cà phê\nCOFFEE_ONLY\n## 9. Đáp án\nFORMAT_RULES'
        for split,qq in [('train',self.train),('public_test',public)]:
            folder = self.data/split; folder.mkdir(parents=True)
            write(folder/'questions.jsonl',qq)
            (folder/'rulebook.md').write_text(split+'\n'+rulebook)
        write(self.data/'train/answers.jsonl',[
            dict(id='t1',type='number',answer=300),dict(id='t2',type='unanswerable'),
            dict(id='t3',type='number',answer=2)])
        tables = dict(orders=[dict(order_id='o1',order_date='2024-03-01',status='completed',customer_id='c',channel='online'),
                             dict(order_id='o2',order_date='2024-03-04',status='completed',customer_id='c',channel='online')],
                      products=[dict(product_id='x',name='Cà phê',category='Coffee',base_unit='cup',size='M')],
                      lines=[dict(order_id='o1',product_id='x',qty=1,qty_base=1,line_amount=100),
                             dict(order_id='o2',product_id='x',qty=2,qty_base=2,line_amount=200)])
        self.tables = tables
        for sid in ('a','b'):
            folder = self.canon/sid; folder.mkdir(parents=True)
            manifest = dict(tables={})
            for role,rows in tables.items():
                pd.DataFrame(rows).to_pickle(folder/f'{role}.pkl'); manifest['tables'][role]=f'{role}.pkl'
            (folder/'manifest.json').write_text(json.dumps(manifest))
            (self.profiles/f'{sid}.json').write_text(json.dumps(dict(confidence={'orders':0.9,'lines':0.8},date_range={'first':'2024-03-01','last':'2024-03-10'})))
        self.bank = self.root/'bank.jsonl'
        self.calls = []

    async def llm(self, request):
        self.calls.append(request)
        qid,model,mode = json.loads(request['id'])
        measure = {'t1':'revenue','p1':'revenue','t2':'unanswerable','t3':'order_count'}[qid]
        spec = dict(measure=measure,period={'kind':'this_month'},params={'reason':'Thông tin không có'} if measure=='unanswerable' else {})
        choices = [dict(index=i,message=dict(content=json.dumps(spec),reasoning_content='ignored')) for i in range(request['n'])]
        return dict(choices=choices)

    def pipeline(self, split='train', stage='all', **kw):
        return run(split=split,stage=stage,n=6,run_dir=self.root/split,data_root=self.data,
                   canon_dir=self.canon,profile_dir=self.profiles,bank=self.bank,workers=kw.pop('workers',1),
                   complete=self.llm,**kw)

    def test_roundtrip_learning_resume_and_public(self):
        original_open = Path.open
        def guarded(path,*args,**kwargs):
            self.assertNotEqual(path.name,'submission_gold.jsonl')
            return original_open(path,*args,**kwargs)
        with patch.object(Path,'open',guarded), redirect_stdout(StringIO()):
            folder = self.pipeline()
            predictions = read(folder/'pred_train.jsonl')
            self.assertEqual([r['type'] for r in predictions],['number','abstain','number'])
            self.assertEqual(predictions[0]['answer'],300)
            self.assertEqual(len(read(folder/'specs.jsonl')),18)
            self.assertEqual(len({r['id'] for r in read(folder/'specs.jsonl')}),18)
            self.assertEqual(len(read(folder/'exec.jsonl')),18)
            self.assertEqual(len(self.calls),6)
            self.assertEqual({c['temperature'] for c in self.calls},{0.6})
            for c in self.calls:
                self.assertEqual(c['extra']['top_p'], .95)
                self.assertEqual(c['extra']['top_k'], 20)
                self.assertTrue(c['extra']['chat_template_kwargs']['enable_thinking'])
                self.assertEqual(c['max_tokens'], 2048)
                self.assertIn('structured_outputs',c['extra'])
                self.assertIn('FORMAT_RULES',c['messages'][0]['content'])
                self.assertIn('COFFEE_ONLY',c['messages'][0]['content'])
                self.assertNotIn('PHARMACY_ONLY',c['messages'][0]['content'])
            # Interrupted final execution write is repaired, completed rows are skipped.
            with (folder/'exec.jsonl').open('a') as stream: stream.write('{"id":')
            self.pipeline()
            self.assertEqual(len(self.calls),6)
            self.assertEqual(len(read(folder/'exec.jsonl')),18)
            bank = bootstrap(folder,self.data,self.bank)
            self.assertEqual(len(bank),2)
            self.assertTrue(all(r['split']=='train' for r in bank))
            calib = calibrate(folder,self.data)
            self.assertEqual(calib['split'],'train')
            public = self.pipeline('public',workers=2,calibration=folder/'calib.json')
            self.assertEqual(read(public/'pred_public.jsonl')[0]['answer'],100)
            apply(public,calib)
            with self.assertRaises(ValueError): bootstrap(public,self.data,self.bank)
            with self.assertRaises(ValueError): calibrate(public,self.data)
            # Generation refuses changed inputs; exec/vote may replay stored specs (recorded in replay.json).
            with self.assertRaises(ValueError): self.pipeline('train','gen')
            self.pipeline('train','vote')
        self.assertTrue(any('eta_s' in line for line in (folder/'progress.log').read_text().splitlines()))

    def test_invalid_specs_abstain_and_ties(self):
        async def invalid(request):
            return {'choices':[{'message':{'content':'{"measure":"unknown","period":{"kind":"all_data"}}'}} for _ in range(request['n'])]}
        with redirect_stdout(StringIO()):
            folder = run(split='train',n=1,run_dir=self.root/'bad',data_root=self.data,
                         canon_dir=self.canon,profile_dir=self.profiles,bank=self.bank,complete=invalid,workers=1)
        self.assertTrue(all(r['type']=='abstain' for r in read(folder/'pred_train.jsonl')))
        self.assertTrue(all(not r['spec_valid'] for r in read(folder/'exec.jsonl')))
        a = dict(result={'type':'number','answer':1},spec_valid=True,source='model-a')
        b = dict(result={'type':'unanswerable','reason':'missing','reason_code':'info_not_recorded'},spec_valid=True,source='model-b')
        self.assertEqual(vote([a,b])['candidate']['type'],'abstain')
        winner = vote([b,b,a],expected=6)
        self.assertEqual(winner['candidate']['type'],'unanswerable')
        self.assertEqual(decide(winner)['type'],'abstain')
        self.assertEqual(decide(winner,{'thresholds':{'unanswerable':0.3}})['type'],'unanswerable')
        self.assertEqual(winner['features']['missing_samples'],3)
        self.assertEqual(vote([a,a,b])['features']['sources'],{'model-a':2,'model-b':1})

    def test_private_unlabeled_split_and_restored_file_timestamps(self):
        import os
        import shutil
        shutil.copytree(self.data/'public_test', self.data/'private_test_v2')
        (self.data/'private_test_v2/rulebook.md').write_text('PRIVATE_RULEBOOK\nDoanh thu')
        (self.data/'private_test_v2/calendar.csv').write_text('year,start,end\n')
        with redirect_stdout(StringIO()):
            folder = self.pipeline('private',thinking='off')
            self.assertEqual(read(folder/'pred_private.jsonl')[0]['answer'],100)
            self.assertTrue(all('PRIVATE_RULEBOOK' in str(c['messages']) for c in self.calls))
            self.assertTrue(all(not c['extra']['chat_template_kwargs']['enable_thinking'] for c in self.calls))
            count = len(self.calls)
            for path in list(self.canon.rglob('*')) + list(self.profiles.glob('*')):
                if path.is_file(): os.utime(path,(100,100))
            self.pipeline('private','gen',thinking='off')
            self.assertEqual(len(self.calls),count)
            with self.assertRaises(ValueError):
                self.pipeline('private','gen',thinking='on')

    def test_evaluator_equivalence_and_retrieval(self):
        self.assertTrue(equivalent({'type':'string','answer':' Cà-PHÊ! '},{'type':'string','answer':'cà phê'}))
        self.assertFalse(equivalent({'type':'string','answer':'ca phe'},{'type':'string','answer':'cà phê'}))
        self.assertTrue(equivalent({'type':'number','answer':1.0000001},{'type':'number','answer':1}))
        self.assertTrue(equivalent({'type':'percent','answer':1.234},{'type':'percent','answer':1.23}))
        a = {'type':'table','answer':{'columns':['name','qty'],'rows':[['X',1],['Y',2]]}}
        b = {'type':'table','answer':{'columns':['qty','name'],'rows':[[2,'y'],[1,'x']]}}
        self.assertTrue(equivalent(a,b))
        self.assertFalse(equivalent({'type':'list','answer':['x','y']},{'type':'list','answer':['y','x']}))
        bank = [dict(id='1',split='train',question='Doanh thu cà phê'),dict(id='2',split='train',question='Số nhân viên')]
        retrieval = Retriever(bank)
        self.assertEqual(retrieval.retrieve('doanh thu ca phe')[0]['id'],'1')
        self.assertEqual(retrieval.retrieve('doanh thu ca phe',exclude_id='1')[0]['id'],'2')
        with self.assertRaises(ValueError): Retriever([dict(split='public',question='x')])
        s1 = {'measure':'revenue','period':{'kind':'month','month':2}}
        s2 = {'measure':'revenue','period':{'kind':'month','month':3}}
        self.assertEqual(shape(s1),shape(s2))

    def test_calibration_chooses_pa_not_accuracy(self):
        folder = self.root/'fit'; folder.mkdir()
        (folder/'run.json').write_text('{"split":"train"}')
        rows = []
        for q,candidate,share in [(self.train[0],{'type':'number','answer':999},1/3),
                                  (self.train[1],{'type':'unanswerable'},1),
                                  (self.train[2],{'type':'number','answer':2},1)]:
            rows.append(dict(id=q['id'],candidate=candidate,features={'vote_share':share,'tied':False}))
        write(folder/'pred.jsonl',rows)
        with redirect_stdout(StringIO()): calib = calibrate(folder,self.data)
        predictions = read(folder/'pred_train.jsonl')
        self.assertEqual(predictions[0]['type'],'abstain')
        self.assertEqual(predictions[2]['answer'],2)
        self.assertGreater(calib['thresholds']['number'],1/3)

    def test_artifact_repair(self):
        path=self.root/'rows.jsonl'
        path.write_text('{"id":"a"}\n{"id":')
        self.assertEqual(repair(path),[{'id':'a'}])
        path.write_text('{bad}\n{"id":"b"}\n')
        with self.assertRaises(ValueError): repair(path)
        path.write_text('{"id":"a"}\n{"id":"a"}\n')
        with self.assertRaises(ValueError): repair(path)


class VectorTests(unittest.TestCase):
    def test_weekday_calendar_denominator_and_asof(self):
        tables = dict(orders=[dict(order_id='a',order_date='2024-03-04',status='completed')],
                      lines=[dict(order_id='a',line_amount=100)])
        shop = Shop(tables,as_of='2024-03-20',data_start='2024-03-01',data_end='2024-03-31')
        period = resolve({'kind':'weekday','weekday':0,'within':{'kind':'month','month':3}},shop.as_of)
        self.assertEqual(evaluate('weekday_average_revenue',shop,period),100/3)
        self.assertEqual(evaluate('weekday_average_revenue',shop,Period(date(2024,3,1),date(2024,3,20)),weekday=0),100/3)
        # AOV and weighted purchase price use transaction denominators, not dates.
        self.assertEqual(evaluate('avg_order_value',shop,period),100)

    def test_vector_matches_reference_for_filters_and_asof(self):
        from engine.measures import REGISTRY, sales, orders, total
        tables = dict(orders=[dict(order_id=str(i),order_date='2024-03-0'+str(i+1),
                                  status=['completed','cancelled','returned'][i%3],customer_id='c'+str(i%2)) for i in range(6)],
                      products=[dict(product_id='a',name='A',category='X',base_unit='unit')],
                      lines=[dict(order_id=str(i),product_id='a',qty=1,qty_base=1,line_amount=10,cost_per_unit=2) for i in range(6)])
        shop = Shop(tables,as_of='2024-03-04')
        period=Period(date(2024,3,1),date(2024,3,6))
        for name in ('revenue','order_count','cancelled_order_count','returned_order_count','distinct_customers','qty_sold_base','cogs'):
            for filters in ([],[{'dim':'category','value':'X'}],[{'dim':'customer','value':'c0'}]):
                reference = total(sales(shop,period,filters),'line_amount') if name == 'revenue' else len(orders(shop,period,filters)) if name == 'order_count' else REGISTRY[name].function(shop,period,filters)
                self.assertEqual(evaluate(name,shop,period,filters),reference,name)
        first = execute(shop,dict(measure='revenue',period={'kind':'all_data'}))
        shop.as_of = date(2024,3,1)
        second = execute(shop,dict(measure='revenue',period={'kind':'all_data'}))
        self.assertEqual(first.value,20); self.assertEqual(second.value,10)

    def test_product_groups_exclude_service_only_and_count_groups_keep_zero(self):
        tables = dict(orders=[dict(order_id='a',order_date='2024-03-01',status='completed',channel='store'),
                              dict(order_id='b',order_date='2024-03-01',status='cancelled',channel='online')],
                      lines=[dict(order_id='a',product_id='goods',line_amount=10),
                             dict(order_id='a',product_id='service',line_amount=100,is_non_goods=True)])
        shop = Shop(tables,as_of='2024-03-01')
        result = execute(shop,dict(measure='revenue',period={'kind':'all_data'},group_by=['product'],output={'type':'list'}))
        self.assertEqual(result.value,['goods'])
        result = execute(shop,dict(measure='cancelled_order_count',period={'kind':'all_data'},group_by=['channel'],
                                   output={'type':'table','columns':['channel','cancelled_order_count']}))
        self.assertEqual(result.value['rows'],[['online',1],['store',0]])

    def test_missing_status_outside_weekday_does_not_block_and_missing_hour_does(self):
        shop = Shop(dict(orders=[dict(order_id='a',order_date='2024-03-04',status='completed'),
                                dict(order_id='b',order_date='2024-03-05',status=None)],
                         lines=[dict(order_id='a',line_amount=10)]),as_of='2024-03-05')
        period = Period(date(2024,3,4),date(2024,3,5),weekday=0)
        self.assertEqual(evaluate('revenue',shop,period),10)
        with self.assertRaises(Unanswerable): evaluate('revenue',shop,Period(date(2024,3,4),date(2024,3,5),hours=(6,13)))

    def test_benchmark_tiny_fixture(self):
        from pipeline.benchmark import benchmark
        with redirect_stdout(StringIO()): result=benchmark(rows=100,repeats=2)
        self.assertEqual(result['rows'],100)
        self.assertEqual(set(result['queries']),{'revenue','order_count','ranking'})
