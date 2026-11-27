"""Offline regressions for raw-video preservation through instance cleanup."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


HERE = Path(__file__).resolve().parents[1]


def load_module(filename, name):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LocalTransport:
    """Replace cloud transport; execute the real recovery shell and byte copies."""

    def __init__(self, testcase, controller, render_callback, results, expected, fail_raw_copy=False):
        self.testcase = testcase
        self.controller = controller
        self.render_callback = render_callback
        self.results = results
        self.expected = expected
        self.fail_raw_copy = fail_raw_copy
        self.created = False
        self.deleted = False
        self.raw_checked_before_delete = False

    def command(self, args, *, capture=False, timeout):
        args = list(map(str, args))
        if args[:2] == ['tnr', 'status']:
            return '[{"identifier":7}]' if self.created and not self.deleted else '[]'
        if args[:2] == ['tnr', 'create']:
            self.created = True
            return '{"identifier":7,"uuid":"offline-owned-instance"}'
        if args[:2] == ['tnr', 'connect']:
            return '{"ip":"127.0.0.1","port":2222,"key_file":"/tmp/offline-key"}'
        if args[:2] == ['tnr', 'delete']:
            self.testcase.assertEqual(args[2], '7')
            local = self.results / 'incomplete/s01_him/raw.mp4'
            if self.fail_raw_copy:
                partial = local.with_name('.raw.mp4.partial')
                self.testcase.assertFalse(local.exists(), 'Failed transfer was published as a complete raw copy')
                self.testcase.assertTrue(partial.is_file(), 'Partial raw bytes were lost before instance deletion')
                self.testcase.assertEqual(partial.read_bytes(), self.expected['raw'][:128])
            else:
                self.testcase.assertTrue(local.is_file(), 'Raw video was not copied locally before instance deletion')
                self.testcase.assertEqual(local.read_bytes(), self.expected['raw'],
                                          'Raw bytes changed before instance deletion')
            self.raw_checked_before_delete = True
            self.deleted = True
            return '{}'
        if args[:2] == ['tnr', 'scp']:
            remote = next((arg for arg in args[2:-1] if arg.startswith('7:')), None)
            if remote is not None:
                if self.fail_raw_copy and remote.endswith('/raw.mp4'):
                    Path(args[-1]).write_bytes(Path(remote.partition(':')[2]).read_bytes()[:128])
                    raise RuntimeError('injected raw transfer failure')
                shutil.copyfile(remote.partition(':')[2], args[-1])
            return ''
        if args[0] == 'ssh':
            remote = args[-1]
            if 'REA_RENDER' in remote:
                return self.render_callback()
            if 'REA_RECOVER' in remote:
                completed = subprocess.run(['bash', '-c', remote], capture_output=True,
                                           text=True, timeout=timeout, check=True)
                return completed.stdout
            if 'REA_SETUP' in remote:
                return ''
        # Recovery validation, if needed, uses the real local ffprobe boundary.
        if args[0] == 'ffprobe':
            completed = subprocess.run(args, capture_output=True, text=True,
                                       timeout=timeout, check=True)
            return completed.stdout
        raise AssertionError('Unexpected external command: ' + repr(args))


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe') and
                     importlib.util.find_spec('numpy'), 'FFmpeg, ffprobe and NumPy required')
class RawRecoveryTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.prepare = load_module('prepare.py', '_rea_raw_recovery_prepare')
        # render.py's absolute prepare import must not reuse another test module.
        with patch.dict(sys.modules, {'prepare': self.prepare}):
            self.render = load_module('render.py', '_rea_raw_recovery_render')
        self.controller = load_module('thunder_session.py', '_rea_raw_recovery_controller')
        self.frames = np.linspace(0, 1, 9 * 32 * 48 * 3, dtype=np.float32).reshape((1, 9, 32, 48, 3))

    def fixture(self, root):
        runner, job, results = root / 'runner', root / 'job', root / 'results'
        runner.mkdir()
        job.mkdir()
        # Input freezing is outside this regression. The real controller still
        # checks runner files, upload archives and fresh output destinations.
        for name in self.controller.RUNNER_FILES:
            (runner / name).write_text('offline fixture\n')
        (runner / 'prepare.py').write_text(
            'import json\ndef validate_job(job):\n'
            '    return json.loads((job / "manifest.json").read_text())\n')
        shots = []
        for name in ('s01_him', 's02_her'):
            (job / name).mkdir()
            (job / name / 'input.mp4').write_bytes(b'input unused by synthetic pipeline')
            shots.append({'name': name, 'video': name + '/input.mp4', 'prompt': 'synthetic subject',
                          'model_frames': 9, 'source_frames': 7,
                          'native_geometry': {'width': 48, 'height': 32}})
        manifest = {'shots': shots, 'pins': self.prepare.load_pins(),
                    'settings': dict(self.prepare.SETTINGS, width=48, height=32),
                    'negative_prompt': self.prepare.NEGATIVE_PROMPT}
        (job / 'manifest.json').write_text(json.dumps(manifest))
        log = root / 'remote-session.log'
        log.write_text('offline export failure log\n')
        return runner, job, results, manifest, log

    def run_failure_through_cleanup(self, failure_stage, fail_raw_copy=False):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runner, job, results, manifest, log = self.fixture(root)
            expected = {}
            message = 'injected ' + failure_stage + ' failure'

            def fail_preview(raw, destination, frame_count):
                expected['raw'] = raw.read_bytes()
                raise RuntimeError(message)

            def fail_probe(path):
                expected['raw'] = (path.parent / 'raw.mp4').read_bytes()
                raise RuntimeError(message)

            def render_callback():
                self.render.render_shot(lambda **_: SimpleNamespace(frames=self.frames),
                                        job, manifest, manifest['shots'][0], [object()])

            cloud = LocalTransport(self, self.controller, render_callback, results, expected, fail_raw_copy)
            error = None
            with ExitStack() as stack:
                stack.enter_context(patch.object(self.controller, 'REMOTE_JOB', str(job)))
                stack.enter_context(patch.object(self.controller, 'REMOTE_LOG', str(log)))
                stack.enter_context(patch.object(self.controller, 'command', side_effect=cloud.command))
                stack.enter_context(patch.object(self.controller.time, 'sleep', lambda _: None))
                stack.enter_context(patch.dict(sys.modules))
                stack.enter_context(redirect_stdout(io.StringIO()))
                stack.enter_context(redirect_stderr(io.StringIO()))
                if failure_stage == 'preview export':
                    stack.enter_context(patch.object(self.render, 'export_preview', side_effect=fail_preview))
                else:
                    stack.enter_context(patch.object(self.render, 'probe_video', side_effect=fail_probe))
                try:
                    self.controller.session(runner, job, results, budget_usd=3, hourly_usd=5.3)
                except BaseException as caught:
                    error = caught

            self.assertIn('raw', expected, 'Failure injection ran before a real raw encode completed')
            self.assertTrue(cloud.raw_checked_before_delete,
                            'Cleanup reached deletion without a local raw copy; observed error: ' + str(error))
            self.assertTrue(cloud.deleted)
            self.assertIsInstance(error, RuntimeError)
            self.assertIn(message, str(error), 'Cleanup must preserve the original export failure')
            raw = results / 'incomplete/s01_him/raw.mp4'
            self.assertEqual((job / 'out/.incomplete-s01_him/raw.mp4').read_bytes(), expected['raw'])
            if fail_raw_copy:
                self.assertFalse(raw.exists())
                self.assertEqual(raw.with_name('.raw.mp4.partial').read_bytes(), expected['raw'][:128])
            else:
                self.assertEqual(raw.read_bytes(), expected['raw'])
                self.assertEqual(self.prepare.probe_video(raw)['frames'], 9)
            self.assertFalse((job / 'out/s01_him').exists())
            self.assertFalse((results / 'out/s01_him').exists())
            record = json.loads((results / 'session.json').read_text())
            self.assertEqual(record['recovered_raw_shots'], [] if fail_raw_copy else ['s01_him'])
            if fail_raw_copy:
                self.assertTrue(any('injected raw transfer failure' in error for error in record['recovery_errors']))
            self.assertEqual(record['recovered_shots'], [])
            self.assertTrue(record['deletion_confirmed'])
            self.assertEqual((results / 'session.log').read_bytes(), log.read_bytes())

    def test_preview_export_failure_preserves_raw_locally_before_instance_cleanup(self):
        self.run_failure_through_cleanup('preview export')

    def test_post_preview_probe_failure_preserves_raw_locally_before_instance_cleanup(self):
        self.run_failure_through_cleanup('post-preview probe')

    def test_failed_raw_transfer_retains_partial_bytes_and_still_attempts_cleanup(self):
        self.run_failure_through_cleanup('preview export', fail_raw_copy=True)

    def test_raw_encoder_failure_retains_nonempty_possibly_truncated_raw(self):
        with tempfile.TemporaryDirectory() as directory:
            _, job, _, manifest, _ = self.fixture(Path(directory))

            def incomplete_encode(frames, destination):
                destination.write_bytes(b'incomplete H264 stream')
                raise RuntimeError('raw encoder failed after writing bytes')

            with patch.object(self.render, 'export_frames', side_effect=incomplete_encode):
                with self.assertRaisesRegex(RuntimeError, 'raw encoder failed after writing bytes'):
                    self.render.render_shot(lambda **_: SimpleNamespace(frames=self.frames),
                                            job, manifest, manifest['shots'][0], [object()])
            self.assertFalse((job / 'out/s01_him').exists())
            raw = job / 'out/.incomplete-s01_him/raw.mp4'
            self.assertTrue(raw.is_file(), 'Nonempty raw bytes must survive encoder failure')
            self.assertEqual(raw.read_bytes(), b'incomplete H264 stream')

    def test_export_failure_without_raw_removes_empty_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            _, job, _, manifest, _ = self.fixture(Path(directory))
            with patch.object(self.render, 'export_frames', side_effect=RuntimeError('raw encoder failed')):
                with self.assertRaisesRegex(RuntimeError, 'raw encoder failed'):
                    self.render.render_shot(lambda **_: SimpleNamespace(frames=self.frames),
                                            job, manifest, manifest['shots'][0], [object()])
            self.assertFalse((job / 'out/s01_him').exists())
            self.assertEqual(list((job / 'out').iterdir()), [])

    def test_stale_incomplete_raw_is_rejected_before_inference(self):
        with tempfile.TemporaryDirectory() as directory:
            _, job, _, manifest, _ = self.fixture(Path(directory))
            stale = job / 'out/.incomplete-s01_him'
            stale.mkdir(parents=True)
            (stale / 'raw.mp4').write_bytes(b'previous raw must survive')
            calls = []

            def pipeline(**kwargs):
                calls.append(kwargs)
                return SimpleNamespace(frames=self.frames)

            caught = None
            try:
                self.render.render_shot(pipeline, job, manifest, manifest['shots'][0], [object()])
            except FileExistsError as error:
                caught = error
            self.assertEqual(calls, [], 'Stale incomplete output must be rejected before expensive inference')
            self.assertIsNotNone(caught)
            self.assertEqual((stale / 'raw.mp4').read_bytes(), b'previous raw must survive')
            self.assertFalse((job / 'out/s01_him').exists())


if __name__ == '__main__':
    unittest.main()
