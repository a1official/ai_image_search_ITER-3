from sentence_transformers import SentenceTransformer
from PIL import Image
import io
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration

class CLIPModel:
    def __init__(self):
        self.model = SentenceTransformer('clip-ViT-B-32')
        
        # Initialize BLIP for image captioning (lazy loading)
        self.blip_processor = None
        self.blip_model = None
        self._blip_loaded = False

    def _load_blip(self):
        """Lazy load BLIP model for image captioning"""
        if not self._blip_loaded:
            try:
                print("Loading BLIP model for image captioning...")
                self.blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                self.blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
                self._blip_loaded = True
                print("BLIP model loaded successfully!")
            except Exception as e:
                print(f"Failed to load BLIP model: {e}")
                self._blip_loaded = False

    def encode_image(self, image_input):
        # Handle both file paths and file objects (from Streamlit uploads)
        if isinstance(image_input, str):
            # It's a file path
            image = Image.open(image_input).convert('RGB')
        else:
            # It's a file object (from Streamlit file uploader)
            try:
                # For Streamlit UploadedFile, read the bytes directly
                if hasattr(image_input, 'getvalue'):
                    # Streamlit UploadedFile object
                    image_bytes = image_input.getvalue()
                    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
                elif hasattr(image_input, 'read'):
                    # Regular file-like object
                    if hasattr(image_input, 'seek'):
                        image_input.seek(0)
                    image_bytes = image_input.read()
                    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
                else:
                    # Try direct PIL opening as fallback
                    if hasattr(image_input, 'seek'):
                        image_input.seek(0)
                    image = Image.open(image_input).convert('RGB')
            except Exception as e:
                print(f"Error opening image: {e}")
                raise
        
        return self.model.encode([image], convert_to_tensor=False)[0]

    def encode_text(self, text):
        return self.model.encode([text], convert_to_tensor=False)[0]
    
    def generate_caption(self, image_input):
        """Generate caption for an image using BLIP"""
        self._load_blip()
        
        if not self._blip_loaded:
            return "Caption generation unavailable"
        
        try:
            # Handle both file paths and file objects
            if isinstance(image_input, str):
                image = Image.open(image_input).convert('RGB')
            else:
                # Handle Streamlit UploadedFile objects
                if hasattr(image_input, 'getvalue'):
                    # Streamlit UploadedFile object
                    image_bytes = image_input.getvalue()
                    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
                elif hasattr(image_input, 'read'):
                    # Regular file-like object
                    if hasattr(image_input, 'seek'):
                        image_input.seek(0)
                    image_bytes = image_input.read()
                    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
                else:
                    # Try direct PIL opening as fallback
                    if hasattr(image_input, 'seek'):
                        image_input.seek(0)
                    image = Image.open(image_input).convert('RGB')
            
            # Generate caption
            inputs = self.blip_processor(image, return_tensors="pt")
            
            with torch.no_grad():
                out = self.blip_model.generate(**inputs, max_length=50, num_beams=5)
            
            caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
            return caption
            
        except Exception as e:
            print(f"Error generating caption: {e}")
            return "Failed to generate caption"
