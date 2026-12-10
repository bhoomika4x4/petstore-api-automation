
from test_data.store_data import create_order_payload


# Unique order IDs for independent test scenarios
VALID_ORDER_ID = 123456810
GET_ORDER_ID = 123456811
DELETE_ORDER_ID = 123456812


# ============================================================
# GET - STORE INVENTORY
# ============================================================

def test_get_store_inventory(api_client):
    """Verify that store inventory is retrieved successfully."""

    response = api_client.get("/store/inventory")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, dict)
    assert all(isinstance(quantity, int) for quantity in data.values())


# ============================================================
# POST - PLACE ORDER
# ============================================================

def test_place_order(api_client):
    """Verify that a valid order can be placed."""

    order_data = create_order_payload(
        order_id=VALID_ORDER_ID,
        pet_id=198772,
        quantity=2
    )

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == order_data["id"]
    assert data["petId"] == order_data["petId"]
    assert data["quantity"] == order_data["quantity"]
    assert data["status"] == order_data["status"]
    assert data["complete"] == order_data["complete"]


def test_place_order_with_empty_body(api_client):
    """Verify that an empty order body is rejected."""

    response = api_client.post(
        "/store/order",
        json={}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_without_order_id(api_client):
    """Verify that an order without an order ID is rejected."""

    order_data = create_order_payload(order_id=123456813)
    order_data.pop("id")

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_without_pet_id(api_client):
    """Verify that an order without a Pet ID is rejected."""

    order_data = create_order_payload(order_id=123456814)
    order_data.pop("petId")

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_invalid_order_id_type(api_client):
    """Verify that a non-numeric order ID is rejected."""

    order_data = create_order_payload(order_id=123456815)
    order_data["id"] = "abc"

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_invalid_pet_id_type(api_client):
    """Verify that a non-numeric Pet ID is rejected."""

    order_data = create_order_payload(order_id=123456816)
    order_data["petId"] = "abc"

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_zero_quantity(api_client):
    """Verify that zero quantity is rejected."""

    order_data = create_order_payload(order_id=123456817)
    order_data["quantity"] = 0

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_negative_quantity(api_client):
    """Verify that negative quantity is rejected."""

    order_data = create_order_payload(order_id=123456818)
    order_data["quantity"] = -1

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_invalid_status(api_client):
    """Verify that an unsupported order status is rejected."""

    order_data = create_order_payload(order_id=123456819)
    order_data["status"] = "invalid"

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_without_status(api_client):
    """Verify that an order without status is rejected."""

    order_data = create_order_payload(order_id=123456820)
    order_data.pop("status")

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_invalid_complete_type(api_client):
    """Verify that a non-boolean complete value is rejected."""

    order_data = create_order_payload(order_id=123456821)
    order_data["complete"] = "yes"

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_place_order_with_non_existing_pet_id(api_client):
    """Verify that an order for a non-existing Pet is rejected."""

    order_data = create_order_payload(
        order_id=123456822,
        pet_id=999999999
    )

    response = api_client.post(
        "/store/order",
        json=order_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404


# ============================================================
# GET - RETRIEVE ORDER
# ============================================================

def test_get_order_by_id(api_client):
    """Verify that an existing order can be retrieved."""

    order_data = create_order_payload(
        order_id=GET_ORDER_ID,
        pet_id=198772,
        quantity=3
    )

    create_response = api_client.post(
        "/store/order",
        json=order_data
    )

    assert create_response.status_code == 200

    response = api_client.get(
        f"/store/order/{GET_ORDER_ID}"
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == GET_ORDER_ID
    assert data["petId"] == order_data["petId"]
    assert data["quantity"] == order_data["quantity"]
    assert data["status"] == order_data["status"]
    assert data["complete"] == order_data["complete"]


def test_get_order_with_non_existing_id(api_client):
    """Verify that a non-existing order returns 404."""

    response = api_client.get("/store/order/999999999")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404
    assert response.text == "Order not found"


# ============================================================
# DELETE - DELETE ORDER
# ============================================================

def test_delete_existing_order_and_verify(api_client):
    """Verify that an existing order can be deleted."""

    order_data = create_order_payload(
        order_id=DELETE_ORDER_ID,
        pet_id=198772
    )

    create_response = api_client.post(
        "/store/order",
        json=order_data
    )

    assert create_response.status_code == 200

    delete_response = api_client.delete(
        f"/store/order/{DELETE_ORDER_ID}"
    )

    print("Delete Status Code:", delete_response.status_code)
    print("Delete Response Body:", delete_response.text)

    assert delete_response.status_code == 200

    # Verify that the deleted order can no longer be retrieved.
    get_response = api_client.get(
        f"/store/order/{DELETE_ORDER_ID}"
    )

    print("Verification Status Code:", get_response.status_code)
    print("Verification Response Body:", get_response.text)

    assert get_response.status_code == 404
    assert get_response.text == "Order not found"


def test_delete_non_existing_order(api_client):
    """Verify that deleting a non-existing order returns 404."""

    response = api_client.delete("/store/order/999999999")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404
