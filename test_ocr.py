
from modules.ocr import extract_text

image_path = "sample_data/sample_id.png"

result = extract_text(image_path)

print("\n----- OCR RESULT -----")

if result["success"]:
    print("Extracted Text:")
    print(result["extracted_text"])

    print("\nOCR Confidence:")
    print(result["confidence"], "%")
else:
    print("OCR Error:", result["error"])