def test_get_health_is_200(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_get_health_is_empty(client):
    response = client.get("/health")
    assert response.json() == {}
