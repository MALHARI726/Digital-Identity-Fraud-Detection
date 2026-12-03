
from modules.ocr import extract_text, extract_fields
from modules.consistency import check_consistency


# Image location
image_path = "sample_data/sample_id.png"


# Run OCR
result = extract_text(image_path)


if result["success"]:

    print("\n========== OCR RESULT ==========")

    print(result["extracted_text"])

    print("\nOCR Confidence:", result["confidence"], "%")

    # Extract individual fields
    fields = extract_fields(result["extracted_text"])

    print("\n======= EXTRACTED FIELDS =======")

    for field, value in fields.items():
        print(f"{field}: {value}")

    # =================================
    # CHECK DOCUMENT CONSISTENCY
    # =================================

    consistency_result = check_consistency(fields)

    print("\n===== CONSISTENCY CHECK =====")

    if consistency_result["is_consistent"]:
        print("Result: No consistency issues found")
    else:
        print("Result: Issues detected")

    print("\nErrors:")

    for error in consistency_result["errors"]:
        print("-", error)

    print("\nWarnings:")

    for warning in consistency_result["warnings"]:
        print("-", warning)

else:

    print("\nOCR ERROR:")
    print(result["error"])
