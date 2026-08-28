import os
import uuid

import pytest


COLLECTION = os.getenv("REQRES_COLLECTION", "products")
RECORDS = f"/api/collections/{COLLECTION}/records"


def _record_id(body):
    """Support common ReqRes record response shapes."""
    if isinstance(body, dict):
        if body.get("id") is not None:
            return body["id"]
        if isinstance(body.get("data"), dict) and body["data"].get("id") is not None:
            return body["data"]["id"]
    raise AssertionError(f"Could not find record id in response: {body}")


@pytest.mark.crud
@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("REQRES_API_KEY"),
    reason="Set REQRES_API_KEY to run persistent collection CRUD tests",
)
def test_create_read_update_delete_record(api_client):
    """True CRUD lifecycle against a persistent ReqRes collection."""
    unique_name = f"qa-automation-{uuid.uuid4().hex[:8]}"
    create_payload = {
        "data": {
            "name": unique_name,
            "price": 19.99,
            "category": "qa-test",
            "in_stock": True,
        }
    }

    # CREATE
    create = api_client.post(RECORDS, json=create_payload)
    assert create.status_code == 201, create.text
    created = create.json()
    record_id = _record_id(created)

    try:
        # READ
        read = api_client.get(f"{RECORDS}/{record_id}")
        assert read.status_code == 200, read.text
        read_body = read.json()
        read_record = read_body.get("data", read_body)
        assert read_record["name"] == unique_name

        # UPDATE
        update_payload = {
            "data": {
                "name": unique_name,
                "price": 29.99,
                "category": "qa-updated",
                "in_stock": False,
            }
        }
        update = api_client.put(f"{RECORDS}/{record_id}", json=update_payload)
        assert update.status_code == 200, update.text

        # READ AFTER UPDATE
        read_after_update = api_client.get(f"{RECORDS}/{record_id}")
        assert read_after_update.status_code == 200, read_after_update.text
        updated_record = read_after_update.json().get("data", read_after_update.json())
        assert updated_record["price"] == 29.99
        assert updated_record["category"] == "qa-updated"
        assert updated_record["in_stock"] is False

    finally:
        # DELETE even when an assertion above fails.
        delete = api_client.delete(f"{RECORDS}/{record_id}")
        assert delete.status_code == 204, delete.text

    # VERIFY DELETE
    deleted_read = api_client.get(f"{RECORDS}/{record_id}")
    assert deleted_read.status_code == 404
