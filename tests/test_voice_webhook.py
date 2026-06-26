from fastapi.testclient import TestClient

from app.main import app


def test_get_voice_returns_twiml_stream():
    client = TestClient(app)

    response = client.get("/voice", headers={"host": "example.test"})

    assert response.status_code == 200
    assert "<Connect><Stream" in response.text
    assert 'url="wss://example.test/ws"' in response.text


def test_post_voice_returns_twiml_stream():
    client = TestClient(app)

    response = client.post("/voice", headers={"host": "example.test"})

    assert response.status_code == 200
    assert "<Connect><Stream" in response.text
    assert 'url="wss://example.test/ws"' in response.text
