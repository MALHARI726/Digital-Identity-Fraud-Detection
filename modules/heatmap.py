
import os
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageEnhance


def generate_heatmap(image_path, output_path):
    """Generate an ELA-based forensic heatmap."""

    if not os.path.isfile(image_path):
        return {
            "success": False,
            "error": "Image file not found."
        }

    try:

        original = Image.open(
            image_path
        ).convert("RGB")

        # Create compressed reference image
        compressed_path = image_path + ".temp.jpg"

        original.save(
            compressed_path,
            "JPEG",
            quality=90
        )

        compressed = Image.open(
            compressed_path
        ).convert("RGB")

        # Calculate pixel differences
        difference = ImageChops.difference(
            original,
            compressed
        )

        difference = ImageEnhance.Brightness(
            difference
        ).enhance(10)

        # Convert to grayscale
        difference_array = np.array(
            difference.convert("L")
        )

        # Normalize differences
        normalized = cv2.normalize(
            difference_array,
            None,
            0,
            255,
            cv2.NORM_MINMAX
        )

        # Apply heatmap colors
        heatmap = cv2.applyColorMap(
            normalized,
            cv2.COLORMAP_JET
        )

        # Convert original image to OpenCV format
        original_array = cv2.cvtColor(
            np.array(original),
            cv2.COLOR_RGB2BGR
        )

        # Overlay heatmap on original
        result = cv2.addWeighted(
            original_array,
            0.60,
            heatmap,
            0.40,
            0
        )

        # Create output directory
        os.makedirs(
            os.path.dirname(output_path) or ".",
            exist_ok=True
        )

        # Save heatmap
        success = cv2.imwrite(
            output_path,
            result
        )

        os.remove(compressed_path)

        if not success:
            raise ValueError("Unable to save heatmap.")

        return {
            "success": True,
            "heatmap_path": output_path,
            "message": "Heatmap generated successfully."
        }

    except Exception as error:

        if os.path.exists(
            image_path + ".temp.jpg"
        ):
            os.remove(image_path + ".temp.jpg")

        return {
            "success": False,
            "error": str(error)
        }
