# Campus Mart Assistant

A customer assistant for Campus Mart supermarket that uses RAG and MCP.

| Question type | Tool used |
|---|---|
| Store policy (hours, returns, delivery, payment, loyalty) | `search_policy` (RAG over `data/store_policy.txt`) |
| Stock and prices | `check_stock` (MCP tool in `stock_server.py`) |
| Both in one question | both tools |
| Anything else | no tool: "I don't know. Please ask at the customer counter." |

## Setup

```
pip install -r requirements.txt
ollama pull nomic-embed-text
ollama pull qwen3.5:4b
```

To use Gemini for chat, set `CHAT_MODEL` and `CHAT_PROVIDER = "google_genai"` in `agent.py`
and set the `GOOGLE_API_KEY` environment variable. Embeddings still use Ollama.
Never put an API key in the code.

## Run

```
python agent.py
```

It starts the MCP server itself and answers five test questions.

## Screenshots

Save screenshots of the five answers in a `screenshots/` folder.
