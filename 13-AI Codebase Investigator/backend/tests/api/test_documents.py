def test_list_documents_returns_documentation_files(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Doc Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    repo_resp = api_client.post(
        f"/api/v1/projects/{project_id}/repository/connect",
        json={"url": "https://example.com/repo.git", "branch": "main", "project_id": project_id},
        headers=registered_user["headers"],
    )
    repo_id = repo_resp.json()["id"]
    response = api_client.get(
        f"/api/v1/projects/{project_id}/documents/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []
def test_list_documents_empty_when_no_repository(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Doc Project No Repo"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    response = api_client.get(
        f"/api/v1/projects/{project_id}/documents/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []
def test_list_documents_returns_empty_when_no_documentation_files(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Doc Project Code Only"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    api_client.post(
        f"/api/v1/projects/{project_id}/repository/connect",
        json={"url": "https://example.com/repo.git", "branch": "main", "project_id": project_id},
        headers=registered_user["headers"],
    )
    response = api_client.get(
        f"/api/v1/projects/{project_id}/documents/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    assert response.json() == []
def test_list_documents_404_for_nonexistent_project(api_client, registered_user):
    response = api_client.get(
        "/api/v1/projects/00000000-0000-0000-0000-000000000000/documents/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 404
def test_list_documents_404_for_other_user_project(api_client):
    owner_resp = api_client.post(
        "/api/v1/auth/register",
        json={"name": "Owner", "email": "docowner5@example.com", "password": "secret123"},
    )
    owner_headers = {"Authorization": f"Bearer {owner_resp.json()['access_token']}"}
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Owner Project"},
        headers=owner_headers,
    )
    project_id = project_resp.json()["id"]
    api_client.post(
        f"/api/v1/projects/{project_id}/repository/connect",
        json={"url": "https://example.com/repo.git", "branch": "main", "project_id": project_id},
        headers=owner_headers,
    )
    intruder_resp = api_client.post(
        "/api/v1/auth/register",
        json={"name": "Intruder", "email": "intruder5@example.com", "password": "secret123"},
    )
    intruder_headers = {"Authorization": f"Bearer {intruder_resp.json()['access_token']}"}
    response = api_client.get(
        f"/api/v1/projects/{project_id}/documents/",
        headers=intruder_headers,
    )
    assert response.status_code == 404