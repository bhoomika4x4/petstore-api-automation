
from test_data.pet_data import create_pet_payload
from test_data.store_data import create_order_payload


def create_integration_pet_payload(pet_id, name="IntegrationTestPet"):
    """Create pet data for Pet-Store integration testing."""

    return create_pet_payload(
        pet_id=pet_id,
        name=name
    )


def create_integration_order_payload(order_id, pet_id):
    """Create order data using the pet ID created during integration testing."""

    return create_order_payload(
        order_id=order_id,
        pet_id=pet_id,
        quantity=2,
        status="approved",
        complete=True
    )
