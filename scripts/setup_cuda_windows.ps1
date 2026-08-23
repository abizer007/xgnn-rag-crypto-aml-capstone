param(
    [switch]$Install
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Project virtual environment Python is unavailable: $python"
}

& nvidia-smi
& $python --version
& $python -c "import torch; print('before=', torch.__version__, torch.version.cuda, torch.cuda.is_available())"

if ($Install) {
    & $python -m pip install --force-reinstall --no-deps torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
    if ($LASTEXITCODE -ne 0) {
        throw "CUDA_BLOCKED_TORCH_WHEEL"
    }
}

& $python -m pip check
& $python -c "import torch; assert torch.cuda.is_available(), 'CUDA_REQUIRED_BUT_UNAVAILABLE'; print('torch=', torch.__version__); print('runtime=', torch.version.cuda); print('gpu=', torch.cuda.get_device_name(0)); x=torch.randn(1024,1024,device='cuda'); y=x@x; torch.cuda.synchronize(); print('smoke=', y.device, bool(torch.isfinite(y).all()), round(torch.cuda.max_memory_allocated()/1024**2,2))"
