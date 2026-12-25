import contextlib
import importlib.util
import io
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('progress_workflow', ROOT / 'scripts/progress.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class SaveWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = pathlib.Path(self.temp.name)
        (root / 'state').mkdir()
        shutil.copy(ROOT / 'catalog.json', root / 'catalog.json')
        for name in ('progress.json', 'assessment-log.jsonl'):
            shutil.copy(ROOT / 'state' / name, root / 'state' / name)
        self.patches = [
            patch.object(p, 'ROOT', root), patch.object(p, 'CAT', root / 'catalog.json'),
            patch.object(p, 'STATE', root / 'state/progress.json'),
            patch.object(p, 'LOG', root / 'state/assessment-log.jsonl'),
            patch.object(p, 'BACKUPS', root / 'state/checkpoints'),
            patch.object(p, 'LOCK', root / 'state/.lock'),
        ]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def run_cli(self, *args):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['progress.py', *args]), contextlib.redirect_stdout(output):
            p.main()
        return output.getvalue()

    def state(self):
        return json.loads(p.STATE.read_text())

    def test_validation_rejects_bad_level_and_unknown_module(self):
        cat, state = p.load()
        state['modules'] = {'analysis': {'metric': {'level': True}}}
        with self.assertRaises(p.StateError):
            p.validate(cat, state)
        state['modules'] = {'analysis': {'invented': {'level': 1}}}
        with self.assertRaises(p.StateError):
            p.validate(cat, state)

    def test_invalid_assessment_does_not_write(self):
        before = p.STATE.read_bytes(), p.LOG.read_bytes()
        with self.assertRaises(p.StateError):
            self.run_cli('set', 'analysis', 'metric', '4', '--source', 'diagnostic',
                         '--note', 'claim', '--evidence', 'one answer')
        self.assertEqual(before, (p.STATE.read_bytes(), p.LOG.read_bytes()))

    def test_write_ahead_recovery_preserves_placement(self):
        before = p.STATE.read_bytes()
        self.run_cli('set', 'analysis', 'metric', '3', '--source', 'diagnostic', '--note', 'provisional check')
        after = self.state()
        self.assertEqual(after['placement_notes'], json.loads(before)['placement_notes'])
        self.assertEqual(after['modules']['analysis']['metric']['level'], 3)
        self.assertEqual(len(list(p.BACKUPS.iterdir())), 1)
        p.STATE.write_bytes(before)  # Simulate interruption after journal replacement.
        with self.assertRaises(p.StateError):
            p.load()
        self.run_cli('recover', '--confirm')
        self.assertEqual(self.state(), after)
        self.assertEqual(len(p.journal(p.LOG.read_bytes())), 1)

    def test_recovery_from_malformed_progress(self):
        self.run_cli('set', 'analysis', 'metric', '2', '--source', 'oral', '--note', 'partial proof')
        expected = self.state()
        p.STATE.write_text('{invalid')
        self.run_cli('recover', '--confirm')
        self.assertEqual(self.state(), expected)

    def test_checkpoint_restore_keeps_journal_history(self):
        output = self.run_cli('checkpoint')
        name = output.strip().split('/')[-1]
        self.run_cli('set', 'analysis', 'metric', '2', '--source', 'oral', '--note', 'partial proof')
        with self.assertRaises(p.StateError):
            self.run_cli('restore', name)
        self.run_cli('restore', name, '--confirm')
        self.assertEqual(self.state()['modules'], {})
        events = [r['event'] for r in p.journal(p.LOG.read_bytes())]
        self.assertEqual(events, ['set', 'restore'])

    def test_mastery_review_intervals_and_due_order(self):
        args = ('set', 'analysis', 'metric', '4', '--source', 'oral',
                '--note', 'two independent checks', '--evidence', 'proof and new problem')
        self.run_cli(*args)
        record = self.state()['modules']['analysis']['metric']
        self.assertEqual(record['review_date'], (p.today() + p.dt.timedelta(days=1)).isoformat())
        self.assertEqual(p.due_reviews(*p.load()), [])
        self.run_cli('set', 'analysis', 'metric', '4', '--source', 'review',
                     '--note', 'delayed recall', '--evidence', 'fresh proof and variant')
        record = self.state()['modules']['analysis']['metric']
        self.assertEqual(record['review_stage'], 1)
        self.assertEqual(record['review_date'], (p.today() + p.dt.timedelta(days=7)).isoformat())
        self.run_cli('set', 'analysis', 'metric', '4', '--source', 'review',
                     '--note', 'second review', '--evidence', 'fresh proof and variant',
                     '--review-date', p.today().isoformat())
        self.assertIn('analysis/metric', self.run_cli('review'))


if __name__ == '__main__':
    unittest.main()
