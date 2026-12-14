# llama-index-tools-pipeworx

[LlamaIndex](https://www.llamaindex.ai) tool spec for [Pipeworx](https://pipeworx.io), an open gateway that connects AI agents to live public data (SEC filings, FDA, economic statistics, government records, weather, patents and more). Answers carry source citations.

Two tools:

| Tool | Gateway call | Purpose |
|------|--------------|---------|
| `ask_pipeworx` | `POST https://gateway.pipeworx.io/ask` | Ask a plain-English question; Pipeworx picks the data source and returns a cited answer. |
| `discover_tools` | `GET https://gateway.pipeworx.io/tools?q=&limit=` | Search the tool catalog. |

## Install

```bash
pip install llama-index-tools-pipeworx
```

## Use

```python
from llama_index.tools.pipeworx import PipeworxToolSpec

spec = PipeworxToolSpec()                  # anonymous works
# spec = PipeworxToolSpec(api_key="pw_...")  # optional key, sent as X-API-Key
tools = spec.to_tool_list()

print(spec.ask_pipeworx("What was Apple's latest annual revenue?"))
```

With an agent:

```python
from llama_index.core.agent.workflow import FunctionAgent
agent = FunctionAgent(tools=tools, llm=llm)
```

Get a free key at https://pipeworx.io. The key is optional; set it for higher limits.

## Develop

```bash
pip install -e ".[test]"
pytest
```

Tests mock HTTP; nothing in the test suite touches the network.

## License

MIT
