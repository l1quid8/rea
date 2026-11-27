#!/usr/bin/env python3
"""Remote hardware check and official FlashAttention wheel-only installation."""
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import urllib.request

FLASH_VERSION = '2.8.3.post2'


def choose_wheel(assets, python, torch, cuda, abi):
    suffix = f'+cu{cuda}torch{torch}cxx11abi{abi}-{python}-{python}-linux_x86_64.whl'
    matches = [a for a in assets if a['name'].startswith(f'flash_attn-{FLASH_VERSION}') and a['name'].endswith(suffix)]
    if len(matches) != 1:
        raise RuntimeError(f'No unique official flash-attn {FLASH_VERSION} wheel for {suffix}. Stopping; source compilation is disabled.')
    return matches[0]


def main():
    import torch
    print(f'Python: {sys.version}', flush=True)
    print(f'PyTorch: {torch.__version__}; torch CUDA runtime: {torch.version.cuda}', flush=True)
    subprocess.run(['nvidia-smi'], check=True)
    if platform.system() != 'Linux' or platform.machine() != 'x86_64':
        raise RuntimeError('Expected Linux x86_64')
    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        raise RuntimeError('Expected exactly one CUDA GPU')
    gpu = torch.cuda.get_device_properties(0)
    print(f'GPU: {gpu.name}; {gpu.total_memory / 2**30:.1f} GiB', flush=True)
    if 'A100' not in gpu.name or gpu.total_memory < 79 * 2**30:
        raise RuntimeError('Expected A100 80GB; stopping before installs/downloads')
    py = f'cp{sys.version_info.major}{sys.version_info.minor}'
    tv = '.'.join(torch.__version__.split('+')[0].split('.')[:2])
    cv = torch.version.cuda.split('.')[0]
    abi = str(torch._C._GLIBCXX_USE_CXX11_ABI).upper()
    req = urllib.request.Request(f'https://api.github.com/repos/Dao-AILab/flash-attention/releases/tags/v{FLASH_VERSION}', headers={'User-Agent':'REA-video-test'})
    with urllib.request.urlopen(req, timeout=60) as response:
        asset = choose_wheel(json.load(response)['assets'], py, tv, cv, abi)
    url = asset['browser_download_url']
    if not url.startswith(f'https://github.com/Dao-AILab/flash-attention/releases/download/v{FLASH_VERSION}/'):
        raise RuntimeError('Unexpected wheel source')
    print(f'Official wheel: {asset["name"]}', flush=True)
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--only-binary=:all:', '--no-deps', url], check=True, timeout=600)
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--only-binary=:all:', 'einops'], check=True, timeout=120)
    from flash_attn import flash_attn_func
    q = torch.randn(1, 16, 2, 64, device='cuda', dtype=torch.float16)
    result = flash_attn_func(q, q, q)
    torch.cuda.synchronize()
    if not torch.isfinite(result).all().item():
        raise RuntimeError('FlashAttention CUDA smoke test failed')
    # Prevent Wan dependencies (including SAM2) from silently changing the ABI.
    job = Path(os.environ.get('JOB', str(Path.home() / 'job')))
    job.mkdir(parents=True, exist_ok=True)
    pins = []
    from importlib.metadata import version, PackageNotFoundError
    for package in ('torch', 'torchvision', 'torchaudio', 'flash-attn'):
        try:
            pins.append(f'{package}=={version(package)}')
        except PackageNotFoundError:
            pass
    (job / 'torch-constraints.txt').write_text('\n'.join(pins) + '\n')
    print('Hardware and FlashAttention CUDA preflight passed.', flush=True)


if __name__ == '__main__':
    main()
