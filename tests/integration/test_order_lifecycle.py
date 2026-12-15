from datetime import datetime

from test_data.integration_data import (
    create_integration_pet_payload,
    create_integration_order_payload,
)
from utils.id_generator import get_available_ids
from utils.assertions import assert_status_code, assert_equal


def test_create_and_retrieve_order(api_client):
    """INT-005: Create an Order and verify retrieved Order details."""

    print("\n========== INT-005: CREATE AND RETRIEVE ORDER ==========")

    # Step 1: Generate unique Pet and Order IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Create a supporting Pet
    pet_payload = create_integration_pet_payload(
        pet_id=pet_id, name="OrderIntegrationPet"
    )

    print(f"\nCreating supporting Pet: ID={pet_id}")

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200

    created_pet = pet_response.json()

    assert created_pet["id"] == pet_id

    print(f"PASS: Supporting Pet created | ID={created_pet['id']}")

    # Step 3: Create an Order using the supporting Pet ID
    order_payload = create_integration_order_payload(order_id=order_id, pet_id=pet_id)

    print(f"\nCreating Order: ID={order_id}, " f"Pet ID={pet_id}")

    post_response = api_client.post("/store/order", json=order_payload)

    print(f"POST /store/order | Status Code: {post_response.status_code}")

    assert post_response.status_code == 200

    created_order = post_response.json()

    assert created_order["id"] == order_id
    assert created_order["petId"] == pet_id

    print(
        f"PASS: Order created | "
        f"Order ID={created_order['id']}, "
        f"Pet ID={created_order['petId']}"
    )

    # Step 4: Retrieve the Order using Order ID
    get_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | " f"Status Code: {get_response.status_code}"
    )

    assert get_response.status_code == 200

    retrieved_order = get_response.json()

    print(
        f"Retrieved: Order ID={retrieved_order.get('id')}, "
        f"Pet ID={retrieved_order.get('petId')}, "
        f"Quantity={retrieved_order.get('quantity')}, "
        f"Status={retrieved_order.get('status')}, "
        f"Complete={retrieved_order.get('complete')}"
    )

    # Step 5: Validate retrieved Order details
    assert retrieved_order["id"] == order_payload["id"]
    assert retrieved_order["petId"] == order_payload["petId"]
    assert retrieved_order["quantity"] == order_payload["quantity"]
    assert retrieved_order["status"] == order_payload["status"]
    assert retrieved_order["complete"] == order_payload["complete"]

    # Normalize timestamps to milliseconds before comparison
    expected_ship_date = datetime.fromisoformat(order_payload["shipDate"])

    actual_ship_date = datetime.fromisoformat(retrieved_order["shipDate"])

    assert expected_ship_date.isoformat(
        timespec="milliseconds"
    ) == actual_ship_date.isoformat(timespec="milliseconds")

    print("PASS: All Order details verified")
    print("\nINT-005 PASSED")


def test_multiple_pets_and_orders(api_client):
    """INT-006: Create multiple Pets and Orders and verify their relationships."""

    print("\n========== INT-006: MULTIPLE PETS AND ORDERS ==========")

    created_records = []

    # Step 1: Create two Pets and their corresponding Orders
    for number in range(1, 3):

        pet_id, order_id = get_available_ids(api_client)

        pet_payload = create_integration_pet_payload(
            pet_id=pet_id, name=f"IntegrationPet_{number}"
        )

        print(f"\nCreating Pet {number}: ID={pet_id}")

        pet_response = api_client.post("/pet", json=pet_payload)

        print(f"POST /pet | Status Code: {pet_response.status_code}")

        assert pet_response.status_code == 200
        assert pet_response.json()["id"] == pet_id

        print(f"PASS: Pet {number} created")

        # Create an Order for the corresponding Pet
        order_payload = create_integration_order_payload(
            order_id=order_id, pet_id=pet_id
        )

        print(f"\nCreating Order {number}: " f"Order ID={order_id}, Pet ID={pet_id}")

        order_response = api_client.post("/store/order", json=order_payload)

        print(f"POST /store/order | " f"Status Code: {order_response.status_code}")

        assert order_response.status_code == 200

        created_order = order_response.json()

        assert created_order["id"] == order_id
        assert created_order["petId"] == pet_id

        print(f"PASS: Order {number} created successfully")

        created_records.append({"pet_id": pet_id, "order_id": order_id})

    # Step 2: Retrieve each Order and verify its Pet relationship
    for number, record in enumerate(created_records, start=1):

        order_id = record["order_id"]
        expected_pet_id = record["pet_id"]

        response = api_client.get(f"/store/order/{order_id}")

        print(
            f"\nGET /store/order/{order_id} | " f"Status Code: {response.status_code}"
        )

        assert response.status_code == 200

        retrieved_order = response.json()

        print(
            f"Retrieved Order: ID={retrieved_order['id']}, "
            f"Pet ID={retrieved_order['petId']}"
        )

        assert retrieved_order["id"] == order_id
        assert retrieved_order["petId"] == expected_pet_id

        print(
            f"PASS: Order {number} is correctly linked " f"to Pet ID {expected_pet_id}"
        )

    print("\nINT-006 PASSED")


