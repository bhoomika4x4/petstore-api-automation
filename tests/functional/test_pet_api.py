from pathlib import Path
import pytest

from test_data.pet_data import (
    create_pet_payload,
    tag_search_pet_payload,
    update_pet_payload,
    delete_pet_payload
)


# ============================================================
# GET PET BY ID
# ============================================================

def test_get_pet_by_id(api_client):

    pet_id = 1

    response = api_client.get(f"/pet/{pet_id}")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == pet_id
    assert isinstance(data["name"], str)
    assert isinstance(data["photoUrls"], list)
    assert isinstance(data["tags"], list)
    assert data["status"] in ["available", "pending", "sold"]


def test_get_pet_with_non_existing_id(api_client):

    response = api_client.get("/pet/999999999")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404


def test_get_pet_with_alphabetic_id(api_client):

    response = api_client.get("/pet/abc")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400

    error_data = response.json()

    assert error_data["code"] == 400
    assert "message" in error_data


def test_get_pet_with_zero_id(api_client):

    response = api_client.get("/pet/0")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404


def test_get_pet_with_negative_id(api_client):

    response = api_client.get("/pet/-1")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    # Negative IDs should ideally be rejected.
    # Current API behaviour observed: 200.
    assert response.status_code == 404


def test_get_pet_with_max_int64_id(api_client):

    pet_id = 9223372036854775807

    response = api_client.get(f"/pet/{pet_id}")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404


def test_get_pet_with_exceeding_int64_id(api_client):

    pet_id = 9223372036854775808

    response = api_client.get(f"/pet/{pet_id}")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400

    error_data = response.json()

    assert error_data["code"] == 400
    assert "message" in error_data


def test_get_pet_without_id(api_client):

    response = api_client.get("/pet/")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 405


# ============================================================
# GET PETS BY STATUS
# ============================================================

