"""Offline PoT integration tests. All LLM replies and data are synthetic."""
import asyncio
import base64
from collections import Counter
import contextlib
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from baseline.pot import (cache_frames, execute_code, execute_run, extract_code,
                          prepare_run, shop_context, valid_answer)
from llm.batch import collect, launch, prepare, push_batch, run_cloud_batch, write_jsonl
from llm.remote_runner import Transport, repair_output, run_batch
from scripts import cloud
from scripts.analyze_run import analyze
from scripts.common import read_jsonl
from scripts.eval import evaluate


class PotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def fixture(self):
        data = self.folder / 'data'
        for split, shop, marker in (('train', 'shop-a', 'TRAIN RULES'),
                                    ('public_test', 'shop-b', 'PUBLIC RULES')):
            folder = data / split / 'data' / shop
            folder.mkdir(parents=True)
            (folder / 'README.md').write_text('All Value cells are integer amounts; dates use ISO format.')
            (folder / 'sales.csv').write_text('Identifier,Value,Date\n001,10,2026-05-01\n002,20,2026-05-02\n')
            (data / split / 'rulebook.md').write_text(marker)
        questions = [
            dict(id='q1', business_id='shop-a', question='Tổng doanh thu?', as_of_date='2026-05-02'),
            dict(id='q2', business_id='shop-a', question='Unknown measurement?', as_of_date='2026-05-03'),
            dict(id='q3', business_id='shop-a', question='Tồn kho?', as_of_date='2026-05-02'),
            dict(id='q4', business_id='shop-b', question='Repeat buyer?', as_of_date='2026-05-02'),
            dict(id='q5', business_id='shop-b', question='Top product?', as_of_date='2026-05-02'),
        ]
        write_jsonl(data / 'train/questions.jsonl', questions[:3])
        write_jsonl(data / 'public_test/questions.jsonl', questions[3:])
        # Synthetic references are only passed to evaluation, never the solver.
        write_jsonl(data / 'train/answers.jsonl', [dict(id='q1', type='number', answer=30),
                    dict(id='q2', type='unanswerable'), dict(id='q3', type='number', answer=1)])
        # Evaluate the synthetic held-out predictions through a separate train
        # fixture, so the suite never enters public-reference evaluation.
        evaluation = self.folder / 'eval_fixture/train'
        write_jsonl(evaluation / 'questions.jsonl', questions[3:])
        write_jsonl(evaluation / 'answers.jsonl', [dict(id='q4', type='boolean', answer=True),
                    dict(id='q5', type='string', answer='Alpha')])
        return data

    def test_five_question_pipeline_fake_llm_through_official_eval_and_analysis(self):
        data, run_dir = self.fixture(), self.folder / 'run'
        bundle = prepare_run(run_dir, data, self.folder / 'inventory')
        requests = read_jsonl(bundle / 'requests.jsonl')
        contexts = read_jsonl(bundle / 'contexts.jsonl')
        self.assertEqual(len(requests), 5)
        self.assertEqual(len(contexts), 2)
        self.assertNotEqual(requests['q1']['context_id'], requests['q4']['context_id'])
        self.assertEqual(set(requests['q1']), {'id', 'context_id', 'messages', 'temperature', 'max_tokens', 'n', 'extra'})
        for row in requests.values():
            self.assertEqual((row['temperature'], row['max_tokens'], row['n']), (0, 2048, 1))
            self.assertEqual(row['extra'], {'chat_template_kwargs': {'enable_thinking': False}})
            shared = contexts[row['context_id']]['messages']
            self.assertIn('TRAIN RULES' if row['id'] in ('q1', 'q2', 'q3') else 'PUBLIC RULES', shared[0]['content'])
            self.assertIn('sales.csv', shared[1]['content'])
            self.assertLessEqual(len(shared[1]['content'].encode()), 18_000)
        code = {
            'q1': '''```python
def solve(frames, as_of):
    assert as_of == '2026-05-02'
    assert frames['sales.csv']['Identifier'].iloc[0] == '001'
    assert all(isinstance(v, str) for v in frames['sales.csv']['Value'])
    print('diagnostic output')
    return {'type': 'number', 'answer': sum(int(v) for v in frames['sales.csv']['Value'])}
```''',
            'q2': 'def solve(frames, as_of):\n    return {"type":"unanswerable","reason":"Dữ liệu không ghi"}',
            'q3': 'def solve(frames, as_of):\n    raise KeyError("missing column")',
            'q4': '```py\ndef solve(frames, as_of):\n    return {"type":"boolean","answer":True}\n```',
            'q5': 'Here is the code:\n```python\ndef solve(frames, as_of):\n    return {"type":"string","answer":"Wrong"}\n```',
        }
        calls = []
        async def fake_llm(request):
            calls.append(request['id'])
            self.assertEqual(len(request['messages']), 3)
            self.assertIn('as_of_date:', request['messages'][-1]['content'])
            return dict(choices=[dict(index=0, message=dict(content=code[request['id']]))],
                        usage=dict(prompt_tokens=100, completion_tokens=20))
        responses = run_dir / 'responses.jsonl'
        with contextlib.redirect_stdout(io.StringIO()):
            state = asyncio.run(run_batch(bundle, responses, concurrency=2, complete=fake_llm))
            resumed = asyncio.run(run_batch(bundle, responses, complete=fake_llm))
        self.assertEqual((state['completed'], resumed['resumed'], len(calls)), (5, 5, 5))
        from baseline import pot
        with patch('baseline.pot.read_shop', wraps=pot.read_shop) as reader:
            traces = execute_run(responses, run_dir, data, self.folder / 'cache')
            self.assertEqual(reader.call_count, 2)
            execute_run(responses, run_dir, data, self.folder / 'cache', splits=('train',))
            self.assertEqual(reader.call_count, 2)  # pickle reuse, and preserve public traces
        self.assertEqual(len(read_jsonl(run_dir / 'trace.jsonl')), 5)
        self.assertEqual(traces[0]['raw_answer'], dict(type='number', answer=30))
        self.assertIn('diagnostic output', traces[0]['stdout'])
        self.assertEqual(traces[2]['error_category'], 'execution_error')
        self.assertEqual(traces[2]['exception_type'], 'KeyError')
        self.assertEqual(read_jsonl(run_dir / 'train_pred.jsonl')['q3']['type'], 'abstain')
        eval_dir = self.folder / 'eval'
        with contextlib.redirect_stdout(io.StringIO()):
            train = evaluate(run_dir / 'train_pred.jsonl', 'train', data, eval_dir)
            public = evaluate(run_dir / 'public_pred.jsonl', 'train', self.folder/'eval_fixture', eval_dir)
            groups = analyze(run_dir, data, eval_dir)
        self.assertEqual((train['correct'], train['wrong'], train['abstain']), (2, 0, 1))
        self.assertEqual((public['correct'], public['wrong'], public['abstain']), (1, 1, 0))
        self.assertEqual(groups['Per shop']['shop-a'], Counter(correct=2, abstain=1))
        self.assertEqual(groups['Per answer type']['string']['wrong'], 1)
        report = (run_dir / 'report.md').read_text()
        self.assertIn('KeyError', report)
        self.assertIn('q5', report)
        self.assertIn('Per cluster', report)

    def test_prepare_deduplicates_full_prompts_and_only_uploads_two_files(self):
        source = self.folder / 'input.jsonl'
        prefix = [dict(role='system', content='shared' * 100), dict(role='user', content='README')]
        rows = [dict(id=str(i), messages=prefix + [dict(role='user', content=f'question {i}')]) for i in range(5)]
        write_jsonl(source, rows)
        bundle = prepare(source)
        self.assertEqual(len(read_jsonl(bundle / 'contexts.jsonl')), 1)
        self.assertLess(sum(p.stat().st_size for p in bundle.iterdir()), source.stat().st_size)
        with patch('scripts.cloud.push') as push:
            remote_in = push_batch(bundle, '/remote')
        self.assertEqual(remote_in, '/remote/batch')
        self.assertEqual(push.call_count, 2)
        self.assertTrue(push.call_args_list[0].args[0].endswith('llm/remote_runner.py'))
        self.assertEqual(Path(push.call_args_list[1].args[0]), bundle)
        (bundle / 'not-prompts.pickle').write_bytes(b'local-only')
        with self.assertRaises(ValueError), patch('scripts.cloud.push') as push:
            push_batch(bundle)
        push.assert_not_called()

    def test_cloud_orchestration_detaches_and_never_polls(self):
        source = self.folder / 'requests.jsonl'
        write_jsonl(source, [dict(id='one', messages=[dict(role='user', content='Q')])])
        output = self.folder / 'responses.jsonl'
        with patch('scripts.cloud.push') as push, patch('scripts.cloud.sh') as shell, patch('scripts.cloud.pull') as pull:
            job = run_cloud_batch(source, output, '/remote', concurrency=7)
            self.assertEqual(push.call_count, 2)
            shell.assert_called_once()
            command = shell.call_args.args[0]
            self.assertIn('nohup python /remote/remote_runner.py', command)
            self.assertIn('--concurrency 7', command)
            self.assertIn('< /dev/null & echo $!', command)
            pull.assert_not_called()
            collect(job['remote_out'], output)
            pull.assert_called_once_with('/remote/responses.jsonl', str(output))
        self.assertTrue(output.with_suffix('.job.json').exists())

    def test_runner_retries_concurrency_progress_partial_resume_and_failure(self):
        write_jsonl(self.folder / 'requests.jsonl', [dict(id=str(i), messages=[dict(role='user', content='Q')],
                    temperature=0, max_tokens=10, n=1, extra={}) for i in range(4)])
        write_jsonl(self.folder / 'contexts.jsonl', [])
        output = self.folder / 'out.jsonl'
        output.write_text('{"id":"0","choices":["old"],"usage":{}}\n{"id":')
        calls, active, maximum = Counter(), 0, 0
        async def fake(request):
            nonlocal active, maximum
            key = request['id']
            calls[key] += 1
            active += 1
            maximum = max(maximum, active)
            await asyncio.sleep(.025)
            active -= 1
            if key == '1' and calls[key] == 1:
                raise RuntimeError('transient')
            if key == '3':
                raise TimeoutError('persistent')
            return dict(choices=[dict(message=dict(content='code'))], usage={})
        with contextlib.redirect_stdout(io.StringIO()):
            state = asyncio.run(run_batch(self.folder, output, 2, 1, complete=fake, progress_interval=.01, retry_delay=0))
        self.assertEqual((state['resumed'], state['completed'], state['failed']), (1, 2, 1))
        self.assertEqual(calls, Counter({'1': 2, '2': 1, '3': 2}))
        self.assertLessEqual(maximum, 2)
        self.assertEqual(set(read_jsonl(output)), {'0', '1', '2'})
        progress = [json.loads(s) for s in (self.folder / 'progress.log').read_text().splitlines()]
        self.assertGreater(len(progress), 2)
        self.assertIn('eta_s', progress[-1])
        self.assertEqual(read_jsonl(self.folder / 'out_errors.jsonl')['3']['attempts'], 2)
        async def success(request):
            return dict(choices=[dict(message=dict(content='recovered'))], usage={})
        with contextlib.redirect_stdout(io.StringIO()):
            state = asyncio.run(run_batch(self.folder, output, complete=success))
        self.assertEqual((state['resumed'], state['completed']), (3, 1))

    def test_output_repair_rejects_interior_corruption(self):
        output = self.folder / 'out.jsonl'
        output.write_text('garbage\n{"id":"ok","choices":["x"]}\n')
        with self.assertRaises(ValueError):
            repair_output(output)
        output.write_text('{"id":"ok","choices":["x"]}')
        self.assertEqual(repair_output(output), {'ok'})
        self.assertTrue(output.read_bytes().endswith(b'\n'))

    def test_runner_stores_reasoning_separately_in_choice_order(self):
        write_jsonl(self.folder / 'requests.jsonl', [dict(id='json', messages=[dict(role='user', content='Q')],
                    temperature=0, max_tokens=8192, n=2, extra={})])
        write_jsonl(self.folder / 'contexts.jsonl', [])
        async def fake(request):
            return dict(choices=[dict(index=1, message=dict(content='{"b":2}')),
                                 dict(index=0, message=dict(content='{"a":1}', reasoning_content='private thought'))])
        output = self.folder / 'out.jsonl'
        with contextlib.redirect_stdout(io.StringIO()):
            state = asyncio.run(run_batch(self.folder, output, complete=fake, retries=0))
        self.assertEqual(state['completed'], 1)
        record = read_jsonl(output)['json']
        self.assertEqual(record['choices'], ['{"a":1}', '{"b":2}'])
        self.assertEqual(record['reasoning'], ['private thought', None])
        self.assertEqual(repair_output(output), {'json'})

    def test_all_cloud_transports_forward_generation_options_without_network(self):
        request = dict(messages=[dict(role='user', content='Q')], temperature=0, max_tokens=2048, n=1,
                       extra={'chat_template_kwargs': {'enable_thinking': False},
                              'structured_outputs': {'json': {'type': 'object'}}})
        response = dict(choices=[dict(index=0, message=dict(content='code'))], usage={})
        async def exercise(kind):
            if kind == 'openai':
                create = AsyncMock(return_value=SimpleNamespace(model_dump=lambda: response))
                client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)), close=AsyncMock())
                factory = Mock(return_value=client)
                modules = dict(openai=SimpleNamespace(AsyncOpenAI=factory))
            elif kind == 'aiohttp':
                result = SimpleNamespace(raise_for_status=Mock(), json=AsyncMock(return_value=response))
                manager = AsyncMock()
                manager.__aenter__.return_value = result
                client = SimpleNamespace(post=Mock(return_value=manager), close=AsyncMock())
                factory = Mock(return_value=client)
                modules = dict(openai=None, aiohttp=SimpleNamespace(ClientSession=factory, ClientTimeout=Mock()))
            else:
                result = SimpleNamespace(raise_for_status=Mock(), json=lambda: response)
                client = SimpleNamespace(post=AsyncMock(return_value=result), aclose=AsyncMock())
                factory = Mock(return_value=client)
                modules = dict(openai=None, aiohttp=None, httpx=SimpleNamespace(AsyncClient=factory))
            with patch.dict(sys.modules, modules):
                transport = Transport('http://localhost:8000/v1', 'qwen3-14b')
                self.assertEqual(await transport(request), response)
                self.assertEqual(transport.kind, kind)
                await transport.close()
            if kind == 'openai':
                create.assert_awaited_once_with(model='qwen3-14b', messages=request['messages'],
                                               temperature=0, max_tokens=2048, n=1, extra_body=request['extra'])
            else:
                args, kwargs = client.post.call_args
                self.assertEqual(args[0], 'http://localhost:8000/v1/chat/completions')
                self.assertEqual(kwargs['json']['chat_template_kwargs'], {'enable_thinking': False})
                self.assertEqual(kwargs['json']['structured_outputs'], request['extra']['structured_outputs'])
                self.assertEqual(kwargs['json']['model'], 'qwen3-14b')
                self.assertEqual(kwargs['json']['max_tokens'], 2048)
        for kind in ('openai', 'aiohttp', 'httpx'):
            with self.subTest(transport=kind):
                asyncio.run(exercise(kind))

    def test_cloud_pull_chunks_atomic_and_no_credentials_needed_for_import(self):
        remote = self.folder / 'remote.bin'
        local = self.folder / 'download' / 'local.bin'
        remote.write_bytes(bytes(range(256)) * 4)
        calls = []
        def fake_run(code, echo=False):
            calls.append(code)
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                exec(code, {})
            return True, 'remote log\n' + stdout.getvalue() + '\nremote log'
        with patch('scripts.cloud.run', side_effect=fake_run):
            cloud.pull(str(remote), str(local), chunk_mb=.0001)
        self.assertGreater(len(calls), 3)
        self.assertEqual(local.read_bytes(), remote.read_bytes())
        local.write_bytes(b'original')
        encoded = base64.b64encode(gzip.compress(remote.read_bytes()[:104])).decode()
        chunk_output = '__DM_BEGIN__\n' + '\n'.join(encoded[i:i + 76] for i in range(0, len(encoded), 76)) + '\n__DM_END__\n'
        with patch('scripts.cloud.run', side_effect=[(True, 'SIZE 1024\n'), (True, chunk_output), (False, 'failure')]):
            with self.assertRaises(RuntimeError):
                cloud.pull(str(remote), str(local), chunk_mb=.0001)
        self.assertEqual(local.read_bytes(), b'original')
        # The current protocol preserves the destination and leaves its partial
        # download for inspection when a chunk fails.
        self.assertEqual(local.with_name(local.name + '.part').read_bytes(), remote.read_bytes()[:104])

    def test_extraction_and_formats(self):
        code = 'import re\ndef solve(frames, as_of):\n    return {"type":"number","answer":0}'
        for text in (code, f'Explanation\n```python\n{code}\n```\nDone',
                     f'<think>ignored</think>\n```py\n{code}\n```', f'```python\n{code}'):
            self.assertEqual(extract_code(text), code)
        for text in ('no code', '```python\ndef solve(:\n```', 'async def solve(frames, as_of):\n pass'):
            with self.assertRaises(ValueError):
                extract_code(text)
        for answer in (dict(type='number', answer=1), dict(type='percent', answer=12.4),
                       dict(type='boolean', answer=False), dict(type='date', answer='2026-02'),
                       dict(type='string', answer='Tiếng Việt'), dict(type='list', answer=['a', 1]),
                       dict(type='table', answer=dict(columns=['Name', 'Value'], rows=[['a', 1]])),
                       dict(type='unanswerable', reason='missing')):
            self.assertTrue(valid_answer(answer), answer)
        for answer in (None, dict(type='number', answer=True), dict(type='number', answer='3'),
                       dict(type='number', answer=float('nan')), dict(type='date', answer='2026-02-31'),
                       dict(type='boolean', answer=1), dict(type='unanswerable', reason=1),
                       dict(type='number', answer=1, id='extra'), dict(type='abstain'),
                       dict(type='table', answer=dict(columns=['A'], rows=[['a', 1]]))):
            self.assertFalse(valid_answer(answer), answer)

    def test_executor_invalid_exception_timeout_and_mutation_isolation(self):
        folder = self.folder / 'shop'
        folder.mkdir()
        source = folder / 'source.csv'
        source.write_text('Name,Value\na,1\n')
        cache = cache_frames(folder, self.folder / 'cache')
        def execute(body, timeout=60):
            return execute_code('def solve(frames, as_of):\n' + body, cache, '2026-05-02', timeout)
        invalid = execute('    return {"type":"number","answer":"1"}')
        self.assertEqual(invalid['error_category'], 'invalid_format')
        exception = execute('    print("debug")\n    raise ValueError("bad parse")')
        self.assertEqual(exception['exception_type'], 'ValueError')
        self.assertIn('debug', exception['stdout'])
        timeout = execute('    while True: pass', timeout=.5)
        self.assertEqual(timeout['error_category'], 'timeout')
        execute('    frames["source.csv"].iloc[0, 0] = "changed"\n    return {"type":"number","answer":0}')
        fresh = execute('    return {"type":"string","answer":frames["source.csv"].iloc[0, 0]}')
        self.assertEqual(fresh['raw_answer']['answer'], 'a')
        source.write_text('Name,Value\na,2\nmore,3\n')
        self.assertNotEqual(cache_frames(folder, self.folder / 'cache'), cache)

    def test_missing_response_and_extraction_failure_abstain(self):
        data = self.fixture()
        responses = self.folder / 'responses.jsonl'
        write_jsonl(responses, [dict(id='q1', choices=['no Python here'])])
        traces = execute_run(responses, self.folder / 'run', data, self.folder / 'cache')
        self.assertEqual(traces[0]['error_category'], 'extraction_error')
        self.assertTrue(all(t['error_category'] == 'generation_error' for t in traces[1:]))
        self.assertTrue(all(p['type'] == 'abstain' for p in read_jsonl(self.folder / 'run/train_pred.jsonl').values()))


if __name__ == '__main__':
    unittest.main()
