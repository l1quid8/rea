from contextlib import redirect_stderr
import importlib.util
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = pathlib.Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SessionTests(unittest.TestCase):
    @unittest.skipUnless(sys.version_info >= (3, 14), 'Requires Python newer than 3.13')
    def test_new_python_stops_before_package_downloads(self):
        with tempfile.TemporaryDirectory() as root:
            env = dict(os.environ, ROOT=root, JOB=str(pathlib.Path(root) / 'job'))
            p = subprocess.run(['bash', str(HERE / 'run_test.sh'), '--preflight-only'],
                               env=env, capture_output=True, text=True, timeout=60)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('Python newer than 3.13 is unsupported', p.stderr)
            self.assertNotIn('installing pinned PyTorch', p.stdout)

    def test_cleanup_after_every_post_create_failure(self):
        # Without the finally cleanup, any of these failures leaves billing running.
        mod = load('thunder_session')
        for failure in ('connect', 'preflight', 'upload', 'render', 'download', None):
            calls = []
            def run(args, **kw):
                calls.append(args)
                cmd = ' '.join(map(str, args))
                if args[:2] == ['tnr', 'status']:
                    return '[]'
                if args[:2] == ['tnr', 'create']:
                    return json.dumps({'identifier': 7, 'uuid': 'test-uuid'})
                if args[:2] == ['tnr', 'delete']:
                    return '{}'
                if args[:2] == ['tnr', 'connect']:
                    if failure == 'connect':
                        raise RuntimeError('connect failed')
                    return json.dumps({'ip':'127.0.0.1', 'port':2222,'key_file':'/tmp/test-key'})
                if 'REA_POLL' in cmd:
                    return 'exit:0\n'
                stage = ('preflight' if 'REA_PREFLIGHT' in cmd else
                         'render' if 'run_test.sh' in cmd and args[0] == 'ssh' else
                         'download' if args[:2] == ['tnr', 'scp'] and str(args[2]).startswith('7:') else 'upload')
                if failure == stage:
                    raise RuntimeError(stage + ' failed')
                if stage == 'preflight':
                    self.assertIn('--preflight-only', cmd)
                    self.assertTrue(any(x[:2] == ['tnr', 'scp'] for x in calls))
                return 'REA_STARTED\n' if stage == 'render' else ''
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as d:
                with patch.object(mod, 'command', side_effect=run):
                    if failure:
                        with self.assertRaises(RuntimeError):
                            mod.session(HERE, pathlib.Path(d), pathlib.Path(d))
                    else:
                        mod.session(HERE, pathlib.Path(d), pathlib.Path(d))
                self.assertTrue(any(x[:3] == ['tnr', 'delete', '7'] for x in calls))

    def test_finished_shots_copied_back_before_delete_on_failure(self):
        # Run six lost three rendered shots because the instance was deleted with them on it.
        mod = load('thunder_session')
        calls = []
        def run(args, **kw):
            calls.append(args)
            if args[:2] == ['tnr', 'status']:
                return '[]'
            if args[:2] == ['tnr', 'create']:
                return json.dumps({'identifier': 7})
            if args[:2] == ['tnr', 'connect']:
                return json.dumps({'ip': '127.0.0.1', 'port': 2222, 'key_file': '/tmp/k'})
            cmd = ' '.join(map(str, args))
            if args[0] == 'ssh' and 'raw.mp4' in cmd:
                return '/home/ubuntu/job/out/s01_him/raw.mp4\n/home/ubuntu/job/out/s02_her/raw.mp4\n'
            if args[0] == 'ssh' and 'run_test.sh' in cmd and 'REA_PREFLIGHT' not in cmd:
                raise RuntimeError('render crashed')
            return ''
        with tempfile.TemporaryDirectory() as d, patch.object(mod, 'command', side_effect=run):
            with self.assertRaises(RuntimeError):
                mod.session(HERE, pathlib.Path(d), pathlib.Path(d), 'full')
        pulls = [i for i, a in enumerate(calls) if a[:2] == ['tnr', 'scp'] and str(a[2]).startswith('7:')]
        delete = next(i for i, a in enumerate(calls) if a[:2] == ['tnr', 'delete'])
        self.assertEqual(len(pulls), 2)
        self.assertTrue(all(i < delete for i in pulls))

    def detached(self, drops, lost_replies, reachable=True):
        """Run run_detached against a real local shell, failing polls and launch replies."""
        mod = load('thunder_session')
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            bin_dir = root / 'bin'
            bin_dir.mkdir()
            (bin_dir / 'setsid').write_text('#!/bin/sh\nexec "$@"\n')  # macOS has no setsid
            (bin_dir / 'setsid').chmod(0o755)
            env = dict(os.environ, PATH=f'{bin_dir}:{os.environ["PATH"]}')
            release, starts = root / 'release', root / 'starts'
            render = (f'echo start >> {starts}; echo "render started"; '
                      f'for i in $(seq 200); do test -f {release} && break; sleep 0.05; done; '
                      f'test -f {release} && echo "render finished after disconnects"')
            state = {'drops': drops, 'lost_replies': lost_replies, 'launches': [], 'polls': 0}

            def run(args, *, capture=False, timeout=7200):
                self.assertEqual(args[0], 'ssh')
                if not reachable:
                    raise subprocess.CalledProcessError(255, args, output="Can't assign requested address")
                if 'REA_POLL' in args[-1]:
                    state['polls'] += 1
                    if state['drops']:
                        state['drops'] -= 1
                        if not state['drops']:
                            release.write_text('go\n')
                        raise subprocess.CalledProcessError(255, args, output="Can't assign requested address")
                out = subprocess.run(['bash', '-c', args[-1]], capture_output=True, text=True,
                                     timeout=20, env=env, check=True).stdout
                if 'REA_POLL' not in args[-1]:
                    state['launches'].append(out)
                    if state['lost_replies']:
                        state['lost_replies'] -= 1
                        raise subprocess.CalledProcessError(255, args, output='')
                elif not drops:
                    release.write_text('go\n')
                return out

            out = io.BytesIO()
            fake_stdout = io.TextIOWrapper(out, write_through=True)
            with patch.object(mod, 'command', side_effect=run), patch.object(mod, 'REMOTE_RUN', str(root / 'run')), \
                    patch.object(mod, 'REMOTE_LOG', str(root / 'render.log')), patch.object(mod, 'POLL_SECONDS', 0.05), \
                    patch.object(mod, 'LOST_CONTACT_SECONDS', 0.5), patch.object(mod.time, 'sleep', lambda _: None), \
                    patch.object(sys, 'stdout', fake_stdout), redirect_stderr(io.StringIO()) as err:
                try:
                    mod.run_detached(['ssh', 'ubuntu@offline'], render, 60)
                    error = None
                except Exception as e:
                    error = e
                if starts.exists():
                    # Let the fake render exit before its temp dir disappears.
                    release.write_text('go\n')
                    for _ in range(100):
                        if (root / 'run/exit-status').exists():
                            break
                        subprocess.run(['sleep', '0.05'])
            return dict(state, error=error, err=err.getvalue(), out=out.getvalue(),
                        starts=starts.read_text() if starts.exists() else '')

    def test_render_survives_dropped_connections_and_a_lost_launch_reply(self):
        # The 04:00 UniVideo run died when its one long SSH session dropped mid-render.
        r = self.detached(drops=4, lost_replies=1)
        self.assertIsNone(r['error'])
        self.assertEqual(r['launches'], ['REA_STARTED\n', 'REA_ALREADY_STARTED\n'])
        self.assertEqual(r['starts'], 'start\n')
        self.assertEqual(r['err'].count('POLL WARNING'), 4)
        self.assertEqual(r['out'], b'render started\nrender finished after disconnects\n')

    def test_three_lost_launch_replies_reconcile_with_the_running_render(self):
        # Null's review: a fixed three-try launch gave up here and deleted a healthy render.
        r = self.detached(drops=0, lost_replies=3)
        self.assertIsNone(r['error'])
        self.assertEqual(r['launches'], ['REA_STARTED\n'] + ['REA_ALREADY_STARTED\n'] * 3)
        self.assertEqual(r['starts'], 'start\n')
        self.assertEqual(r['err'].count('LAUNCH WARNING'), 3)
        self.assertGreater(r['polls'], 0)
        self.assertEqual(r['out'], b'render started\nrender finished after disconnects\n')

    def test_unreachable_launch_gives_up_after_the_contact_grace(self):
        r = self.detached(drops=0, lost_replies=0, reachable=False)
        self.assertIsInstance(r['error'], RuntimeError)
        self.assertIn('Launch unconfirmed', str(r['error']))
        self.assertGreater(r['err'].count('LAUNCH WARNING'), 3)
        self.assertEqual(r['polls'], 0)

    def test_help_never_creates(self):
        p = subprocess.run(['bash', str(HERE / 'thunder_run.sh'), '--help'], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('--run', p.stdout)


class WheelTests(unittest.TestCase):
    def test_official_torch28_cp312_wheels_both_abis(self):
        mod = load('preflight')
        names = [
            'flash_attn-2.8.3.post2+cu12torch2.8cxx11abiFALSE-cp312-cp312-linux_x86_64.whl',
            'flash_attn-2.8.3.post2+cu12torch2.8cxx11abiTRUE-cp312-cp312-linux_x86_64.whl',
        ]
        assets = [{'name': name} for name in names]
        for abi, expected in [('FALSE', names[0]), ('TRUE', names[1])]:
            with self.subTest(abi=abi):
                self.assertEqual(mod.choose_wheel(assets, 'cp312', '2.8', '12', abi)['name'], expected)
                with self.assertRaises(RuntimeError):
                    mod.choose_wheel(assets + assets, 'cp312', '2.8', '12', abi)

    def test_wheel_must_match_all_tags(self):
        mod = load('preflight')
        name = 'flash_attn-2.8.3.post2+cu12torch2.9cxx11abiTRUE-cp311-cp311-linux_x86_64.whl'
        self.assertEqual(mod.choose_wheel([{'name':name}], 'cp311', '2.9', '12', 'TRUE')['name'], name)
        for py, torch, cuda, abi in [('cp312','2.9','12','TRUE'),('cp311','2.8','12','TRUE'),('cp311','2.9','13','TRUE'),('cp311','2.9','12','FALSE')]:
            with self.assertRaises(RuntimeError):
                mod.choose_wheel([{'name':name}], py, torch, cuda, abi)


if __name__ == '__main__':
    unittest.main()