def test_delete_order_and_verify_retrieval(api_client):
    """INT-007: Delete an Order and verify it cannot be retrieved."""

    print("\n========== INT-007: DELETE AND VERIFY ORDER ==========")

    # Step 1: Generate unique Pet and Order IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Create a supporting Pet
    pet_payload = create_integration_pet_payload(
        pet_id=pet_id, name="DeleteOrderIntegrationPet"
    )

    print(f"\nCreating Pet: ID={pet_id}")

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200
    assert pet_response.json()["id"] == pet_id

    print("PASS: Supporting Pet created")

    # Step 3: Create an Order
    order_payload = create_integration_order_payload(order_id=order_id, pet_id=pet_id)

    print(f"\nCreating Order: ID={order_id}")

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"POST /store/order | Status Code: {order_response.status_code}")

    assert order_response.status_code == 200
    assert order_response.json()["id"] == order_id

    print("PASS: Order created successfully")

    # Step 4: Delete the Order
    delete_response = api_client.delete(f"/store/order/{order_id}")

    print(
        f"\nDELETE /store/order/{order_id} | "
        f"Status Code: {delete_response.status_code}"
    )

    assert delete_response.status_code == 200

    print("PASS: Order deleted successfully")

    # Step 5: Try retrieving the deleted Order
    get_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | " f"Status Code: {get_response.status_code}"
    )

    assert get_response.status_code == 404

    print("PASS: Deleted Order cannot be retrieved")
    print("\nINT-007 PASSED")


def test_delete_order_and_pet_and_verify_retrieval(api_client):
    """INT-008: Delete an Order and its supporting Pet, then verify both are unavailable."""

    print("\n========== INT-008: DELETE ORDER AND PET ==========")

    # Step 1: Generate unique Pet and Order IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Create a supporting Pet
    pet_payload = create_integration_pet_payload(
        pet_id=pet_id, name="CleanupIntegrationPet"
    )

    print(f"\nCreating Pet: ID={pet_id}")

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200
    assert pet_response.json()["id"] == pet_id

    print("PASS: Pet created successfully")

    # Step 3: Create an Order linked to the Pet
    order_payload = create_integration_order_payload(order_id=order_id, pet_id=pet_id)

    print(f"\nCreating Order: ID={order_id}, Pet ID={pet_id}")

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"POST /store/order | Status Code: {order_response.status_code}")

    assert order_response.status_code == 200

    created_order = order_response.json()

    assert created_order["id"] == order_id
    assert created_order["petId"] == pet_id

    print("PASS: Order created successfully")

    # Step 4: Delete the Order
    delete_order_response = api_client.delete(f"/store/order/{order_id}")

    print(
        f"\nDELETE /store/order/{order_id} | "
        f"Status Code: {delete_order_response.status_code}"
    )

    assert delete_order_response.status_code == 200

    print("PASS: Order deleted successfully")

    # Step 5: Delete the supporting Pet
    delete_pet_response = api_client.delete(f"/pet/{pet_id}")

    print(
        f"\nDELETE /pet/{pet_id} | " f"Status Code: {delete_pet_response.status_code}"
    )

    assert delete_pet_response.status_code == 200

    print("PASS: Pet deleted successfully")

    # Step 6: Verify the Order is unavailable
    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | "
        f"Status Code: {get_order_response.status_code}"
    )

    assert get_order_response.status_code == 404

    print("PASS: Deleted Order cannot be retrieved")

    # Step 7: Verify the Pet is unavailable
    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"\nGET /pet/{pet_id} | " f"Status Code: {get_pet_response.status_code}")

    assert get_pet_response.status_code == 404

    print("PASS: Deleted Pet cannot be retrieved")

    print("\nINT-008 PASSED")


