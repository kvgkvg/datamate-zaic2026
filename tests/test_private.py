"""Offline proof of private split routing, archive boundaries and resume planning."""
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from scripts.common import shops, split_folder
from scripts.private_cloud import extract, steps, main


class PrivateCloudTests(unittest.TestCase):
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
