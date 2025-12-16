#!/usr/bin/env python3
"""
Intelligent Metadata Generator for Uploaded Images
Automatically generates rich metadata to improve search performance
"""

import re
from PIL import Image
import numpy as np
from utils.clip_utils import CLIPModel

class IntelligentMetadataGenerator:
    def __init__(self):
        self.clip_model = CLIPModel()
        
        # Predefined categories and their keywords
        self.category_keywords = {
            'nature': [
                'tree', 'forest', 'mountain', 'hill', 'landscape', 'scenery', 'outdoor',
                'sky', 'cloud', 'sunset', 'sunrise', 'horizon', 'field', 'grass',
                'flower', 'plant', 'garden', 'park', 'natural', 'wilderness'
            ],
            'water': [
                'ocean', 'sea', 'water', 'wave', 'beach', 'lake', 'river', 'pond',
                'swimming', 'boat', 'ship', 'surf', 'tide', 'shore', 'coast'
            ],
            'urban': [
                'building', 'city', 'street', 'road', 'urban', 'downtown', 'skyline',
                'architecture', 'construction', 'bridge', 'tower', 'skyscraper',
                'traffic', 'sidewalk', 'intersection', 'neighborhood'
            ],
            'people': [
                'person', 'people', 'man', 'woman', 'child', 'baby', 'family',
                'group', 'crowd', 'face', 'portrait', 'human', 'individual',
                'walking', 'standing', 'sitting', 'smiling', 'looking'
            ],
            'vehicles': [
                'car', 'vehicle', 'automobile', 'truck', 'bus', 'motorcycle',
                'bicycle', 'train', 'plane', 'airplane', 'transport', 'traffic',
                'driving', 'parking', 'road', 'highway'
            ],
            'animals': [
                'dog', 'cat', 'bird', 'horse', 'cow', 'sheep', 'animal', 'pet',
                'wildlife', 'zoo', 'farm', 'domestic', 'wild', 'mammal'
            ],
            'food': [
                'food', 'meal', 'restaurant', 'kitchen', 'cooking', 'eating',
                'fruit', 'vegetable', 'bread', 'cake', 'drink', 'coffee', 'dinner'
            ],
            'indoor': [
                'interior', 'inside', 'room', 'house', 'home', 'office', 'indoor',
                'furniture', 'table', 'chair', 'bed', 'window', 'door', 'wall'
            ],
            'sports': [
                'sport', 'game', 'playing', 'ball', 'field', 'court', 'stadium',
                'athlete', 'competition', 'team', 'exercise', 'fitness'
            ],
            'technology': [
                'computer', 'phone', 'screen', 'device', 'electronic', 'digital',
                'technology', 'machine', 'equipment', 'tool', 'gadget'
            ]
        }
        
        # Color detection keywords
        self.color_keywords = {
            'red': ['red', 'crimson', 'scarlet', 'cherry'],
            'blue': ['blue', 'azure', 'navy', 'cyan', 'turquoise'],
            'green': ['green', 'emerald', 'lime', 'olive', 'forest'],
            'yellow': ['yellow', 'golden', 'amber', 'lemon'],
            'orange': ['orange', 'tangerine', 'peach', 'coral'],
            'purple': ['purple', 'violet', 'lavender', 'magenta'],
            'pink': ['pink', 'rose', 'salmon', 'fuchsia'],
            'brown': ['brown', 'tan', 'beige', 'chocolate'],
            'black': ['black', 'dark', 'shadow', 'night'],
            'white': ['white', 'bright', 'light', 'pale'],
            'gray': ['gray', 'grey', 'silver', 'metallic']
        }
        
        # Mood/atmosphere keywords
        self.mood_keywords = {
            'bright': ['bright', 'sunny', 'cheerful', 'vibrant', 'colorful', 'vivid'],
            'dark': ['dark', 'night', 'shadow', 'moody', 'dramatic', 'mysterious'],
            'peaceful': ['peaceful', 'calm', 'serene', 'quiet', 'tranquil', 'relaxing'],
            'energetic': ['energetic', 'dynamic', 'active', 'busy', 'lively', 'vibrant'],
            'romantic': ['romantic', 'sunset', 'golden', 'warm', 'intimate', 'cozy'],
            'professional': ['professional', 'business', 'formal', 'clean', 'modern']
        }
    
    def generate_comprehensive_metadata(self, image_path, uploaded_filename=None):
        """Generate comprehensive metadata for an uploaded image"""
        try:
            # Generate caption using BLIP
            caption = self.clip_model.generate_caption(image_path)
            
            # Analyze image properties
            image_analysis = self._analyze_image_properties(image_path)
            
            # Extract semantic information from caption
            semantic_info = self._extract_semantic_info(caption)
            
            # Determine category
            category = self._determine_category(caption, semantic_info)
            
            # Generate tags
            tags = self._generate_tags(caption, semantic_info, image_analysis)
            
            # Generate keywords for better search
            keywords = self._generate_keywords(caption, semantic_info)
            
            # Create comprehensive metadata
            metadata = {
                'original_name': uploaded_filename or 'uploaded_image',
                'caption': caption,
                'category': category,
                'tags': list(set(tags)),  # Remove duplicates
                'keywords': list(set(keywords)),  # Remove duplicates
                'colors': image_analysis.get('dominant_colors', []),
                'brightness': image_analysis.get('brightness', 'medium'),
                'size_category': image_analysis.get('size_category', 'medium'),
                'aspect_ratio': image_analysis.get('aspect_ratio', 'landscape'),
                'complexity': semantic_info.get('complexity', 'medium'),
                'scene_type': semantic_info.get('scene_type', 'general'),
                'objects': semantic_info.get('objects', []),
                'activities': semantic_info.get('activities', []),
                'location_type': semantic_info.get('location_type', 'unknown'),
                'time_of_day': semantic_info.get('time_of_day', 'unknown'),
                'weather': semantic_info.get('weather', 'unknown'),
                'mood': semantic_info.get('mood', 'neutral')
            }
            
            return metadata
            
        except Exception as e:
            print(f"Error generating metadata: {e}")
            # Return basic metadata as fallback
            return {
                'original_name': uploaded_filename or 'uploaded_image',
                'caption': 'Image uploaded by user',
                'category': 'uploaded',
                'tags': ['user_upload'],
                'keywords': ['uploaded', 'image'],
                'colors': [],
                'brightness': 'medium',
                'complexity': 'medium'
            }
    
    def _analyze_image_properties(self, image_path):
        """Analyze basic image properties"""
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                
                # Determine aspect ratio
                ratio = width / height
                if ratio > 1.3:
                    aspect_ratio = 'landscape'
                elif ratio < 0.7:
                    aspect_ratio = 'portrait'
                else:
                    aspect_ratio = 'square'
                
                # Determine size category
                total_pixels = width * height
                if total_pixels > 2000000:  # > 2MP
                    size_category = 'large'
                elif total_pixels > 500000:  # > 0.5MP
                    size_category = 'medium'
                else:
                    size_category = 'small'
                
                # Analyze brightness (simplified)
                if img.mode == 'RGB':
                    img_array = np.array(img)
                    avg_brightness = np.mean(img_array)
                    
                    if avg_brightness > 180:
                        brightness = 'bright'
                    elif avg_brightness < 80:
                        brightness = 'dark'
                    else:
                        brightness = 'medium'
                else:
                    brightness = 'medium'
                
                # Detect dominant colors (simplified)
                dominant_colors = self._detect_dominant_colors(img)
                
                return {
                    'aspect_ratio': aspect_ratio,
                    'size_category': size_category,
                    'brightness': brightness,
                    'dominant_colors': dominant_colors,
                    'dimensions': f"{width}x{height}"
                }
                
        except Exception as e:
            print(f"Error analyzing image properties: {e}")
            return {
                'aspect_ratio': 'landscape',
                'size_category': 'medium',
                'brightness': 'medium',
                'dominant_colors': []
            }
    
    def _detect_dominant_colors(self, img):
        """Detect dominant colors in the image"""
        try:
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize for faster processing
            img = img.resize((50, 50))
            img_array = np.array(img)
            
            # Calculate average RGB values
            avg_r = np.mean(img_array[:, :, 0])
            avg_g = np.mean(img_array[:, :, 1])
            avg_b = np.mean(img_array[:, :, 2])
            
            colors = []
            
            # Determine dominant colors based on RGB values
            if avg_r > avg_g and avg_r > avg_b and avg_r > 120:
                colors.append('red')
            if avg_g > avg_r and avg_g > avg_b and avg_g > 120:
                colors.append('green')
            if avg_b > avg_r and avg_b > avg_g and avg_b > 120:
                colors.append('blue')
            if avg_r > 200 and avg_g > 200 and avg_b > 200:
                colors.append('white')
            if avg_r < 80 and avg_g < 80 and avg_b < 80:
                colors.append('black')
            if abs(avg_r - avg_g) < 30 and abs(avg_g - avg_b) < 30:
                if avg_r > 150:
                    colors.append('gray')
            
            return colors[:3]  # Return top 3 colors
            
        except Exception as e:
            print(f"Error detecting colors: {e}")
            return []
    
    def _extract_semantic_info(self, caption):
        """Extract semantic information from the caption"""
        caption_lower = caption.lower()
        words = re.findall(r'\b\w+\b', caption_lower)
        
        # Detect objects
        objects = []
        common_objects = [
            'person', 'car', 'tree', 'building', 'house', 'dog', 'cat', 'bird',
            'flower', 'mountain', 'ocean', 'sky', 'cloud', 'sun', 'moon',
            'table', 'chair', 'window', 'door', 'road', 'bridge', 'boat'
        ]
        
        for obj in common_objects:
            if obj in caption_lower:
                objects.append(obj)
        
        # Detect activities
        activities = []
        activity_words = [
            'walking', 'running', 'sitting', 'standing', 'playing', 'eating',
            'drinking', 'sleeping', 'working', 'reading', 'writing', 'driving',
            'swimming', 'flying', 'jumping', 'dancing', 'singing'
        ]
        
        for activity in activity_words:
            if activity in caption_lower:
                activities.append(activity)
        
        # Detect time of day
        time_of_day = 'unknown'
        if any(word in caption_lower for word in ['sunset', 'sunrise', 'dawn', 'dusk']):
            time_of_day = 'golden_hour'
        elif any(word in caption_lower for word in ['night', 'dark', 'evening']):
            time_of_day = 'night'
        elif any(word in caption_lower for word in ['morning', 'early']):
            time_of_day = 'morning'
        elif any(word in caption_lower for word in ['noon', 'midday', 'bright']):
            time_of_day = 'day'
        
        # Detect weather
        weather = 'unknown'
        if any(word in caption_lower for word in ['sunny', 'bright', 'clear']):
            weather = 'sunny'
        elif any(word in caption_lower for word in ['cloudy', 'overcast']):
            weather = 'cloudy'
        elif any(word in caption_lower for word in ['rainy', 'rain', 'wet']):
            weather = 'rainy'
        elif any(word in caption_lower for word in ['snowy', 'snow', 'winter']):
            weather = 'snowy'
        
        # Detect location type
        location_type = 'unknown'
        if any(word in caption_lower for word in ['indoor', 'inside', 'interior']):
            location_type = 'indoor'
        elif any(word in caption_lower for word in ['outdoor', 'outside', 'exterior']):
            location_type = 'outdoor'
        
        # Detect scene complexity
        complexity = 'medium'
        if len(objects) > 5 or len(words) > 15:
            complexity = 'complex'
        elif len(objects) < 2 or len(words) < 5:
            complexity = 'simple'
        
        # Detect mood
        mood = 'neutral'
        for mood_type, mood_words in self.mood_keywords.items():
            if any(word in caption_lower for word in mood_words):
                mood = mood_type
                break
        
        return {
            'objects': objects,
            'activities': activities,
            'time_of_day': time_of_day,
            'weather': weather,
            'location_type': location_type,
            'complexity': complexity,
            'mood': mood,
            'scene_type': self._determine_scene_type(caption_lower)
        }
    
    def _determine_scene_type(self, caption_lower):
        """Determine the type of scene"""
        if any(word in caption_lower for word in ['portrait', 'face', 'person looking']):
            return 'portrait'
        elif any(word in caption_lower for word in ['landscape', 'scenery', 'view', 'horizon']):
            return 'landscape'
        elif any(word in caption_lower for word in ['close', 'detail', 'macro']):
            return 'close_up'
        elif any(word in caption_lower for word in ['group', 'crowd', 'many']):
            return 'group'
        elif any(word in caption_lower for word in ['action', 'moving', 'fast']):
            return 'action'
        else:
            return 'general'
    
    def _determine_category(self, caption, semantic_info):
        """Determine the main category based on caption and semantic info"""
        caption_lower = caption.lower()
        
        # Score each category based on keyword matches
        category_scores = {}
        
        for category, keywords in self.category_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in caption_lower:
                    score += 1
            
            # Boost score based on semantic info
            if category == 'nature' and semantic_info.get('location_type') == 'outdoor':
                score += 2
            elif category == 'indoor' and semantic_info.get('location_type') == 'indoor':
                score += 2
            elif category == 'people' and 'person' in semantic_info.get('objects', []):
                score += 2
            
            category_scores[category] = score
        
        # Return category with highest score, or 'general' if no clear winner
        if category_scores:
            best_category = max(category_scores, key=category_scores.get)
            if category_scores[best_category] > 0:
                return best_category
        
        return 'general'
    
    def _generate_tags(self, caption, semantic_info, image_analysis):
        """Generate comprehensive tags"""
        tags = []
        caption_lower = caption.lower()
        
        # Add category-based tags
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in caption_lower:
                    tags.append(keyword)
        
        # Add color tags
        for color, color_words in self.color_keywords.items():
            for color_word in color_words:
                if color_word in caption_lower:
                    tags.append(color)
        
        # Add detected colors from image analysis
        tags.extend(image_analysis.get('dominant_colors', []))
        
        # Add semantic tags
        tags.extend(semantic_info.get('objects', []))
        tags.extend(semantic_info.get('activities', []))
        
        # Add contextual tags
        if semantic_info.get('time_of_day') != 'unknown':
            tags.append(semantic_info['time_of_day'])
        
        if semantic_info.get('weather') != 'unknown':
            tags.append(semantic_info['weather'])
        
        if semantic_info.get('location_type') != 'unknown':
            tags.append(semantic_info['location_type'])
        
        # Add image property tags
        tags.append(image_analysis.get('brightness', 'medium'))
        tags.append(image_analysis.get('aspect_ratio', 'landscape'))
        
        # Add mood tags
        if semantic_info.get('mood') != 'neutral':
            tags.append(semantic_info['mood'])
        
        # Clean and return unique tags
        cleaned_tags = []
        for tag in tags:
            if tag and len(tag) > 2 and tag not in cleaned_tags:
                cleaned_tags.append(tag.lower())
        
        return cleaned_tags[:15]  # Limit to 15 most relevant tags
    
    def _generate_keywords(self, caption, semantic_info):
        """Generate search keywords"""
        keywords = []
        
        # Extract all meaningful words from caption
        caption_words = re.findall(r'\b\w+\b', caption.lower())
        
        # Filter out common words
        stop_words = {
            'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him',
            'her', 'us', 'them', 'my', 'your', 'his', 'its', 'our', 'their',
            'and', 'or', 'but', 'if', 'then', 'else', 'when', 'where', 'why',
            'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other',
            'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so',
            'than', 'too', 'very', 'just', 'now'
        }
        
        meaningful_words = [word for word in caption_words if len(word) > 2 and word not in stop_words]
        keywords.extend(meaningful_words)
        
        # Add semantic keywords
        keywords.extend(semantic_info.get('objects', []))
        keywords.extend(semantic_info.get('activities', []))
        
        # Add contextual keywords
        context_keywords = [
            semantic_info.get('time_of_day', ''),
            semantic_info.get('weather', ''),
            semantic_info.get('location_type', ''),
            semantic_info.get('scene_type', ''),
            semantic_info.get('mood', '')
        ]
        
        keywords.extend([kw for kw in context_keywords if kw and kw != 'unknown'])
        
        # Clean and return unique keywords
        cleaned_keywords = []
        for keyword in keywords:
            if keyword and len(keyword) > 2 and keyword not in cleaned_keywords:
                cleaned_keywords.append(keyword.lower())
        
        return cleaned_keywords[:20]  # Limit to 20 most relevant keywords