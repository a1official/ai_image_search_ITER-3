import faiss
import pickle
import numpy as np
import os
import json
import pandas as pd
from utils.clip_utils import CLIPModel

class ImageSearchEngine:
    def __init__(self):
        self.model = CLIPModel()
        self.index = None
        self.image_paths = []
        self.metadata = {}
        
        # Load index and metadata
        self._load_index()
        self._load_metadata()

    def _load_index(self):
        """Load FAISS index and image paths"""
        if os.path.exists("faiss_index/image_index.faiss") and os.path.exists("faiss_index/image_paths.pkl"):
            try:
                self.index = faiss.read_index("faiss_index/image_index.faiss")
                with open("faiss_index/image_paths.pkl", "rb") as f:
                    self.image_paths = pickle.load(f)
                print(f"Loaded index with {len(self.image_paths)} images")
            except Exception as e:
                print(f"Error loading index: {e}")
                self.index = None
                self.image_paths = []
        else:
            print("Index files not found. Please run index_builder.py first.")

    def _load_metadata(self):
        """Load image metadata if available"""
        metadata_path = "faiss_index/metadata.json"
        if os.path.exists(metadata_path):
            try:
                with open(metadata_path, "r") as f:
                    self.metadata = json.load(f)
                print(f"Loaded metadata for {len(self.metadata)} images")
            except Exception as e:
                print(f"Error loading metadata: {e}")
                self.metadata = {}
        else:
            self.metadata = {}

    def get_image_metadata(self, image_path):
        """Get metadata for a specific image"""
        return self.metadata.get(image_path, {})

    def get_available_tags(self):
        """Get all unique tags from metadata"""
        tags = set()
        for meta in self.metadata.values():
            if 'tags' in meta:
                tags.update(meta['tags'])
        return sorted(list(tags))

    def get_available_categories(self):
        """Get all unique categories from metadata"""
        categories = set()
        for meta in self.metadata.values():
            if 'category' in meta:
                categories.add(meta['category'])
        return sorted(list(categories))

    def search_by_image(self, image_input, top_k=50, category_filter=None, tag_filter=None):
        if self.index is None or len(self.image_paths) == 0:
            return []
        
        query_emb = np.array([self.model.encode_image(image_input)]).astype('float32')
        
        # Search with larger k to allow for filtering
        search_k = min(top_k * 3, len(self.image_paths))
        D, I = self.index.search(query_emb, search_k)
        
        results = []
        for j, i in enumerate(I[0]):
            image_path = self.image_paths[i]
            score = float(D[0][j])
            metadata = self.get_image_metadata(image_path)
            
            # Apply filters
            if category_filter and metadata.get('category') != category_filter:
                continue
            if tag_filter and tag_filter not in metadata.get('tags', []):
                continue
                
            results.append({
                'path': image_path,
                'score': score,
                'metadata': metadata
            })
            
            if len(results) >= top_k:
                break
                
        return results

    def search_by_text(self, query, top_k=50, category_filter=None, tag_filter=None):
        if self.index is None or len(self.image_paths) == 0:
            return []
        
        # Enhanced text processing
        processed_query = self._enhance_text_query(query)
        
        # Get multiple embeddings for better matching
        embeddings = []
        
        # Original query
        embeddings.append(self.model.encode_text(query))
        
        # Enhanced query (if different)
        if processed_query != query:
            embeddings.append(self.model.encode_text(processed_query))
        
        # Add related terms
        related_terms = self._get_related_terms(query)
        for term in related_terms[:2]:  # Limit to 2 additional terms
            embeddings.append(self.model.encode_text(term))
        
        # Combine embeddings (average for better representation)
        if len(embeddings) > 1:
            combined_embedding = np.mean(embeddings, axis=0)
        else:
            combined_embedding = embeddings[0]
            
        query_emb = np.array([combined_embedding]).astype('float32')
        
        # Search with larger k to allow for filtering
        search_k = min(top_k * 3, len(self.image_paths))
        D, I = self.index.search(query_emb, search_k)
        
        results = []
        for j, i in enumerate(I[0]):
            image_path = self.image_paths[i]
            score = float(D[0][j])
            metadata = self.get_image_metadata(image_path)
            
            # Enhanced scoring with metadata boost
            enhanced_score = self._calculate_enhanced_score(score, query, metadata)
            
            # Apply filters
            if category_filter and metadata.get('category') != category_filter:
                continue
            if tag_filter and tag_filter not in metadata.get('tags', []):
                continue
                
            results.append({
                'path': image_path,
                'score': enhanced_score,
                'metadata': metadata,
                'original_score': score
            })
            
            if len(results) >= top_k:
                break
        
        # Re-sort by enhanced score
        results.sort(key=lambda x: x['score'])
        return results
    
    def _enhance_text_query(self, query):
        """Enhance text query for better matching"""
        # Convert to lowercase and clean
        enhanced = query.lower().strip()
        
        # Add descriptive terms for common queries
        enhancements = {
            'sunset': 'sunset evening golden hour sky',
            'nature': 'nature outdoor landscape natural scenery',
            'ocean': 'ocean sea water waves beach',
            'mountain': 'mountain hill peak landscape scenic',
            'city': 'city urban building street architecture',
            'car': 'car vehicle automobile transportation',
            'person': 'person people human portrait',
            'building': 'building architecture structure urban'
        }
        
        for key, enhancement in enhancements.items():
            if key in enhanced:
                return enhancement
        
        return enhanced
    
    def _get_related_terms(self, query):
        """Get related terms for query expansion"""
        related_terms_map = {
            'sunset': ['evening', 'golden hour', 'dusk'],
            'nature': ['outdoor', 'landscape', 'scenery'],
            'ocean': ['sea', 'water', 'waves'],
            'mountain': ['hill', 'peak', 'landscape'],
            'city': ['urban', 'street', 'downtown'],
            'car': ['vehicle', 'automobile', 'transport'],
            'person': ['people', 'human', 'individual'],
            'building': ['architecture', 'structure', 'construction'],
            'colorful': ['vibrant', 'bright', 'vivid'],
            'outdoor': ['outside', 'nature', 'landscape']
        }
        
        query_lower = query.lower()
        for key, terms in related_terms_map.items():
            if key in query_lower:
                return terms
        
        return []
    
    def _calculate_enhanced_score(self, original_score, query, metadata):
        """Calculate enhanced score using comprehensive metadata"""
        score = original_score
        query_lower = query.lower()
        query_words = query_lower.split()
        
        # 1. Caption matching (highest priority)
        if 'caption' in metadata:
            caption = metadata['caption'].lower()
            matches = sum(1 for word in query_words if word in caption)
            if matches > 0:
                score = score * (1 - 0.2 * matches)  # Strong boost for caption matches
        
        # 2. Keywords matching (very high priority)
        if 'keywords' in metadata:
            keywords = [kw.lower() for kw in metadata['keywords']]
            matches = sum(1 for word in query_words if word in keywords)
            if matches > 0:
                score = score * (1 - 0.18 * matches)
        
        # 3. Tags matching (high priority)
        if 'tags' in metadata:
            tags = [tag.lower() for tag in metadata['tags']]
            matches = sum(1 for word in query_words if word in tags)
            if matches > 0:
                score = score * (1 - 0.15 * matches)
        
        # 4. Category matching
        if 'category' in metadata:
            category = metadata['category'].lower()
            if category in query_lower:
                score = score * 0.75  # 25% boost
        
        # 5. Color matching
        if 'colors' in metadata:
            colors = [color.lower() for color in metadata['colors']]
            color_matches = sum(1 for word in query_words if word in colors)
            if color_matches > 0:
                score = score * (1 - 0.1 * color_matches)
        
        # 6. Objects matching
        if 'objects' in metadata:
            objects = [obj.lower() for obj in metadata['objects']]
            object_matches = sum(1 for word in query_words if word in objects)
            if object_matches > 0:
                score = score * (1 - 0.12 * object_matches)
        
        # 7. Activities matching
        if 'activities' in metadata:
            activities = [act.lower() for act in metadata['activities']]
            activity_matches = sum(1 for word in query_words if word in activities)
            if activity_matches > 0:
                score = score * (1 - 0.1 * activity_matches)
        
        # 8. Scene type matching
        if 'scene_type' in metadata:
            scene_type = metadata['scene_type'].lower()
            if scene_type in query_lower:
                score = score * 0.85  # 15% boost
        
        # 9. Mood matching
        if 'mood' in metadata:
            mood = metadata['mood'].lower()
            if mood in query_lower:
                score = score * 0.9  # 10% boost
        
        # 10. Time of day matching
        if 'time_of_day' in metadata:
            time_of_day = metadata['time_of_day'].lower()
            time_keywords = ['morning', 'noon', 'afternoon', 'evening', 'night', 'sunset', 'sunrise', 'dawn', 'dusk']
            if any(time_word in query_lower for time_word in time_keywords):
                if time_of_day in query_lower or any(word in time_of_day for word in query_words):
                    score = score * 0.85
        
        # 11. Weather matching
        if 'weather' in metadata:
            weather = metadata['weather'].lower()
            weather_keywords = ['sunny', 'cloudy', 'rainy', 'snowy', 'clear', 'overcast']
            if any(weather_word in query_lower for weather_word in weather_keywords):
                if weather in query_lower:
                    score = score * 0.9
        
        # 12. Location type matching
        if 'location_type' in metadata:
            location_type = metadata['location_type'].lower()
            if location_type in query_lower:
                score = score * 0.9
        
        # 13. Brightness matching
        if 'brightness' in metadata:
            brightness = metadata['brightness'].lower()
            brightness_keywords = ['bright', 'dark', 'light', 'dim']
            if any(bright_word in query_lower for bright_word in brightness_keywords):
                if brightness in query_lower:
                    score = score * 0.95
        
        return score

    def add_image_to_index(self, image_path, metadata=None, generate_intelligent_metadata=True):
        """Add a new image to the search index with intelligent metadata generation"""
        try:
            # Encode the new image
            embedding = self.model.encode_image(image_path)
            embedding = np.array([embedding]).astype('float32')
            
            # Add to index
            if self.index is None:
                # Create new index if none exists
                dim = embedding.shape[1]
                self.index = faiss.IndexFlatL2(dim)
                self.image_paths = []
            
            self.index.add(embedding)
            self.image_paths.append(image_path)
            
            # Generate intelligent metadata if requested
            if generate_intelligent_metadata:
                from metadata_generator import IntelligentMetadataGenerator
                
                generator = IntelligentMetadataGenerator()
                original_filename = metadata.get('original_name') if metadata else None
                
                # Generate comprehensive metadata
                intelligent_metadata = generator.generate_comprehensive_metadata(
                    image_path, 
                    original_filename
                )
                
                # Merge with provided metadata (provided metadata takes precedence)
                if metadata:
                    intelligent_metadata.update(metadata)
                
                self.metadata[image_path] = intelligent_metadata
                print(f"Generated intelligent metadata for {os.path.basename(image_path)}")
                
            elif metadata:
                # Use provided metadata only
                self.metadata[image_path] = metadata
            
            # Save updated index and metadata
            self._save_index()
            self._save_metadata()
            
            return True
            
        except Exception as e:
            print(f"Error adding image to index: {e}")
            return False

    def _save_index(self):
        """Save the current index and image paths"""
        os.makedirs("faiss_index", exist_ok=True)
        faiss.write_index(self.index, "faiss_index/image_index.faiss")
        with open("faiss_index/image_paths.pkl", "wb") as f:
            pickle.dump(self.image_paths, f)

    def _save_metadata(self):
        """Save the current metadata"""
        os.makedirs("faiss_index", exist_ok=True)
        with open("faiss_index/metadata.json", "w") as f:
            json.dump(self.metadata, f, indent=2)
