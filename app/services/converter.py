import os
import time
import logging
import vtracer
from pathlib import Path
from app.utils.image_helpers import preprocess_image, generate_preview, create_zip_package
from app.utils.svg_optimizer import optimize_svg

logger = logging.getLogger(__name__)

# Pre-defined modes and their VTracer configurations
MODES = {
    "fast": {
        "colormode": "color",
        "hierarchical": "stacked",
        "mode": "polygon",
        "filter_speckle": 10,
        "color_precision": 4,
        "layer_difference": 16,
        "corner_threshold": 60,
        "length_threshold": 4.0,
        "path_precision": 3
    },
    "high_quality": {
        "colormode": "color",
        "hierarchical": "stacked",
        "mode": "spline",
        "filter_speckle": 2,
        "color_precision": 8,
        "layer_difference": 16,
        "corner_threshold": 30,
        "length_threshold": 4.0,
        "max_iterations": 10,
        "splice_threshold": 45,
        "path_precision": 5
    },
    "logo": {
        "colormode": "color",
        "hierarchical": "cutout",
        "mode": "spline",
        "filter_speckle": 4,
        "color_precision": 6,
        "layer_difference": 16,
        "corner_threshold": 60,
        "length_threshold": 4.0,
        "path_precision": 3
    },
    "gradient_premium": {
        "colormode": "color",
        "hierarchical": "stacked",
        "mode": "spline",
        "filter_speckle": 1,
        "color_precision": 10, # Note: vtracer might cap this, but we request high precision
        "layer_difference": 8,
        "corner_threshold": 30,
        "length_threshold": 4.0,
        "path_precision": 5
    }
}

async def process_image_to_svg(
    input_path: str, 
    mode: str, 
    results_dir: str, 
    previews_dir: str
) -> dict:
    """
    Main conversion pipeline:
    1. Preprocess (resize, format)
    2. VTracer conversion
    3. SVGO optimization
    4. Generate Preview
    5. Package into ZIP
    """
    start_time = time.time()
    
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    processed_png = os.path.join(results_dir, f"{base_name}_processed.png")
    raw_svg = os.path.join(results_dir, f"{base_name}_raw.svg")
    optimized_svg = os.path.join(results_dir, f"{base_name}.svg")
    preview_png = os.path.join(previews_dir, f"{base_name}_preview.png")
    zip_path = os.path.join(results_dir, f"{base_name}.zip")

    try:
        # 1. Preprocess
        logger.info(f"Preprocessing image: {input_path}")
        preprocess_image(input_path, processed_png)

        # 2. VTracer conversion
        if mode not in MODES:
            mode = "fast"
        settings = MODES[mode]
        
        logger.info(f"Running VTracer with mode '{mode}'")
        vtracer.convert_image_to_svg_py(
            processed_png,
            raw_svg,
            **settings
        )

        # 3. Optimize SVG
        logger.info(f"Optimizing SVG")
        await optimize_svg(raw_svg, optimized_svg)
        
        if os.path.exists(raw_svg) and raw_svg != optimized_svg:
            os.remove(raw_svg)

        # 4. Generate preview
        logger.info(f"Generating preview")
        generate_preview(optimized_svg, preview_png)

        # 5. Create ZIP
        logger.info(f"Creating ZIP package")
        create_zip_package(optimized_svg, preview_png, settings, zip_path)

        file_size_svg = os.path.getsize(optimized_svg)
        processing_time = time.time() - start_time

        # Cleanup processed PNG
        if os.path.exists(processed_png):
            os.remove(processed_png)

        return {
            "svg_path": optimized_svg,
            "preview_path": preview_png,
            "zip_path": zip_path,
            "file_size_svg": file_size_svg,
            "processing_time": processing_time,
            "settings": settings
        }

    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        # Try to cleanup intermediate files on failure
        for f in [processed_png, raw_svg, optimized_svg, preview_png, zip_path]:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass
        raise
