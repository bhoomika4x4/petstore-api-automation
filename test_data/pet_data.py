
def create_pet_payload(pet_id=123456789, name="AutomationTestPet"):
    """Return a valid pet creation payload."""

    return {
        "id": pet_id,
        "category": {
            "id": 1,
            "name": "Dogs"
        },
        "name": name,
        "photoUrls": [
            "https://example.com/dog.jpg"
        ],
        "tags": [
            {
                "id": 1,
                "name": "automation"
            }
        ],
        "status": "available"
    }


def tag_search_pet_payload():
    """Return a pet payload for tag-search testing."""

    return {
        "id": 123456792,
        "name": "TagSearchTestPet",
        "photoUrls": [],
        "tags": [
            {
                "id": 1,
                "name": "tagsearchtest"
            }
        ],
        "status": "available"
    }


def update_pet_payload(pet_id=123456793):
    """Return updated pet details."""

    return {
        "id": pet_id,
        "name": "PetAfterUpdate",
        "photoUrls": [
            "https://example.com/updated.jpg"
        ],
        "tags": [
            {
                "id": 2,
                "name": "updated"
            }
        ],
        "status": "sold"
    }


def delete_pet_payload(pet_id=123456794):
    """Return a pet payload for deletion testing."""

    return {
        "id": pet_id,
        "name": "PetToDelete",
        "photoUrls": [],
        "tags": [],
        "status": "available"
    }
