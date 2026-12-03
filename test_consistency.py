
from modules.consistency import check_consistency


# Test Case 1: All correct details
valid_data = {
    "document_number": "IND987654321",
    "surname": "VERMA",
    "name": "AMAN",
    "date_of_birth": "18-08-2001",
    "place_of_birth": "DELHI"
}


# Test Case 2: Invalid document number
invalid_document = {
    "document_number": "ABC123",
    "surname": "VERMA",
    "name": "AMAN",
    "date_of_birth": "18-08-2001",
    "place_of_birth": "DELHI"
}


# Test Case 3: Missing surname
missing_surname = {
    "document_number": "IND987654321",
    "surname": None,
    "name": "AMAN",
    "date_of_birth": "18-08-2001",
    "place_of_birth": "DELHI"
}


# Test Case 4: Invalid date
invalid_date = {
    "document_number": "IND987654321",
    "surname": "VERMA",
    "name": "AMAN",
    "date_of_birth": "31-02-2001",
    "place_of_birth": "DELHI"
}


# Test Case 5: Missing place of birth
missing_place = {
    "document_number": "IND987654321",
    "surname": "VERMA",
    "name": "AMAN",
    "date_of_birth": "18-08-2001",
    "place_of_birth": None
}


# Run all test cases
test_cases = {
    "Valid Document": valid_data,
    "Invalid Document Number": invalid_document,
    "Missing Surname": missing_surname,
    "Invalid Date of Birth": invalid_date,
    "Missing Place of Birth": missing_place
}


for test_name, data in test_cases.items():

    print("\n================================")
    print("TEST:", test_name)
    print("================================")

    result = check_consistency(data)

    if result["is_consistent"]:
        print("STATUS: PASSED")
        print("No consistency issues found.")

    else:
        print("STATUS: ISSUES DETECTED")

    print("\nErrors:")

    for error in result["errors"]:
        print("-", error)

    print("\nWarnings:")

    for warning in result["warnings"]:
        print("-", warning)
