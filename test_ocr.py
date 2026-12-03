
from modules.ocr import extract_text, extract_fields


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

else:

    print("\nOCR ERROR:")
    print(result["error"])
