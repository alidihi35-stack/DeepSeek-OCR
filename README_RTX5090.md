# RTX 5090 Support for DeepSeek-OCR

This directory contains fixes and tools for running DeepSeek-OCR on NVIDIA RTX 5090 GPUs.

## Quick Start

### Option 1: Automated Installation (Recommended)

```bash
# Run the compatibility checker first
python check_rtx5090_compatibility.py

# If issues are found, run the installation script
bash install_rtx5090.sh

# Verify the installation
python check_rtx5090_compatibility.py
```

### Option 2: Manual Installation

```bash
# 1. Create environment
conda create -n deepseek-ocr python=3.12.9 -y
conda activate deepseek-ocr

# 2. Install PyTorch with CUDA 12.4 (nightly)
pip install --pre torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/nightly/cu124

# 3. Install vLLM
pip install vllm==0.8.5+cu124 \
  --extra-index-url https://download.vllm.io/whl/cu124

# 4. Install other requirements
pip install -r requirements.txt

# 5. Install flash-attention
pip install flash-attn==2.7.3 --no-build-isolation
```

## Files in This Fix

| File | Description |
|------|-------------|
| `RTX_5090_FIX.md` | Detailed explanation of the issue and solutions |
| `ALTERNATIVE_SOLUTIONS.md` | Alternative approaches if main fix doesn't work |
| `check_rtx5090_compatibility.py` | System compatibility checker |
| `install_rtx5090.sh` | Automated installation script |
| `requirements_rtx5090.txt` | Updated requirements file |
| `rtx5090_compatibility_patch.py` | Code patch for better error handling |
| `README_RTX5090.md` | This file |

## Understanding the Issue

The RTX 5090 uses the Blackwell architecture with compute capability `sm_120`. The error occurs because:

1. **Current Setup**: CUDA 11.8 + PyTorch 2.6.0
2. **Problem**: PyTorch 2.6.0 only supports up to `sm_90` (RTX 4090)
3. **Solution**: Upgrade to CUDA 12.4+ and PyTorch 2.7.0+

### Error Message

```
RuntimeError: CUDA error: no kernel image is available for execution on the device
NVIDIA GeForce RTX 5090 with CUDA capability sm_120 is not compatible with the current PyTorch installation.
```

## System Requirements

- **GPU**: NVIDIA RTX 5090
- **Driver**: 560.x or higher
- **CUDA**: 12.4 or higher
- **PyTorch**: 2.7.0 or higher (currently nightly builds)
- **Python**: 3.12.9
- **OS**: Linux (Ubuntu 22.04+ recommended), Windows with WSL2

## Step-by-Step Guide

### Step 1: Check Current System

```bash
python check_rtx5090_compatibility.py
```

This will check:
- ✓ NVIDIA driver version
- ✓ CUDA toolkit version
- ✓ PyTorch installation and CUDA support
- ✓ GPU detection and compute capability
- ✓ vLLM installation
- ✓ flash-attention installation

### Step 2: Install Prerequisites

#### Update NVIDIA Driver (if needed)

```bash
# Check current driver
nvidia-smi

# If driver is older than 560.x, update it
# Ubuntu/Debian:
sudo apt-get update
sudo apt-get install -y nvidia-driver-560

# Or download from: https://www.nvidia.com/download/index.aspx
```

#### Install CUDA 12.4+ (if needed)

```bash
# Download CUDA Toolkit 12.4 or higher
wget https://developer.download.nvidia.com/compute/cuda/12.4.0/local_installers/cuda_12.4.0_550.54.14_linux.run
sudo sh cuda_12.4.0_550.54.14_linux.run

# Add to PATH
echo 'export PATH=/usr/local/cuda-12.4/bin:$PATH' >> ~/.bashrc
echo 'export LD_LIBRARY_PATH=/usr/local/cuda-12.4/lib64:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

### Step 3: Install DeepSeek-OCR

#### Using the Installation Script

```bash
bash install_rtx5090.sh
```

#### Manual Installation

See "Option 2: Manual Installation" above.

### Step 4: Verify Installation

```bash
# Activate environment
conda activate deepseek-ocr

# Run compatibility checker
python check_rtx5090_compatibility.py

# Test PyTorch CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0)}'); print(f'Compute capability: {torch.cuda.get_device_capability(0)}')"
```

Expected output:
```
CUDA available: True
GPU: NVIDIA GeForce RTX 5090
Compute capability: (12, 0)
```

### Step 5: Test DeepSeek-OCR

```bash
cd DeepSeek-OCR-master/DeepSeek-OCR-vllm

# Update config.py with your image path
# INPUT_PATH = 'path/to/your/image.jpg'
# OUTPUT_PATH = 'path/to/output/directory'

# Run inference
python run_dpsk_ocr_image.py
```

## Troubleshooting

### Issue: "CUDA error: no kernel image is available"

**Cause**: PyTorch doesn't support your GPU's compute capability.

**Solution**: Install PyTorch nightly with CUDA 12.4+
```bash
pip install --pre torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/nightly/cu124
```

### Issue: "vLLM not found" or vLLM installation fails

**Solution 1**: Try installing from alternative source
```bash
pip install vllm==0.8.5
```

**Solution 2**: Use Transformers backend instead
```bash
cd DeepSeek-OCR-master/DeepSeek-OCR-hf
python run_dpsk_ocr.py
```

### Issue: "flash-attention installation fails"

**Solution**: Ensure you have the correct CUDA toolkit and build tools
```bash
# Install build dependencies
sudo apt-get install -y build-essential

# Install flash-attention with verbose output
pip install flash-attn==2.7.3 --no-build-isolation -v
```

### Issue: "Out of memory" errors

**Solution**: Adjust batch size and crop settings in `config.py`
```python
MAX_CROPS = 4  # Reduce from 6
MAX_CONCURRENCY = 50  # Reduce from 100
```

### Issue: WSL warning about pin_memory

This is expected on WSL and won't cause the main error. You can ignore it.

## Performance Optimization

The RTX 5090 has 32GB VRAM, so you can increase performance:

```python
# In config.py
MAX_CROPS = 9  # Increase from 6
MAX_CONCURRENCY = 200  # Increase from 100
```

## Alternative Approaches

If the main fix doesn't work, see `ALTERNATIVE_SOLUTIONS.md` for:

1. Using Transformers backend instead of vLLM
2. Docker-based setup
3. Building PyTorch from source
4. Using cloud GPU services

## Getting Help

1. **Check compatibility**: `python check_rtx5090_compatibility.py`
2. **Read detailed docs**: `RTX_5090_FIX.md`
3. **Try alternatives**: `ALTERNATIVE_SOLUTIONS.md`
4. **GitHub Issues**: Report issues at https://github.com/deepseek-ai/DeepSeek-OCR/issues

## Contributing

If you find additional solutions or improvements, please:

1. Test thoroughly on RTX 5090
2. Document the steps clearly
3. Submit a pull request

## References

- [PyTorch Installation Guide](https://pytorch.org/get-started/locally/)
- [CUDA Toolkit Downloads](https://developer.nvidia.com/cuda-downloads)
- [vLLM Documentation](https://docs.vllm.ai/)
- [DeepSeek-OCR Repository](https://github.com/deepseek-ai/DeepSeek-OCR)

## License

This fix documentation is provided as-is for the DeepSeek-OCR community.
