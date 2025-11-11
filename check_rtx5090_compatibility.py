#!/usr/bin/env python3
"""
Compatibility checker for RTX 5090 with DeepSeek-OCR
This script checks if your system is properly configured for RTX 5090
"""

import sys
import subprocess

def check_nvidia_driver():
    """Check NVIDIA driver version"""
    print("=" * 60)
    print("Checking NVIDIA Driver...")
    print("=" * 60)
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ NVIDIA driver is installed")
            print(result.stdout.split('\n')[2:6])  # Print relevant lines
            
            # Extract driver version
            for line in result.stdout.split('\n'):
                if 'Driver Version:' in line:
                    driver_version = line.split('Driver Version:')[1].split()[0]
                    driver_major = int(driver_version.split('.')[0])
                    if driver_major >= 560:
                        print(f"✓ Driver version {driver_version} supports RTX 5090")
                    else:
                        print(f"✗ Driver version {driver_version} may not support RTX 5090")
                        print("  Recommended: 560.x or higher")
                    break
            return True
        else:
            print("✗ nvidia-smi failed")
            return False
    except FileNotFoundError:
        print("✗ nvidia-smi not found. Please install NVIDIA drivers.")
        return False
    except Exception as e:
        print(f"✗ Error checking NVIDIA driver: {e}")
        return False

def check_cuda_toolkit():
    """Check CUDA toolkit version"""
    print("\n" + "=" * 60)
    print("Checking CUDA Toolkit...")
    print("=" * 60)
    try:
        result = subprocess.run(['nvcc', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ CUDA toolkit is installed")
            for line in result.stdout.split('\n'):
                if 'release' in line.lower():
                    print(f"  {line.strip()}")
                    # Extract version
                    if 'release 12.' in line.lower() or 'release 13.' in line.lower():
                        print("✓ CUDA version supports RTX 5090 (sm_120)")
                    else:
                        print("✗ CUDA version may not support RTX 5090")
                        print("  Recommended: CUDA 12.4 or higher")
            return True
        else:
            print("✗ nvcc not found")
            return False
    except FileNotFoundError:
        print("✗ CUDA toolkit not found or nvcc not in PATH")
        print("  Install from: https://developer.nvidia.com/cuda-downloads")
        return False
    except Exception as e:
        print(f"✗ Error checking CUDA toolkit: {e}")
        return False

def check_pytorch():
    """Check PyTorch installation and CUDA support"""
    print("\n" + "=" * 60)
    print("Checking PyTorch...")
    print("=" * 60)
    try:
        import torch
        print(f"✓ PyTorch is installed: {torch.__version__}")
        
        # Check CUDA availability
        if torch.cuda.is_available():
            print(f"✓ CUDA is available in PyTorch")
            print(f"  CUDA version: {torch.version.cuda}")
            
            # Check GPU
            try:
                gpu_name = torch.cuda.get_device_name(0)
                print(f"  GPU detected: {gpu_name}")
                
                # Check compute capability
                capability = torch.cuda.get_device_capability(0)
                print(f"  Compute capability: sm_{capability[0]}{capability[1]}")
                
                if capability[0] == 12:
                    print("✓ RTX 5090 (sm_120) is supported!")
                elif capability[0] >= 8:
                    print(f"✓ GPU compute capability sm_{capability[0]}{capability[1]} is supported")
                else:
                    print(f"⚠ GPU compute capability sm_{capability[0]}{capability[1]} may have limited support")
                
                # Try to allocate memory
                try:
                    test_tensor = torch.zeros(1).cuda()
                    print("✓ Successfully allocated GPU memory")
                    del test_tensor
                    torch.cuda.empty_cache()
                except Exception as e:
                    print(f"✗ Failed to allocate GPU memory: {e}")
                    return False
                    
            except Exception as e:
                print(f"✗ Error accessing GPU: {e}")
                return False
        else:
            print("✗ CUDA is not available in PyTorch")
            print("  This is the main issue for RTX 5090 compatibility")
            print("  Solution: Install PyTorch with CUDA 12.4+ support")
            return False
            
        return True
    except ImportError:
        print("✗ PyTorch is not installed")
        return False
    except Exception as e:
        print(f"✗ Error checking PyTorch: {e}")
        return False

def check_vllm():
    """Check vLLM installation"""
    print("\n" + "=" * 60)
    print("Checking vLLM...")
    print("=" * 60)
    try:
        import vllm
        print(f"✓ vLLM is installed: {vllm.__version__}")
        return True
    except ImportError:
        print("✗ vLLM is not installed")
        return False
    except Exception as e:
        print(f"✗ Error checking vLLM: {e}")
        return False

def check_flash_attention():
    """Check flash-attention installation"""
    print("\n" + "=" * 60)
    print("Checking flash-attention...")
    print("=" * 60)
    try:
        import flash_attn
        print(f"✓ flash-attention is installed: {flash_attn.__version__}")
        return True
    except ImportError:
        print("✗ flash-attention is not installed")
        return False
    except Exception as e:
        print(f"✗ Error checking flash-attention: {e}")
        return False

def print_recommendations(results):
    """Print recommendations based on check results"""
    print("\n" + "=" * 60)
    print("RECOMMENDATIONS")
    print("=" * 60)
    
    all_passed = all(results.values())
    
    if all_passed:
        print("✓ All checks passed! Your system should work with RTX 5090.")
        print("\nYou can now run DeepSeek-OCR:")
        print("  cd DeepSeek-OCR-master/DeepSeek-OCR-vllm")
        print("  python run_dpsk_ocr_image.py")
    else:
        print("✗ Some checks failed. Please follow these steps:\n")
        
        if not results['driver']:
            print("1. Install NVIDIA driver 560.x or higher")
            print("   Download from: https://www.nvidia.com/download/index.aspx\n")
        
        if not results['cuda']:
            print("2. Install CUDA Toolkit 12.4 or higher")
            print("   Download from: https://developer.nvidia.com/cuda-downloads\n")
        
        if not results['pytorch']:
            print("3. Install PyTorch with CUDA 12.4+ support:")
            print("   pip install --pre torch torchvision torchaudio \\")
            print("     --index-url https://download.pytorch.org/whl/nightly/cu124\n")
        
        if not results['vllm']:
            print("4. Install vLLM:")
            print("   pip install vllm==0.8.5+cu124 \\")
            print("     --extra-index-url https://download.vllm.io/whl/cu124\n")
        
        if not results['flash_attn']:
            print("5. Install flash-attention:")
            print("   pip install flash-attn==2.7.3 --no-build-isolation\n")
        
        print("\nFor a complete installation script, run:")
        print("  bash install_rtx5090.sh")
        print("\nFor detailed instructions, see:")
        print("  RTX_5090_FIX.md")

def main():
    """Main function"""
    print("\n" + "=" * 60)
    print("RTX 5090 Compatibility Checker for DeepSeek-OCR")
    print("=" * 60)
    
    results = {
        'driver': check_nvidia_driver(),
        'cuda': check_cuda_toolkit(),
        'pytorch': check_pytorch(),
        'vllm': check_vllm(),
        'flash_attn': check_flash_attention(),
    }
    
    print_recommendations(results)
    
    # Exit with appropriate code
    sys.exit(0 if all(results.values()) else 1)

if __name__ == "__main__":
    main()
