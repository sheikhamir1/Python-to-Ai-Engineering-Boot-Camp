from unittest.mock import patch
def test_create_conversation(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Chat Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    response = api_client.post(
        f"/api/v1/projects/{project_id}/conversations/",
        json={"title": "Test Chat"},
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Chat"
    assert data["project_id"] == project_id
def test_list_conversations(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Conv Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    api_client.post(
        f"/api/v1/projects/{project_id}/conversations/",
        json={"title": "C1"},
        headers=registered_user["headers"],
    )
    api_client.post(
        f"/api/v1/projects/{project_id}/conversations/",
        json={"title": "C2"},
        headers=registered_user["headers"],
    )
    response = api_client.get(
        f"/api/v1/projects/{project_id}/conversations/",
        headers=registered_user["headers"],
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
def test_chat_message(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Chat Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    conv_resp = api_client.post(
        f"/api/v1/projects/{project_id}/conversations/",
        json={"title": "Chat"},
        headers=registered_user["headers"],
    )
    conversation_id = conv_resp.json()["id"]
    with patch("app.services.chat_service.generate_answer", return_value={"answer": "Mocked answer", "sources": []}):
        response = api_client.post(
            f"/api/v1/projects/{project_id}/chat/",
            json={"conversation_id": conversation_id, "role": "user", "content": "How does auth work?"},
            headers=registered_user["headers"],
        )
    assert response.status_code == 200
    data = response.json()
    assert data["conversation_id"] == conversation_id
    assert data["message"] == "Mocked answer"
    assert data["sources"] == []
def test_stream_chat_message(api_client, registered_user):
    project_resp = api_client.post(
        "/api/v1/projects/",
        json={"name": "Stream Chat Project"},
        headers=registered_user["headers"],
    )
    project_id = project_resp.json()["id"]
    conv_resp = api_client.post(
        f"/api/v1/projects/{project_id}/conversations/",
        json={"title": "Stream Chat"},
        headers=registered_user["headers"],
    )
    conversation_id = conv_resp.json()["id"]
    with patch("app.services.chat_service.stream_answer", return_value=iter(["data: Hello \n\n", "data: world\n\n", "event: sources\ndata: []\n\n", "event: done\ndata: [DONE]\n\n"])):
        response = api_client.post(
            f"/api/v1/projects/{project_id}/chat/stream",
            json={"conversation_id": conversation_id, "role": "user", "content": "How does auth work?"},
            headers=registered_user["headers"],
        )
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream; charset=utf-8"
    assert "Hello " in response.text
    assert "world" in response.text