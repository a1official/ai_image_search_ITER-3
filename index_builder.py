import os
import faiss
import pickle
import numpy as np
import json
from utils.clip_utils import CLIPModel

def generate_sample_metadata(image_paths, clip_model):
    """Generate sample metadata including categories, tags, and captions"""
    metadata = {}
    
    # Sample categories and tags for demo
    categories = ["nature", "urban", "people", "objects", "abstract"]
    tag_options = ["outdoor", "indoor", "colorful", "bright", "dark", "landscape", "portrait", "architecture"]
    
    print("Generating metadata and captions...")
    
    for i, path in enumerate(image_paths):
        print(f"Processing {i+1}/{len(image_paths)}: {os.path.basename(path)}")
        
        # Generate caption using BLIP
        try:
            caption = clip_model.generate_caption(path)
        except Exception as e:
            print(f"Failed to generate caption for {path}: {e}")
            caption = "Image"
        
        # Assign sample category and tags based on filename or random
        filename = os.path.basename(path).lower()
        
        # Enhanced categorization based on caption content
        caption_lower = caption.lower()
        
        # Analyze caption for better categorization
        if any(word in caption_lower for word in ["sunset", "sunrise", "sky", "cloud", "horizon"]):
            category = "nature"
            tags = ["outdoor", "landscape", "sky"]
        elif any(word in caption_lower for word in ["ocean", "sea", "water", "wave", "beach"]):
            category = "nature" 
            tags = ["outdoor", "landscape", "water"]
        elif any(word in caption_lower for word in ["mountain", "hill", "forest", "tree", "park"]):
            category = "nature"
            tags = ["outdoor", "landscape", "nature"]
        elif any(word in caption_lower for word in ["building", "street", "city", "urban", "architecture"]):
            category = "urban"
            tags = ["outdoor", "architecture", "city"]
        elif any(word in caption_lower for word in ["person", "people", "man", "woman", "child"]):
            category = "people"
            tags = ["portrait", "people"]
        elif any(word in caption_lower for word in ["car", "vehicle", "train", "transport"]):
            category = "objects"
            tags = ["vehicle", "transport"]
        elif any(word in caption_lower for word in ["interior", "inside", "room", "indoor"]):
            category = "objects"
            tags = ["indoor", "interior"]
        else:
            # Fallback categorization
            import random
            category = categories[i % len(categories)]
            tags = random.sample(tag_options, random.randint(1, 3))
        
        # Add color-based tags
        if any(word in caption_lower for word in ["bright", "colorful", "vibrant", "vivid"]):
            tags.append("colorful")
        if any(word in caption_lower for word in ["dark", "night", "shadow"]):
            tags.append("dark")
        else:
            tags.append("bright")
        
        metadata[path] = {
            "category": category,
            "tags": tags,
            "caption": caption,
            "filename": os.path.basename(path)
        }
    
    return metadata

def main():
    # Load model
    print("Loading CLIP model...")
    clip_model = CLIPModel()

    # Image dataset folder
    image_dir = "dataset"
    if not os.path.exists(image_dir):
        print(f"Dataset directory '{image_dir}' not found!")
        return

    # Get all image files
    image_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    image_paths = [
        os.path.join(image_dir, f) 
        for f in os.listdir(image_dir) 
        if f.lower().endswith(image_extensions)
    ]

    if not image_paths:
        print(f"No images found in '{image_dir}' directory!")
        return

    print(f"Found {len(image_paths)} images")

    # Encode all images
    print("Encoding images with CLIP...")
    embeddings = []
    for i, path in enumerate(image_paths):
        print(f"Encoding {i+1}/{len(image_paths)}: {os.path.basename(path)}")
        try:
            embedding = clip_model.encode_image(path)
            embeddings.append(embedding)
        except Exception as e:
            print(f"Failed to encode {path}: {e}")
            continue

    if not embeddings:
        print("No images were successfully encoded!")
        return

    embeddings = np.array(embeddings).astype('float32')

    # Create FAISS index
    print("Creating FAISS index...")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # Generate metadata
    metadata = generate_sample_metadata(image_paths[:len(embeddings)], clip_model)

    # Save everything
    os.makedirs("faiss_index", exist_ok=True)
    
    print("Saving index files...")
    faiss.write_index(index, "faiss_index/image_index.faiss")
    
    with open("faiss_index/image_paths.pkl", "wb") as f:
        pickle.dump(image_paths[:len(embeddings)], f)
    
    with open("faiss_index/metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"✅ Successfully indexed {len(embeddings)} images with metadata!")
    print(f"   - Index: faiss_index/image_index.faiss")
    print(f"   - Paths: faiss_index/image_paths.pkl") 
    print(f"   - Metadata: faiss_index/metadata.json")

if __name__ == "__main__":
    main()
