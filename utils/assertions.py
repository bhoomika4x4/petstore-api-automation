
def assert_status_code(response, expected_status, operation, context=None):
    """Validate an API response status and report dynamic failure details."""

    if isinstance(expected_status, int):
        expected_status = (expected_status,)

    if response.status_code not in expected_status:
        details = [
            f"API VALIDATION FAILED",
            f"Operation: {operation}",
            f"Expected Status: {expected_status}",
            f"Actual Status: {response.status_code}",
        ]

        if context:
            details.append(f"Context: {context}")

        details.append(f"Response Body: {response.text}")

        raise AssertionError("\n".join(details))


def assert_equal(actual, expected, field, context=None):
    """Compare values and report dynamic failure details."""

    if actual != expected:
        details = [
            "DATA VALIDATION FAILED",
            f"Field: {field}",
            f"Expected Value: {expected}",
            f"Actual Value: {actual}",
        ]

        if context:
            details.append(f"Context: {context}")

        raise AssertionError("\n".join(details))
