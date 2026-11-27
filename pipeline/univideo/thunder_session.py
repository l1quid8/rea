#!/usr/bin/env python3
"""Own one disposable Thunder instance; default execution only prints a plan.

The dollar budget is an elapsed-time estimate at the caller's assumed TOTAL
hourly rate, not a provider billing limit. SIGKILL, an ambiguous create response,
or lost network access can prevent deletion; retained ownership files make that
visible and support manual recovery. Never delete an unidentified instance.

The render runs detached on the instance. The Mac only launches it and polls
with short SSH calls, so a dropped connection costs a retry, not the render.
"""
import argparse
import base64
from contextlib import contextmanager
from fractions import Fraction
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
RUNNER_FILES = ('bootstrap.sh', 'pins.json', 'requirements.txt', 'download_models.py', 'render.py', 'prepare.py')
SHOTS = ('s01_him', 's02_her')
ARTIFACTS = ('raw.mp4', 'video.mp4', 'metadata.json')
REMOTE_RUNNER = '/home/ubuntu/rea-univideo-runner'
REMOTE_JOB = '/home/ubuntu/rea-univideo-job'
REMOTE_LOG = '/home/ubuntu/rea-univideo-session.log'
# mkdir of this directory is the launch lock; it also holds the render pid and exit status.
REMOTE_RUN = '/home/ubuntu/rea-univideo-run'
RESERVE_USD = 0.35
MAX_WORK_SECONDS = 7200
RECOVERY_SECONDS = 45
DELETE_SECONDS = 120
POLL_SECONDS = 20
POLL_TIMEOUT_SECONDS = 30
LOST_CONTACT_SECONDS = 600
LOG_CHUNK_BYTES = 256 * 1024


def command(args, *, capture=False, timeout):
    """Run one bounded command, killing its local process group on interruption."""
    process = subprocess.Popen(list(map(str, args)), text=True,
                               stdout=subprocess.PIPE if capture else None,
                               start_new_session=True)
    try:
        output, _ = process.communicate(timeout=timeout)
    except BaseException:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        raise
    if process.returncode:
        if capture and output:
            print(output, file=sys.stderr, flush=True)
        raise subprocess.CalledProcessError(process.returncode, args, output=output)
    return output or ''


def work_seconds(budget_usd, hourly_usd):
    for name, value in (('budget-usd', budget_usd), ('hourly-usd', hourly_usd)):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f'--{name} must be finite and positive')
    reserve = cleanup_reserve(hourly_usd)
    if budget_usd <= reserve:
        raise ValueError(f'--budget-usd must exceed the ${reserve:.4f} effective cleanup reserve')
    seconds = (budget_usd - reserve) / hourly_usd * 3600
    if not math.isfinite(seconds):
        seconds = MAX_WORK_SECONDS
    if seconds < 1:
        raise ValueError('Budget/rate leaves less than one second before the cleanup reserve')
    return min(MAX_WORK_SECONDS, seconds)


def cleanup_reserve(hourly_usd):
    return max(RESERVE_USD, hourly_usd * (RECOVERY_SECONDS + DELETE_SECONDS) / 3600)


@contextmanager
def deferred_interrupts():
    """Keep ordinary termination from interrupting the finite cleanup window."""
    previous = {}
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            previous[sig] = signal.signal(sig, signal.SIG_IGN)
    except ValueError:
        # signal handlers can only be set from the main thread; the CLI is one.
        pass
    try:
        yield
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)


def bounded(args, deadline, *, capture=False, cap=None):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('Overall elapsed-time deadline exhausted')
    return command(args, capture=capture, timeout=min(remaining, cap) if cap else remaining)


def instance_id(value):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError('Invalid Thunder instance identifier')
    result = str(value)
    if not re.fullmatch(r'0|[1-9][0-9]*', result):
        raise ValueError('Invalid Thunder instance identifier')
    return result


def status_ids(raw):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError('Thunder status must be a JSON list; refusing an uncertain ownership state')
    return {instance_id(item['identifier']) for item in data}


