
from datetime import datetime, timezone


def create_order_payload(
    order_id=123456781,
    pet_id=198772,
    quantity=7,
    status="approved",
    complete=True
):
    """Return a valid order creation payload."""

    return {
        "id": order_id,
        "petId": pet_id,
        "quantity": quantity,
        "shipDate": datetime.now(timezone.utc).isoformat(),
        "status": status,
        "complete": complete
    }
