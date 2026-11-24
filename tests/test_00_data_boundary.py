"""Install a process-wide boundary before test discovery imports other tests."""
import os
import sys
import unittest


def deny_public_gold(event, args):
    if event == 'open' and isinstance(args[0],(str,bytes,os.PathLike)):
        if os.fsdecode(os.fspath(args[0])).replace('\\','/').rsplit('/',1)[-1] == 'submission_gold.jsonl':
            raise AssertionError('Unit tests must use synthetic train references; public gold access is forbidden')


sys.addaudithook(deny_public_gold)


class DataBoundaryTests(unittest.TestCase):
    def test_guard_rejects_reference_path_without_opening_it(self):
        with self.assertRaises(AssertionError):
            sys.audit('open','/synthetic/submission_gold.jsonl','r',0)
        deny_public_gold('open',('/synthetic/train/answers.jsonl','r',0))