def validate_inputs(here, job, results):
    if results.exists():
        raise FileExistsError(f'Results directory must be new: {results}')
    for name in RUNNER_FILES:
        path = here / name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f'Missing or symlinked runner file: {path}')
    for relative in ('manifest.json', 's01_him/input.mp4', 's02_her/input.mp4'):
        if not (job / relative).is_file():
            raise ValueError(f'Missing portable input: {job / relative}')
    if (job / 'out').exists():
        raise ValueError('Portable job must have no previous out/ directory')
    if job.is_symlink() or any(path.is_symlink() for path in job.rglob('*')):
        raise ValueError('Portable job may not contain symlinks')
    name = '_rea_univideo_prepare_validator'
    spec = importlib.util.spec_from_file_location(name, here / 'prepare.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.validate_job(job)


def make_archives(here, job, temporary):
    runner_archive, job_archive = temporary / 'runner.tar.gz', temporary / 'job.tar.gz'
    with tarfile.open(runner_archive, 'w:gz') as archive:
        for name in RUNNER_FILES:
            archive.add(here / name, arcname=name, recursive=False)
    with tarfile.open(job_archive, 'w:gz') as archive:
        for path in sorted(job.rglob('*')):
            if path.is_file():
                archive.add(path, arcname=path.relative_to(job), recursive=False)
    return runner_archive, job_archive


def ssh_args(connection):
    ip = connection['ip']
    port = connection['port']
    key = connection['key_file']
    if not isinstance(ip, str) or not re.fullmatch(r'[A-Za-z0-9.:_-]+', ip):
        raise ValueError('Unsafe Thunder SSH host')
    if isinstance(port, bool) or not str(port).isdigit() or not 0 < int(port) < 65536:
        raise ValueError('Invalid Thunder SSH port')
    if not isinstance(key, str) or not key:
        raise ValueError('Invalid Thunder SSH key path')
    return ['ssh', '-o', 'BatchMode=yes', '-o', 'IdentityAgent=none', '-o', 'IdentitiesOnly=yes',
            '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ConnectTimeout=10',
            '-o', 'ServerAliveInterval=10', '-o', 'ServerAliveCountMax=2',
            '-i', key, '-p', str(port), 'ubuntu@' + ip]


def validate_recovered_shot(directory, shot_name, job, manifest, deadline):
    """Verify provenance, bytes, decoded frame counts, fps and native geometry."""
    def digest(path):
        value = hashlib.sha256()
        with path.open('rb') as stream:
            while True:
                if time.monotonic() >= deadline:
                    raise TimeoutError('Recovery deadline exhausted during hashing')
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                value.update(chunk)
        return value.hexdigest()

    for name in ARTIFACTS:
        path = directory / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f'Missing or unsafe recovered artifact: {name}')
    metadata = json.loads((directory / 'metadata.json').read_text())
    shot = next((item for item in manifest['shots'] if item['name'] == shot_name), None)
    if not isinstance(metadata, dict) or shot is None:
        raise ValueError('Recovered shot is absent from the validated manifest')
    required = {'schema_version': 1, 'fps': 24, 'shot': shot, 'pins': manifest['pins'],
                'settings': manifest['settings'], 'manifest_sha256': digest(job / 'manifest.json')}
    for key, expected in required.items():
        if metadata.get(key) != expected:
            raise ValueError(f'Recovered metadata provenance mismatch: {key}')
    for key, count in (('raw', shot['model_frames']), ('video', shot['source_frames'])):
        path = directory / (key + '.mp4')
        info = metadata.get(key, {})
        if not isinstance(info, dict) or info.get('sha256') != digest(path):
            raise ValueError(f'Recovered {key} hash mismatch')
        expected = {'frames': count, 'fps': 24, 'width': shot['native_geometry']['width'],
                    'height': shot['native_geometry']['height']}
        if any(info.get(field) != value for field, value in expected.items()):
            raise ValueError(f'Recovered {key} metadata has wrong frame count, fps or geometry')
        try:
            raw = bounded(['ffprobe', '-v', 'quiet', '-select_streams', 'v:0', '-count_frames',
                           '-show_entries', 'stream=width,height,avg_frame_rate,r_frame_rate,nb_read_frames',
                           '-of', 'json', str(path)], deadline, capture=True, cap=10)
            streams = json.loads(raw)['streams']
            if len(streams) != 1:
                raise ValueError('Expected one video stream')
            stream = streams[0]
            actual = {'frames': int(stream['nb_read_frames']), 'fps': 24,
                      'width': int(stream['width']), 'height': int(stream['height'])}
            rates = [Fraction(stream[field]) for field in ('avg_frame_rate', 'r_frame_rate')]
            if actual != expected or any(rate != 24 for rate in rates):
                raise ValueError('Decoded frame count, fps or geometry differs from frozen job')
        except (subprocess.CalledProcessError, KeyError, ValueError, ZeroDivisionError) as error:
            raise ValueError(f'Invalid or truncated recovered {key} export: {error}') from error


