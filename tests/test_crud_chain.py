def _register_and_login(client, email: str) -> dict:
    client.post(
        "/api/v1/auth/register",
        json={"name": "User", "email": email, "password": "password123"},
    )
    login = client.post(
        "/api/v1/auth/login", data={"username": email, "password": "password123"}
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_home_room_appliance_chain(client, auth_headers):
    home = client.post(
        "/api/v1/homes", json={"name": "My House", "address": "123 Main St"}, headers=auth_headers
    ).json()

    room = client.post(
        f"/api/v1/homes/{home['id']}/rooms", json={"name": "Kitchen"}, headers=auth_headers
    ).json()

    appliance = client.post(
        f"/api/v1/rooms/{room['id']}/appliances",
        json={"name": "Fridge", "brand": "LG"},
        headers=auth_headers,
    ).json()
    assert appliance["room_id"] == room["id"]

    listed = client.get(
        f"/api/v1/rooms/{room['id']}/appliances", headers=auth_headers
    ).json()
    assert len(listed) == 1
    assert listed[0]["id"] == appliance["id"]


def test_cascade_delete_home_removes_children(client, auth_headers):
    home = client.post(
        "/api/v1/homes", json={"name": "My House", "address": "123 Main St"}, headers=auth_headers
    ).json()
    room = client.post(
        f"/api/v1/homes/{home['id']}/rooms", json={"name": "Kitchen"}, headers=auth_headers
    ).json()
    appliance = client.post(
        f"/api/v1/rooms/{room['id']}/appliances", json={"name": "Fridge"}, headers=auth_headers
    ).json()

    delete_response = client.delete(f"/api/v1/homes/{home['id']}", headers=auth_headers)
    assert delete_response.status_code == 204

    assert client.get(f"/api/v1/rooms/{room['id']}", headers=auth_headers).status_code == 404
    assert (
        client.get(f"/api/v1/appliances/{appliance['id']}", headers=auth_headers).status_code
        == 404
    )


def test_cross_user_isolation(client, auth_headers):
    home = client.post(
        "/api/v1/homes", json={"name": "My House", "address": "123 Main St"}, headers=auth_headers
    ).json()

    other_headers = _register_and_login(client, "other@example.com")
    response = client.get(f"/api/v1/homes/{home['id']}", headers=other_headers)
    assert response.status_code == 404
