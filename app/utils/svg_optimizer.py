import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

async def optimize_svg(input_path: str, output_path: str | None = None) -> str:
    """
    Optimizes an SVG file using SVGO (Node.js).
    If svgo is not available or fails, returns the original file path.
    """
    if output_path is None:
        output_path = input_path

    try:
        # Check if svgo is installed
        subprocess.run(["svgo", "--version"], capture_output=True, check=True)
        
        # Run svgo
        result = subprocess.run(
            ["svgo", "-i", input_path, "-o", output_path],
            capture_output=True,
            text=True,
            check=True
        )
        logger.info(f"SVGO optimization successful: {result.stdout}")
        return output_path
    except FileNotFoundError:
        logger.warning("SVGO not found. Skipping optimization.")
        return input_path
    except subprocess.CalledProcessError as e:
        logger.error(f"SVGO optimization failed: {e.stderr}")
        return input_path
    except Exception as e:
        logger.error(f"Unexpected error during SVGO optimization: {e}")
        return input_path
