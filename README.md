# 🔍 Advanced Image Search Engine

A powerful and feature-rich image search engine built with FAISS, CLIP, BLIP, and Streamlit. Search through your image collection using images, text descriptions, or automatically generated captions.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)

## ✨ Features

### Core Search Capabilities
- **Image-to-Image Search**: Upload an image and find visually similar images
- **Text-to-Image Search**: Search for images using natural language descriptions
- **Fast Vector Search**: Uses FAISS for efficient similarity search at scale
- **CLIP Embeddings**: Leverages OpenAI's CLIP model for understanding images and text

### Advanced Features
- **📄 Pagination & Infinite Scroll**: Browse through large result sets with configurable page sizes
- **🏷️ Metadata Filtering**: Filter results by categories, tags, and custom metadata
- **📤 Dataset Upload UI**: Add new images to your collection directly through the web interface
- **🤖 Automatic Image Captioning**: Generate captions using BLIP (Bootstrapped Language-Image Pre-training)
- **📊 Metadata Management**: Organize your images with categories, tags, and custom fields
- **📈 Analytics Dashboard**: View statistics about your image collection

### User Interface
- **Clean Tabbed Interface**: Separate tabs for different search modes and features
- **Real-time Filtering**: Dynamic category and tag filters in the sidebar
- **Responsive Design**: Works on desktop and mobile devices
- **Progress Indicators**: Visual feedback during search and processing operations

## 🚀 Quick Start

