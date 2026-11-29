"""Offline proof of private split routing, archive boundaries and resume planning."""
import io
import argparse
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from unittest.mock import Mock

from scripts.common import shops, split_folder
from scripts.private_cloud import extract, steps, main
from scripts import private_cloud as cloud


class PrivateCloudTests(unittest.TestCase):
    def test_orchestrator_continues_resumes_and_explicitly_retries(self):
        from pipeline.common import write
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            out, source = root / 'artifacts/private', root / 'private_test_v2'
            for shop in ('expense', 'retail'):
                (source / 'data' / shop).mkdir(parents=True)
            write(source / 'questions.jsonl', [dict(id=shop, business_id=shop)
                                              for shop in ('expense', 'retail')])
            cloud.atomic_json(out / 'inputs/manifest.json', {'files': {}, 'calibration': {}})

            def subprocess(command, **kwargs):
                stage = command[command.index('--worker') + 1]
                if stage == 'canon' and command[command.index('--shop') + 1] == 'expense':
                    cloud.record_canon_failure('expense', 'No sales data at all: []')
                return Mock(poll=Mock(return_value=0), returncode=0)

            with patch.object(cloud, 'ROOT', root), patch.object(cloud, 'OUT', out), \
                    patch.object(cloud, 'RUN', out / 'run'), patch.object(cloud, 'cloud_only'), \
                    patch.object(cloud, 'source_hash', return_value='source'), \
                    patch.object(cloud, 'assets', return_value=[{'name': cloud.INPUT_ASSET}]), \
                    patch.object(cloud, 'download'), patch.object(cloud, 'extract'), \
                    patch.object(cloud, 'snapshot'), patch('signal.signal'), \
                    patch.dict('os.environ', {'GH_TOKEN': 'synthetic'}), \
                    patch('scripts.common.split_folder', return_value=source), \
                    patch('urllib.request.urlopen', side_effect=lambda *a, **k: io.BytesIO(
                        b'{"data": [{"id": "qwen3-14b"}]}')), \
                    patch('subprocess.Popen', side_effect=subprocess) as processes, \
                    patch('sys.stdout', new_callable=io.StringIO), \
                    patch('sys.argv', ['private_cloud']):
                main()
                state = json.loads((out / 'state.json').read_text())
                self.assertTrue(state['success'])
                self.assertIn('expense', state['canon_failed'])
                self.assertIn('retail/canon', state['completed'])
                self.assertIn('submission', state['completed'])
                processes.reset_mock()
                main()
                processes.assert_not_called()
                (out / 'run').mkdir()
                (out / 'run/marker').write_text('preserve samples')
                with patch('sys.argv', ['private_cloud', '--retry-canon-failed']):
                    main()
                self.assertEqual(processes.call_count, 5)  # canon, gen, exec, vote, submission
                self.assertEqual(len(list(out.glob('run-before-retry-*/marker'))), 1)

    def test_canon_failure_is_recorded_after_one_repair(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            out = root / 'artifacts/private'
            cloud.atomic_json(out / 'state.json', {'completed': []})
            cloud.atomic_json(out / 'profiles/expense.json', {'repair_rounds': 0})
            cloud.atomic_json(out / 'profiles/expense.report.json',
                              {'passed': False, 'error': 'No sales data at all: []'})
            args = argparse.Namespace(worker='canon', shop='expense', concurrency=1)
            original_worker = cloud.worker

            def repair(args):
                self.assertEqual((args.worker, args.phase), ('profile', 'repair'))
                cloud.atomic_json(out / 'profiles/expense.json', {'repair_rounds': 1})

            with patch.object(cloud, 'OUT', out), patch.object(cloud, 'cloud_only'), \
                    patch('scripts.common.split_folder', return_value=root), \
                    patch('canon.run.main', side_effect=SystemExit('Validation failures recorded')) as canon, \
                    patch.object(cloud, 'worker', side_effect=repair) as repaired, \
                    patch('sys.stdout', new_callable=io.StringIO):
                # Call the original function while intercepting its recursive repair call.
                original_worker(args)
                self.assertEqual(canon.call_count, 2)
                repaired.assert_called_once()
                state = json.loads((out / 'state.json').read_text())
                self.assertIn('No sales data at all', state['canon_failed']['expense']['reason'])
                self.assertEqual([key for key, _ in steps(['expense', 'retail'], state['canon_failed'])],
                                 [key for key, _ in steps(['retail'])])
                # Explicitly retrying canon does not spend another repair round.
                original_worker(args)
                repaired.assert_called_once()
                output = io.StringIO()
                with patch('sys.stdout', output):
                    cloud.failed_summary(state, {'q1': {'business_id': 'expense'},
                                                 'q2': {'business_id': 'expense'}})
                self.assertEqual(json.loads(output.getvalue())['canon_failed'][0]['question_count'], 2)

    def test_failed_shop_questions_are_filtered_and_submitted_as_abstains(self):
        from pipeline.common import read, write
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'private_test_v2'
            out, run = root / 'artifacts/private', root / 'artifacts/private/run'
            questions = [dict(id='e1', business_id='expense'), dict(id='r1', business_id='retail'),
                         dict(id='e2', business_id='expense')]
            write(source / 'questions.jsonl', questions)
            (source / 'rulebook.md').write_text('synthetic rules')
            (source / 'calendar.csv').write_text('date\n')
            cloud.atomic_json(out / 'state.json', {'canon_failed': {'expense': {'reason': 'no sales'}}})

            def pipeline(**kwargs):
                filtered = Path(kwargs['data_root']) / 'private_test_v2'
                self.assertEqual(read(filtered / 'questions.jsonl'), [questions[1]])
                self.assertEqual((filtered / 'rulebook.md').read_text(), 'synthetic rules')
                stage = kwargs['stage']
                if stage == 'vote':
                    write(run / 'pred_private.jsonl', [dict(id='r1', type='number', answer=7)])
                else:
                    write(run / ('specs.jsonl' if stage == 'gen' else 'exec.jsonl'),
                          [dict(id=f's{i}', question_id='r1') for i in range(10)])

            with patch.object(cloud, 'ROOT', root), patch.object(cloud, 'OUT', out), \
                    patch.object(cloud, 'RUN', run), patch.object(cloud, 'cloud_only'), \
                    patch('scripts.common.split_folder', return_value=source), \
                    patch('pipeline.run.run', side_effect=pipeline) as pipeline_run:
                for stage in ('gen', 'exec', 'vote', 'submission'):
                    cloud.worker(argparse.Namespace(worker=stage, concurrency=1))
                self.assertEqual(pipeline_run.call_count, 3)
                self.assertEqual(read(root / 'submission_private.jsonl'),
                                 [dict(id='e1', type='abstain'), dict(id='r1', type='number', answer=7),
                                  dict(id='e2', type='abstain')])
                # An entirely unsupported split needs no pipeline/LLM calls at all.
                cloud.atomic_json(out / 'state.json', {'canon_failed': {
                    'expense': {'reason': 'no sales'}, 'retail': {'reason': 'invalid'}}})
                pipeline_run.reset_mock()
                for stage in ('gen', 'exec', 'vote', 'submission'):
                    cloud.worker(argparse.Namespace(worker=stage, concurrency=1))
                pipeline_run.assert_not_called()
                self.assertEqual(read(root / 'submission_private.jsonl'),
                                 [dict(id=q['id'], type='abstain') for q in questions])

    def test_split_resolution_and_inventory_discovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for folder in ('train', 'public_test', 'private_test_v2'):
                (root / folder / 'data' / 'arbitrary-shop').mkdir(parents=True)
            self.assertEqual(split_folder('private', root), root / 'private_test_v2')
            self.assertEqual([split for split, _ in shops(data_root=root)],
                             ['train', 'public_test', 'private_test_v2'])
            with self.assertRaises(ValueError):
                split_folder('unknown', root)

    def test_archive_rejects_escape_and_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, symlink in [('../escape', False), ('private/link', True), ('unexpected/data', False)]:
                archive = root / 'test.tar.gz'
                with tarfile.open(archive, 'w:gz') as target:
                    info = tarfile.TarInfo(name)
                    if symlink:
                        info.type, info.linkname = tarfile.SYMTYPE, '/tmp'
                    target.addfile(info)
                with self.assertRaises(ValueError):
                    extract(archive, root / 'out', {'private'})
            with tarfile.open(archive, 'w:gz') as target:
                info = tarfile.TarInfo('private/state.json')
                info.size = 2
                target.addfile(info, io.BytesIO(b'{}'))
            extract(archive, root / 'out', {'private'})
            self.assertEqual((root / 'out/private/state.json').read_text(), '{}')

    def test_plan_includes_f_before_canon_and_dry_run_is_offline(self):
        plan = list(steps(['any-business']))
        self.assertEqual([key for key, _ in plan], ['any-business/inventory', 'any-business/A',
                         'any-business/B', 'any-business/C', 'any-business/F', 'any-business/canon',
                         'gen', 'exec', 'vote', 'submission'])
        with patch('sys.argv', ['private_cloud', '--dry-run']), patch('sys.stdout', new_callable=io.StringIO) as output, patch('urllib.request.urlopen', side_effect=AssertionError('network')):
            main()
        result = json.loads(output.getvalue())
        self.assertEqual((result['split'], result['n'], result['thinking']), ('private', 10, 'off'))
