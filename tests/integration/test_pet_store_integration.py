import json

from test_data.integration_data import (
    create_integration_pet_payload,
    create_integration_order_payload,
)
from test_data.pet_data import update_pet_payload
from utils.id_generator import get_available_ids


def print_json(label, data):
    """Print API request or response data in readable JSON format."""

    print(f"\n{label}:")
    print(json.dumps(data, indent=4))


def test_create_pet_and_place_order(api_client):
    """
    INT-001: Create a pet, retrieve it, place an order
    using the created Pet ID, and verify the order.
    """

    print("\n========== INT-001: Pet to Store Integration ==========")

    # Step 1: Generate available IDs
    pet_id, order_id = get_available_ids(api_client)

    print(f"\nGenerated Pet ID: {pet_id}")
    print(f"Generated Order ID: {order_id}")

    # Step 2: Create a pet
    print("\nStep 1: Creating Pet")

    pet_payload = create_integration_pet_payload(pet_id=pet_id)
    print_json("Pet Request Payload", pet_payload)

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"Pet Creation Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200, (
        f"Pet creation failed: {pet_response.status_code}, "
        f"Response: {pet_response.text}"
    )

    print_json("Pet Creation Response", pet_response.json())
    print("PASS: Pet created successfully")

    # Step 3: Retrieve and verify the pet
    print("\nStep 2: Retrieving Pet")

    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"Pet Retrieval Status Code: {get_pet_response.status_code}")

    assert get_pet_response.status_code == 200

    pet_data = get_pet_response.json()

    print_json("Retrieved Pet Details", pet_data)

    assert pet_data["id"] == pet_id
    assert pet_data["name"] == pet_payload["name"]

    print("PASS: Pet details verified")

    # Step 4: Create an order using the retrieved Pet ID
    print("\nStep 3: Creating Order")

    order_payload = create_integration_order_payload(
        order_id=order_id, pet_id=pet_data["id"]
    )

    print_json("Order Request Payload", order_payload)

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"Order Creation Status Code: {order_response.status_code}")

    assert order_response.status_code == 200, (
        f"Order creation failed: {order_response.status_code}, "
        f"Response: {order_response.text}"
    )

    print_json("Order Creation Response", order_response.json())
    print("PASS: Order created successfully")

    # Step 5: Retrieve and verify the order
    print("\nStep 4: Retrieving Order")

    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(f"Order Retrieval Status Code: {get_order_response.status_code}")

    assert get_order_response.status_code == 200

    order_data = get_order_response.json()

    print_json("Retrieved Order Details", order_data)

    # Step 6: Validate order details
    assert order_data["id"] == order_id
    assert order_data["petId"] == pet_id
    assert order_data["quantity"] == order_payload["quantity"]
    assert order_data["status"] == order_payload["status"]
    assert order_data["complete"] == order_payload["complete"]

    print("PASS: Order ID verified")
    print("PASS: Pet ID mapping verified")
    print("PASS: Order quantity verified")
    print("PASS: Order status verified")
    print("PASS: Order completion status verified")

    print("\n========== INT-001 COMPLETED SUCCESSFULLY ==========")


