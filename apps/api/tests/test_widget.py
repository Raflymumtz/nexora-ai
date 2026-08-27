import app.api.v1.endpoints.widget as widget_module


class FakeAIAgentService:
    """Avoids real LLM/embedding API calls in tests."""

    def __init__(self, db, agent):
        self.agent = agent

    def process_message(self, message, conversation_id, customer_id, conversation_history=None):
        return {
            "response": f"Thanks for your message: {message}",
            "confidence": 0.95,
            "sources": [],
            "should_escalate": False,
            "retrieval_chunks": 0,
            "model": self.agent.model,
            "provider": self.agent.model_provider,
        }


def _create_agent(client):
    token = client.post("/api/v1/auth/register", json={
        "email": "widget-owner@example.com",
        "password": "supersecret123",
        "full_name": "Widget Owner",
        "organization_name": "Widget Co",
    }).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    org_id = client.get("/api/v1/organizations", headers=headers).json()[0]["id"]

    agent = client.post(
        f"/api/v1/ai-agents?organization_id={org_id}",
        headers=headers,
        json={
            "name": "Support Bot",
            "system_prompt": "You are a helpful assistant.",
            "model_provider": "openai",
            "model": "gpt-4",
        },
    ).json()
    return agent["id"]


def test_widget_config_for_unknown_agent_is_404(client):
    response = client.get("/api/v1/widget/00000000-0000-0000-0000-000000000000/config")
    assert response.status_code == 404


def test_widget_config_for_active_agent(client):
    agent_id = _create_agent(client)
    response = client.get(f"/api/v1/widget/{agent_id}/config")
    assert response.status_code == 200
    assert response.json()["agent_name"] == "Support Bot"


def test_widget_conversation_flow(client, monkeypatch):
    monkeypatch.setattr(widget_module, "AIAgentService", FakeAIAgentService)

    agent_id = _create_agent(client)

    session = client.post(f"/api/v1/widget/{agent_id}/session", json={
        "visitor_id": "visitor-123",
        "name": "Anonymous Visitor",
    })
    assert session.status_code == 200
    conversation_id = session.json()["conversation_id"]

    reply = client.post(
        f"/api/v1/widget/{agent_id}/conversations/{conversation_id}/messages",
        json={"content": "What are your hours?"},
    )
    assert reply.status_code == 200
    messages = reply.json()
    assert len(messages) == 2
    assert messages[0]["sender_type"] == "CUSTOMER"
    assert messages[1]["sender_type"] == "AI"
    assert "What are your hours?" in messages[1]["content"]

    history = client.get(f"/api/v1/widget/{agent_id}/conversations/{conversation_id}/messages")
    assert history.status_code == 200
    assert len(history.json()) == 2

    # Sending again from the same visitor should reuse the open conversation.
    second_session = client.post(f"/api/v1/widget/{agent_id}/session", json={
        "visitor_id": "visitor-123",
    })
    assert second_session.json()["conversation_id"] == conversation_id