def test_update_pet_after_order_creation(api_client):
    """INT-009: Update a Pet after Order creation and verify Order consistency."""

    print("\n========== INT-009: UPDATE PET AFTER ORDER CREATION ==========")

    # Step 1: Generate unique IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Create a Pet
    pet_payload = create_integration_pet_payload(pet_id=pet_id, name="BeforeUpdatePet")

    print(f"\nCreating Pet: ID={pet_id}, Name={pet_payload['name']}")

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200
    assert pet_response.json()["id"] == pet_id

    print("PASS: Pet created successfully")

    # Step 3: Create an Order linked to the Pet
    order_payload = create_integration_order_payload(order_id=order_id, pet_id=pet_id)

    print(f"\nCreating Order: ID={order_id}, Pet ID={pet_id}")

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"POST /store/order | Status Code: {order_response.status_code}")

    assert order_response.status_code == 200

    created_order = order_response.json()

    assert created_order["id"] == order_id
    assert created_order["petId"] == pet_id

    print("PASS: Order created successfully")

    # Step 4: Update the Pet
    updated_pet_payload = {**pet_payload, "name": "AfterUpdatePet", "status": "sold"}

    print(
        f"\nUpdating Pet: ID={pet_id}, "
        f"Name={updated_pet_payload['name']}, "
        f"Status={updated_pet_payload['status']}"
    )

    update_response = api_client.put("/pet", json=updated_pet_payload)

    print(f"PUT /pet | Status Code: {update_response.status_code}")

    assert update_response.status_code == 200
    assert update_response.json()["id"] == pet_id

    print("PASS: Pet updated successfully")

    # Step 5: Retrieve the Pet and verify updated values
    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"\nGET /pet/{pet_id} | " f"Status Code: {get_pet_response.status_code}")

    assert get_pet_response.status_code == 200

    retrieved_pet = get_pet_response.json()

    assert retrieved_pet["name"] == "AfterUpdatePet"
    assert retrieved_pet["status"] == "sold"

    print(
        f"PASS: Updated Pet verified | "
        f"Name={retrieved_pet['name']}, "
        f"Status={retrieved_pet['status']}"
    )

    # Step 6: Retrieve the existing Order and verify consistency
    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | "
        f"Status Code: {get_order_response.status_code}"
    )

    assert get_order_response.status_code == 200

    retrieved_order = get_order_response.json()

    assert retrieved_order["id"] == order_id
    assert retrieved_order["petId"] == pet_id

    print(
        f"PASS: Existing Order verified | "
        f"Order ID={retrieved_order['id']}, "
        f"Pet ID={retrieved_order['petId']}"
    )

    print("\nINT-009 PASSED")


def test_create_order_with_non_existing_pet(api_client):
    """INT-010: Verify that an Order cannot be created with a non-existing Pet ID."""

    print("\n========== INT-010: ORDER WITH NON-EXISTING PET ==========")

    # Step 1: Generate unique Pet and Order IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Verify that the Pet does not exist
    print(f"\nChecking Pet: ID={pet_id}")

    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"GET /pet/{pet_id} | Status Code: {get_pet_response.status_code}")

    assert_status_code(
        get_pet_response, 404, "Verify non-existing Pet", context={"pet_id": pet_id}
    )

    print("PASS: Pet does not exist")

    # Step 3: Attempt to create an Order using the non-existing Pet ID
    order_payload = create_integration_order_payload(order_id=order_id, pet_id=pet_id)

    print(f"\nCreating Order: ID={order_id}, Pet ID={pet_id}")

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"POST /store/order | Status Code: {order_response.status_code}")

    # Step 4: Verify that the API rejects the Order
    assert_status_code(
        order_response,
        (400, 404),
        "Create Order with non-existing Pet",
        context={"pet_id": pet_id, "order_id": order_id},
    )

    print("PASS: API rejected the Order")

    # Step 5: Verify that the Order was not created
    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | "
        f"Status Code: {get_order_response.status_code}"
    )

    assert_status_code(
        get_order_response,
        404,
        "Verify Order was not created",
        context={"pet_id": pet_id, "order_id": order_id},
    )

    print("PASS: Order does not exist")

    print("\nINT-010 PASSED")