def test_update_pet_and_place_order(api_client):
    """
    INT-002: Create a pet, update its details, retrieve the updated pet,
    and place an order using the updated pet ID.
    """

    print("\n========== INT-002: Updated Pet to Store Integration ==========")

    # Step 1: Generate available IDs
    pet_id, order_id = get_available_ids(api_client)

    print(f"\nGenerated Pet ID: {pet_id}")
    print(f"Generated Order ID: {order_id}")

    # Step 2: Create a pet
    print("\nStep 1: Creating Pet")

    pet_payload = create_integration_pet_payload(pet_id=pet_id)
    print_json("Pet Request Payload", pet_payload)

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"Pet Creation Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200, (
        f"Pet creation failed: {pet_response.status_code}, "
        f"Response: {pet_response.text}"
    )

    print_json("Pet Creation Response", pet_response.json())
    print("PASS: Pet created successfully")

    # Step 3: Update the created pet
    print("\nStep 2: Updating Pet")

    updated_pet_payload = update_pet_payload(pet_id=pet_id)
    print_json("Pet Update Request Payload", updated_pet_payload)

    update_response = api_client.put("/pet", json=updated_pet_payload)

    print(f"Pet Update Status Code: {update_response.status_code}")

    assert update_response.status_code == 200, (
        f"Pet update failed: {update_response.status_code}, "
        f"Response: {update_response.text}"
    )

    print_json("Pet Update Response", update_response.json())
    print("PASS: Pet updated successfully")

    # Step 4: Retrieve and verify the updated pet
    print("\nStep 3: Retrieving Updated Pet")

    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"Pet Retrieval Status Code: {get_pet_response.status_code}")

    assert get_pet_response.status_code == 200

    pet_data = get_pet_response.json()

    print_json("Retrieved Updated Pet Details", pet_data)

    assert pet_data["id"] == pet_id
    assert pet_data["name"] == updated_pet_payload["name"]
    assert pet_data["status"] == updated_pet_payload["status"]

    print("PASS: Updated Pet ID verified")
    print("PASS: Updated Pet name verified")
    print("PASS: Updated Pet status verified")

    # Step 5: Create an order using the updated Pet ID
    print("\nStep 4: Creating Order")

    order_payload = create_integration_order_payload(
        order_id=order_id, pet_id=pet_data["id"]
    )

    print_json("Order Request Payload", order_payload)

    order_response = api_client.post("/store/order", json=order_payload)

    print(f"Order Creation Status Code: {order_response.status_code}")

    assert order_response.status_code == 200, (
        f"Order creation failed: {order_response.status_code}, "
        f"Response: {order_response.text}"
    )

    print_json("Order Creation Response", order_response.json())
    print("PASS: Order created successfully")

    # Step 6: Retrieve and verify the order
    print("\nStep 5: Retrieving Order")

    get_order_response = api_client.get(f"/store/order/{order_id}")

    print(f"Order Retrieval Status Code: {get_order_response.status_code}")

    assert get_order_response.status_code == 200

    order_data = get_order_response.json()

    print_json("Retrieved Order Details", order_data)

    # Step 7: Validate order details
    assert order_data["id"] == order_id
    assert order_data["petId"] == pet_id
    assert order_data["quantity"] == order_payload["quantity"]
    assert order_data["status"] == order_payload["status"]
    assert order_data["complete"] == order_payload["complete"]

    print("PASS: Order ID verified")
    print("PASS: Pet ID mapping verified")
    print("PASS: Order quantity verified")
    print("PASS: Order status verified")
    print("PASS: Order completion status verified")

    print("\n========== INT-002 COMPLETED SUCCESSFULLY ==========")


