import pytest


USERS = "/api/users"
LOGIN = "/api/login"
REGISTER = "/api/register"


@pytest.mark.legacy
@pytest.mark.parametrize("user_id", ["2ohk", "999999"])
def test_get_invalid_user_returns_404_without_error_message(api_client, api_key, user_id):
    response = api_client.get(f"{USERS}/{user_id}")

    assert response.status_code == 404
    # Exploratory finding: the observed response had no useful error message.
    assert response.text in ("", "{}")


@pytest.mark.legacy
def test_get_existing_user_returns_expected_structure(api_client, api_key):
    response = api_client.get(f"{USERS}/2")

    assert response.status_code == 200
    body = response.json()
    user = body["data"]

    assert user["id"] == 2
    assert user["email"]
    assert user["first_name"]
    assert user["last_name"]
    assert user["avatar"]


@pytest.mark.legacy
def test_list_users_returns_pagination_and_user_fields(api_client, api_key):
    response = api_client.get(USERS)

    assert response.status_code == 200
    body = response.json()

    assert isinstance(body["data"], list)
    assert body["page"] >= 1
    assert body["per_page"] > 0
    assert body["total"] >= len(body["data"])
    assert body["total_pages"] >= 1

    for user in body["data"]:
        assert {"id", "email", "first_name", "last_name", "avatar"} <= user.keys()


@pytest.mark.legacy
def test_login_with_known_fixture_user_returns_token(api_client, api_key):
    payload = {
        "email": "eve.holt@reqres.in",
        "password": "cityslicka",
    }

    response = api_client.post(LOGIN, json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["token"]


@pytest.mark.legacy
def test_login_with_unknown_user_returns_400_and_error(api_client, api_key):
    payload = {
        "email": "eve.holts.in",
        "password": "cityslicka",
    }

    response = api_client.post(LOGIN, json=payload)

    assert response.status_code == 400
    assert response.json()["error"] == "user not found"


@pytest.mark.legacy
def test_register_with_undefined_user_returns_400(api_client, api_key):
    payload = {
        "email": "eve.holt@reqres.sana",
        "password": "sananaa",
    }

    response = api_client.post(REGISTER, json=payload)

    assert response.status_code == 400
    assert "Only defined users succeed registration" in response.json()["error"]


@pytest.mark.legacy
def test_update_user_returns_200_but_is_explicitly_read_only_demo(api_client, api_key):
    payload = {
        "name": "morpheus",
        "job": "zion snaa",
    }

    response = api_client.put(f"{USERS}/2", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == payload["name"]
    assert body["job"] == payload["job"]
    assert body["_meta"]["context"] == "legacy_success"
    assert "read-only demo endpoint" in body["_meta"]["message"]


@pytest.mark.legacy
def test_delete_existing_user_returns_204(api_client, api_key):
    response = api_client.delete(f"{USERS}/2")

    assert response.status_code == 204
    assert response.text == ""


@pytest.mark.legacy
def test_delete_invalid_user_currently_returns_204(api_client, api_key):
    """Documents the observed behaviour rather than hiding it as a test failure."""
    response = api_client.delete(f"{USERS}/1122677aa")

    assert response.status_code == 204
    assert response.text == ""
