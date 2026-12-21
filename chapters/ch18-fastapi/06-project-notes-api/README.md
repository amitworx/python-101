# Notes API (Chapter 18.6)

A small, complete REST API for notes: FastAPI, Pydantic, SQLite and an API key.

```bash
NOTES_API_KEY=dev-key-123 uv run fastapi dev chapters/ch18-fastapi/06-project-notes-api/notes_app.py
```

Open http://127.0.0.1:8000/docs, click **Authorize**, enter the key, and try the routes.

| Method and path | What it does |
| --- | --- |
| `POST /notes` | Create a note |
| `GET /notes?q=&tag=&limit=&offset=` | Search and page through notes |
| `GET /notes/tags` | Count notes per tag |
| `GET /notes/{id}` | One note |
| `PATCH /notes/{id}` | Change some fields |
| `DELETE /notes/{id}` | Delete a note |
| `GET /health` | Health check (no key needed) |

Settings come from `NOTES_*` environment variables or a `.env` file: `NOTES_API_KEY` (required), `NOTES_DB_PATH` (default `notes.db`), `NOTES_MAX_PAGE_SIZE` (default 100).
