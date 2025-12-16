import requests
import os
from PIL import Image
import io

def download_sample_images():
    """Download diverse sample images for testing the search engine"""
    
    # More diverse sample image URLs with specific themes
    sample_urls = [
        # Nature/Landscape
        "https://picsum.photos/400/300?random=1",
        "https://picsum.photos/400/300?random=2", 
        "https://picsum.photos/400/300?random=3",
        # Urban/City
        "https://picsum.photos/400/300?random=4",
        "https://picsum.photos/400/300?random=5",
        "https://picsum.photos/400/300?random=6",
        # People/Portraits
        "https://picsum.photos/400/300?random=7",
        "https://picsum.photos/400/300?random=8",
        # Objects/Architecture
        "https://picsum.photos/400/300?random=9",
        "https://picsum.photos/400/300?random=10",
        # Additional diverse images
        "https://picsum.photos/400/300?random=11",
        "https://picsum.photos/400/300?random=12",
        "https://picsum.photos/400/300?random=13",
        "https://picsum.photos/400/300?random=14",
        "https://picsum.photos/400/300?random=15",
        "https://picsum.photos/400/300?random=16",
        "https://picsum.photos/400/300?random=17",
        "https://picsum.photos/400/300?random=18",
        "https://picsum.photos/400/300?random=19",
        "https://picsum.photos/400/300?random=20"
    ]
    
    os.makedirs("dataset", exist_ok=True)
    
    for i, url in enumerate(sample_urls):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                image = Image.open(io.BytesIO(response.content))
                image.save(f"dataset/sample_{i+1:02d}.jpg")
                print(f"Downloaded sample_{i+1:02d}.jpg")
        except Exception as e:
            print(f"Failed to download image {i+1}: {e}")
    
    print(f"Downloaded sample images to dataset folder")

if __name__ == "__main__":
    download_sample_images()