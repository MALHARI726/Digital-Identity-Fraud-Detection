
from modules.ocr import extract_text, extract_fields
from modules.consistency import check_consistency


def process_document(image_path):
    """
    Complete forensic processing pipeline.

    1. Extract text using OCR
    2. Extract individual document fields
    3. Check field consistency
    4. Return a combined report
    """

    # Step 1: Run OCR
    ocr_result = extract_text(image_path)

    if not ocr_result["success"]:
        return {
            "success": False,
            "error": ocr_result["error"]
        }

    # Step 2: Extract fields
    extracted_fields = extract_fields(
        ocr_result["extracted_text"]
    )

    # Step 3: Check consistency
    consistency_result = check_consistency(
        extracted_fields
    )

    # Step 4: Prepare final report
    return {
        "success": True,
        "extracted_text": ocr_result["extracted_text"],
        "confidence": ocr_result["confidence"],
        "fields": extracted_fields,
        "consistency": consistency_result
    }
