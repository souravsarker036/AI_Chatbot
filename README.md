# Company Document Chatbot

A chatbot that answers questions using only company documents (PDF, DOCX, Excel).
An administrator uploads documents; users ask questions and get answers with
source references. If the information is not in the documents, the chatbot says so.

**Stack:** React + Vite + Tailwind CSS, Python + FastAPI, ChromaDB (vectors),
SQLite (documents and chat history), a local multilingual embedding model
(`intfloat/multilingual-e5-small`), and an OpenRouter model for writing answers.
Built with test-driven development (Pytest, Vitest).

## How it works

1. **Upload:** the admin uploads a file. The text is extracted, split into chunks
   (each Excel row stays as one record), converted to vectors, and stored in ChromaDB.
2. **Ask:** the question is searched with vector search and keyword search combined,
   so exact names and SKUs are found as well as meaning-based matches.
3. **Answer:** the best chunks are sent to the AI model with strict rules: answer only
   from the documents, never invent prices, and reply "not found" otherwise.
4. **Sources:** only the chunks the answer actually used are shown.

## Requirements

- Python 3.11
- Node.js 20 or newer
- An OpenRouter API key (free models are available)

## Setup

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows. On Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values:

```
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=openrouter/free
ADMIN_PASSWORD=...
```

Never commit `.env`. The first run downloads the embedding model (about 470 MB).

```bash
uvicorn app.main:app --reload
```

The API runs on http://127.0.0.1:8000 (interactive docs at `/docs`).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. To use a different backend address, set `VITE_API_URL`.

## Using it

- **Admin tab:** log in with `ADMIN_PASSWORD`, upload PDF, DOCX or XLSX files
  (maximum 10 MB), and delete documents you no longer want used.
- **Chat tab:** ask questions in English or Bengali. Press **New chat** to start over.
  The chat survives a page refresh.

## Tests

```bash
cd backend && pytest
cd frontend && npm test -- --run
```

External services (the AI model and embeddings) are replaced with fakes in the tests,
so the tests need no internet connection or API key.

To measure search quality on a sample catalogue: `python eval_retrieval.py`
(in `backend`).

## Security notes

- Upload and delete need the admin password. Chat is open to everyone.
- Uploads are limited by type, size, and file content; files are stored under
  generated names, never the name the user gave.
- Secrets live only in `.env`. Error messages do not reveal internal details.
- Document text is treated as untrusted data, not as instructions.
- The admin password is sent in a request header. **Use HTTPS in any real
  deployment**, and set the allowed website address in the backend CORS settings.
- Document text is sent to the AI provider (OpenRouter) to write each answer. Check
  that the provider's data policy is acceptable before using confidential documents.
  Some free models may use prompts for training.
- Chat is limited to 20 requests per minute per IP address; five wrong admin
  passwords block further attempts for five minutes. These limits are kept in
  memory and reset when the server restarts. Behind a reverse proxy, configure
  it to pass the real client address, or every visitor will count as one.

## Known limitations

- Scanned PDFs (images of text) are not supported; there is no OCR.
- No user accounts: all users share the same documents.
- Free AI models can be slow, rate limited, or occasionally ignore instructions.
- Search quality was measured on a small sample catalogue only. Re-run
  `eval_retrieval.py` with real questions on the real documents before relying on it.