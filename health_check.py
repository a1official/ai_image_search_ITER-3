#!/usr/bin/env python3
"""
Health check script to verify deployment readiness
"""

import os
import sys

def check_requirements():
    """Check if all required packages can be imported"""
    required_packages = [
        'streamlit',
        'PIL',
        'numpy',
        'torch',
        'transformers',
        'sentence_transformers',
        'faiss',
        'pandas',
        'requests'
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'faiss':
                import faiss
            else:
                __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing.append(package)
    
    return len(missing) == 0

def check_file_structure():
    """Check if all required files exist"""
    required_files = [
        'app.py',
        'search_engine.py',
        'utils/clip_utils.py',
        'index_builder.py',
        'metadata_generator.py',
        'requirements.txt',
        'README.md'
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
            missing.append(file)
    
    return len(missing) == 0

def check_directories():
    """Check if required directories exist"""
    required_dirs = [
        'utils',
        '.streamlit'
    ]
    
    for dir_name in required_dirs:
        if os.path.exists(dir_name):
            print(f"✅ {dir_name}/")
        else:
            print(f"❌ {dir_name}/")
            return False
    
    return True

def main():
    print("🔍 Image Search Engine - Deployment Health Check")
    print("=" * 50)
    
    print("\n📦 Checking Python packages...")
    packages_ok = check_requirements()
    
    print("\n📁 Checking file structure...")
    files_ok = check_file_structure()
    
    print("\n📂 Checking directories...")
    dirs_ok = check_directories()
    
    print("\n" + "=" * 50)
    
    if packages_ok and files_ok and dirs_ok:
        print("✅ All checks passed! Ready for deployment.")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())