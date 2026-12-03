
from modules.forensics import process_document


# Sample image path
image_path = "sample_data/sample_id.png"


# Run complete forensic pipeline
result = process_document(image_path)


if result["success"]:

    print("\n========== VERIDEX FORENSIC REPORT ==========")

    print("\n1. OCR CONFIDENCE")
    print(result["confidence"], "%")

    print("\n2. EXTRACTED DOCUMENT DETAILS")

    for field, value in result["fields"].items():
        print(f"{field}: {value}")

    print("\n3. CONSISTENCY CHECK")

    consistency = result["consistency"]

    if consistency["is_consistent"]:
        print("Result: No consistency issues found")
    else:
        print("Result: Issues detected")

    print("\nErrors:")
    for error in consistency["errors"]:
        print("-", error)

    print("\nWarnings:")
    for warning in consistency["warnings"]:
        print("-", warning)

else:

    print("\nFORENSIC PROCESSING FAILED")
    print(result["error"])
