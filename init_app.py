#!/usr/bin/env python3
"""
Initialization script for Streamlit Cloud deployment
This script ensures the app has sample data to work with
"""

import os
import requests
from PIL import Image
import io

def download_sample_images():
    """Download a few sample images for demonstration"""
    
    # Create dataset directory if it doesn't exist
    os.makedirs("dataset", exist_ok=True)
    
    # Sample images from Unsplash (free to use)
    sample_urls = [
        "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&h=300&fit=crop",  # Mountain
        "https://images.unsplash.com/photo-1439066615861-d1af74d74000?w=400&h=300&fit=crop",  # Lake
        "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=400&h=300&fit=crop",  # Forest
        "https://images.unsplash.com/photo-1449824913935-59a10b8d2000?w=400&h=300&fit=crop",  # City
        "https://images.unsplash.com/photo-1444927714506-8492d94b5ba0?w=400&h=300&fit=crop",  # Beach
    ]
    
    for i, url in enumerate(sample_urls):
        try:
            filename = f"sample_{i+1:02d}.jpg"
            filepath = os.path.join("dataset", filename)
            
            # Skip if file already exists
            if os.path.exists(filepath):
                continue
                
            print(f"Downloading {filename}...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Save image
            img = Image.open(io.BytesIO(response.content))
            img = img.convert('RGB')
            img.save(filepath, 'JPEG', quality=85)
            
            print(f"✅ Downloaded {filename}")
            
        except Exception as e:
            print(f"❌ Failed to download sample_{i+1:02d}.jpg: {e}")
    
    print(f"Sample images ready in dataset/ folder")

def build_initial_index():
    """Build the search index with sample images"""
    try:
        from index_builder import main as build_index
        print("Building search index...")
        build_index()
        print("✅ Search index built successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to build index: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Initializing Image Search Engine...")
    
    # Download sample images if dataset is empty
    if not os.path.exists("dataset") or len(os.listdir("dataset")) == 0:
        download_sample_images()
    
    # Build index if it doesn't exist
    if not os.path.exists("faiss_index/image_index.faiss"):
        build_initial_index()
    
    print("✅ Initialization complete!")