
import os
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageEnhance


def perform_ela(image_path):
    """Perform Error Level Analysis on an image."""

    try:
        original = Image.open(image_path).convert("RGB")

        temp_path = image_path + ".ela_temp.jpg"

        original.save(
            temp_path,
            "JPEG",
            quality=90
        )

        compressed = Image.open(temp_path).convert("RGB")

        ela_image = ImageChops.difference(
            original, compressed
        )

        enhancer = ImageEnhance.Brightness(ela_image)

        ela_image = enhancer.enhance(10)

        ela_array = np.array(ela_image)

        os.remove(temp_path)

        return ela_array

    except Exception:
        return None


def analyze_noise(image):
    """Analyze noise variation across image regions."""

    gray = cv2.cvtColor(
        image, cv2.COLOR_BGR2GRAY
    )

    noise = cv2.Laplacian(
        gray, cv2.CV_64F
    )

    height, width = gray.shape

    regions = []

    block_size = 64

    for y in range(0, height, block_size):
        for x in range(0, width, block_size):

            block = noise[
                y:min(y + block_size, height),
                x:min(x + block_size, width)
            ]

            if block.size > 0:
                regions.append(float(np.var(block)))

    return regions


def analyze_edges(image):
    """Analyze edge patterns in the document."""

    gray = cv2.cvtColor(
        image, cv2.COLOR_BGR2GRAY
    )

    edges = cv2.Canny(
        gray, 100, 200
    )

    edge_density = float(
        np.count_nonzero(edges) / edges.size
    )

    return edge_density


def analyze_visuals(image_path):
    """Run visual forensic analysis."""

    if not os.path.isfile(image_path):
        return {
            "success": False,
            "error": "Image file not found."
        }

    try:

        image = cv2.imread(image_path)

        if image is None:
            raise ValueError("Unable to read image.")

        # Error Level Analysis
        ela_result = perform_ela(image_path)

        if ela_result is None:
            raise ValueError("ELA processing failed.")

        ela_score = float(np.mean(ela_result))

        # Noise analysis
        noise_regions = analyze_noise(image)

        noise_variation = (
            float(np.std(noise_regions))
            if noise_regions else 0.0
        )

        # Edge analysis
        edge_density = analyze_edges(image)

        # Calculate heuristic anomaly score
        ela_component = min(ela_score / 50, 1) * 40

        noise_component = min(
            noise_variation / 1000, 1
        ) * 35

        edge_component = min(
            edge_density / 0.5, 1
        ) * 25

        anomaly_score = round(
            ela_component +
            noise_component +
            edge_component,
            2
        )

        # Classify the result
        if anomaly_score < 30:
            status = "Low Visual Anomalies"

        elif anomaly_score < 60:
            status = "Moderate Visual Anomalies"

        else:
            status = "High Visual Anomalies"

        return {
            "success": True,
            "ela_score": round(ela_score, 2),
            "noise_variation": round(noise_variation, 2),
            "edge_density": round(edge_density, 4),
            "anomaly_score": anomaly_score,
            "status": status,
            "note": (
                "Heuristic screening only. "
                "Anomalies do not prove document fraud."
            )
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
