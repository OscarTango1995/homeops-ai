import struct
import zlib

from app.ai.extraction.vision import ApplianceIdentification


def _make_png(width: int = 4, height: int = 4) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    raw = b"".join(b"\x00" + bytes((200, 200, 200)) * width for _ in range(height))
    idat = chunk(b"IDAT", zlib.compress(raw))
    iend = chunk(b"IEND", b"")
    return sig + ihdr + idat + iend


def _room_id(client, auth_headers) -> str:
    home = client.post(
        "/api/v1/homes", json={"name": "Home", "address": "1 St"}, headers=auth_headers
    ).json()
    room = client.post(
        f"/api/v1/homes/{home['id']}/rooms", json={"name": "Kitchen"}, headers=auth_headers
    ).json()
    return room["id"]


def test_identify_creates_appliance(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.appliance_ai_service.identify_appliance_from_image",
        lambda image_bytes, mime_type: ApplianceIdentification(
            name="Refrigerator", brand="Samsung", model="RF28", serial_number="SN123"
        ),
    )
    room_id = _room_id(client, auth_headers)

    response = client.post(
        f"/api/v1/rooms/{room_id}/appliances/identify",
        headers=auth_headers,
        files={"photo": ("test.png", _make_png(), "image/png")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Refrigerator"
    assert body["brand"] == "Samsung"
    assert body["room_id"] == room_id


def test_identify_rejects_wrong_content_type(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.appliance_ai_service.identify_appliance_from_image",
        lambda image_bytes, mime_type: ApplianceIdentification(name="X"),
    )
    room_id = _room_id(client, auth_headers)

    response = client.post(
        f"/api/v1/rooms/{room_id}/appliances/identify",
        headers=auth_headers,
        files={"photo": ("test.png", b"not actually a png", "image/png")},
    )
    assert response.status_code == 415


def test_identify_404_for_unowned_room(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.appliance_ai_service.identify_appliance_from_image",
        lambda image_bytes, mime_type: ApplianceIdentification(name="X"),
    )
    fake_room_id = "00000000-0000-0000-0000-000000000000"
    response = client.post(
        f"/api/v1/rooms/{fake_room_id}/appliances/identify",
        headers=auth_headers,
        files={"photo": ("test.png", _make_png(), "image/png")},
    )
    assert response.status_code == 404
