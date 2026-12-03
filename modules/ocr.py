
from PIL import Image
import pytesseract


def extract_text(image_path):
    """
    Extract text from an uploaded identity document image.
    """

    try:
        # Open the uploaded image
        image = Image.open(image_path)

        # Extract text using Tesseract OCR
        extracted_text = pytesseract.image_to_string(image)

        # Get OCR confidence scores
        ocr_data = pytesseract.image_to_data(
            image,
            output_type=pytesseract.Output.DICT
        )

        confidence_scores = [
            float(score)
            for score in ocr_data["conf"]
            if score != "-1"
        ]

        average_confidence = (
            sum(confidence_scores) / len(confidence_scores)
            if confidence_scores else 0
        )

        return {
            "success": True,
            "extracted_text": extracted_text.strip(),
            "confidence": round(average_confidence, 2)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
