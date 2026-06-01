# MemBase — AI Memory Layer

Cross-platform persistent memory for AI agents. One API to save, search, and recall memories from any LLM platform.

## Features
- REST API: POST/GET/DELETE /memories
- SQLite backend: zero config
- Search: full-text with tags
- Auth: Bearer token
- Web UI: /ui for visual management

## Quick Start
```bash
curl -X POST https://membase.dev/memories \
  -H "Authorization: Bearer YOUR_KEY" \
  -d '{"platform":"openai","content":"User prefers dark mode","tags":["prefs"]}'
```

## Deploy
```bash
pip install flask
python3 server.py
```

## License
MIT
