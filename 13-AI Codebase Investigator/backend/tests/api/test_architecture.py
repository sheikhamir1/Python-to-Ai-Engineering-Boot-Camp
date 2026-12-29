def test_get_architecture_returns_components(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Arch Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    response = api_client.get(
        f"/api/v1/projects/{project_id}/architecture/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["project_id"] == project_id
    assert "components" in data
    assert "dependency_graph" in data
    assert "services" in data