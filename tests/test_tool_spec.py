import json
from unittest.mock import MagicMock

import pytest

from llama_index.tools.pipeworx import PipeworxToolSpec


def fake_session(status=200, payload=None):
    resp = MagicMock()
    resp.status_code = status
    resp.json.return_value = payload if payload is not None else {}
    session = MagicMock()
    session.request.return_value = resp
    return session


def test_spec_functions_and_tool_list():
    tools = PipeworxToolSpec().to_tool_list()
    assert {t.metadata.name for t in tools} == {"ask_pipeworx", "discover_tools"}


def test_ask_posts_question():
    s = fake_session(payload={"answer": "42", "citations": [{"source": "x"}]})
    out = json.loads(PipeworxToolSpec(session=s).ask_pipeworx("q?"))
    args, kwargs = s.request.call_args
    assert args == ("POST", "https://gateway.pipeworx.io/ask")
    assert kwargs["json"] == {"question": "q?"}
    assert "X-API-Key" not in kwargs["headers"]
    assert out["answer"] == "42"


def test_api_key_header():
    s = fake_session(payload={})
    PipeworxToolSpec(api_key="pw_test", session=s).ask_pipeworx("q")
    assert s.request.call_args.kwargs["headers"]["X-API-Key"] == "pw_test"


def test_discover_params():
    s = fake_session(payload={"tools": [{"name": "t"}]})
    out = json.loads(PipeworxToolSpec(session=s).discover_tools("weather", 3))
    args, kwargs = s.request.call_args
    assert args == ("GET", "https://gateway.pipeworx.io/tools")
    assert kwargs["params"] == {"q": "weather", "limit": 3}
    assert out["tools"][0]["name"] == "t"


def test_http_error_raises():
    s = fake_session(status=429, payload={"error": "rate limited"})
    with pytest.raises(ValueError, match="429"):
        PipeworxToolSpec(session=s).ask_pipeworx("q")