def test_delete_pet_after_order_creation(api_client):
    """INT-011: Delete a Pet after Order creation and verify Order remains available."""

    print("\n========== INT-011: DELETE PET AFTER ORDER CREATION ==========")

    # Step 1: Generate unique Pet and Order IDs
    pet_id, order_id = get_available_ids(api_client)

    # Step 2: Create a Pet
    pet_payload = create_integration_pet_payload(
        pet_id=pet_id,
        name="DeletePetAfterOrder"
    )

    print(f"\nCreating Pet: ID={pet_id}, Name={pet_payload['name']}")

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    assert_status_code(
        pet_response,
        200,
        "Create supporting Pet",
        context={"pet_id": pet_id}
    )

    assert_equal(
        pet_response.json().get("id"),
        pet_id,
        "Pet ID",
        context={"pet_id": pet_id}
    )

    print("PASS: Pet created successfully")

    # Step 3: Create an Order linked to the Pet
    order_payload = create_integration_order_payload(
        order_id=order_id,
        pet_id=pet_id
    )

    print(f"\nCreating Order: ID={order_id}, Pet ID={pet_id}")

    order_response = api_client.post(
        "/store/order",
        json=order_payload
    )

    print(f"POST /store/order | Status Code: {order_response.status_code}")

    assert_status_code(
        order_response,
        200,
        "Create Order",
        context={"pet_id": pet_id, "order_id": order_id}
    )

    assert_equal(
        order_response.json().get("id"),
        order_id,
        "Order ID"
    )

    assert_equal(
        order_response.json().get("petId"),
        pet_id,
        "Order Pet ID"
    )

    print("PASS: Order created successfully")

    # Step 4: Delete the Pet
    print(f"\nDeleting Pet: ID={pet_id}")

    delete_pet_response = api_client.delete(f"/pet/{pet_id}")

    print(f"DELETE /pet/{pet_id} | Status Code: {delete_pet_response.status_code}")

    assert_status_code(
        delete_pet_response,
        200,
        "Delete Pet",
        context={"pet_id": pet_id}
    )

    print("PASS: Pet deleted successfully")

    # Step 5: Verify that the Pet is unavailable
    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"\nGET /pet/{pet_id} | Status Code: {get_pet_response.status_code}")

    assert_status_code(
        get_pet_response,
        404,
        "Verify deleted Pet is unavailable",
        context={"pet_id": pet_id}
    )

    print("PASS: Deleted Pet cannot be retrieved")

    # Step 6: Verify that the existing Order remains available
    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(
        f"\nGET /store/order/{order_id} | "
        f"Status Code: {get_order_response.status_code}"
    )

    assert_status_code(
        get_order_response,
        200,
        "Verify existing Order remains available",
        context={"order_id": order_id, "pet_id": pet_id}
    )

    retrieved_order = get_order_response.json()

    assert_equal(
        retrieved_order.get("id"),
        order_id,
        "Order ID"
    )

    assert_equal(
        retrieved_order.get("petId"),
        pet_id,
        "Order Pet ID"
    )

    print(
        f"PASS: Existing Order remains available | "
        f"Order ID={order_id}, Pet ID={pet_id}"
    )

    print("\nINT-011 PASSED")


from utils.assertions import assert_status_code, assert_equal


