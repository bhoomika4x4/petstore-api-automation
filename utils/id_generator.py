
import time


def get_available_ids(api_client):
    """Generate unused Pet and Order IDs."""

    pet_id = time.time_ns() // 1_000_000

    while True:
        order_id = pet_id + 1

        pet_check = api_client.get(f"/pet/{pet_id}")
        order_check = api_client.get(f"/store/order/{order_id}")

        assert pet_check.status_code in (200, 404), (
            f"Unexpected Pet ID check response: {pet_check.status_code}"
        )

        assert order_check.status_code in (200, 404), (
            f"Unexpected Order ID check response: {order_check.status_code}"
        )

        if pet_check.status_code == 404 and order_check.status_code == 404:
            return pet_id, order_id

        pet_id += 2