def recover_outputs(ssh, instance, results, job, manifest):
    """Recover verified shots and separate incomplete raw files before deletion."""
    deadline = time.monotonic() + RECOVERY_SECONDS
    recovered, recovered_raw, errors = set(), set(), []
    listing = 'REA_RECOVER=1; for s in s01_him s02_her; do d=' + REMOTE_JOB + '/out/$s; '
    listing += 'if test -s "$d/raw.mp4" && test -s "$d/video.mp4" && test -s "$d/metadata.json"; then printf "%s\\n" "$s"; fi; '
    listing += 'd=' + REMOTE_JOB + '/out/.incomplete-$s; if test -s "$d/raw.mp4"; then printf "raw:%s\\n" "$s"; fi; done'
    try:
        complete = bounded(ssh + [listing], deadline, capture=True, cap=12).splitlines()
        if any(name not in SHOTS and name not in {'raw:' + shot for shot in SHOTS} for name in complete):
            raise ValueError('Unexpected shot name in remote completion listing')
        for entry in dict.fromkeys(complete):
            if entry.startswith('raw:'):
                shot = entry.removeprefix('raw:')
                destination = results / 'incomplete' / shot
                try:
                    destination.mkdir(parents=True)
                    partial = destination / '.raw.mp4.partial'
                    bounded(['tnr', 'scp', f'{instance}:{REMOTE_JOB}/out/.incomplete-{shot}/raw.mp4', str(partial)], deadline)
                    if partial.is_symlink() or not partial.is_file() or partial.stat().st_size == 0:
                        raise ValueError('Missing or empty incomplete raw transfer')
                    partial.rename(destination / 'raw.mp4')
                    recovered_raw.add(shot)
                except Exception as error:
                    errors.append(f'{shot} raw recovery: {error}; any partial bytes retained at {destination}')
                continue
            shot = entry
            try:
                staging = results / ('.recover-' + shot)
                staging.mkdir()
                for name in ARTIFACTS:
                    bounded(['tnr', 'scp', f'{instance}:{REMOTE_JOB}/out/{shot}/{name}', str(staging / name)], deadline)
                validate_recovered_shot(staging, shot, job, manifest, deadline)
                (results / 'out').mkdir(exist_ok=True)
                staging.rename(results / 'out' / shot)
                recovered.add(shot)
            except Exception as error:
                errors.append(f'{shot}: {error}; unverified files retained at {staging}')
    except Exception as error:
        errors.append(f'completion listing: {error}')
    try:
        log = results / '.session.log.partial'
        bounded(['tnr', 'scp', f'{instance}:{REMOTE_LOG}', str(log)], deadline, cap=10)
        log.rename(results / 'session.log')
    except Exception as error:
        errors.append(f'log recovery: {error}')
    return recovered, recovered_raw, errors


