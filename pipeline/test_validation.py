
from ingest import validate_row

test_row = {
    "COMP_NO": "TEST_BAD_001",
    "REG_DT": "",
    "CLOSE_DT": "",
    "COMP_TYPE": "LEAKAGE",
    "ZONE": "Z-01",
    "STATUS": "OPEN",
    "SOURCE": "APP",
    "CONSUMER": "",
    "MOBILE": "",
    "LOCALITY": "TEST LOCALITY",
    "RESOLVED_DT": "",
}

reasons = validate_row(test_row)

print("Test complaint:", test_row["COMP_NO"])
print("Validation reasons:", reasons)

if "INVALID_REG_DT" in reasons:
    print("PASS: Invalid registration date correctly rejected.")
else:
    print("FAIL: Invalid registration date was not detected.")
