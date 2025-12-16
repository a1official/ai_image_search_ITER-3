#!/usr/bin/env python3
"""
Enhanced Setup script for the Advanced Image Search Engine
This script will:
1. Install dependencies
2. Download sample images
3. Build the search index with metadata and captions
4. Launch the Streamlit app
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def main():
    print("🚀 Setting up Advanced Image Search Engine...")
    print("Features: Image/Text Search, Pagination, Metadata Filtering, Dataset Upload, Image Captioning")
    
    # Install dependencies
    print("\n📦 Installing dependencies...")
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        print("Failed to install dependencies. Please install manually:")
        print("pip install -r requirements.txt")
        return
    
    # Download sample images
    if not os.path.exists("dataset") or len([f for f in os.listdir("dataset") if f.lower().endswith(('.jpg', '.jpeg', '.png'))]) == 0:
        print("\n📥 Downloading sample images...")
        if not run_command("python download_sample_images.py", "Downloading sample images"):
            print("Failed to download sample images. You can add your own images to the dataset/ folder.")
    else:
        existing_images = len([f for f in os.listdir("dataset") if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        print(f"✅ Found {existing_images} images in dataset folder")
    
    # Build search index with metadata and captions
    print("\n🔨 Building enhanced search index...")
    print("This will generate CLIP embeddings, BLIP captions, and metadata for all images...")
    if not run_command("python index_builder.py", "Building search index with metadata and captions"):
        print("Failed to build search index. Please run manually:")
        print("python index_builder.py")
        return
    
    print("\n🎉 Setup complete! Available apps:")
    print("1. Main Search Engine: streamlit run app.py")
    print("2. Metadata Manager: streamlit run metadata_manager.py")
    print("\nStarting the main search engine...")
    print("The app will open in your browser at http://localhost:8501")
    
    # Launch Streamlit app
    try:
        subprocess.run("streamlit run app.py", shell=True)
    except KeyboardInterrupt:
        print("\n👋 Thanks for using the Advanced Image Search Engine!")

if __name__ == "__main__":
    main()