def test_pet_lifecycle_and_inventory_consistency(api_client):
    """INT-012: Verify Store inventory changes after Pet creation, update and deletion."""

    print("\n========== INT-012: PET LIFECYCLE AND INVENTORY CONSISTENCY ==========")

    # Step 1: Generate unique Pet ID
    pet_id, _ = get_available_ids(api_client)

    print(f"\nPet ID: {pet_id}")

    # Step 2: Retrieve initial Store inventory
    inventory_response = api_client.get("/store/inventory")

    print(
        f"\nGET /store/inventory | "
        f"Status Code: {inventory_response.status_code}"
    )

    assert_status_code(
        inventory_response,
        200,
        "Retrieve initial Store inventory"
    )

    initial_inventory = inventory_response.json()

    print(
        f"Initial Inventory | "
        f"Available={initial_inventory.get('available', 0)}, "
        f"Sold={initial_inventory.get('sold', 0)}"
    )

    # Step 3: Create a Pet with available status
    pet_payload = create_integration_pet_payload(
        pet_id=pet_id,
        name="InventoryTestPet"
    )

    print(f"\nCreating Pet: ID={pet_id}, Status=available")

    create_response = api_client.post(
        "/pet",
        json=pet_payload
    )

    print(f"POST /pet | Status Code: {create_response.status_code}")

    assert_status_code(
        create_response,
        200,
        "Create Pet",
        context={"pet_id": pet_id}
    )

    print("PASS: Pet created")

    # Step 4: Verify inventory after Pet creation
    created_inventory_response = api_client.get("/store/inventory")

    print(
        f"\nGET /store/inventory after creation | "
        f"Status Code: {created_inventory_response.status_code}"
    )

    assert_status_code(
        created_inventory_response,
        200,
        "Retrieve inventory after Pet creation",
        context={"pet_id": pet_id}
    )

    created_inventory = created_inventory_response.json()

    assert_equal(
        created_inventory.get("available", 0),
        initial_inventory.get("available", 0) + 1,
        "Available count after Pet creation",
        context={"pet_id": pet_id}
    )

    print("PASS: Available inventory increased by 1")

    # Step 5: Update Pet status from available to sold
    updated_pet_payload = {
        **pet_payload,
        "name": "InventoryTestPetUpdated",
        "status": "sold"
    }

    print(f"\nUpdating Pet: ID={pet_id}, Status=sold")

    update_response = api_client.put(
        "/pet",
        json=updated_pet_payload
    )

    print(f"PUT /pet | Status Code: {update_response.status_code}")

    assert_status_code(
        update_response,
        200,
        "Update Pet status",
        context={"pet_id": pet_id}
    )

    print("PASS: Pet status updated")

    # Step 6: Verify inventory after Pet update
    updated_inventory_response = api_client.get("/store/inventory")

    print(
        f"\nGET /store/inventory after update | "
        f"Status Code: {updated_inventory_response.status_code}"
    )

    assert_status_code(
        updated_inventory_response,
        200,
        "Retrieve inventory after Pet update",
        context={"pet_id": pet_id}
    )

    updated_inventory = updated_inventory_response.json()

    assert_equal(
        updated_inventory.get("available", 0),
        initial_inventory.get("available", 0),
        "Available count after Pet update",
        context={"pet_id": pet_id}
    )

    assert_equal(
        updated_inventory.get("sold", 0),
        initial_inventory.get("sold", 0) + 1,
        "Sold count after Pet update",
        context={"pet_id": pet_id}
    )

    print("PASS: Inventory reflects the updated Pet status")

    # Step 7: Delete the Pet
    print(f"\nDeleting Pet: ID={pet_id}")

    delete_response = api_client.delete(f"/pet/{pet_id}")

    print(f"DELETE /pet/{pet_id} | Status Code: {delete_response.status_code}")

    assert_status_code(
        delete_response,
        200,
        "Delete Pet",
        context={"pet_id": pet_id}
    )

    print("PASS: Pet deleted")

    # Step 8: Verify inventory after Pet deletion
    deleted_inventory_response = api_client.get("/store/inventory")

    print(
        f"\nGET /store/inventory after deletion | "
        f"Status Code: {deleted_inventory_response.status_code}"
    )

    assert_status_code(
        deleted_inventory_response,
        200,
        "Retrieve inventory after Pet deletion",
        context={"pet_id": pet_id}
    )

    deleted_inventory = deleted_inventory_response.json()

    assert_equal(
        deleted_inventory.get("sold", 0),
        initial_inventory.get("sold", 0),
        "Sold count after Pet deletion",
        context={"pet_id": pet_id}
    )

    print("PASS: Inventory reflects Pet deletion")

    print("\nINT-012 PASSED")


