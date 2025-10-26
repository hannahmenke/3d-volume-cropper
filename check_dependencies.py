#!/usr/bin/env python3
"""
Dependency checker for the volume cropping script.
Run this to verify all required packages are installed correctly.
"""

import sys
import importlib

def check_package(package_name):
    """Check if a package is available."""
    try:
        importlib.import_module(package_name)
        print(f"✅ {package_name} - Available")
        return True
    except ImportError:
        print(f"❌ {package_name} - Missing")
        return False

def check_version(package_name, min_version=None):
    """Check package version if available."""
    try:
        module = importlib.import_module(package_name)
        if hasattr(module, '__version__'):
            version = module.__version__
            print(f"   Version: {version}")
            return version
        else:
            print(f"   Version: Unknown")
            return None
    except ImportError:
        return None

def main():
    print("🔍 Checking Volume Cropping Script Dependencies\n")
    
    # Required packages
    required_packages = ['numpy', 'PIL']
    print("📦 Required Packages:")
    missing_required = []
    
    for package in required_packages:
        available = check_package(package)
        if 'PIL' in package and available:
            check_version('PIL')
        elif 'numpy' in package and available:
            check_version('numpy')
        if not available:
            missing_required.append(package)
    
    # Optional packages
    optional_packages = ['tifffile']
    print(f"\n🎯 Optional Packages:")
    
    for package in optional_packages:
        available = check_package(package)
        if available:
            check_version(package)
    
    # Python version check
    print(f"\n🐍 Python Version:")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    
    if version >= (3, 8):
        print("✅ Python version is compatible (>= 3.8)")
    else:
        print("⚠️  Warning: Python < 3.8 may cause issues")
    
    # Summary
    print(f"\n📋 Summary:")
    if missing_required:
        print(f"❌ Missing required packages: {', '.join(missing_required)}")
        print("\n💡 To install missing packages, run:")
        for pkg in missing_required:
            if pkg == 'PIL':
                print("   pip install Pillow")
            else:
                print(f"   pip install {pkg}")
        return False
    else:
        print("✅ All required dependencies are installed!")
        print("🚀 Ready to use the volume cropping script!")
        
        if not check_package('tifffile'):
            print("\n💡 Tip: Install 'tifffile' for better multi-frame TIFF performance:")
            print("   pip install tifffile")
        
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
