
import re
from datetime import datetime, date


def check_consistency(extracted_fields):
    """
    Validate the fields extracted by the OCR module.

    Checks:
    1. Missing fields
    2. Document number format
    3. Name and surname format
    4. Date of birth validity
    """

    errors = []
    warnings = []

    required_fields = [
        "document_number",
        "surname",
        "name",
        "date_of_birth",
        "place_of_birth"
    ]

    # 1. Check for missing fields
    for field in required_fields:
        value = extracted_fields.get(field)

        if not value or not str(value).strip():
            errors.append(f"Missing field: {field}")

    # 2. Validate document number
    document_number = extracted_fields.get("document_number")

    if document_number:
        if not re.fullmatch(r"IND\d{9}", document_number):
            errors.append("Invalid document number format")

    # 3. Validate surname
    surname = extracted_fields.get("surname")

    if surname:
        if not re.fullmatch(r"[A-Z][A-Z '-]*", surname.upper()):
            errors.append("Invalid surname format")

    # 4. Validate name
    name = extracted_fields.get("name")

    if name:
        if not re.fullmatch(r"[A-Z][A-Z '-]*", name.upper()):
            errors.append("Invalid name format")

    # 5. Validate date of birth
    dob = extracted_fields.get("date_of_birth")

    if dob:
        valid_date = False

        for date_format in ("%d-%m-%Y", "%d/%m/%Y"):
            try:
                birth_date = datetime.strptime(
                    dob, date_format
                ).date()

                if birth_date <= date.today():
                    valid_date = True
                else:
                    errors.append("Date of birth cannot be in the future")

                break

            except ValueError:
                continue

        if not valid_date and not any(
            "future" in error for error in errors
        ):
            errors.append("Invalid date of birth")

    # 6. Validate place of birth
    place = extracted_fields.get("place_of_birth")

    if place:
        if not re.fullmatch(r"[A-Z][A-Z '-]*", place.upper()):
            warnings.append("Place of birth may contain OCR errors")

    # 7. Final result
    return {
        "is_consistent": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }

