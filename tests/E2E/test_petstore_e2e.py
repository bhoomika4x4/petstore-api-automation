from test_data.integration_data import (
    create_integration_pet_payload,
    create_integration_order_payload,
)
from test_data.pet_data import update_pet_payload
from utils.id_generator import get_available_ids
from utils.assertions import assert_status_code, assert_equal


def log_step(step, title, method, endpoint, request_details, response, result):
    print(f"\n{'=' * 65}")
    print(f"STEP {step}: {title}")
    print(f"{'=' * 65}")
    print(f"Request Method : {method}")
    print(f"Endpoint       : {endpoint}")
    print(f"Request Details: {request_details}")
    print(f"Response Code  : {response.status_code}")
    print(f"Result         : {result}")


def test_complete_pet_purchase_lifecycle(api_client):

    print("\n")
    print("#" * 75)
    print("E2E-001: COMPLETE PET PURCHASE LIFECYCLE")
    print("#" * 75)

    # Step 1: Generate unique IDs
    pet_id, order_id = get_available_ids(api_client)

    print("\nSTEP 1: GENERATE UNIQUE TEST DATA")
    print(f"Pet ID   : {pet_id}")
    print(f"Order ID : {order_id}")
    print("Result   : Unique IDs generated successfully")

    # Step 2: Create Pet
    pet_payload = create_integration_pet_payload(pet_id)

    response = api_client.post("/pet", json=pet_payload)

    log_step(
        2,
        "CREATE PET",
        "POST",
        "/pet",
        f"Pet ID={pet_id}, Name={pet_payload['name']}, "
        f"Status={pet_payload['status']}",
        response,
        "Pet creation response received",
    )

    assert_status_code(response, 200, "Create Pet", f"Pet ID: {pet_id}")
    print("Validation     : PASSED - Pet created successfully")

    # Step 3: Retrieve Pet
    response = api_client.get(f"/pet/{pet_id}")

    log_step(
        3,
        "RETRIEVE PET",
        "GET",
        f"/pet/{pet_id}",
        f"Pet ID={pet_id}",
        response,
        "Pet retrieval response received",
    )

    assert_status_code(response, 200, "Retrieve Pet", f"Pet ID: {pet_id}")

    pet_data = response.json()
    assert_equal(pet_data["id"], pet_id, "Pet ID")
    assert_equal(pet_data["status"], "available", "Pet Status")

    print(f"Response Data  : Name={pet_data['name']}, " f"Status={pet_data['status']}")
    print("Validation     : PASSED - Pet details verified")

    # Step 4: Search Pet by available status
    response = api_client.get("/pet/findByStatus", params={"status": "available"})

    log_step(
        4,
        "SEARCH PET BY STATUS",
        "GET",
        "/pet/findByStatus",
        "Query Parameter: status=available",
        response,
        "Pet search response received",
    )

    assert_status_code(response, 200, "Search Available Pets")

    available_pets = response.json()
    matching_pet = any(pet.get("id") == pet_id for pet in available_pets)

    assert matching_pet, f"Created Pet ID {pet_id} not found in available Pets"

    print(f"Response Data  : Total Pets returned={len(available_pets)}")
    print(f"Matching Pet   : {pet_id}")
    print("Validation     : PASSED - Created Pet found in search results")

    # Step 5: Place Order
    order_payload = create_integration_order_payload(order_id, pet_id)

    response = api_client.post("/store/order", json=order_payload)

    log_step(
        5,
        "PLACE ORDER",
        "POST",
        "/store/order",
        f"Order ID={order_id}, Pet ID={pet_id}, "
        f"Quantity={order_payload['quantity']}, "
        f"Status={order_payload['status']}",
        response,
        "Order creation response received",
    )

    assert_status_code(
        response, 200, "Place Order", f"Pet ID: {pet_id}, Order ID: {order_id}"
    )

    print("Validation     : PASSED - Order placed successfully")

    # Step 6: Retrieve Order
    response = api_client.get(f"/store/order/{order_id}")

    log_step(
        6,
        "RETRIEVE ORDER",
        "GET",
        f"/store/order/{order_id}",
        f"Order ID={order_id}",
        response,
        "Order retrieval response received",
    )

    assert_status_code(response, 200, "Retrieve Order", f"Order ID: {order_id}")

    order_data = response.json()

    assert_equal(order_data["id"], order_id, "Order ID")
    assert_equal(order_data["petId"], pet_id, "Order Pet ID")

    print(
        f"Response Data  : Order ID={order_data['id']}, "
        f"Pet ID={order_data['petId']}, "
        f"Status={order_data['status']}"
    )
    print("Validation     : PASSED - Order details and Pet reference verified")

    # Step 7: Update Pet status to sold
    update_payload = update_pet_payload(pet_id=pet_id)

    response = api_client.put("/pet", json=update_payload)

    log_step(
        7,
        "UPDATE PET STATUS",
        "PUT",
        "/pet",
        f"Pet ID={pet_id}, New Status={update_payload['status']}",
        response,
        "Pet update response received",
    )

    assert_status_code(response, 200, "Update Pet Status", f"Pet ID: {pet_id}")

    print("Validation     : PASSED - Pet update successful")

    # Step 8: Verify updated Pet
    response = api_client.get(f"/pet/{pet_id}")

    log_step(
        8,
        "VERIFY UPDATED PET",
        "GET",
        f"/pet/{pet_id}",
        f"Verify Pet ID={pet_id}, Expected Status=sold",
        response,
        "Updated Pet retrieval response received",
    )

    assert_status_code(response, 200, "Verify Updated Pet")

    updated_pet = response.json()

    assert_equal(updated_pet["status"], "sold", "Updated Pet Status")

    print(
        f"Response Data  : Pet ID={updated_pet['id']}, "
        f"Status={updated_pet['status']}"
    )
    print("Validation     : PASSED - Updated Pet status verified")

    # Step 9: Verify Order still exists
    response = api_client.get(f"/store/order/{order_id}")

    log_step(
        9,
        "VERIFY ORDER CONSISTENCY",
        "GET",
        f"/store/order/{order_id}",
        f"Verify Order ID={order_id}, Expected Pet ID={pet_id}",
        response,
        "Order consistency response received",
    )

    assert_status_code(response, 200, "Verify Existing Order")

    existing_order = response.json()

    assert_equal(existing_order["petId"], pet_id, "Order Pet ID")

    print(
        f"Response Data  : Order ID={existing_order['id']}, "
        f"Pet ID={existing_order['petId']}"
    )
    print("Validation     : PASSED - Order remains consistent")

    # Step 10: Delete Order
    response = api_client.delete(f"/store/order/{order_id}")

    log_step(
        10,
        "DELETE ORDER",
        "DELETE",
        f"/store/order/{order_id}",
        f"Order ID={order_id}",
        response,
        "Order deletion response received",
    )

    assert_status_code(response, 200, "Delete Order", f"Order ID: {order_id}")

    print("Validation     : PASSED - Order deleted successfully")

    # Step 11: Verify Order deletion
    response = api_client.get(f"/store/order/{order_id}")

    log_step(
        11,
        "VERIFY ORDER DELETION",
        "GET",
        f"/store/order/{order_id}",
        f"Order ID={order_id}, Expected Status Code=404",
        response,
        "Order deletion verification response received",
    )

    assert_status_code(response, 404, "Verify Order Deletion")

    print("Validation     : PASSED - Order no longer exists")

    # Step 12: Delete Pet
    response = api_client.delete(f"/pet/{pet_id}")

    log_step(
        12,
        "DELETE PET",
        "DELETE",
        f"/pet/{pet_id}",
        f"Pet ID={pet_id}",
        response,
        "Pet deletion response received",
    )

    assert_status_code(response, 200, "Delete Pet", f"Pet ID: {pet_id}")

    print("Validation     : PASSED - Pet deleted successfully")

    # Step 13: Verify Pet deletion
    response = api_client.get(f"/pet/{pet_id}")

    log_step(
        13,
        "VERIFY PET DELETION",
        "GET",
        f"/pet/{pet_id}",
        f"Pet ID={pet_id}, Expected Status Code=404",
        response,
        "Pet deletion verification response received",
    )

    assert_status_code(response, 404, "Verify Pet Deletion")

    print("Validation     : PASSED - Pet no longer exists")

    print("\n")
    print("#" * 75)
    print("E2E-001: COMPLETED SUCCESSFULLY")
    print(f"Pet ID   : {pet_id}")
    print(f"Order ID : {order_id}")
    print("Final State: Order and Pet deleted and verified")
    print("#" * 75)
