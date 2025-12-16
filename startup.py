#!/usr/bin/env python3
"""
Startup script for Streamlit Cloud
This ensures the app has data to work with on first deployment
"""

import os
import sys

def ensure_dataset_exists():
    """Ensure we have some images to work with"""
    if not os.path.exists("dataset"):
        os.makedirs("dataset", exist_ok=True)
    
    # Check if we have any images
    image_files = [f for f in os.listdir("dataset") if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if len(image_files) == 0:
        print("No images found, will download samples when app starts...")
        return False
    
    print(f"Found {len(image_files)} images in dataset")
    return True

def main():
    print("🚀 Streamlit Cloud Startup Check")
    ensure_dataset_exists()
    print("✅ Startup complete")

if __name__ == "__main__":
    main()