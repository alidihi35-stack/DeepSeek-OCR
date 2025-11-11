"""
Compatibility patch for RTX 5090
This script adds GPU compatibility checking to DeepSeek-OCR

Usage:
    python rtx5090_compatibility_patch.py
"""

import os
import sys

def create_gpu_checker():
    """Create a GPU compatibility checker module"""
    
    checker_code = '''"""
GPU Compatibility Checker for DeepSeek-OCR
Checks if the GPU is compatible before model initialization
"""

import torch
import sys
import warnings

def check_gpu_compatibility(verbose=True):
    """
    Check if GPU is compatible with current PyTorch installation
    
    Args:
        verbose: If True, print detailed information
        
    Returns:
        bool: True if compatible, False otherwise
    """
    if not torch.cuda.is_available():
        if verbose:
            print("✗ CUDA is not available")
            print("  Please install PyTorch with CUDA support")
        return False
    
    try:
        device_name = torch.cuda.get_device_name(0)
        capability = torch.cuda.get_device_capability(0)
        
        if verbose:
            print(f"Detected GPU: {device_name}")
            print(f"Compute capability: sm_{capability[0]}{capability[1]}")
        
        # Try to create a simple tensor on GPU
        try:
            test_tensor = torch.zeros(1, device='cuda')
            del test_tensor
            torch.cuda.empty_cache()
            
            if verbose:
                print("✓ GPU is compatible with current PyTorch installation")
            return True
            
        except RuntimeError as e:
            error_msg = str(e)
            
            if "no kernel image is available" in error_msg:
                if verbose:
                    print(f"\\n{'='*60}")
                    print("✗ GPU COMPATIBILITY ERROR")
                    print(f"{'='*60}")
                    print(f"GPU: {device_name}")
                    print(f"Compute capability: sm_{capability[0]}{capability[1]}")
                    print(f"\\nYour GPU is not supported by the current PyTorch installation.")
                    print(f"\\nSOLUTION:")
                    
                    if capability[0] == 12:  # RTX 5090
                        print("Your RTX 5090 requires PyTorch 2.7.0+ with CUDA 12.4+")
                        print("\\nInstall with:")
                        print("  pip install --pre torch torchvision torchaudio \\\\")
                        print("    --index-url https://download.pytorch.org/whl/nightly/cu124")
                    else:
                        print(f"Your GPU (sm_{capability[0]}{capability[1]}) requires a newer PyTorch version")
                        print("\\nCheck compatibility at:")
                        print("  https://pytorch.org/get-started/locally/")
                    
                    print(f"\\nFor detailed instructions, see: RTX_5090_FIX.md")
                    print(f"{'='*60}\\n")
                
                return False
            else:
                # Some other CUDA error
                if verbose:
                    print(f"✗ CUDA error: {error_msg}")
                raise
                
    except Exception as e:
        if verbose:
            print(f"✗ Error checking GPU compatibility: {e}")
        return False

def check_and_exit_if_incompatible():
    """Check GPU compatibility and exit if incompatible"""
    if not check_gpu_compatibility(verbose=True):
        print("\\nExiting due to GPU incompatibility.")
        print("Please fix the issues above and try again.")
        sys.exit(1)

def get_compatible_device():
    """
    Get a compatible device (cuda if available and compatible, else cpu)
    
    Returns:
        torch.device: Compatible device
    """
    if check_gpu_compatibility(verbose=False):
        return torch.device('cuda')
    else:
        warnings.warn(
            "GPU is not compatible, falling back to CPU. "
            "This will be very slow. Please upgrade PyTorch for GPU support.",
            RuntimeWarning
        )
        return torch.device('cpu')
'''
    
    return checker_code

def patch_deepseek_ocr():
    """Add GPU compatibility checking to deepseek_ocr.py"""
    
    deepseek_ocr_path = "DeepSeek-OCR-master/DeepSeek-OCR-vllm/deepseek_ocr.py"
    
    if not os.path.exists(deepseek_ocr_path):
        print(f"✗ File not found: {deepseek_ocr_path}")
        print("  Please run this script from the repository root directory")
        return False
    
    # Read the original file
    with open(deepseek_ocr_path, 'r') as f:
        content = f.read()
    
    # Check if already patched
    if 'gpu_compatibility_checker' in content:
        print("✓ File already patched")
        return True
    
    # Add import at the top (after other imports)
    import_line = "from gpu_compatibility_checker import check_and_exit_if_incompatible\n"
    
    # Find the right place to add the import (after the last import)
    lines = content.split('\n')
    last_import_idx = 0
    for i, line in enumerate(lines):
        if line.startswith('import ') or line.startswith('from '):
            last_import_idx = i
    
    # Insert the import
    lines.insert(last_import_idx + 1, import_line)
    
    # Add compatibility check in __init__ method
    # Find the __init__ method of DeepseekOCRForCausalLM
    init_found = False
    for i, line in enumerate(lines):
        if 'def __init__(self, *, vllm_config: VllmConfig' in line:
            # Find the super().__init__() call
            for j in range(i, min(i + 20, len(lines))):
                if 'super().__init__()' in lines[j]:
                    # Add check after super().__init__()
                    indent = '        '  # 8 spaces
                    check_lines = [
                        '',
                        indent + '# Check GPU compatibility for RTX 5090 and other new GPUs',
                        indent + 'check_and_exit_if_incompatible()',
                    ]
                    for k, check_line in enumerate(check_lines):
                        lines.insert(j + 1 + k, check_line)
                    init_found = True
                    break
            break
    
    if not init_found:
        print("✗ Could not find __init__ method to patch")
        return False
    
    # Write the patched file
    patched_content = '\n'.join(lines)
    
    # Create backup
    backup_path = deepseek_ocr_path + '.backup'
    with open(backup_path, 'w') as f:
        f.write(content)
    print(f"✓ Created backup: {backup_path}")
    
    # Write patched file
    with open(deepseek_ocr_path, 'w') as f:
        f.write(patched_content)
    print(f"✓ Patched: {deepseek_ocr_path}")
    
    return True

def main():
    """Main function"""
    print("=" * 60)
    print("RTX 5090 Compatibility Patch")
    print("=" * 60)
    print()
    
    # Create GPU checker module
    print("Creating GPU compatibility checker module...")
    checker_code = create_gpu_checker()
    
    checker_path = "DeepSeek-OCR-master/DeepSeek-OCR-vllm/gpu_compatibility_checker.py"
    os.makedirs(os.path.dirname(checker_path), exist_ok=True)
    
    with open(checker_path, 'w') as f:
        f.write(checker_code)
    print(f"✓ Created: {checker_path}")
    print()
    
    # Patch deepseek_ocr.py
    print("Patching deepseek_ocr.py...")
    if patch_deepseek_ocr():
        print()
        print("=" * 60)
        print("✓ Patch applied successfully!")
        print("=" * 60)
        print()
        print("The code will now check GPU compatibility before initialization.")
        print("If your GPU is not supported, you'll see a clear error message")
        print("with instructions on how to fix it.")
        print()
        print("To revert the patch, restore from backup:")
        print("  cp DeepSeek-OCR-master/DeepSeek-OCR-vllm/deepseek_ocr.py.backup \\")
        print("     DeepSeek-OCR-master/DeepSeek-OCR-vllm/deepseek_ocr.py")
    else:
        print()
        print("=" * 60)
        print("✗ Patch failed")
        print("=" * 60)
        print()
        print("Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