def test_multiple_independent_pet_order_workflows(api_client):
    """INT-013: Verify data isolation across multiple Pet and Order workflows."""

    print("\n========== INT-013: MULTIPLE INDEPENDENT WORKFLOWS ==========")

    # Step 1: Generate IDs for the first workflow
    pet_id_1, order_id_1 = get_available_ids(api_client)

    # Step 2: Generate IDs for the second workflow
    pet_id_2, order_id_2 = get_available_ids(api_client)

    print(f"\nWorkflow 1 | Pet ID={pet_id_1}, Order ID={order_id_1}")
    print(f"Workflow 2 | Pet ID={pet_id_2}, Order ID={order_id_2}")

    # Step 3: Create the first Pet
    pet_1_payload = create_integration_pet_payload(
        pet_id=pet_id_1,
        name="IndependentPetOne"
    )

    print("\nCreating Pet 1")

    pet_1_response = api_client.post(
        "/pet",
        json=pet_1_payload
    )

    print(f"POST /pet | Status Code: {pet_1_response.status_code}")

    assert_status_code(
        pet_1_response,
        200,
        "Create Pet 1",
        context={"pet_id": pet_id_1}
    )

    print("PASS: Pet 1 created")

    # Step 4: Create the second Pet
    pet_2_payload = create_integration_pet_payload(
        pet_id=pet_id_2,
        name="IndependentPetTwo"
    )

    print("\nCreating Pet 2")

    pet_2_response = api_client.post(
        "/pet",
        json=pet_2_payload
    )

    print(f"POST /pet | Status Code: {pet_2_response.status_code}")

    assert_status_code(
        pet_2_response,
        200,
        "Create Pet 2",
        context={"pet_id": pet_id_2}
    )

    print("PASS: Pet 2 created")

    # Step 5: Create an Order linked to Pet 1
    order_1_payload = create_integration_order_payload(
        order_id=order_id_1,
        pet_id=pet_id_1
    )

    print(f"\nCreating Order 1 for Pet ID={pet_id_1}")

    order_1_response = api_client.post(
        "/store/order",
        json=order_1_payload
    )

    print(f"POST /store/order | Status Code: {order_1_response.status_code}")

    assert_status_code(
        order_1_response,
        200,
        "Create Order 1",
        context={"order_id": order_id_1, "pet_id": pet_id_1}
    )

    print("PASS: Order 1 created")

    # Step 6: Create an Order linked to Pet 2
    order_2_payload = create_integration_order_payload(
        order_id=order_id_2,
        pet_id=pet_id_2
    )

    print(f"\nCreating Order 2 for Pet ID={pet_id_2}")

    order_2_response = api_client.post(
        "/store/order",
        json=order_2_payload
    )

    print(f"POST /store/order | Status Code: {order_2_response.status_code}")

    assert_status_code(
        order_2_response,
        200,
        "Create Order 2",
        context={"order_id": order_id_2, "pet_id": pet_id_2}
    )

    print("PASS: Order 2 created")

    # Step 7: Retrieve and verify Pet 1
    get_pet_1_response = api_client.get(f"/pet/{pet_id_1}")

    print(f"\nGET /pet/{pet_id_1} | Status Code: {get_pet_1_response.status_code}")

    assert_status_code(
        get_pet_1_response,
        200,
        "Retrieve Pet 1",
        context={"pet_id": pet_id_1}
    )

    assert_equal(
        get_pet_1_response.json().get("name"),
        "IndependentPetOne",
        "Pet 1 Name"
    )

    print("PASS: Pet 1 details verified")

    # Step 8: Retrieve and verify Pet 2
    get_pet_2_response = api_client.get(f"/pet/{pet_id_2}")

    print(f"\nGET /pet/{pet_id_2} | Status Code: {get_pet_2_response.status_code}")

    assert_status_code(
        get_pet_2_response,
        200,
        "Retrieve Pet 2",
        context={"pet_id": pet_id_2}
    )

    assert_equal(
        get_pet_2_response.json().get("name"),
        "IndependentPetTwo",
        "Pet 2 Name"
    )

    print("PASS: Pet 2 details verified")

    # Step 9: Retrieve and verify Order 1
    get_order_1_response = api_client.get(
        f"/store/order/{order_id_1}"
    )

    print(
        f"\nGET /store/order/{order_id_1} | "
        f"Status Code: {get_order_1_response.status_code}"
    )

    assert_status_code(
        get_order_1_response,
        200,
        "Retrieve Order 1",
        context={"order_id": order_id_1}
    )

    order_1 = get_order_1_response.json()

    assert_equal(order_1.get("id"), order_id_1, "Order 1 ID")
    assert_equal(order_1.get("petId"), pet_id_1, "Order 1 Pet ID")

    print("PASS: Order 1 is linked to Pet 1")

    # Step 10: Retrieve and verify Order 2
    get_order_2_response = api_client.get(
        f"/store/order/{order_id_2}"
    )

    print(
        f"\nGET /store/order/{order_id_2} | "
        f"Status Code: {get_order_2_response.status_code}"
    )

    assert_status_code(
        get_order_2_response,
        200,
        "Retrieve Order 2",
        context={"order_id": order_id_2}
    )

    order_2 = get_order_2_response.json()

    assert_equal(order_2.get("id"), order_id_2, "Order 2 ID")
    assert_equal(order_2.get("petId"), pet_id_2, "Order 2 Pet ID")

    print("PASS: Order 2 is linked to Pet 2")

    # Step 11: Verify that the two workflows remain independent
    assert order_1.get("petId") != order_2.get("petId"), (
        "DATA ISOLATION FAILED: Both Orders reference the same Pet"
    )

    print("\nPASS: Both workflows contain independent Pet and Order data")
    print("\nINT-013 PASSED")

