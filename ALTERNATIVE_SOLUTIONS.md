# Alternative Solutions for RTX 5090 Compatibility

## Overview

If upgrading to PyTorch 2.7.0+ with CUDA 12.4+ is not immediately feasible, here are alternative approaches:

## Solution 1: Use CPU Fallback (Not Recommended for Production)

Modify the code to fall back to CPU if GPU initialization fails. This is only for testing and will be very slow.

## Solution 2: Use Transformers Backend Instead of vLLM

The Transformers implementation may have better compatibility and doesn't require vLLM.

### Steps:

1. Install only the base requirements:
```bash
conda create -n deepseek-ocr python=3.12.9 -y
conda activate deepseek-ocr

# Install PyTorch nightly with CUDA 12.4
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu124

# Install requirements (without vLLM)
pip install transformers==4.46.3 tokenizers==0.20.3
pip install PyMuPDF img2pdf einops easydict addict Pillow numpy

# Install flash-attention
pip install flash-attn==2.7.3 --no-build-isolation
```

2. Use the Hugging Face implementation:
```bash
cd DeepSeek-OCR-master/DeepSeek-OCR-hf
python run_dpsk_ocr.py
```

## Solution 3: Use Docker with Pre-built Environment

Create a Docker container with the correct environment:

```dockerfile
FROM nvidia/cuda:12.4.0-devel-ubuntu22.04

# Install Python
RUN apt-get update && apt-get install -y python3.12 python3-pip git

# Install PyTorch with CUDA 12.4
RUN pip3 install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu124

# Install DeepSeek-OCR dependencies
WORKDIR /workspace
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# Install vLLM and flash-attention
RUN pip3 install vllm==0.8.5
RUN pip3 install flash-attn==2.7.3 --no-build-isolation

# Copy DeepSeek-OCR code
COPY . .

CMD ["/bin/bash"]
```

Build and run:
```bash
docker build -t deepseek-ocr-rtx5090 .
docker run --gpus all -it deepseek-ocr-rtx5090
```

## Solution 4: Modify Code to Use Lazy Initialization

Create a wrapper that delays GPU initialization until after checking compatibility:

```python
# Add to deepseek_ocr.py before model initialization

import torch

def check_gpu_compatibility():
    """Check if GPU is compatible before initializing models"""
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available")
    
    capability = torch.cuda.get_device_capability(0)
    device_name = torch.cuda.get_device_name(0)
    
    print(f"Detected GPU: {device_name}")
    print(f"Compute capability: sm_{capability[0]}{capability[1]}")
    
    # Check if PyTorch supports this GPU
    try:
        # Try to create a simple tensor on GPU
        test_tensor = torch.zeros(1, device='cuda')
        del test_tensor
        torch.cuda.empty_cache()
        print("✓ GPU is compatible with current PyTorch installation")
        return True
    except RuntimeError as e:
        if "no kernel image is available" in str(e):
            print(f"✗ GPU compute capability sm_{capability[0]}{capability[1]} is not supported")
            print("  Current PyTorch installation does not support this GPU")
            print("  Please upgrade to PyTorch 2.7.0+ with CUDA 12.4+")
            return False
        raise

# Call this before model initialization
if not check_gpu_compatibility():
    sys.exit(1)
```

## Solution 5: Use Remote GPU Service

If local setup is problematic, consider using cloud GPU services that already support RTX 5090:

1. **Google Colab Pro** (when RTX 5090 becomes available)
2. **AWS EC2 with RTX 5090 instances**
3. **Lambda Labs** (GPU cloud)
4. **RunPod** (GPU cloud)

## Solution 6: Downgrade to RTX 4090 or Earlier

If you have access to other GPUs, use RTX 4090 (sm_90) or earlier which are fully supported by PyTorch 2.6.0.

## Solution 7: Build PyTorch from Source

For advanced users who need immediate RTX 5090 support:

```bash
# Install dependencies
sudo apt-get install -y build-essential cmake git

# Install CUDA 12.4
# Download from https://developer.nvidia.com/cuda-downloads

# Clone PyTorch
git clone --recursive https://github.com/pytorch/pytorch
cd pytorch
git checkout main  # or latest stable branch with sm_120 support

# Set environment variables
export CMAKE_PREFIX_PATH=${CONDA_PREFIX:-"$(dirname $(which conda))/../"}
export TORCH_CUDA_ARCH_LIST="12.0"  # For RTX 5090
export CUDA_HOME=/usr/local/cuda-12.4
export MAX_JOBS=8  # Adjust based on your CPU cores

# Install dependencies
pip install -r requirements.txt
pip install mkl mkl-include

# Build PyTorch (this will take 30-60 minutes)
python setup.py develop

# Verify
python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_capability())"
```

## Recommended Approach

**For most users**: Follow Solution 1 (main fix) - upgrade to PyTorch nightly with CUDA 12.4

**If that fails**: Try Solution 2 - use Transformers backend instead of vLLM

**For production**: Wait for PyTorch 2.7.0 stable release or use Solution 7 (build from source)

## Verification After Any Solution

Always verify your installation:

```bash
python check_rtx5090_compatibility.py
```

This will check all components and provide specific recommendations.
