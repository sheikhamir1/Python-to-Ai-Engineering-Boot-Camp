def test_create_project(api_client, registered_user):
    response = api_client.post(
        "/api/v1/projects/",
        json={"name": "My Project", "description": "A test project"},
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "My Project"
    assert data["description"] == "A test project"
    assert data["user_id"] == registered_user["user"]["id"]
def test_list_projects(api_client, registered_user):
    api_client.post(
        "/api/v1/projects/",
        json={"name": "P1"},
        headers=registered_user["headers"],
    )
    api_client.post(
        "/api/v1/projects/",
        json={"name": "P2"},
        headers=registered_user["headers"],
    )
    response = api_client.get("/api/v1/projects/", headers=registered_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
def test_get_project(api_client, registered_user):
    create_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Get Project"},
        headers=registered_user["headers"],
    )
    project_id = create_resp.json()["id"]
    response = api_client.get(f"/api/v1/projects/{project_id}", headers=registered_user["headers"])
    assert response.status_code == 200
    assert response.json()["id"] == project_id
def test_update_project(api_client, registered_user):
    create_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Old Name"},
        headers=registered_user["headers"],
    )
    project_id = create_resp.json()["id"]
    response = api_client.patch(
        f"/api/v1/projects/{project_id}",
        json={"name": "New Name"},
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"
def test_delete_project(api_client, registered_user):
    create_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "To Delete"},
        headers=registered_user["headers"],
    )
    project_id = create_resp.json()["id"]
    response = api_client.delete(f"/api/v1/projects/{project_id}", headers=registered_user["headers"])
    assert response.status_code == 204
    response = api_client.get(f"/api/v1/projects/{project_id}", headers=registered_user["headers"])
    assert response.status_code == 404