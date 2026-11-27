"""Offline lifecycle tests. The command boundary never contacts Thunder."""
import importlib.util
import hashlib
import io
import json
import os
import re
from pathlib import Path
import signal
import shutil
import shlex
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]


def load():
    path = HERE / 'thunder_session.py'
    if not path.exists():
        raise AssertionError('The disposable session controller is not implemented')
    spec = importlib.util.spec_from_file_location('univideo_thunder_session', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FakeCloud:
    """Only subprocess I/O is replaced; lifecycle and filesystem writes are real."""
    def __init__(self, failure=None, completed=('s01_him', 's02_her')):
        self.failure = failure
        self.completed = completed
        self.calls = []
        self.now = 100.0
        self.created = False
        self.deleted = False
        self.create_elapsed = 0
        self.setup_elapsed = 0
        self.other_instance_after_delete = False
        self.upload_contents = {}

    def clock(self):
        return self.now

    def command(self, args, *, capture=False, timeout):
        args = list(map(str, args))
        self.calls.append((args, timeout, self.now))
        if args[:2] == ['tnr', 'status']:
            if not self.created or self.deleted:
                return '[{"identifier":99}]' if self.deleted and self.other_instance_after_delete else '[]'
            return '[{"identifier":7}]'
        if args[:2] == ['tnr', 'create']:
            self.created = True
            self.now += self.create_elapsed
            if self.failure == 'ambiguous_create':
                raise subprocess.TimeoutExpired(args, timeout)
            return '{"identifier":7,"uuid":"owned-instance"}'
        if args[:2] == ['tnr', 'delete']:
            if self.failure == 'delete':
                raise RuntimeError('network delete failed')
            self.deleted = True
            return '{}'
        if args[:2] == ['tnr', 'connect']:
            if self.failure == 'connect':
                raise RuntimeError('connect failed')
            return '{"ip":"127.0.0.1","port":2222,"key_file":"/tmp/offline-key"}'
        if args[0] == 'ssh':
            remote = args[-1]
            if 'REA_RECOVER' in remote:
                return ''.join(name + '\n' for name in self.completed)
            if 'REA_RENDER' in remote:
                if self.failure == 'interrupt':
                    raise KeyboardInterrupt()
                if self.failure == 'render':
                    raise RuntimeError('render failed')
                return 'REA_STARTED\n'
            if 'REA_POLL' in remote:
                if self.failure == 'lost':
                    raise subprocess.CalledProcessError(255, args, output='')
                if self.failure == 'vanished':
                    return 'missing\n'
                return 'exit:1\n' if self.failure == 'render_exit' else 'exit:0\n'
            elif 'REA_SETUP' in remote:
                self.now += self.setup_elapsed
                if self.failure == 'setup':
                    raise RuntimeError('setup failed')
            return ''
        if args[:2] == ['tnr', 'scp']:
            remote = next((arg for arg in args[2:-1] if arg.startswith('7:')), None)
            if remote and remote.endswith('session.log'):
                Path(args[-1]).write_text('remote log\n')
            elif remote:
                if self.failure == 'download':
                    raise RuntimeError('download failed')
                destination = Path(args[-1])
                destination.write_bytes(b'{}' if remote.endswith('json') else b'complete-video')
            elif self.failure == 'upload':
                raise RuntimeError('upload failed')
            else:
                for source in args[2:-1]:
                    with tarfile.open(source) as archive:
                        self.upload_contents[Path(source).name] = archive.getnames()
            return ''
        raise AssertionError('Unexpected external command: ' + repr(args))


class SessionTests(unittest.TestCase):
    def fixture(self, root):
        root = Path(root)
        runner = root / 'runner'
        runner.mkdir()
        for name in ('bootstrap.sh', 'pins.json', 'requirements.txt', 'download_models.py', 'render.py'):
            (runner / name).write_text('fixture\n')
        (runner / 'prepare.py').write_text('def validate_job(job):\n    return {"shots": []}\n')
        job = root / 'job'
        job.mkdir()
        (job / 'manifest.json').write_text('{}')
        for shot in ('s01_him', 's02_her'):
            (job / shot).mkdir()
            (job / shot / 'input.mp4').write_bytes(b'input')
        return runner, job, root / 'results'

    def run_session(self, module, cloud, runner, job, results, **kwargs):
        with patch.object(module, 'command', side_effect=cloud.command), patch.object(module, 'validate_recovered_shot'), patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', lambda _: None), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return module.session(runner, job, results, budget_usd=3, hourly_usd=5.3, **kwargs)

    def test_single_shot_job_succeeds_when_only_that_shot_is_recovered(self):
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            (runner / 'prepare.py').write_text('def validate_job(job):\n    return {"shots": [], "render_order": ["s02_her"]}\n')
            cloud = FakeCloud(completed=('s02_her',))
            self.run_session(module, cloud, runner, job, results)
            self.assertEqual(json.loads((results / 'session.json').read_text())['recovered_shots'], ['s02_her'])
            self.assertTrue(cloud.deleted)
            # A full job that recovers only one shot still fails loudly.
            (runner / 'prepare.py').write_text('def validate_job(job):\n    return {"shots": [], "render_order": ["s02_her", "s01_him"]}\n')
            with self.assertRaisesRegex(RuntimeError, 's01_him'):
                self.run_session(module, FakeCloud(completed=('s02_her',)), runner, job, Path(directory) / 'results2')

    def test_unanswered_launch_retries_for_the_contact_grace_then_deletes(self):
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            cloud = FakeCloud()
            launches = []

            def command(args, *, capture=False, timeout):
                if str(args[0]) == 'ssh' and 'REA_RENDER' in str(args[-1]):
                    launches.append(cloud.now)
                    raise subprocess.CalledProcessError(255, args, output='')
                return cloud.command(args, capture=capture, timeout=timeout)

            def sleep(seconds):
                cloud.now += seconds

            with patch.object(module, 'command', side_effect=command), patch.object(module, 'validate_recovered_shot'), \
                    patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', sleep), \
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError, 'Launch unconfirmed'):
                    module.session(runner, job, results, budget_usd=3, hourly_usd=5.3)
            # Far more than the old three tries, bounded by the 600 s grace, and never polled.
            self.assertGreater(len(launches), 3)
            self.assertLessEqual(launches[-1] - launches[0], module.LOST_CONTACT_SECONDS)
            self.assertFalse(any('REA_POLL' in call[0][-1] for call in cloud.calls))
            self.assertTrue(cloud.deleted)

    def test_default_and_help_never_call_commands(self):
        # A default path that enters session() would spend money without --run.
        module = load()
        for argv in ([], ['--help']):
            with self.subTest(argv=argv), patch.object(module, 'command', side_effect=AssertionError('cloud call')), redirect_stdout(io.StringIO()) as output:
                try:
                    code = module.main(argv)
                except SystemExit as error:
                    code = error.code
                self.assertIn(code, (0, None))
                self.assertIn('--run', output.getvalue())

    def test_shell_entrypoint_default_and_help_never_invoke_tnr(self):
        self.assertTrue((HERE / 'thunder_run.sh').is_file(), 'Shell entrypoint is not implemented')
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / 'called'
            fake = Path(directory) / 'tnr'
            fake.write_text('#!/bin/sh\ntouch "$TNR_TEST_MARKER"\nexit 91\n')
            fake.chmod(0o755)
            env = dict(os.environ, PATH=directory + ':' + os.environ['PATH'], TNR_TEST_MARKER=str(marker))
            for argv in ([], ['--help']):
                result = subprocess.run(['bash', str(HERE / 'thunder_run.sh'), *argv], env=env, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(marker.exists())

    def test_run_requires_job_and_explicit_total_hourly_rate(self):
        module = load()
        for argv in (['--run'], ['--run', '--job', '/missing'], ['--run', '--hourly-usd', '2']):
            with self.subTest(argv=argv), patch.object(module, 'command', side_effect=AssertionError('cloud call')), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    module.main(argv)
                self.assertEqual(raised.exception.code, 2)

    def test_nonfinite_nonpositive_and_exhausted_budgets_are_rejected(self):
        module = load()
        invalid = (('--budget-usd', 'nan'), ('--budget-usd', 'inf'), ('--budget-usd', '-1'), ('--budget-usd', '0'), ('--budget-usd', '0.35'), ('--hourly-usd', 'nan'), ('--hourly-usd', 'inf'), ('--hourly-usd', '0'), ('--hourly-usd', '-2'))
        for option, value in invalid:
            with self.subTest(option=option, value=value), patch.object(module, 'command', side_effect=AssertionError('cloud call')), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    module.main([option, value])

    def test_deadline_consumes_create_and_setup_time(self):
        # $2.65 at $5.30/h is exactly1800 work seconds, including provisioning.
        module = load()
        cloud = FakeCloud()
        cloud.create_elapsed = 120
        cloud.setup_elapsed = 80
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            self.run_session(module, cloud, runner, job, results)
            render = next(args for args, _, _ in cloud.calls if args[0] == 'ssh' and 'REA_RENDER' in args[-1])
            remote_seconds = float(re.search(r'--kill-after=1s ([0-9.]+)s', render[-1]).group(1))
            self.assertLessEqual(remote_seconds, 1600)
            self.assertGreater(remote_seconds, 1590)
            self.assertIn('instance-id.txt', [path.name for path in results.iterdir()])
            for args, timeout, at in cloud.calls:
                if args[:2] != ['tnr', 'status'] and args[:2] != ['tnr', 'delete'] and not any('REA_RECOVER' in arg or arg.startswith('7:') for arg in args):
                    self.assertLessEqual(timeout, 1900 - at + 1e-6)

    def test_budget_expiring_during_create_stops_setup_and_deletes(self):
        module = load()
        cloud = FakeCloud()
        cloud.create_elapsed = 1801
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with self.assertRaises(TimeoutError):
                self.run_session(module, cloud, runner, job, results)
            self.assertTrue(cloud.deleted)
            self.assertFalse(any(args[:2] == ['tnr', 'connect'] for args, _, _ in cloud.calls))

    def test_every_post_create_failure_deletes_only_owned_instance(self):
        module = load()
        for failure in ('connect', 'setup', 'upload', 'render', 'download', 'interrupt', None):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                runner, job, results = self.fixture(directory)
                cloud = FakeCloud(failure)
                if failure:
                    with self.assertRaises((RuntimeError, KeyboardInterrupt)):
                        self.run_session(module, cloud, runner, job, results)
                else:
                    self.run_session(module, cloud, runner, job, results)
                self.assertTrue(cloud.deleted)
                deleted = [args[2] for args, _, _ in cloud.calls if args[:2] == ['tnr', 'delete']]
                self.assertTrue(deleted)
                self.assertEqual(set(deleted), {'7'})

    def test_completed_outputs_and_logs_are_saved_before_delete_after_render_failure(self):
        module = load()
        cloud = FakeCloud('render', completed=('s01_him',))
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with self.assertRaisesRegex(RuntimeError, 'render failed'):
                self.run_session(module, cloud, runner, job, results)
            for name in ('raw.mp4', 'video.mp4', 'metadata.json'):
                self.assertTrue((results / 'out' / 's01_him' / name).is_file())
            self.assertEqual((results / 'session.log').read_text(), 'remote log\n')
            deletion = next(index for index, (args, _, _) in enumerate(cloud.calls) if args[:2] == ['tnr', 'delete'])
            downloads = [index for index, (args, _, _) in enumerate(cloud.calls) if args[:2] == ['tnr', 'scp'] and any(arg.startswith('7:') for arg in args[2:-1])]
            self.assertTrue(downloads and all(index < deletion for index in downloads))

    def test_existing_instance_blocks_create(self):
        module = load()
        cloud = FakeCloud()
        cloud.created = True
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with self.assertRaisesRegex(RuntimeError, 'Existing'):
                self.run_session(module, cloud, runner, job, results)
            self.assertFalse(any(args[:2] == ['tnr', 'create'] for args, _, _ in cloud.calls))
            self.assertFalse(cloud.deleted)

    def test_ambiguous_create_is_not_retried_or_blindly_deleted(self):
        module = load()
        cloud = FakeCloud('ambiguous_create')
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with self.assertRaises(subprocess.TimeoutExpired):
                self.run_session(module, cloud, runner, job, results)
            self.assertEqual(sum(args[:2] == ['tnr', 'create'] for args, _, _ in cloud.calls), 1)
            self.assertFalse(any(args[:2] == ['tnr', 'delete'] for args, _, _ in cloud.calls))

    def test_delete_verification_checks_owned_id_not_empty_account(self):
        module = load()
        cloud = FakeCloud()
        cloud.other_instance_after_delete = True
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            self.run_session(module, cloud, runner, job, results)
            self.assertTrue(cloud.deleted)

    def test_failed_delete_raises_explicit_unconfirmed_error(self):
        module = load()
        cloud = FakeCloud('delete')
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with self.assertRaisesRegex(RuntimeError, 'DELETION NOT CONFIRMED.*7'):
                self.run_session(module, cloud, runner, job, results)
            self.assertFalse(cloud.deleted)

    def test_reused_results_and_stale_job_outputs_are_rejected_before_cloud(self):
        module = load()
        for reuse in ('results', 'job'):
            with self.subTest(reuse=reuse), tempfile.TemporaryDirectory() as directory:
                runner, job, results = self.fixture(directory)
                if reuse == 'results':
                    results.mkdir()
                else:
                    (job / 'out').mkdir()
                    (job / 'out' / 'stale.mp4').write_bytes(b'old')
                cloud = FakeCloud()
                with self.assertRaises((FileExistsError, ValueError)):
                    self.run_session(module, cloud, runner, job, results)
                self.assertEqual(cloud.calls, [])

    def test_portable_job_and_only_runner_files_are_uploaded(self):
        module = load()
        cloud = FakeCloud()
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            (runner / 'secret-unrelated.txt').write_text('never upload')
            self.run_session(module, cloud, runner, job, results)
            uploads = [args for args, _, _ in cloud.calls if args[:2] == ['tnr', 'scp'] and not any(arg.startswith('7:') for arg in args[2:-1])]
            self.assertFalse(any('secret-unrelated' in ' '.join(args) for args in uploads))
            self.assertTrue(any(args[-1] == '7:/home/ubuntu/' for args in uploads))
            self.assertEqual(set(cloud.upload_contents['runner.tar.gz']), {'bootstrap.sh', 'pins.json', 'requirements.txt', 'download_models.py', 'render.py', 'prepare.py'})
            self.assertTrue({'manifest.json', 's01_him/input.mp4', 's02_her/input.mp4'} <= set(cloud.upload_contents['job.tar.gz']))
            self.assertFalse(any('-r' in args for args in uploads))

    def test_high_rate_reserves_the_whole_bounded_cleanup_window(self):
        # At$36/h cleanup's165seconds cost$1.65, leaving135workseconds from$3.
        module = load()
        self.assertAlmostEqual(module.work_seconds(3, 36), 135)
        with self.assertRaises(ValueError):
            module.work_seconds(1, 36)

    def test_unexpected_recovery_error_still_deletes_owned_instance(self):
        module = load()
        cloud = FakeCloud()
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with patch.object(module, 'recover_outputs', side_effect=RuntimeError('local recovery crashed')):
                with self.assertRaises(RuntimeError):
                    self.run_session(module, cloud, runner, job, results)
            self.assertTrue(cloud.deleted)

    def test_invalid_completed_remote_files_are_retained_without_publishing(self):
        module = load()
        cloud = FakeCloud()
        with tempfile.TemporaryDirectory() as directory:
            runner, job, results = self.fixture(directory)
            with patch.object(module, 'command', side_effect=cloud.command), patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', lambda _: None), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError, 'complete exports were not recovered'):
                    module.session(runner, job, results, budget_usd=3, hourly_usd=5.3)
            self.assertTrue(cloud.deleted)
            self.assertFalse((results / 'out' / 's01_him').exists())
            self.assertTrue((results / '.recover-s01_him' / 'raw.mp4').is_file())

    def test_signals_during_render_or_cleanup_finish_deletion_and_restore_handlers(self):
        module = load()
        for sig, stage in ((signal.SIGTERM, 'REA_RENDER'), (signal.SIGINT, 'REA_RENDER'), (signal.SIGTERM, 'REA_RECOVER')):
            with self.subTest(signal=sig, stage=stage), tempfile.TemporaryDirectory() as directory:
                runner, job, results = self.fixture(directory)
                cloud = FakeCloud()
                previous = {item: signal.getsignal(item) for item in (signal.SIGINT, signal.SIGTERM)}
                sent = False

                def invoke(args, **kwargs):
                    nonlocal sent
                    if not sent and args[0] == 'ssh' and stage in args[-1]:
                        sent = True
                        signal.raise_signal(sig)
                    return cloud.command(args, **kwargs)

                with patch.object(module, 'HERE', runner), patch.object(module, 'command', side_effect=invoke), patch.object(module, 'validate_recovered_shot'), patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', lambda _: None), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    if stage == 'REA_RENDER':
                        with self.assertRaises(SystemExit) as raised:
                            module.main(['--run', '--job', str(job), '--results-dir', str(results), '--hourly-usd', '5.3'])
                        self.assertEqual(raised.exception.code, 128 + sig)
                    else:
                        self.assertEqual(module.main(['--run', '--job', str(job), '--results-dir', str(results), '--hourly-usd', '5.3']), 0)
                self.assertTrue(sent)
                self.assertTrue(cloud.deleted)
                self.assertEqual({item: signal.getsignal(item) for item in previous}, previous)


class LocalShellCloud(FakeCloud):
    """Run the controller's real launch and poll shell locally; Thunder stays fake."""
    def __init__(self, root, dropped_polls=0, lose_launch_reply=False, on_last_drop=None):
        super().__init__()
        bin_dir = root / 'bin'
        bin_dir.mkdir()
        # macOS lacks GNU timeout and setsid; these stubs only drop their options.
        for name, body in (('timeout', 'shift 3\nexec "$@"'), ('setsid', 'exec "$@"')):
            (bin_dir / name).write_text('#!/bin/sh\n' + body + '\n')
            (bin_dir / name).chmod(0o755)
        self.env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}')
        self.dropped_polls = dropped_polls
        self.lose_launch_reply = int(lose_launch_reply)  # True loses one reply
        self.on_last_drop = on_last_drop
        self.launch_outputs = []

    def shell(self, args, script):
        result = subprocess.run(['bash', '-c', script], capture_output=True, text=True, timeout=20, env=self.env)
        if result.returncode:
            raise subprocess.CalledProcessError(result.returncode, args, output=result.stdout, stderr=result.stderr)
        return result.stdout

    def command(self, args, *, capture=False, timeout):
        args = list(map(str, args))
        if args[0] == 'ssh' and 'REA_RENDER' in args[-1]:
            self.calls.append((args, timeout, self.now))
            output = self.shell(args, shlex.split(args[-1])[2])
            self.launch_outputs.append(output)
            if self.lose_launch_reply:
                self.lose_launch_reply -= 1
                raise subprocess.CalledProcessError(255, args, output='', stderr='connection reset')
            return output
        if args[0] == 'ssh' and 'REA_POLL' in args[-1]:
            self.calls.append((args, timeout, self.now))
            threading.Event().wait(0.05)  # time.sleep is patched out in the controller
            if self.dropped_polls:
                self.dropped_polls -= 1
                if not self.dropped_polls and self.on_last_drop:
                    self.on_last_drop()
                raise subprocess.CalledProcessError(255, args, output='', stderr="Can't assign requested address")
            return self.shell(args, args[-1])
        if args[:2] == ['tnr', 'scp'] and args[2].startswith('7:') and args[2].endswith('session.log'):
            self.calls.append((args, timeout, self.now))
            shutil.copyfile(args[2].partition(':')[2], args[-1])
            return ''
        return super().command(args, capture=capture, timeout=timeout)


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Real FFmpeg required for prepared job validation')
class ShellLoggingTests(unittest.TestCase):
    def prepared_fixture(self, root):
        """Keep the manifest, hashes, clips and validator real; no cloud or model I/O."""
        runner = root / 'runner'
        runner.mkdir()
        for name in load().RUNNER_FILES:
            shutil.copyfile(HERE / name, runner / name)
        spec = importlib.util.spec_from_file_location('univideo_prepare_log_test', runner / 'prepare.py')
        prepare = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prepare)
        media = root / 'media'
        media.mkdir()
        source = root / 'source.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-f', 'lavfi', '-i',
                        'color=c=black:s=64x48:r=24', '-frames:v', '76', '-an',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(source)],
                       check=True, capture_output=True, timeout=15)
        for who in ('him', 'her'):
            subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-f', 'lavfi', '-i',
                            'color=c=white:s=64x48', '-frames:v', '1', '-update', '1',
                            str(media / (who + '_reference.jpg'))],
                           check=True, capture_output=True, timeout=15)
        job = root / 'rea-univideo-job'
        crop_file = root / 'reference-crops.json'
        crop_file.write_text(json.dumps({'schema_version': 1,
                                        'boxes': {'him': [8, 4, 40, 36], 'her': [8, 4, 40, 36]}}))
        prepare.prepare_job(job, source, media, HERE.parent / 'rented/shots_full.csv',
                            HERE.parents[1] / 'evidence/kling-4-omni-2026-10-27/successful-prompt.txt',
                            crop_file=crop_file)
        return runner, job, prepare

    def test_live_shell_log_is_outside_validated_job_and_recovered(self):
        # Moving tee back into the job must fail the real bootstrap validation.
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runner, job, _ = self.prepared_fixture(root)
            sibling_log = root / Path(module.REMOTE_LOG).relative_to(Path(module.REMOTE_JOB).parent)
            observed = root / 'validation-state.json'
            bootstrap = '\n'.join((
                '#!/usr/bin/env bash', 'set -euo pipefail',
                shlex.quote(sys.executable) + ' - ' + ' '.join(map(shlex.quote, (
                    str(runner), str(job), str(sibling_log), str(observed)))) + " <<'PY'",
                'import json, sys, time', 'from pathlib import Path',
                'sys.path.insert(0, sys.argv[1])', 'from prepare import validate_job',
                'job, log, observed = map(Path, sys.argv[2:])',
                'deadline = time.monotonic() + 5',
                "while not log.exists() and not (job / 'session.log').exists():",
                "    if time.monotonic() >= deadline: raise TimeoutError('tee did not create a live log')",
                '    time.sleep(0.01)',
                "observed.write_text(json.dumps({'sibling_log_exists': log.is_file(),",
                "    'job_log_exists': (job / 'session.log').exists(),",
                "    'job_files': sorted(str(path.relative_to(job)) for path in job.rglob('*') if path.is_file())}))",
                'validate_job(job)', "print('validated frozen job while live tee log exists', flush=True)",
                'PY', ''))
            (runner / 'bootstrap.sh').write_text(bootstrap)

            cloud = LocalShellCloud(root)
            results = root / 'results'
            with patch.object(module, 'REMOTE_RUNNER', str(runner)), patch.object(module, 'REMOTE_JOB', str(job)), patch.object(module, 'REMOTE_LOG', str(sibling_log)), patch.object(module, 'REMOTE_RUN', str(root / 'run')):
                try:
                    SessionTests().run_session(module, cloud, runner, job, results)
                except subprocess.CalledProcessError as error:
                    self.fail('Actual local shell pipeline failed:\n' + error.output + error.stderr)
            state = json.loads(observed.read_text())
            self.assertTrue(state['sibling_log_exists'], state)
            self.assertFalse(state['job_log_exists'], state)
            self.assertNotIn('session.log', state['job_files'])
            self.assertIn('validated frozen job while live tee log exists', sibling_log.read_text())
            self.assertEqual((results / 'session.log').read_bytes(), sibling_log.read_bytes())
            self.assertTrue(cloud.deleted)

    def test_render_survives_dropped_connections_and_a_lost_launch_reply(self):
        # The 04:00 run died when its one long SSH session dropped mid-render.
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runner, job, _ = self.prepared_fixture(root)
            log, release, starts = root / 'remote-session.log', root / 'release', root / 'starts'
            (runner / 'bootstrap.sh').write_text('\n'.join((
                '#!/usr/bin/env bash', 'set -euo pipefail',
                'echo start >> ' + shlex.quote(str(starts)),
                'echo "render started"',
                'for i in $(seq 200); do test -f ' + shlex.quote(str(release)) + ' && break; sleep 0.05; done',
                'test -f ' + shlex.quote(str(release)),
                'echo "render finished after disconnects"', '')))
            cloud = LocalShellCloud(root, dropped_polls=4, lose_launch_reply=True,
                                    on_last_drop=lambda: release.write_text('go\n'))
            results, out, err = root / 'results', io.StringIO(), io.StringIO()
            with patch.object(module, 'REMOTE_RUNNER', str(runner)), patch.object(module, 'REMOTE_JOB', str(job)), \
                    patch.object(module, 'REMOTE_LOG', str(log)), patch.object(module, 'REMOTE_RUN', str(root / 'run')), \
                    patch.object(module, 'command', side_effect=cloud.command), patch.object(module, 'validate_recovered_shot'), \
                    patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', lambda _: None), \
                    redirect_stdout(out), redirect_stderr(err):
                module.session(runner, job, results, budget_usd=3, hourly_usd=5.3)
            # The lost reply's retry hit the launch lock instead of starting a second render.
            self.assertEqual(cloud.launch_outputs, ['REA_STARTED\n', 'REA_ALREADY_STARTED\n'])
            self.assertEqual(starts.read_text(), 'start\n')
            self.assertEqual((root / 'run/exit-status').read_text(), '0\n')
            self.assertEqual(err.getvalue().count('POLL WARNING'), 4)
            self.assertIn('render started\nrender finished after disconnects\n', out.getvalue())
            self.assertEqual((results / 'session.log').read_bytes(), log.read_bytes())
            self.assertEqual(sorted(json.loads((results / 'session.json').read_text())['recovered_shots']), ['s01_him', 's02_her'])
            self.assertTrue(cloud.deleted)

    def test_three_lost_launch_replies_do_not_delete_a_running_render(self):
        # Null's case: the old controller gave up after three lost replies and deleted a healthy render.
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runner, job, _ = self.prepared_fixture(root)
            log, starts = root / 'remote-session.log', root / 'starts'
            (runner / 'bootstrap.sh').write_text('\n'.join((
                '#!/usr/bin/env bash', 'set -euo pipefail',
                'echo start >> ' + shlex.quote(str(starts)), 'echo "render finished"', '')))
            cloud = LocalShellCloud(root, lose_launch_reply=3)
            results, out = root / 'results', io.StringIO()
            with patch.object(module, 'REMOTE_RUNNER', str(runner)), patch.object(module, 'REMOTE_JOB', str(job)), \
                    patch.object(module, 'REMOTE_LOG', str(log)), patch.object(module, 'REMOTE_RUN', str(root / 'run')), \
                    patch.object(module, 'command', side_effect=cloud.command), patch.object(module, 'validate_recovered_shot'), \
                    patch.object(module.time, 'monotonic', cloud.clock), patch.object(module.time, 'sleep', lambda _: None), \
                    redirect_stdout(out), redirect_stderr(io.StringIO()):
                module.session(runner, job, results, budget_usd=3, hourly_usd=5.3)
            self.assertEqual(cloud.launch_outputs, ['REA_STARTED\n'] + ['REA_ALREADY_STARTED\n'] * 3)
            self.assertEqual(starts.read_text(), 'start\n')
            self.assertIn('render finished\n', out.getvalue())
            self.assertTrue(cloud.deleted)

    def test_log_inside_prepared_job_is_still_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            _, job, prepare = self.prepared_fixture(Path(directory))
            (job / 'session.log').write_text('unexpected mutable file\n')
            with self.assertRaisesRegex(ValueError, 'Unexpected or missing job files'):
                prepare.validate_job(job)


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Real FFmpeg required for export validation')
class ArtifactValidationTests(unittest.TestCase):
    def create_video(self, path, frames=47, fps=24, geometry='64x32'):
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-f', 'lavfi', '-i',
                        f'color=c=black:s={geometry}:r={fps}', '-frames:v', str(frames),
                        '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(path)], check=True,
                       capture_output=True, timeout=15)

    def fixture(self, directory):
        root = Path(directory)
        job, export = root / 'job', root / 'export'
        job.mkdir()
        export.mkdir()
        shot = {'name': 's01_him', 'source_frames': 47, 'model_frames': 49,
                'native_geometry': {'width': 64, 'height': 32}}
        manifest = {'shots': [shot], 'pins': {'upstream': 'immutable'}, 'settings': {'seed': 42}}
        (job / 'manifest.json').write_text(json.dumps(manifest))
        self.create_video(export / 'raw.mp4', frames=49)
        self.create_video(export / 'video.mp4')
        metadata = {'schema_version': 1, 'fps': 24, 'shot': shot, 'pins': manifest['pins'],
                    'settings': manifest['settings'], 'manifest_sha256': hashlib.sha256((job / 'manifest.json').read_bytes()).hexdigest()}
        for name, count in (('raw', 49), ('video', 47)):
            metadata[name] = {'frames': count, 'fps': 24, 'width': 64, 'height': 32,
                              'sha256': hashlib.sha256((export / (name + '.mp4')).read_bytes()).hexdigest()}
        (export / 'metadata.json').write_text(json.dumps(metadata))
        return job, export, manifest, metadata

    def validate(self, module, job, export, manifest):
        with redirect_stderr(io.StringIO()):
            module.validate_recovered_shot(export, 's01_him', job, manifest, time.monotonic() + 20)

    def test_valid_export_is_accepted_using_real_ffprobe(self):
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            job, export, manifest, _ = self.fixture(directory)
            self.validate(module, job, export, manifest)

    def test_modified_video_bytes_fail_hash_validation(self):
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            job, export, manifest, _ = self.fixture(directory)
            with (export / 'video.mp4').open('ab') as stream:
                stream.write(b'changed')
            with self.assertRaisesRegex(ValueError, 'hash'):
                self.validate(module, job, export, manifest)

    def test_truncated_video_fails_even_when_its_metadata_hash_is_updated(self):
        module = load()
        with tempfile.TemporaryDirectory() as directory:
            job, export, manifest, metadata = self.fixture(directory)
            (export / 'video.mp4').write_bytes((export / 'video.mp4').read_bytes()[:100])
            metadata['video']['sha256'] = hashlib.sha256((export / 'video.mp4').read_bytes()).hexdigest()
            (export / 'metadata.json').write_text(json.dumps(metadata))
            with self.assertRaises(ValueError):
                self.validate(module, job, export, manifest)

    def test_wrong_frames_fps_or_geometry_fail_real_probing(self):
        module = load()
        for kwargs in ({'frames': 46}, {'fps': 25}, {'geometry': '64x48'}):
            with self.subTest(kwargs=kwargs), tempfile.TemporaryDirectory() as directory:
                job, export, manifest, metadata = self.fixture(directory)
                self.create_video(export / 'video.mp4', **kwargs)
                metadata['video']['sha256'] = hashlib.sha256((export / 'video.mp4').read_bytes()).hexdigest()
                (export / 'metadata.json').write_text(json.dumps(metadata))
                with self.assertRaises(ValueError):
                    self.validate(module, job, export, manifest)

    def test_wrong_manifest_pins_settings_or_identity_fail_provenance(self):
        module = load()
        mutations = {'manifest_sha256': '0' * 64, 'pins': {}, 'settings': {}, 'shot': {'name': 's02_her'}, 'fps': 25}
        with tempfile.TemporaryDirectory() as directory:
            job, export, manifest, metadata = self.fixture(directory)
            for key, replacement in mutations.items():
                with self.subTest(key=key):
                    bad = dict(metadata, **{key: replacement})
                    (export / 'metadata.json').write_text(json.dumps(bad))
                    with self.assertRaises(ValueError):
                        self.validate(module, job, export, manifest)


if __name__ == '__main__':
    unittest.main()