### 🌐 Try it Online
Visit the live demo: **[Image Search Engine](https://your-app-url.streamlit.app)**

### 💻 Run Locally

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/image-search-engine.git
cd image-search-engine
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Initialize the app** (downloads sample images and builds index):
```bash
python init_app.py
```

4. **Launch the app**:
```bash
streamlit run app.py
```

### 🚀 Deploy on Streamlit Cloud

1. Fork this repository
2. Connect your GitHub account to [Streamlit Cloud](https://share.streamlit.io/)
3. Deploy with main file: `app.py`
4. The app will automatically initialize with sample images

## 📁 Project Structure

```
image-search-engine/
├── app.py                    # Main Streamlit web interface with all features
├── metadata_manager.py       # Metadata management interface
├── search_engine.py          # Enhanced search engine with filtering and pagination
├── index_builder.py          # Enhanced index builder with metadata and captions
├── download_sample_images.py # Download sample images for testing
├── setup.py                  # Automated setup script
├── test_setup.py            # Setup verification script
├── requirements.txt          # Python dependencies
├── README.md                # This file
├── dataset/                  # Your image collection
├── faiss_index/             # Generated search index and metadata files
│   ├── image_index.faiss    # FAISS vector index
│   ├── image_paths.pkl      # Image file paths
│   └── metadata.json        # Image metadata (categories, tags, captions)
└── utils/
    └── clip_utils.py        # CLIP and BLIP model wrappers
```

## How It Works

1. **Encoding**: Images and text are encoded into high-dimensional vectors using CLIP
2. **Indexing**: Image vectors are stored in a FAISS index for fast similarity search
3. **Search**: Query vectors are compared against the index to find most similar images
4. **Results**: Top matching images are returned with similarity scores

## Requirements

- Python 3.8+
- CUDA (optional, for GPU acceleration)
- At least 4GB RAM
- Internet connection (for downloading CLIP model on first run)

## Customization

- **Add your own images**: Place them in the `dataset/` folder and rebuild the index
- **Change search parameters**: Modify `top_k` in search functions
- **Use different CLIP model**: Update the model name in `clip_utils.py`
- **Adjust UI**: Customize the Streamlit interface in `app.py`

## Troubleshooting

- **"Index files not found"**: Run `python index_builder.py` to build the search index
- **Empty results**: Make sure you have images in the `dataset/` folder
- **Memory issues**: Reduce batch size or use a smaller CLIP model
- **Slow performance**: Consider using GPU acceleration or a smaller dataset

## 🚀 Deployment

### Streamlit Cloud
This app is optimized for Streamlit Cloud deployment:

1. **Fork this repository** to your GitHub account
2. **Connect to Streamlit Cloud** at [share.streamlit.io](https://share.streamlit.io/)
3. **Deploy** with these settings:
   - **Repository**: `yourusername/image-search-engine`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. **Wait for deployment** - the app will automatically download sample images and build the search index

### Local Development
```bash
git clone https://github.com/yourusername/image-search-engine.git
cd image-search-engine
pip install -r requirements.txt
python init_app.py  # Initialize with sample data
streamlit run app.py
```

### Environment Variables
No environment variables required - the app works out of the box!

## 📝 License

MIT License - feel free to use and modify as needed!
## 
🎯 Usage Guide

### Main Search Interface

1. **Image Search Tab**: Upload an image to find visually similar ones
2. **Text Search Tab**: Enter descriptions like "sunset over mountains" or "red car"
3. **Image Captioning Tab**: Upload images to generate automatic captions

### Advanced Features

#### Filtering & Pagination
- Use the sidebar filters to narrow results by category or tags
- Adjust results per page (5-50 images)
- Navigate through pages with Previous/Next buttons

#### Dataset Management
- Upload new images directly through the sidebar
- Images are automatically indexed and categorized
- View collection statistics at the bottom of the page

#### Metadata Management
- Run `streamlit run metadata_manager.py` for detailed metadata editing
- Add custom categories, tags, and fields
- Bulk operations for organizing large collections

### Search Tips

- **For better text search**: Use descriptive terms like "blue ocean waves" instead of just "blue"
- **For image search**: Upload clear, well-lit images for best similarity matching
- **Use filters**: Combine text/image search with category/tag filters for precise results
- **Captions**: Generated captions can be used as search queries for finding similar themes

## 🔧 Advanced Configuration

### Custom Categories and Tags

Edit `faiss_index/metadata.json` or use the metadata manager to add:
- **Categories**: High-level groupings (nature, urban, people, etc.)
- **Tags**: Specific attributes (outdoor, colorful, portrait, etc.)
- **Custom Fields**: Any additional metadata you need

### Performance Tuning

- **Large datasets**: Consider using `faiss.IndexIVFFlat` for faster search on 10k+ images
- **Memory usage**: Reduce batch size in index_builder.py if running out of RAM
- **GPU acceleration**: Install `faiss-gpu` instead of `faiss-cpu` for CUDA support

### Model Customization

- **CLIP model**: Change model in `clip_utils.py` (e.g., 'clip-ViT-L-14' for better quality)
- **BLIP model**: Modify BLIP model in `clip_utils.py` for different captioning styles
- **Languages**: CLIP supports multiple languages for text search

## 🐛 Troubleshooting

### Common Issues

- **"Index files not found"**: Run `python index_builder.py` to build the search index
- **Empty results**: Make sure you have images in the `dataset/` folder
- **Memory errors**: Reduce batch size or use a smaller model
- **Slow captioning**: BLIP model downloads ~2GB on first use
- **Upload failures**: Check file permissions in the dataset folder

### Performance Issues

- **Slow search**: Consider using GPU acceleration or smaller image embeddings
- **High memory usage**: Process images in smaller batches
- **Large index files**: Use quantization or dimensionality reduction for very large datasets

### Model Download Issues

- **CLIP model**: Downloads automatically from Hugging Face (~600MB)
- **BLIP model**: Downloads automatically from Hugging Face (~2GB)
- **Offline usage**: Pre-download models and set `TRANSFORMERS_OFFLINE=1`

## 🤝 Contributing

Feel free to contribute by:
- Adding new search algorithms
- Improving the UI/UX
- Adding support for more image formats
- Optimizing performance
- Adding new metadata fields

## 📄 License

MIT License - feel free to use and modify as needed!

## 🙏 Acknowledgments

- **OpenAI CLIP**: For powerful image-text understanding
- **Salesforce BLIP**: For automatic image captioning
- **Facebook FAISS**: For efficient similarity search
- **Streamlit**: For the beautiful web interface
- **Hugging Face**: For model hosting and transformers library