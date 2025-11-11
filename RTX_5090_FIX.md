# Fix for RTX 5090 Compatibility Issue (GitHub Issue #53)

## Problem Analysis

The RTX 5090 GPU uses the Blackwell architecture with compute capability `sm_120`, which is not supported by the current environment configuration:
- Current: CUDA 11.8 + PyTorch 2.6.0
- Issue: PyTorch 2.6.0 only supports up to `sm_90` (RTX 4090)

## Solution

Upgrade to CUDA 12.4+ and PyTorch 2.7.0+ (or nightly builds) which include support for `sm_120`.

### Option 1: Use PyTorch Nightly Build (Recommended)

This is the fastest solution as PyTorch 2.7.0 stable may not be released yet.

```bash
# Activate your conda environment
conda activate deepseek-ocr

# Uninstall current PyTorch
pip uninstall torch torchvision torchaudio -y

# Install PyTorch nightly with CUDA 12.4
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu124

# Reinstall vLLM for CUDA 12.4
pip uninstall vllm -y
pip install vllm==0.8.5+cu124 --extra-index-url https://download.vllm.io/whl/cu124

# Reinstall flash-attention
pip uninstall flash-attn -y
pip install flash-attn==2.7.3 --no-build-isolation

# Reinstall other requirements
pip install -r requirements.txt
```

### Option 2: Use PyTorch 2.7.0+ Stable (When Available)

Once PyTorch 2.7.0 stable is released:

```bash
# Activate your conda environment
conda activate deepseek-ocr

# Uninstall current PyTorch
pip uninstall torch torchvision torchaudio -y

# Install PyTorch 2.7.0+ with CUDA 12.4
pip install torch==2.7.0 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124

# Reinstall vLLM for CUDA 12.4
pip uninstall vllm -y
pip install vllm==0.8.5+cu124 --extra-index-url https://download.vllm.io/whl/cu124

# Reinstall flash-attention
pip uninstall flash-attn -y
pip install flash-attn==2.7.3 --no-build-isolation

# Reinstall other requirements
pip install -r requirements.txt
```

### Option 3: Build PyTorch from Source (Advanced)

If pre-built wheels are not available:

```bash
# Install CUDA 12.4 toolkit first
# Download from: https://developer.nvidia.com/cuda-downloads

# Clone PyTorch
git clone --recursive https://github.com/pytorch/pytorch
cd pytorch
git checkout main  # or a specific tag that supports sm_120

# Set environment variables
export CMAKE_PREFIX_PATH=${CONDA_PREFIX:-"$(dirname $(which conda))/../"}
export TORCH_CUDA_ARCH_LIST="12.0"  # For RTX 5090
export CUDA_HOME=/usr/local/cuda-12.4

# Build and install
pip install -r requirements.txt
python setup.py develop
```

## Verification

After installation, verify the setup:

```python
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU name: {torch.cuda.get_device_name(0)}")
print(f"GPU compute capability: {torch.cuda.get_device_capability(0)}")
```

Expected output should show:
- CUDA available: True
- GPU compute capability: (12, 0) or similar for RTX 5090

## Alternative: Use Transformers Backend Instead of vLLM

If you continue to have issues with vLLM, you can use the Transformers backend which may have better compatibility:

```bash
cd DeepSeek-OCR-master/DeepSeek-OCR-hf
python run_dpsk_ocr.py
```

The Transformers implementation doesn't require vLLM and may work with the updated PyTorch installation.

## Updated Installation Instructions

Here's the complete updated installation process for RTX 5090:

```bash
# 1. Create conda environment
conda create -n deepseek-ocr python=3.12.9 -y
conda activate deepseek-ocr

# 2. Install PyTorch with CUDA 12.4 (nightly or stable when available)
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu124

# 3. Install vLLM with CUDA 12.4 support
pip install vllm==0.8.5+cu124 --extra-index-url https://download.vllm.io/whl/cu124

# 4. Install other requirements
pip install -r requirements.txt

# 5. Install flash-attention
pip install flash-attn==2.7.3 --no-build-isolation
```

## Notes

1. **CUDA Toolkit**: Ensure you have CUDA 12.4 or higher installed on your system
2. **Driver Version**: RTX 5090 requires NVIDIA driver version 560.x or higher
3. **Memory**: RTX 5090 has 32GB VRAM, you can increase `MAX_CROPS` in `config.py` if needed
4. **WSL Users**: The warning about WSL and `pin_memory=False` is expected and won't cause the main error

## Troubleshooting

If you still encounter issues:

1. Check CUDA installation: `nvcc --version`
2. Check driver version: `nvidia-smi`
3. Verify PyTorch CUDA support: `python -c "import torch; print(torch.cuda.is_available())"`
4. Check compute capability support: `python -c "import torch; print(torch.cuda.get_device_capability())"`

## References

- PyTorch CUDA compatibility: https://pytorch.org/get-started/locally/
- vLLM installation: https://docs.vllm.ai/en/latest/getting_started/installation.html
- NVIDIA CUDA downloads: https://developer.nvidia.com/cuda-downloads