def launch_command(remote_seconds):
    """Start bootstrap detached from this SSH session; a repeat launch is a no-op."""
    render = (f'echo $$ > {REMOTE_RUN}/pid.tmp && mv {REMOTE_RUN}/pid.tmp {REMOTE_RUN}/pid; '
              f'timeout --signal=TERM --kill-after=1s {remote_seconds:.3f}s '
              f'bash {REMOTE_RUNNER}/bootstrap.sh {REMOTE_JOB} > {REMOTE_LOG} 2>&1; '
              f'echo $? > {REMOTE_RUN}/exit-status.tmp && mv {REMOTE_RUN}/exit-status.tmp {REMOTE_RUN}/exit-status')
    return (f'REA_RENDER=1; mkdir {REMOTE_RUN} 2>/dev/null || {{ echo REA_ALREADY_STARTED; exit 0; }}; '
            f'nohup setsid bash -c {shlex.quote(render)} </dev/null >/dev/null 2>&1 & '
            f'for i in $(seq 50); do test -f {REMOTE_RUN}/pid && break; sleep 0.1; done; '
            f'test -f {REMOTE_RUN}/pid && echo REA_STARTED')


def poll_command(offset):
    """First line: running, missing or exit:N. Then base64 of the log from byte offset."""
    return (f'REA_POLL=1; d={REMOTE_RUN}; s=missing; '
            'if test -f "$d/pid" && kill -0 "$(cat "$d/pid")" 2>/dev/null; then s=running; fi; '
            # Checked after liveness: the exit status is written before the render shell exits.
            'if test -f "$d/exit-status"; then s="exit:$(cat "$d/exit-status")"; fi; '
            'printf "%s\\n" "$s"; '
            f'if test -f {REMOTE_LOG}; then tail -c +{offset + 1} {REMOTE_LOG} | head -c {LOG_CHUNK_BYTES} | base64; fi')


def launch_render(ssh, remote_seconds, deadline):
    first_try = time.monotonic()
    while True:
        try:
            output = bounded(ssh + ['bash -lc ' + shlex.quote(launch_command(remote_seconds))],
                             deadline, capture=True, cap=60)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            # A lost reply is ambiguous: the render may be running. The lock turns each retry
            # into a status check, so retry within the same grace as polling, not a fixed count.
            lost = time.monotonic() - first_try
            if lost >= LOST_CONTACT_SECONDS:
                raise RuntimeError(f'Launch unconfirmed after {lost:.0f}s without a reply') from error
            print(f'LAUNCH WARNING: {error}; retrying', file=sys.stderr, flush=True)
            time.sleep(min(5, max(0, deadline - time.monotonic())))
            continue
        if 'REA_STARTED' in output or 'REA_ALREADY_STARTED' in output:
            return
        raise RuntimeError('Remote render did not report a running process')


def wait_for_render(ssh, deadline):
    """Stream the remote log into ours until the detached render exits."""
    offset, missing, last_contact = 0, 0, time.monotonic()
    stream = getattr(sys.stdout, 'buffer', None)
    while True:
        try:
            output = bounded(ssh + [poll_command(offset)], deadline, capture=True, cap=POLL_TIMEOUT_SECONDS)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            lost = time.monotonic() - last_contact
            if lost >= LOST_CONTACT_SECONDS:
                raise RuntimeError(f'No contact with the instance for {lost:.0f}s') from error
            print(f'POLL WARNING: instance unreachable for {lost:.0f}s ({error}); '
                  'the render continues remotely, retrying', file=sys.stderr, flush=True)
            time.sleep(min(POLL_SECONDS, max(0, deadline - time.monotonic())))
            continue
        last_contact = time.monotonic()
        status, _, encoded = output.partition('\n')
        chunk = base64.b64decode(''.join(encoded.split()), validate=True)
        if chunk:
            if stream is not None:
                sys.stdout.flush()
                stream.write(chunk)
                stream.flush()
            else:
                print(chunk.decode('utf-8', 'replace'), end='', flush=True)
            offset += len(chunk)
        if len(chunk) == LOG_CHUNK_BYTES:
            continue
        if status.startswith('exit:'):
            if status != 'exit:0':
                raise RuntimeError(f'Remote render failed with status {status[5:]}; see the session log')
            return
        if status == 'missing':
            # Twice in a row rules out the pid file appearing between launch and first poll.
            missing += 1
            if missing >= 2:
                raise RuntimeError('Remote render is not running and left no exit status')
        elif status == 'running':
            missing = 0
        else:
            raise ValueError(f'Unexpected remote render status: {status!r}')
        time.sleep(min(POLL_SECONDS, max(0, deadline - time.monotonic())))