def test_get_pets_by_available_status(api_client):

    response = api_client.get(
        "/pet/findByStatus",
        params={"status": "available"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    for pet in data:
        assert pet["status"] == "available"


def test_get_pets_by_pending_status(api_client):

    response = api_client.get(
        "/pet/findByStatus",
        params={"status": "pending"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    for pet in data:
        assert pet["status"] == "pending"


def test_get_pets_by_sold_status(api_client):

    response = api_client.get(
        "/pet/findByStatus",
        params={"status": "sold"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    for pet in data:
        assert pet["status"] == "sold"


def test_get_pets_by_invalid_status(api_client):

    response = api_client.get(
        "/pet/findByStatus",
        params={"status": "invalid"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400

    error_data = response.json()

    assert error_data["code"] == 400
    assert "message" in error_data


def test_get_pets_without_status(api_client):

    response = api_client.get("/pet/findByStatus")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400




# ============================================================
# POST PET
# ============================================================

def test_create_pet_and_verify(api_client):
    """Verify pet creation with valid details and retrieve the created pet."""

    pet_data = create_pet_payload()

    # Create pet
    post_response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("POST Status Code:", post_response.status_code)
    print("POST Response:", post_response.text)

    assert post_response.status_code == 200

    created_pet = post_response.json()

    assert created_pet["id"] == pet_data["id"]
    assert created_pet["name"] == pet_data["name"]

    # Retrieve created pet
    pet_id = created_pet["id"]

    get_response = api_client.get(f"/pet/{pet_id}")

    print("GET Status Code:", get_response.status_code)
    print("GET Response:", get_response.text)

    assert get_response.status_code == 200

    retrieved_pet = get_response.json()

    assert retrieved_pet["id"] == pet_data["id"]
    assert retrieved_pet["name"] == pet_data["name"]
    assert retrieved_pet["category"] == pet_data["category"]
    assert retrieved_pet["photoUrls"] == pet_data["photoUrls"]
    assert retrieved_pet["tags"] == pet_data["tags"]
    assert retrieved_pet["status"] == pet_data["status"]


def test_create_pet_with_unsupported_status(api_client):
    """Verify that unsupported pet status is rejected."""

    pet_data = create_pet_payload()
    pet_data["status"] = "invalid_status"

    response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_create_pet_with_invalid_id_type(api_client):
    """Verify pet creation with an invalid ID type."""

    pet_data = create_pet_payload()
    pet_data["id"] = "invalid_id"

    response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400

    error_data = response.json()

    assert error_data["code"] == 400
    assert "message" in error_data


def test_create_pet_with_empty_request_body(api_client):
    """Verify that an empty request body is rejected."""

    response = api_client.post(
        "/pet",
        json={}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_create_pet_without_id(api_client):
    """Verify pet creation without the required ID."""

    pet_data = create_pet_payload()
    pet_data.pop("id")

    response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_create_pet_without_name(api_client):
    """Verify pet creation without a name."""

    pet_data = create_pet_payload()
    pet_data.pop("name")

    response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200


def test_create_pet_with_null_id(api_client):
    """Verify pet creation with a null ID."""

    pet_data = create_pet_payload()
    pet_data["id"] = None

    response = api_client.post(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_create_pet_with_duplicate_id(api_client):
    """Verify duplicate ID rejection and preservation of original pet data."""

    pet_id = 123456789

    # Create original pet
    original_pet = create_pet_payload()
    original_pet["id"] = pet_id
    original_pet["name"] = "OriginalPet"

    first_response = api_client.post(
        "/pet",
        json=original_pet
    )

    print("First POST Status:", first_response.status_code)
    print("First POST Response:", first_response.text)

    assert first_response.status_code == 200

    # Attempt to create another pet using the same ID
    duplicate_pet = create_pet_payload()
    duplicate_pet["id"] = pet_id
    duplicate_pet["name"] = "DuplicatePet"

    duplicate_response = api_client.post(
        "/pet",
        json=duplicate_pet
    )

    print("Duplicate POST Status:", duplicate_response.status_code)
    print("Duplicate POST Response:", duplicate_response.text)

    # Retrieve pet to verify original data is preserved
    get_response = api_client.get(f"/pet/{pet_id}")

    print("GET Status:", get_response.status_code)
    print("GET Response:", get_response.text)

    assert get_response.status_code == 200

    retrieved_pet = get_response.json()

    # Verify duplicate request is rejected
    assert duplicate_response.status_code == 400

    # Verify original record is not overwritten
    assert retrieved_pet["name"] == "OriginalPet"

  


# ============================================================
# GET PETS BY TAGS
# ============================================================

def test_get_pets_by_existing_tag(api_client):

    pet_data = tag_search_pet_payload()

    # Create pet with known tag
    post_response = api_client.post(
        "/pet",
        json=pet_data
    )

    assert post_response.status_code == 200

    # Search using existing tag
    response = api_client.get(
        "/pet/findByTags",
        params={"tags": "tagsearchtest"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    matching_pet = next(
        (pet for pet in data if pet["id"] == pet_data["id"]),
        None
    )

    assert matching_pet is not None
    assert matching_pet["name"] == pet_data["name"]


def test_get_pets_by_multiple_tags(api_client):

    pet_data = tag_search_pet_payload()

    # Create test pet independently
    post_response = api_client.post(
        "/pet",
        json=pet_data
    )

    assert post_response.status_code == 200

    response = api_client.get(
        "/pet/findByTags",
        params=[
            ("tags", "tagsearchtest"),
            ("tags", "another_tag")
        ]
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    pet_ids = [pet["id"] for pet in data]

    assert pet_data["id"] in pet_ids


def test_get_pets_by_non_existing_tag(api_client):

    response = api_client.get(
        "/pet/findByTags",
        params={"tags": "nonexistenttag123"}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert data == []


def test_get_pets_without_tags(api_client):

    response = api_client.get("/pet/findByTags")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


# ============================================================
# PUT PET
# ============================================================

def test_update_pet_and_verify(api_client):

    pet_data = create_pet_payload(
        pet_id=123456793,
        name="PetBeforeUpdate"
    )

    # Create pet before updating
    post_response = api_client.post(
        "/pet",
        json=pet_data
    )

    assert post_response.status_code == 200

    # Prepare updated details
    updated_pet = update_pet_payload(
        pet_id=pet_data["id"]
    )

    # Update pet
    put_response = api_client.put(
        "/pet",
        json=updated_pet
    )

    print("PUT Status Code:", put_response.status_code)
    print("PUT Response:", put_response.text)

    assert put_response.status_code == 200

    updated_data = put_response.json()

    assert updated_data["id"] == updated_pet["id"]
    assert updated_data["name"] == updated_pet["name"]
    assert updated_data["status"] == updated_pet["status"]

    # Retrieve updated pet
    get_response = api_client.get(
        f"/pet/{updated_pet['id']}"
    )

    print("GET Status Code:", get_response.status_code)
    print("GET Response:", get_response.text)

    assert get_response.status_code == 200

    retrieved_pet = get_response.json()

    assert retrieved_pet["id"] == updated_pet["id"]
    assert retrieved_pet["name"] == updated_pet["name"]
    assert retrieved_pet["photoUrls"] == updated_pet["photoUrls"]
    assert retrieved_pet["tags"] == updated_pet["tags"]
    assert retrieved_pet["status"] == updated_pet["status"]


def test_update_non_existing_pet(api_client):

    pet_data = create_pet_payload(
        pet_id=987654321,
        name="NonExistingPet"
    )

    response = api_client.put(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404
    assert response.text == "Pet not found"


def test_update_pet_with_invalid_id(api_client):

    pet_data = {
        "id": "invalid_id",
        "name": "InvalidPet",
        "photoUrls": [],
        "tags": [],
        "status": "available"
    }

    response = api_client.put(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400


def test_update_pet_without_id(api_client):

    pet_data = {
        "name": "PetWithoutID",
        "photoUrls": [],
        "tags": [],
        "status": "available"
    }

    response = api_client.put(
        "/pet",
        json=pet_data
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 500


def test_update_pet_with_empty_request_body(api_client):

    response = api_client.put(
        "/pet",
        json={}
    )

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 500


# ============================================================
# DELETE PET
# ============================================================

def test_delete_pet_and_verify(api_client):

    pet_data = delete_pet_payload()

    # Create pet before deletion
    post_response = api_client.post(
        "/pet",
        json=pet_data
    )

    assert post_response.status_code == 200

    pet_id = pet_data["id"]

    # Delete pet
    delete_response = api_client.delete(
        f"/pet/{pet_id}"
    )

    print("DELETE Status Code:", delete_response.status_code)
    print("DELETE Response:", delete_response.text)

    assert delete_response.status_code == 200

    # Verify pet no longer exists
    get_response = api_client.get(
        f"/pet/{pet_id}"
    )

    print("GET Status Code:", get_response.status_code)
    print("GET Response:", get_response.text)

    assert get_response.status_code == 404


def test_delete_non_existing_pet(api_client):

    pet_id = 987654321

    response = api_client.delete(f"/pet/{pet_id}")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 404
    assert response.text == "Pet deleted"


def test_delete_pet_with_zero_id(api_client):

    response = api_client.delete("/pet/0")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400
    assert response.text == "Pet deleted"


def test_delete_pet_with_negative_id(api_client):

    response = api_client.delete("/pet/-1")

    print("Status Code:", response.status_code)
    print("Response Body:", response.text)

    assert response.status_code == 400
    assert response.text == "Pet deleted"



# Image upload test data
IMAGE_PATH = Path(__file__).resolve().parents[2] / "images" / "pet_image1.jpg"
UPLOAD_PET_ID = 123456899


def test_upload_valid_pet_image(api_client):
    """Verify successful upload of a valid image."""

    assert IMAGE_PATH.exists(), f"Image file not found: {IMAGE_PATH}"
    assert IMAGE_PATH.stat().st_size > 0, "Image file is empty."
    assert IMAGE_PATH.suffix.lower() in [".jpg", ".jpeg", ".png"]

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            f"/pet/{UPLOAD_PET_ID}/uploadImage",
            files={"file": ("pet_image1.jpg", image, "image/jpeg")}
        )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == UPLOAD_PET_ID
    assert response_data["name"] == "ImageUploadTestPet"
    assert isinstance(response_data["photoUrls"], list)
    assert len(response_data["photoUrls"]) > 0
    assert all(
        isinstance(url, str) and url.strip()
        for url in response_data["photoUrls"]
    )


def test_upload_image_with_invalid_pet_id(api_client):
    """Verify image upload with an invalid Pet ID."""

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            "/pet/invalid/uploadImage",
            files={"file": ("pet_image1.jpg", image, "image/jpeg")}
        )

    assert response.status_code in [400, 404]


def test_upload_image_for_non_existing_pet(api_client):
    """Verify image upload for a Pet ID that does not exist."""

    non_existing_pet_id = 999999999

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            f"/pet/{non_existing_pet_id}/uploadImage",
            files={"file": ("pet_image1.jpg", image, "image/jpeg")}
        )

    assert response.status_code == 404


def test_upload_image_without_file(api_client):
    """Verify upload request without selecting a file."""

    response = api_client.upload_file(
        f"/pet/{UPLOAD_PET_ID}/uploadImage",
        files={}
    )

    assert response.status_code in [400, 404]


def test_upload_non_image_file(api_client, tmp_path):
    """Verify upload behaviour for a non-image file."""

    text_file = tmp_path / "test_file.txt"
    text_file.write_text("This is a test text file.", encoding="utf-8")

    with open(text_file, "rb") as file:
        response = api_client.upload_file(
            f"/pet/{UPLOAD_PET_ID}/uploadImage",
            files={"file": ("test_file.txt", file, "text/plain")}
        )

    assert response.status_code in [400, 415]



# ============================================================
# PET IMAGE UPLOAD TESTS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

IMAGE_PATH = PROJECT_ROOT / "images" / "pet_image1.jpg"
TEXT_FILE_PATH = PROJECT_ROOT / "images" / "test_file.txt"

UPLOAD_PET_ID = 123456899


def test_upload_valid_pet_image(api_client):
    """Verify successful upload of a valid image."""

    assert IMAGE_PATH.exists()
    assert IMAGE_PATH.stat().st_size > 0

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            f"/pet/{UPLOAD_PET_ID}/uploadImage",
            file=image
        )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["id"] == UPLOAD_PET_ID
    assert response_data["name"] == "ImageUploadTestPet"
    assert isinstance(response_data["photoUrls"], list)
    assert len(response_data["photoUrls"]) > 0


def test_upload_image_with_invalid_pet_id(api_client):
    """Verify upload using an invalid Pet ID."""

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            "/pet/invalid/uploadImage",
            file=image
        )

    assert response.status_code in [400, 404]


def test_upload_image_for_non_existing_pet(api_client):
    """Verify upload for a non-existing pet."""

    non_existing_pet_id = 999999999

    with open(IMAGE_PATH, "rb") as image:
        response = api_client.upload_file(
            f"/pet/{non_existing_pet_id}/uploadImage",
            file=image
        )

    assert response.status_code == 404


def test_upload_image_without_file(api_client):
    """Verify upload request without a file."""

    response = api_client.upload_file(
        f"/pet/{UPLOAD_PET_ID}/uploadImage"
    )

    assert response.status_code == 400


def test_upload_non_image_file(api_client):
    """Verify that non-image files are rejected."""

    with open(TEXT_FILE_PATH, "rb") as file:
        response = api_client.upload_file(
            f"/pet/{UPLOAD_PET_ID}/uploadImage",
            file=file
        )

    assert response.status_code in [400, 415]
