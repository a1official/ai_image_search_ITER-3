#!/usr/bin/env python3
"""
Quick deployment verification
"""

import os

def verify_deployment():
    print("🔍 Verifying deployment readiness...")
    
    # Check essential files
    essential_files = [
        'app.py',
        'requirements.txt', 
        'search_engine.py',
        'utils/clip_utils.py',
        'index_builder.py',
        '.streamlit/config.toml'
    ]
    
    missing_files = []
    for file in essential_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print("✅ All essential files present")
    
    # Check if requirements.txt has all needed packages
    with open('requirements.txt', 'r') as f:
        requirements = f.read()
        
    needed_packages = ['streamlit', 'torch', 'transformers', 'faiss-cpu', 'sentence-transformers']
    missing_packages = []
    
    for package in needed_packages:
        if package not in requirements:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages in requirements.txt: {missing_packages}")
        return False
    
    print("✅ All required packages in requirements.txt")
    
    # Check project structure
    if not os.path.exists('utils') or not os.path.exists('.streamlit'):
        print("❌ Missing required directories")
        return False
    
    print("✅ Project structure is correct")
    print("🚀 Ready for Streamlit Cloud deployment!")
    return True

if __name__ == "__main__":
    verify_deployment()