def test_update_pet_status_and_search(api_client):
    """
    INT-003: Create a pet, update its status,
    and verify it appears in the status search results.
    """

    print("\n========== INT-003: Pet Status Update and Search ==========")

    # Step 1: Generate an available Pet ID
    pet_id, _ = get_available_ids(api_client)

    print(f"\nGenerated Pet ID: {pet_id}")

    # Step 2: Create a pet
    print("\nStep 1: Creating Pet")

    pet_payload = create_integration_pet_payload(pet_id=pet_id)

    print_json("Pet Request Payload", pet_payload)

    pet_response = api_client.post("/pet", json=pet_payload)

    print(f"Pet Creation Status Code: {pet_response.status_code}")

    assert pet_response.status_code == 200, (
        f"Pet creation failed: {pet_response.status_code}, "
        f"Response: {pet_response.text}"
    )

    print_json("Pet Creation Response", pet_response.json())
    print("PASS: Pet created successfully with available status")

    # Step 3: Update the pet status
    print("\nStep 2: Updating Pet Status")

    updated_pet_payload = update_pet_payload(pet_id=pet_id)

    print_json("Pet Update Request Payload", updated_pet_payload)

    update_response = api_client.put("/pet", json=updated_pet_payload)

    print(f"Pet Update Status Code: {update_response.status_code}")

    assert update_response.status_code == 200, (
        f"Pet update failed: {update_response.status_code}, "
        f"Response: {update_response.text}"
    )

    print_json("Pet Update Response", update_response.json())
    print("PASS: Pet status updated successfully")

    # Step 4: Verify the updated pet status
    print("\nStep 3: Retrieving Updated Pet")

    get_pet_response = api_client.get(f"/pet/{pet_id}")

    print(f"Pet Retrieval Status Code: {get_pet_response.status_code}")

    assert get_pet_response.status_code == 200

    pet_data = get_pet_response.json()

    print_json("Retrieved Pet Details", pet_data)

    assert pet_data["id"] == pet_id
    assert pet_data["status"] == "sold"

    print("PASS: Pet status verified as sold")

    # Step 5: Search pets by updated status
    print("\nStep 4: Searching Pets by Sold Status")

    search_response = api_client.get("/pet/findByStatus", params={"status": "sold"})

    print(f"Pet Search Status Code: {search_response.status_code}")

    assert search_response.status_code == 200, (
        f"Pet search failed: {search_response.status_code}, "
        f"Response: {search_response.text}"
    )

    search_results = search_response.json()

    print_json("Pet Search Results", search_results)

    # Step 6: Verify the updated pet appears in search results
    matching_pets = [pet for pet in search_results if pet["id"] == pet_id]

    assert matching_pets, f"Pet ID {pet_id} was not found in sold status search results"

    assert matching_pets[0]["status"] == "sold"

    print(f"PASS: Pet ID {pet_id} found in sold status search")
    print("PASS: Pet status matches the search criteria")

    print("\n========== INT-003 COMPLETED SUCCESSFULLY ==========")


def test_multiple_pets_and_search_by_status(api_client):
    """INT-004: Create multiple pets and verify status-based search."""

    statuses = ["available", "pending", "sold"]
    created_pets = []

    print("\n========== INT-004: MULTIPLE PETS AND STATUS SEARCH ==========")

    # Step 1: Create three Pets with different statuses
    for status in statuses:
        pet_id, _ = get_available_ids(api_client)

        payload = create_integration_pet_payload(
            pet_id=pet_id, name=f"IntegrationPet_{status}"
        )
        payload["status"] = status

        print(f"\nCreating Pet: ID={pet_id}, Status={status}")

        response = api_client.post("/pet", json=payload)

        print(f"POST /pet | Status Code: {response.status_code}")

        assert response.status_code == 200

        response_data = response.json()

        print(
            f"Response: ID={response_data.get('id')}, "
            f"Status={response_data.get('status')}"
        )

        assert response_data["id"] == pet_id
        assert response_data["status"] == status

        created_pets.append({"id": pet_id, "status": status})

        print("PASS: Pet created successfully")

    # Step 2: Retrieve each Pet and verify its details
    for pet in created_pets:
        pet_id = pet["id"]
        expected_status = pet["status"]

        response = api_client.get(f"/pet/{pet_id}")

        print(f"\nGET /pet/{pet_id} | Status Code: {response.status_code}")

        assert response.status_code == 200

        response_data = response.json()

        print(
            f"Retrieved: ID={response_data.get('id')}, "
            f"Status={response_data.get('status')}"
        )

        assert response_data["id"] == pet_id
        assert response_data["status"] == expected_status

        print("PASS: Pet details verified")

    # Step 3: Search Pets by each status and verify using Pet ID
    for status in statuses:

        response = api_client.get("/pet/findByStatus", params={"status": status})

        print(f"\nSearching Pets: Status={status}")
        print(f"GET /pet/findByStatus | Status Code: {response.status_code}")

        assert response.status_code == 200

        search_results = response.json()

        expected_pet = next(pet for pet in created_pets if pet["status"] == status)

        matching_pet = next(
            (pet for pet in search_results if pet.get("id") == expected_pet["id"]), None
        )

        assert (
            matching_pet is not None
        ), f"Pet ID {expected_pet['id']} not found in {status} search"

        print(f"Found: ID={matching_pet['id']}, " f"Status={matching_pet['status']}")

        assert matching_pet["status"] == status

        print(f"PASS: Search verified for status '{status}'")

    print("\nINT-004 PASSED")
