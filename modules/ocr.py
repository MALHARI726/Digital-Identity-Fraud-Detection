
from PIL import Image, ImageOps
import pytesseract
import re

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

def read_field(image, box, whitelist):
    """
    Crop one field and extract its text using Tesseract.
    """

    width, height = image.size

    x1, y1, x2, y2 = box

    crop = image.crop((
        int(x1 * width),
        int(y1 * height),
        int(x2 * width),
        int(y2 * height)
    ))

    # Preprocess the cropped field
    crop = ImageOps.grayscale(crop)
    crop = ImageOps.autocontrast(crop, cutoff=1)

    crop = crop.resize(
        (crop.width * 3, crop.height * 3),
        Image.Resampling.LANCZOS
    )

    config = (
        f'--oem 3 --psm 7 '
        f'-c tessedit_char_whitelist={whitelist}'
    )

    # Extract text
    text = pytesseract.image_to_string(
        crop,
        config=config
    ).strip()

    # Calculate confidence
    data = pytesseract.image_to_data(
        crop,
        config=config,
        output_type=pytesseract.Output.DICT
    )

    scores = [
        float(score)
        for score in data["conf"]
        if score != "-1" and float(score) >= 0
    ]

    confidence = (
        sum(scores) / len(scores)
        if scores else 0
    )

    return text, confidence


def extract_text(image_path):
    """
    Extract individual fields from the fictional sample ID card.
    """

    try:
        image = Image.open(image_path).convert("RGB")

        # Coordinates are proportional to the new sample image.
        # This allows the code to work with different image sizes.

        field_boxes = {
            "document_number": (0.30, 0.275, 0.62, 0.335),
            "surname": (0.30, 0.400, 0.62, 0.465),
            "name": (0.30, 0.530, 0.62, 0.595),
            "date_of_birth": (0.30, 0.655, 0.62, 0.720),
            "place_of_birth": (0.30, 0.770, 0.62, 0.835)
        }

        whitelist = {
            "document_number": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            "surname": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "name": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "date_of_birth": "0123456789-/",
            "place_of_birth": "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        }

        results = {}
        confidence_scores = []

        for field, box in field_boxes.items():

            value, confidence = read_field(
                image,
                box,
                whitelist[field]
            )

            # Clean extracted value
            value = re.sub(
                r'[^A-Z0-9/-]',
                '',
                value.upper()
            )

            results[field] = value if value else None

            if confidence > 0:
                confidence_scores.append(confidence)

        average_confidence = (
            sum(confidence_scores) / len(confidence_scores)
            if confidence_scores else 0
        )

        # Build readable OCR text
        labels = {
            "document_number": "Document Number",
            "surname": "Surname",
            "name": "Name",
            "date_of_birth": "Date of Birth",
            "place_of_birth": "Place of Birth"
        }

        extracted_text = "\n".join(
            f"{labels[field]}:\n{value or ''}"
            for field, value in results.items()
        )

        return {
            "success": True,
            "extracted_text": extracted_text,
            "confidence": round(average_confidence, 2)
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }


def extract_fields(extracted_text):
    """
    Extract structured fields from OCR text.
    """

    fields = {
        "document_number": None,
        "surname": None,
        "name": None,
        "date_of_birth": None,
        "place_of_birth": None
    }

    labels = {
        "document_number": "DOCUMENT NUMBER",
        "surname": "SURNAME",
        "name": "NAME",
        "date_of_birth": "DATE OF BIRTH",
        "place_of_birth": "PLACE OF BIRTH"
    }

    lines = [
        line.strip().upper()
        for line in extracted_text.splitlines()
        if line.strip()
    ]

    for field, label in labels.items():

        for index, line in enumerate(lines):

            if line == label or line.startswith(label + ":"):

                # Value may be on the same line
                value = line[len(label):].strip(" :")

                # Otherwise check the following line
                if not value and index + 1 < len(lines):
                    value = lines[index + 1]

                value = re.sub(r'[^A-Z0-9/-]', '', value)

                if value:
                    fields[field] = value

                break

    return fields