def delete_owned(instance):
    """Retry only the owned ID; absence of that ID confirms deletion."""
    deadline = time.monotonic() + DELETE_SECONDS
    failures = []
    for attempt in range(3):
        try:
            bounded(['tnr', 'delete', instance, '--yes', '--json'], deadline, cap=25)
        except Exception as error:
            failures.append(str(error))
        try:
            remaining = status_ids(bounded(['tnr', 'status', '--json'], deadline, capture=True, cap=15))
            if instance not in remaining:
                return
            failures.append('owned ID remains in status')
        except Exception as error:
            failures.append(str(error))
        if attempt < 2:
            pause = min(3, max(0, deadline - time.monotonic()))
            if pause:
                time.sleep(pause)
    raise RuntimeError(f'DELETION NOT CONFIRMED for owned instance {instance}. '
                       f'Check tnr status --json and delete {instance} manually. Details: {"; ".join(failures)}')


def session(here, job, results, *, budget_usd=3.0, hourly_usd):
    seconds = work_seconds(budget_usd, hourly_usd)
    here, job, results = Path(here).resolve(), Path(job).resolve(), Path(results).absolute()
    manifest = validate_inputs(here, job, results)
    results.mkdir(parents=True)
    instance = ssh = None
    recovered, recovered_raw, recovery_errors = set(), set(), []
    succeeded = deleted = create_attempted = False
    with tempfile.TemporaryDirectory(prefix='rea-univideo-upload-') as directory:
        archives = make_archives(here, job, Path(directory))
        started = time.monotonic()
        deadline = started + seconds
        record = {'budget_usd': budget_usd, 'assumed_total_hourly_usd': hourly_usd,
                  'cleanup_reserve_usd': cleanup_reserve(hourly_usd), 'work_seconds': seconds,
                  'deletion_confirmed': False,
                  'recovery_max_seconds': RECOVERY_SECONDS, 'delete_max_seconds': DELETE_SECONDS}
        (results / 'session.json').write_text(json.dumps(record, indent=2) + '\n')
        try:
            if status_ids(bounded(['tnr', 'status', '--json'], deadline, capture=True, cap=60)):
                raise RuntimeError('Existing Thunder instances found; refusing to create a mixed session')
            # No retry: a timeout or malformed reply can hide a successfully created billable instance.
            create_attempted = True
            raw = bounded(['tnr', 'create', '--gpu', 'a100', '--num-gpus', '1', '--vcpus', '8',
                           '--disk', '150', '--template', 'base', '--json', '--yes'], deadline, capture=True, cap=600)
            instance = instance_id(json.loads(raw)['identifier'])
            (results / 'instance-id.txt').write_text(instance + '\n')
            (results / 'create.json').write_text(raw + '\n')
            print(f'Owned instance {instance}; cleanup will delete only this ID.', flush=True)
            connection = None
            for attempt in range(12):
                try:
                    connection = json.loads(bounded(['tnr', 'connect', instance, '--json'], deadline, capture=True, cap=45))
                    break
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    if attempt == 11:
                        raise
                    pause = min(5, max(0, deadline - time.monotonic()))
                    if pause:
                        time.sleep(pause)
            ssh = ssh_args(connection)
            bounded(['tnr', 'scp', *map(str, archives), f'{instance}:/home/ubuntu/'], deadline, cap=600)
            setup = (f'REA_SETUP=1; mkdir -p {REMOTE_RUNNER} {REMOTE_JOB} && '
                     f'tar -xzf /home/ubuntu/runner.tar.gz -C {REMOTE_RUNNER} && '
                     f'tar -xzf /home/ubuntu/job.tar.gz -C {REMOTE_JOB}')
            bounded(ssh + [setup], deadline, cap=60)
            remaining = deadline - time.monotonic()
            if remaining <= 2:
                raise TimeoutError('No elapsed-time budget remains for bootstrap/render')
            # The remote timeout stops the detached render just before the local deadline.
            launch_render(ssh, remaining - 1, deadline)
            wait_for_render(ssh, deadline)
            succeeded = True
        finally:
            with deferred_interrupts():
                try:
                    if ssh is not None:
                        recovered, recovered_raw, recovery_errors = recover_outputs(ssh, instance, results, job, manifest)
                        for error in recovery_errors:
                            print('RECOVERY WARNING: ' + error, file=sys.stderr, flush=True)
                finally:
                    try:
                        if instance is not None:
                            delete_owned(instance)
                            deleted = True
                            print(f'Owned instance {instance} is absent from Thunder status.', flush=True)
                        elif create_attempted:
                            print('No owned instance ID received. Check Thunder status manually; '
                                  'ambiguous creation is never retried or blindly deleted.', file=sys.stderr, flush=True)
                    finally:
                        record.update(instance_id=instance, recovered_shots=sorted(recovered),
                                      recovered_raw_shots=sorted(recovered_raw), recovery_errors=recovery_errors,
                                      deletion_confirmed=deleted, create_attempted=create_attempted,
                                      elapsed_seconds=time.monotonic() - started)
                        try:
                            (results / 'session.json').write_text(json.dumps(record, indent=2) + '\n')
                        except OSError as error:
                            print(f'Could not save final session record: {error}', file=sys.stderr, flush=True)
    expected = set(manifest.get('render_order', SHOTS))
    if succeeded and recovered != expected:
        raise RuntimeError(f'Render exited successfully but complete exports were not recovered for {sorted(expected - recovered)}; see {results}')
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description='UniVideo disposable A100 session. Default/help are free; --run creates a billable instance.')
    parser.add_argument('--run', action='store_true', help='Explicitly create a billable instance and render the validated two-shot job')
    parser.add_argument('--job', type=Path, help='Portable job directory produced by prepare.py (required with --run)')
    parser.add_argument('--results-dir', type=Path, default=HERE / 'results' / time.strftime('%Y%m%d-%H%M%S') / str(time.time_ns()), help='New local output directory; reuse is rejected')
    parser.add_argument('--budget-usd', type=float, default=3.0, help='Estimated budget; default 3, with at least $0.35 reserved for cleanup')
    parser.add_argument('--hourly-usd', type=float, help='Explicit assumed TOTAL effective hourly price including GPU/CPU/disk; required with --run, not a verified current price')
    args = parser.parse_args(argv)
    try:
        if not math.isfinite(args.budget_usd) or args.budget_usd <= RESERVE_USD:
            raise ValueError(f'--budget-usd must be finite and exceed ${RESERVE_USD:.2f}')
        if args.hourly_usd is not None:
            seconds = work_seconds(args.budget_usd, args.hourly_usd)
        if args.run and (args.job is None or args.hourly_usd is None):
            parser.error('--run requires both --job and an explicit assumed total --hourly-usd')
    except ValueError as error:
        parser.error(str(error))
    if not args.run:
        parser.print_help()
        print('\nDRY RUN: no cloud commands. Proposed shape: 1×A100, 8 vCPU, 150 GB, base template.')
        if args.hourly_usd is not None:
            print(f'At assumed TOTAL ${args.hourly_usd:g}/h: {seconds:.1f}s overall create/setup/upload/render deadline; ${cleanup_reserve(args.hourly_usd):.4f} effective cleanup reserve.')
        print('Recovery is bounded to 45 s, deletion/read-back to 120 s. Charges may exceed the estimate if cleanup fails. '
              'SIGKILL, ambiguous create responses and network failure can prevent deletion.')
        return 0
    previous = {sig: signal.getsignal(sig) for sig in (signal.SIGINT, signal.SIGTERM)}

    def interrupted(signum, frame):
        for sig in previous:
            signal.signal(sig, signal.SIG_IGN)
        raise SystemExit(128 + signum)

    for sig in previous:
        signal.signal(sig, interrupted)
    try:
        session(HERE, args.job, args.results_dir, budget_usd=args.budget_usd, hourly_usd=args.hourly_usd)
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
