# RTX 5090 Quick Reference Card

## The Problem
```
RuntimeError: CUDA error: no kernel image is available for execution on the device
RTX 5090 (sm_120) not supported by PyTorch 2.6.0 + CUDA 11.8
```

## The Solution
```bash
# Install PyTorch 2.7.0+ with CUDA 12.4+
pip install --pre torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/nightly/cu124
```

## Quick Fix (3 Commands)

```bash
# 1. Check what's wrong
python check_rtx5090_compatibility.py

# 2. Fix it automatically
bash install_rtx5090.sh

# 3. Verify it works
python check_rtx5090_compatibility.py
```

## Manual Fix (5 Steps)

```bash
# 1. Create environment
conda create -n deepseek-ocr python=3.12.9 -y
conda activate deepseek-ocr

# 2. Install PyTorch with CUDA 12.4
pip install --pre torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/nightly/cu124

# 3. Install vLLM
pip install vllm==0.8.5+cu124 \
  --extra-index-url https://download.vllm.io/whl/cu124

# 4. Install requirements
pip install -r requirements.txt

# 5. Install flash-attention
pip install flash-attn==2.7.3 --no-build-isolation
```

## Verify Installation

```python
import torch
print(f"CUDA: {torch.cuda.is_available()}")  # Should be True
print(f"GPU: {torch.cuda.get_device_name(0)}")  # Should be RTX 5090
print(f"Capability: {torch.cuda.get_device_capability(0)}")  # Should be (12, 0)
```

## Requirements

| Component | Version | Why |
|-----------|---------|-----|
| NVIDIA Driver | 560.x+ | RTX 5090 support |
| CUDA Toolkit | 12.4+ | sm_120 support |
| PyTorch | 2.7.0+ | sm_120 kernels |
| Python | 3.12.9 | Recommended |

## Alternative: Use Transformers

If vLLM doesn't work:
```bash
cd DeepSeek-OCR-master/DeepSeek-OCR-hf
python run_dpsk_ocr.py
```

## Common Errors

| Error | Fix |
|-------|-----|
| "no kernel image available" | Upgrade PyTorch to 2.7.0+ |
| "CUDA not available" | Check driver with `nvidia-smi` |
| "vLLM install fails" | Use Transformers backend |
| "Out of memory" | Reduce MAX_CROPS in config.py |

## Performance Tips

RTX 5090 has 32GB VRAM - optimize config.py:
```python
MAX_CROPS = 9  # Increase from 6
MAX_CONCURRENCY = 200  # Increase from 100
```

## Get Help

1. **Check system**: `python check_rtx5090_compatibility.py`
2. **Read docs**: `README_RTX5090.md`
3. **Try alternatives**: `ALTERNATIVE_SOLUTIONS.md`
4. **Report issue**: GitHub with checker output

## Files in This Package

- `install_rtx5090.sh` - Automated installer
- `check_rtx5090_compatibility.py` - System checker
- `README_RTX5090.md` - Full guide
- `RTX_5090_FIX.md` - Technical details
- `ALTERNATIVE_SOLUTIONS.md` - Other approaches
- `QUICK_REFERENCE.md` - This file

---
**TL;DR**: RTX 5090 needs PyTorch 2.7.0+ with CUDA 12.4+. Run `bash install_rtx5090.sh` to fix.
