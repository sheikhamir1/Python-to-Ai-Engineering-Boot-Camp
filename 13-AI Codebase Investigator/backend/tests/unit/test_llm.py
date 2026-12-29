from unittest.mock import MagicMock, patch
from app.llm.client import LLMClient
from app.llm.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.llm.generator import generate_answer, stream_answer
from app.core.config import settings
def test_llm_client_openai():
    client = LLMClient()
    with patch.object(client, "_generate_with_openai", return_value="Answer") as mock:
        with patch.object(settings, "LLM_PROVIDER", "openai"):
            result = client.generate("prompt", "system")
            assert result == "Answer"
            mock.assert_called_once_with("prompt", "system")
def test_llm_client_gemini():
    client = LLMClient()
    with patch.object(client, "_generate_with_gemini", return_value="Gemini answer") as mock:
        with patch.object(settings, "LLM_PROVIDER", "gemini"):
            result = client.generate("prompt", "system")
            assert result == "Gemini answer"
            mock.assert_called_once_with("prompt", "system")
def test_system_prompt_contains_grounded_rules():
    assert "Do not invent" in SYSTEM_PROMPT
    assert "cite source files" in SYSTEM_PROMPT or "Cite source files" in SYSTEM_PROMPT
def test_user_prompt_template_contains_question_and_context():
    prompt = USER_PROMPT_TEMPLATE.format(question="How does auth work?", context="ctx")
    assert "How does auth work?" in prompt
    assert "ctx" in prompt
def test_generate_answer_with_mocked_client():
    chunks = [
        {
            "file_path": "app/auth.py",
            "start_line": 10,
            "end_line": 20,
            "language": "python",
            "symbol_name": "login",
            "symbol_type": "function",
            "content": "def login(): pass",
        }
    ]
    with patch("app.llm.generator.LLMClient") as MockClient:
        mock_client = MockClient.return_value
        mock_client.generate.return_value = "Auth is handled in login()."
        result = generate_answer("How does login work?", chunks)
        assert result["answer"] == "Auth is handled in login()."
        assert len(result["sources"]) == 1
        assert result["sources"][0]["file_path"] == "app/auth.py"
        assert mock_client.generate.called
def test_generate_answer_empty_chunks():
    result = generate_answer("question", [])
    assert result["answer"] == "I couldn't find enough evidence in the indexed repository to answer this reliably."
    assert result["sources"] == []
def test_stream_answer_yields_tokens():
    chunks = [
        {
            "file_path": "app/auth.py",
            "start_line": 10,
            "end_line": 20,
            "language": "python",
            "symbol_name": "login",
            "symbol_type": "function",
            "content": "def login(): pass",
        }
    ]
    with patch("app.llm.generator.LLMClient") as MockClient:
        mock_client = MockClient.return_value
        mock_client.generate_stream.return_value = iter(["Hello ", "world"])
        events = list(stream_answer("How does login work?", chunks))
        assert events[0] == "data: Hello \n\n"
        assert events[1] == "data: world\n\n"
        assert events[2].startswith("event: sources")
        assert events[3] == "event: done\ndata: [DONE]\n\n"
def test_stream_answer_empty_chunks():
    events = list(stream_answer("question", []))
    assert events[0].startswith("data: ")
    assert events[1] == "data: [DONE]\n\n"