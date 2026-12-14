"""LlamaIndex tool spec for the Pipeworx gateway (https://pipeworx.io)."""

from typing import Any, Dict, List, Optional

import requests
from llama_index.core.tools.tool_spec.base import BaseToolSpec

DEFAULT_BASE_URL = "https://gateway.pipeworx.io"
_USER_AGENT = "llama-index-tools-pipeworx/0.1.0"


class PipeworxToolSpec(BaseToolSpec):
    """Pipeworx tools: cited answers from live public data, and catalog search.

    Args:
        api_key: Optional Pipeworx key, sent as ``X-API-Key``. Anonymous use works.
        base_url: Gateway URL. Defaults to the public gateway.
        timeout: Request timeout in seconds.
    """

    spec_functions = ["ask_pipeworx", "discover_tools"]

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 60.0,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._session = session or requests.Session()

    def _headers(self) -> Dict[str, str]:
        headers = {"User-Agent": _USER_AGENT, "Accept": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        return headers

    def _call(self, method: str, path: str, **kwargs: Any) -> Dict[str, Any]:
        resp = self._session.request(
            method,
            f"{self.base_url}{path}",
            headers=self._headers(),
            timeout=self.timeout,
            **kwargs,
        )
        try:
            data = resp.json()
        except ValueError:
            data = {"error": resp.text[:500]}
        if resp.status_code >= 400:
            msg = data.get("error") if isinstance(data, dict) else None
            raise ValueError(f"Pipeworx returned HTTP {resp.status_code}: {msg or data}")
        return data

    def ask_pipeworx(self, question: str) -> str:
        """Ask a plain-English question about public data (SEC filings, FDA,
        economic statistics, government records, weather, patents and more).
        Returns JSON text with the answer and its source citations.

        Args:
            question: The question to answer.
        """
        import json

        return json.dumps(self._call("POST", "/ask", json={"question": question}), ensure_ascii=False)

    def discover_tools(self, query: str = "", limit: int = 10) -> str:
        """Search the Pipeworx tool catalog by keyword. Returns JSON text with
        tool names, descriptions and input schemas.

        Args:
            query: Keywords describing the task or data needed.
            limit: Maximum number of tools to return.
        """
        import json

        return json.dumps(
            self._call("GET", "/tools", params={"q": query, "limit": limit}),
            ensure_ascii=False,
        )
