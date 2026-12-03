
import os
import fitz
import pytesseract

from PIL import Image
from pytesseract import Output

from backend.ocr.extractor import extract_text as backend_extract_text
from modules.ocr import extract_fields
from modules.consistency import check_consistency
from modules.metadata import extract_metadata
from modules.visual_analysis import analyze_visuals
from modules.heatmap import generate_heatmap


def calculate_ocr_confidence(file_path):
    """
    Calculate average OCR confidence using Tesseract.

    For images: analyze the uploaded image.
    For PDFs: render and analyze up to 5 pages.
    """

    extension = os.path.splitext(file_path)[1].lower()
    confidence_scores = []

    try:

        if extension in [".png", ".jpg", ".jpeg"]:

            image = Image.open(file_path).convert("RGB")

            data = pytesseract.image_to_data(
                image,
                output_type=Output.DICT
            )

            for score in data["conf"]:
                try:
                    score = float(score)

                    if score >= 0:
                        confidence_scores.append(score)

                except (ValueError, TypeError):
                    continue

        elif extension == ".pdf":

            with fitz.open(file_path) as document:

                for page_number, page in enumerate(document):

                    if page_number >= 5:
                        break

                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        alpha=False
                    )

                    image = Image.frombytes(
                        "RGB",
                        [pix.width, pix.height],
                        pix.samples
                    )

                    data = pytesseract.image_to_data(
                        image,
                        output_type=Output.DICT
                    )

                    for score in data["conf"]:
                        try:
                            score = float(score)

                            if score >= 0:
                                confidence_scores.append(score)

                        except (ValueError, TypeError):
                            continue

        else:
            return None

        if not confidence_scores:
            return 0.0

        return round(
            sum(confidence_scores) / len(confidence_scores),
            2
        )

    except Exception:
        return None


def process_document(file_path, output_dir="static/results"):
    """
    Complete VERIDEX forensic processing pipeline.

    1. OCR text extraction
    2. OCR confidence calculation
    3. Field extraction
    4. Consistency checking
    5. Metadata extraction
    6. Visual analysis
    7. Heatmap generation
    """

    if not os.path.isfile(file_path):
        return {
            "success": False,
            "error": "Document file not found."
        }

    extension = os.path.splitext(file_path)[1].lower()

    if extension not in [".png", ".jpg", ".jpeg", ".pdf"]:
        return {
            "success": False,
            "error": "Unsupported document format."
        }

    try:

        # 1. OCR TEXT EXTRACTION
        extracted_text = backend_extract_text(file_path)

        if not extracted_text:
            return {
                "success": False,
                "error": "No text could be extracted."
            }

        # 2. OCR CONFIDENCE
        confidence = calculate_ocr_confidence(file_path)

        # 3. FIELD EXTRACTION
        fields = extract_fields(extracted_text)

        # 4. CONSISTENCY CHECK
        consistency = check_consistency(fields)

        # 5. METADATA EXTRACTION
        metadata = extract_metadata(file_path)

        # 6. PREPARE IMAGE FOR VISUAL ANALYSIS
        visual_path = file_path
        temporary_image = None

        if extension == ".pdf":

            with fitz.open(file_path) as document:

                if len(document) == 0:
                    raise ValueError("PDF contains no pages.")

                page = document[0]

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                import tempfile

                with tempfile.NamedTemporaryFile(
                    suffix=".png",
                    delete=False
                ) as temp:

                    temporary_image = temp.name

                pix.save(temporary_image)

            visual_path = temporary_image

        try:

            # 7. VISUAL ANALYSIS
            visual_analysis = analyze_visuals(visual_path)

            # 8. HEATMAP GENERATION
            os.makedirs(output_dir, exist_ok=True)

            heatmap_filename = (
                os.path.splitext(os.path.basename(file_path))[0]
                + "_heatmap.jpg"
            )

            heatmap_output = os.path.join(
                output_dir,
                heatmap_filename
            )

            heatmap = generate_heatmap(
                visual_path,
                heatmap_output
            )

        finally:

            if temporary_image and os.path.exists(temporary_image):
                os.remove(temporary_image)

        # 9. COMPLETE FORENSIC REPORT
        return {
            "success": True,

            "extracted_text": extracted_text,

            "confidence": confidence,

            "fields": fields,

            "consistency": consistency,

            "metadata": metadata,

            "visual_analysis": visual_analysis,

            "heatmap": heatmap
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
