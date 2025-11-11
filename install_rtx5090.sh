#!/bin/bash
# Installation script for DeepSeek-OCR on RTX 5090
# This script installs the necessary dependencies with CUDA 12.4 support

set -e  # Exit on error

echo "=========================================="
echo "DeepSeek-OCR Installation for RTX 5090"
echo "=========================================="

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "Error: conda is not installed or not in PATH"
    exit 1
fi

# Check NVIDIA driver
echo "Checking NVIDIA driver..."
if ! command -v nvidia-smi &> /dev/null; then
    echo "Error: nvidia-smi not found. Please install NVIDIA drivers."
    exit 1
fi

nvidia-smi
echo ""

# Create conda environment
echo "Creating conda environment: deepseek-ocr"
conda create -n deepseek-ocr python=3.12.9 -y

# Activate environment
echo "Activating environment..."
eval "$(conda shell.bash hook)"
conda activate deepseek-ocr

# Uninstall any existing PyTorch installation
echo "Removing any existing PyTorch installation..."
pip uninstall torch torchvision torchaudio -y 2>/dev/null || true

# Install PyTorch with CUDA 12.4 support (nightly build)
echo "Installing PyTorch nightly with CUDA 12.4 support..."
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cu124

# Verify PyTorch installation
echo "Verifying PyTorch installation..."
python -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}'); print(f'CUDA version: {torch.version.cuda}')"

# Check if GPU is detected
echo "Checking GPU..."
python -c "import torch; print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"Not detected\"}'); print(f'Compute capability: {torch.cuda.get_device_capability(0) if torch.cuda.is_available() else \"N/A\"}')"

# Install vLLM with CUDA 12.4 support
echo "Installing vLLM with CUDA 12.4 support..."
pip uninstall vllm -y 2>/dev/null || true

# Try to install vLLM 0.8.5 with CUDA 12.4
# Note: If this fails, we'll try alternative methods
if pip install vllm==0.8.5+cu124 --extra-index-url https://download.vllm.io/whl/cu124 2>/dev/null; then
    echo "vLLM installed successfully"
else
    echo "Warning: vLLM 0.8.5+cu124 not available, trying alternative installation..."
    # Try installing from PyPI (may need to build from source)
    pip install vllm==0.8.5 || {
        echo "Warning: Could not install vLLM. You may need to build from source."
        echo "See: https://docs.vllm.ai/en/latest/getting_started/installation.html"
    }
fi

# Install other requirements
echo "Installing other requirements..."
pip install -r requirements.txt

# Install flash-attention
echo "Installing flash-attention..."
pip uninstall flash-attn -y 2>/dev/null || true
pip install flash-attn==2.7.3 --no-build-isolation

echo ""
echo "=========================================="
echo "Installation completed!"
echo "=========================================="
echo ""
echo "To verify the installation, run:"
echo "  conda activate deepseek-ocr"
echo "  python -c 'import torch; print(torch.cuda.is_available())'"
echo ""
echo "To test DeepSeek-OCR:"
echo "  cd DeepSeek-OCR-master/DeepSeek-OCR-vllm"
echo "  python run_dpsk_ocr_image.py"
echo ""
