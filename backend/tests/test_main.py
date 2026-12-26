def test_root_reports_api_is_running(anonymous):
    response = anonymous.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "ValencIA Tennis Performance AI API is running"}


def test_health_returns_ok(anonymous):
    response = anonymous.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_swagger_docs_open(anonymous):
    response = anonymous.get("/docs")

    assert response.status_code == 200
    assert "swagger-ui" in response.text


def test_unknown_route_returns_404(anonymous):
    assert anonymous.get("/does-not-exist").status_code == 404
