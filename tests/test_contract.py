import yaml
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_openapi_contract_file_is_strict():
    with open("openapi.yaml", "r", encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    schema = spec["components"]["schemas"]["ProcessResponse"]
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {"status", "request_id"}

def test_endpoint_response_shape_matches_contract():
    r = client.post("/process", json={"email": "user@example.com", "text": "hello"})
    assert r.status_code == 200
    data = r.json()
    assert set(data.keys()) == {"status", "request_id"}
    assert data["status"] == "ok"
    assert isinstance(data["request_id"], str)

def test_busy_returns_immediate_429():
    import threading
    results = []

    def call():
        resp = client.post("/process", json={"email": "user@example.com", "text": "hello"})
        results.append(resp.status_code)

    t1 = threading.Thread(target=call)
    t2 = threading.Thread(target=call)
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert sorted(results) == [200, 429]
