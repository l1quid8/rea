#!/usr/bin/env python3
"""Create one disposable Thunder instance, run test, retrieve output, delete it.

The render runs detached on the instance; the Mac launches it and polls with short
SSH calls, so a dropped connection costs a retry, not the render.
"""
import argparse
import base64
import json
from pathlib import Path
import shlex
import signal
import sys
import subprocess
import threading
import time

HERE = Path(__file__).resolve().parent


def command(args, *, capture=False, timeout=7200):
    result = subprocess.run(args, text=True, stdout=subprocess.PIPE if capture else None, timeout=timeout)
    if result.returncode:
        if capture and result.stdout:
            print(result.stdout, file=sys.stderr, flush=True)  # tnr --json reports errors on stdout
        raise subprocess.CalledProcessError(result.returncode, args, output=result.stdout)
    return result.stdout if capture else ''


def pull_shots(ssh, instance, results, seen):
    """Copy every finished raw render back to the Mac and retime it to a 24 fps preview."""
    # raw.mp4 only appears via an atomic rename once a shot is fully written.
    listing = command(ssh + ['ls -1 "$HOME"/job/out/*/raw.mp4 2>/dev/null || true'], capture=True, timeout=60)
    shots = results / 'shots'
    for remote in (listing or '').split():
        name = Path(remote).parent.name
        if name in seen:
            continue
        shots.mkdir(parents=True, exist_ok=True)
        raw = shots / f'{name}_raw.mp4'
        command(['tnr', 'scp', f'{instance}:{remote}', str(raw)], timeout=600)
        # Same retime run_test.sh applies: Wan labels 30 fps, frames are 1:1 with the 24 fps source.
        # Never rescale: a render at the wrong size is kept as-is and flagged, not stretched.
        size = command(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=s=x:p=0', str(raw)], capture=True, timeout=60).strip()
        if size != '1280x720':
            print(f'WARNING {name}: render is {size}, not 1280x720; preview left unscaled', flush=True)
        command(['ffmpeg', '-y', '-v', 'error', '-i', str(raw), '-vf', 'setpts=N/24/TB', '-r', '24',
                 '-an', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(shots / f'{name}.mp4')], timeout=300)
        seen.add(name)
        print(f'Copied {name} to {shots / (name + ".mp4")}', flush=True)


def watch_shots(stop, ssh, instance, results, seen, every=60):
    while not stop.wait(every):
        try:
            pull_shots(ssh, instance, results, seen)
        except Exception as e:  # a missed poll is retried next minute and by the final sweep
            print(f'shot copy-back poll failed: {e}', file=sys.stderr, flush=True)


REMOTE_RUN = '/home/ubuntu/rea-wan-run'  # mkdir is the launch lock; holds pid and exit status
REMOTE_LOG = '/home/ubuntu/rea-wan-render.log'
POLL_SECONDS = 20
LOST_CONTACT_SECONDS = 600
LOG_CHUNK_BYTES = 256 * 1024


def launch_command(render):
    """Start render detached from this SSH session; a repeat launch is a no-op."""
    inner = (f'echo $$ > {REMOTE_RUN}/pid.tmp && mv {REMOTE_RUN}/pid.tmp {REMOTE_RUN}/pid; '
             f'{{ {render}; }} > {REMOTE_LOG} 2>&1; '
             f'echo $? > {REMOTE_RUN}/exit-status.tmp && mv {REMOTE_RUN}/exit-status.tmp {REMOTE_RUN}/exit-status')
    return (f'mkdir {REMOTE_RUN} 2>/dev/null || {{ echo REA_ALREADY_STARTED; exit 0; }}; '
            f'nohup setsid bash -c {shlex.quote(inner)} </dev/null >/dev/null 2>&1 & '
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


def run_detached(ssh, render, seconds):
    """Launch, then stream the remote log into ours until the render exits."""
    deadline = time.monotonic() + seconds
    first_try = time.monotonic()
    while True:
        if time.monotonic() >= deadline:
            raise TimeoutError('Render deadline passed before the launch was confirmed')
        try:
            output = command(ssh + [launch_command(render)], capture=True, timeout=60)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            # A lost reply is ambiguous: the render may be running. The lock turns each retry
            # into a status check, so retry within the same grace as polling, not a fixed count.
            lost = time.monotonic() - first_try
            if lost >= LOST_CONTACT_SECONDS:
                raise RuntimeError(f'Launch unconfirmed after {lost:.0f}s without a reply') from e
            print(f'LAUNCH WARNING: {e}; retrying', file=sys.stderr, flush=True)
            time.sleep(5)
            continue
        if 'REA_STARTED' in output or 'REA_ALREADY_STARTED' in output:
            break
        raise RuntimeError('Remote render did not report a running process')
    offset, missing, last_contact = 0, 0, time.monotonic()
    while True:
        if time.monotonic() >= deadline:
            raise TimeoutError('Render deadline passed')
        try:
            output = command(ssh + [poll_command(offset)], capture=True, timeout=30)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            lost = time.monotonic() - last_contact
            if lost >= LOST_CONTACT_SECONDS:
                raise RuntimeError(f'No contact with the instance for {lost:.0f}s') from e
            print(f'POLL WARNING: instance unreachable for {lost:.0f}s ({e}); '
                  'the render continues remotely, retrying', file=sys.stderr, flush=True)
            time.sleep(POLL_SECONDS)
            continue
        last_contact = time.monotonic()
        status, _, encoded = output.partition('\n')
        chunk = base64.b64decode(''.join(encoded.split()), validate=True)
        if chunk:
            sys.stdout.flush()
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            offset += len(chunk)
        if len(chunk) == LOG_CHUNK_BYTES:
            continue
        if status.startswith('exit:'):
            if status != 'exit:0':
                raise RuntimeError(f'Remote render failed with status {status[5:]}')
            return
        if status == 'missing':
            missing += 1  # twice in a row rules out the pid file appearing late
            if missing >= 2:
                raise RuntimeError('Remote render is not running and left no exit status')
        elif status == 'running':
            missing = 0
        else:
            raise ValueError(f'Unexpected remote render status: {status!r}')
        time.sleep(POLL_SECONDS)


SHOT_LISTS = {'test': ('shots_test.csv', 100), 'full': ('shots_full.csv', 240),
              'pair': ('shots_pair.csv', 60)}  # name -> (csv, render cap in minutes)
MODE = 'replace'  # keeps the source scene, like Kling's Recreate; animate is opt-in in run_test.sh


def session(here, media, results, shots='test'):
    shots_csv, render_min = SHOT_LISTS[shots]
    results.mkdir(parents=True, exist_ok=True)
    before = json.loads(command(['tnr', 'status', '--json'], capture=True, timeout=120))
    if before:
        raise RuntimeError('Existing Thunder instances found; refusing to mix this test with other sessions.')
    instance = ssh = None
    seen, stop = set(), threading.Event()
    try:
        raw = command(['tnr', 'create', '--gpu', 'a100', '--num-gpus', '1', '--vcpus', '8', '--disk', '150', '--template', 'base', '--json', '--yes'], capture=True, timeout=600)
        data = json.loads(raw)
        instance = str(int(data['identifier']))
        (results / 'create.json').write_text(raw)
        (results / 'instance-id.txt').write_text(instance + '\n')
        print(f'Created instance {instance}; cleanup will delete only this instance.', flush=True)
        connection = None
        for attempt in range(60):
            try:
                connection = json.loads(command(['tnr', 'connect', instance, '--json'], capture=True, timeout=120))
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                if attempt == 59:
                    raise
                time.sleep(10)
        ssh = ['ssh', '-o', 'BatchMode=yes', '-o', 'IdentityAgent=none', '-o', 'IdentitiesOnly=yes',
               '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ConnectTimeout=20',
               '-o', 'ServerAliveInterval=15', '-o', 'ServerAliveCountMax=3',
               '-i', connection['key_file'], '-p', str(connection['port']), 'ubuntu@' + connection['ip']]
        # No eval of the CLI's ssh_command string.
        for attempt in range(30):
            try:
                command(ssh + ['true'], timeout=40)
                break
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                if attempt == 29:
                    raise
                time.sleep(5)
        command(ssh + ['mkdir -p "$HOME/job"'], timeout=40)
        inputs = [here / 'run_test.sh', here / shots_csv, here / 'preflight.py',
                  here.parent / 'work/source_720p24.mp4', media / 'her_reference.jpg',
                  media / 'him_reference.jpg']
        command(['tnr', 'scp', *map(str, inputs), f'{instance}:/home/ubuntu/job/'], timeout=600)
        # The early preflight must bootstrap the same venv used by rendering.
        # No model downloads happen in this mode. REA_PREFLIGHT identifies this stage.
        command(ssh + ['bash -lc ' + shlex.quote(
            'export ROOT="$HOME" JOB="$HOME/job"; bash "$JOB/run_test.sh" --preflight-only # REA_PREFLIGHT')], timeout=900)
        threading.Thread(target=watch_shots, args=(stop, ssh, instance, results, seen), daemon=True).start()
        # Remote deadline bounds render time; the local finally still deletes on failure.
        run_detached(ssh, f'timeout --signal=TERM --kill-after=30s {render_min}m bash -lc ' + shlex.quote(
            f'export ROOT="$HOME" JOB="$HOME/job" MODE={MODE} SHOTS="$HOME/job/{shots_csv}"; bash "$JOB/run_test.sh"'),
            render_min * 60 + 60)
        command(['tnr', 'scp', f'{instance}:/home/ubuntu/job/out/ours.mp4', str(results / 'ours.mp4')], timeout=600)
    finally:
        stop.set()
        if ssh is not None:
            # Final sweep, success or failure: nothing rendered is deleted with the instance.
            try:
                pull_shots(ssh, instance, results, seen)
            except Exception as e:
                print(f'FINAL SHOT COPY FAILED ({e}); deleting anyway to stop billing.', file=sys.stderr, flush=True)
            print(f'{len(seen)} rendered shot(s) saved under {results / "shots"}', flush=True)
        if instance is not None:
            deleted = False
            for attempt in range(3):
                try:
                    command(['tnr', 'delete', instance, '--yes', '--json'], timeout=120)
                    remaining = json.loads(command(['tnr', 'status', '--json'], capture=True, timeout=120))
                    if remaining == []:
                        deleted = True
                        break
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    pass
                time.sleep(3)
            if not deleted:
                raise RuntimeError(f'DELETION NOT CONFIRMED: run tnr status --json and tnr delete {instance} --yes immediately. Details: {results}')
            print(f'Instance {instance} deleted; Thunder status is empty.', flush=True)
        else:
            print('No instance ID received. If creation was interrupted, check tnr status --json immediately.', flush=True)


def main():
    parser = argparse.ArgumentParser(description='Disposable A100 test. Default/help does not spend money. --run creates a billable instance.')
    parser.add_argument('--run', action='store_true', help='Create a billable instance and run the test after approval')
    parser.add_argument('--media-dir', type=Path, default=Path.home() / 'Downloads')
    parser.add_argument('--results-dir', type=Path, default=HERE / 'results' / time.strftime('%Y%m%d-%H%M%S'))
    parser.add_argument('--shots', choices=sorted(SHOT_LISTS), default='test',
                        help='test = 3 s window (100 min cap); full = all 15 s, 11 shots (240 min cap); pair = s01 him, s02 her, s01 him with a wider mask (60 min cap)')
    args = parser.parse_args()
    if not args.run:
        parser.print_help()
        return
    for path in [HERE / 'run_test.sh', HERE / SHOT_LISTS[args.shots][0], HERE / 'preflight.py', HERE.parent / 'work/source_720p24.mp4',
                 args.media_dir / 'her_reference.jpg', args.media_dir / 'him_reference.jpg', args.media_dir / 'kling_20261026_VIDEO_Recreate_t_3250_0.mp4']:
        if not path.is_file():
            parser.error(f'Missing input: {path}')
    def terminate(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, terminate)
    session(HERE, args.media_dir.resolve(), args.results_dir.resolve(), args.shots)


if __name__ == '__main__':
    main()