def test_invalid_pet_creation_and_order_workflow(api_client):
    """INT-014: Verify Order workflow after invalid Pet creation."""

    print("\n========== INT-014: INVALID PET AND ORDER WORKFLOW ==========")

    failures = []

    def validate_status(response, expected, operation, context=None):
        """Validate response and collect failures without stopping execution."""

        try:
            assert_status_code(
                response,
                expected,
                operation,
                context=context
            )
            print(f"PASS: {operation}")
        except AssertionError as error:
            failures.append(str(error))
            print(f"FAIL: {operation}")
            print(f"Actual Status: {response.status_code}")

    # Step 1: Generate unique IDs
    pet_id, order_id = get_available_ids(api_client)

    print(f"\nCandidate Pet ID: {pet_id}")
    print(f"Order ID: {order_id}")

    # Step 2: Attempt Pet creation with missing ID
    invalid_pet_payload = {
        "category": {
            "id": 1,
            "name": "Dogs"
        },
        "name": "InvalidIntegrationPet",
        "photoUrls": [],
        "tags": [],
        "status": "available"
    }

    print("\nAttempting Pet creation with missing ID")

    pet_response = api_client.post(
        "/pet",
        json=invalid_pet_payload
    )

    print(f"POST /pet | Status Code: {pet_response.status_code}")

    validate_status(
        pet_response,
        400,
        "Reject Pet creation with missing ID",
        context={"candidate_pet_id": pet_id}
    )

    # Step 3: Verify candidate Pet ID does not exist
    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(
        f"\nGET /pet/{pet_id} | "
        f"Status Code: {get_pet_response.status_code}"
    )

    validate_status(
        get_pet_response,
        404,
        "Verify candidate Pet ID does not exist",
        context={"pet_id": pet_id}
    )

    # Step 4: Attempt Order creation using candidate Pet ID
    order_payload = create_integration_order_payload(
        order_id=order_id,
        pet_id=pet_id
    )

    print(
        f"\nCreating Order: ID={order_id}, "
        f"Pet ID={pet_id}"
    )

    order_response = api_client.post(
        "/store/order",
        json=order_payload
    )

    print(
        f"POST /store/order | "
        f"Status Code: {order_response.status_code}"
    )

    validate_status(
        order_response,
        (400, 404),
        "Reject Order using non-existing Pet ID",
        context={
            "pet_id": pet_id,
            "order_id": order_id
        }
    )

    # Step 5: Verify Order was not created
    get_order_response = api_client.get(
        f"/store/order/{order_id}"
    )

    print(
        f"\nGET /store/order/{order_id} | "
        f"Status Code: {get_order_response.status_code}"
    )

    validate_status(
        get_order_response,
        404,
        "Verify Order was not created",
        context={
            "pet_id": pet_id,
            "order_id": order_id
        }
    )

    # Step 6: Final test result
    print("\n========== INT-014 VALIDATION SUMMARY ==========")

    if failures:
        print(f"Failed validations: {len(failures)}")

        for index, failure in enumerate(failures, start=1):
            print(f"\nFailure {index}:\n{failure}")

        raise AssertionError(
            f"INT-014 FAILED: {len(failures)} validation(s) failed."
        )

    print("All validations passed")
    print("\nINT-014 PASSED")
