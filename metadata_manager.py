#!/usr/bin/env python3
"""
Metadata Management Utility for Image Search Engine
Allows manual editing and management of image metadata
"""

import json
import os
import streamlit as st
from PIL import Image

def load_metadata():
    """Load existing metadata"""
    metadata_path = "faiss_index/metadata.json"
    if os.path.exists(metadata_path):
        with open(metadata_path, "r") as f:
            return json.load(f)
    return {}

def save_metadata(metadata):
    """Save metadata to file"""
    os.makedirs("faiss_index", exist_ok=True)
    with open("faiss_index/metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

def main():
    st.set_page_config(page_title="Metadata Manager", layout="wide")
    st.title("🏷️ Image Metadata Manager")
    
    # Load current metadata
    metadata = load_metadata()
    
    if not metadata:
        st.warning("No metadata found. Please run index_builder.py first.")
        return
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        image_paths = list(metadata.keys())
        selected_image = st.selectbox("Select Image", image_paths)
        
        st.header("Bulk Operations")
        if st.button("Add New Category"):
            st.session_state.show_new_category = True
        
        if st.button("Add New Tag"):
            st.session_state.show_new_tag = True
    
    if selected_image:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # Display image
            if os.path.exists(selected_image):
                image = Image.open(selected_image)
                st.image(image, caption=os.path.basename(selected_image), use_column_width=True)
            else:
                st.error("Image file not found")
        
        with col2:
            # Edit metadata
            st.subheader("Edit Metadata")
            
            current_meta = metadata.get(selected_image, {})
            
            # Category
            all_categories = set()
            for meta in metadata.values():
                if 'category' in meta:
                    all_categories.add(meta['category'])
            all_categories = sorted(list(all_categories))
            
            current_category = current_meta.get('category', '')
            if current_category not in all_categories:
                all_categories.append(current_category)
            
            new_category = st.selectbox(
                "Category", 
                all_categories,
                index=all_categories.index(current_category) if current_category in all_categories else 0
            )
            
            # Tags
            all_tags = set()
            for meta in metadata.values():
                if 'tags' in meta:
                    all_tags.update(meta['tags'])
            all_tags = sorted(list(all_tags))
            
            current_tags = current_meta.get('tags', [])
            new_tags = st.multiselect("Tags", all_tags, default=current_tags)
            
            # Caption
            current_caption = current_meta.get('caption', '')
            new_caption = st.text_area("Caption", value=current_caption, height=100)
            
            # Custom fields
            st.subheader("Custom Fields")
            custom_fields = {}
            for key, value in current_meta.items():
                if key not in ['category', 'tags', 'caption', 'filename']:
                    custom_fields[key] = st.text_input(f"{key}", value=str(value))
            
            # Add new custom field
            with st.expander("Add Custom Field"):
                new_field_key = st.text_input("Field Name")
                new_field_value = st.text_input("Field Value")
                if st.button("Add Field") and new_field_key:
                    custom_fields[new_field_key] = new_field_value
                    st.rerun()
            
            # Save changes
            if st.button("💾 Save Changes", type="primary"):
                updated_meta = {
                    'category': new_category,
                    'tags': new_tags,
                    'caption': new_caption,
                    'filename': os.path.basename(selected_image)
                }
                updated_meta.update(custom_fields)
                
                metadata[selected_image] = updated_meta
                save_metadata(metadata)
                st.success("Metadata updated successfully!")
                st.rerun()
    
    # Statistics
    st.markdown("---")
    st.subheader("📊 Metadata Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_images = len(metadata)
        st.metric("Total Images", total_images)
    
    with col2:
        categories = set()
        for meta in metadata.values():
            if 'category' in meta:
                categories.add(meta['category'])
        st.metric("Categories", len(categories))
    
    with col3:
        tags = set()
        for meta in metadata.values():
            if 'tags' in meta:
                tags.update(meta['tags'])
        st.metric("Unique Tags", len(tags))
    
    # Category distribution
    if metadata:
        st.subheader("Category Distribution")
        category_counts = {}
        for meta in metadata.values():
            category = meta.get('category', 'Unknown')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        st.bar_chart(category_counts)

if __name__ == "__main__":
    main()