import os
import zipfile
import json
from pathlib import Path
from PIL import Image
import cairosvg
import logging

logger = logging.getLogger(__name__)

def preprocess_image(input_path: str, output_path: str, max_size: int = 4096) -> str:
    """
    Prepares the image for vtracer:
    - Converts to RGBA
    - Resizes if dimensions exceed max_size
    - Saves as PNG
    """
    try:
        with Image.open(input_path) as img:
            # Convert to RGBA
            img = img.convert("RGBA")
            
            # Resize if needed
            width, height = img.size
            if width > max_size or height > max_size:
                ratio = min(max_size / width, max_size / height)
                new_size = (int(width * ratio), int(height * ratio))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
                logger.info(f"Resized image from {width}x{height} to {new_size}")
            
            img.save(output_path, "PNG")
            return output_path
    except Exception as e:
        logger.error(f"Error preprocessing image: {e}")
        raise

def generate_preview(svg_path: str, png_output_path: str, width: int = 1024) -> str:
    """
    Generates a PNG preview from the SVG file using cairosvg.
    """
    try:
        cairosvg.svg2png(url=svg_path, write_to=png_output_path, output_width=width)
        return png_output_path
    except Exception as e:
        logger.error(f"Error generating preview: {e}")
        raise

def create_zip_package(svg_path: str, preview_path: str, settings: dict, zip_output_path: str) -> str:
    """
    Creates a ZIP archive containing the SVG, preview PNG, and a settings JSON.
    """
    try:
        with zipfile.ZipFile(zip_output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(svg_path, arcname=os.path.basename(svg_path))
            zipf.write(preview_path, arcname=os.path.basename(preview_path))
            
            # Add settings.json
            zipf.writestr("settings.json", json.dumps(settings, indent=2))
            
        return zip_output_path
    except Exception as e:
        logger.error(f"Error creating ZIP package: {e}")
        raise
