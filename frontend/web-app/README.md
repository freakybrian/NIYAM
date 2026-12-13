# NIYAM web app (prototype)

React + Vite + TypeScript + Tailwind frontend for the NIYAM FastAPI backend.
It lives in `frontend\web-app\` and does not touch `backend\` or `frontend\Android Project\`.

## 1. One-time setup (PowerShell)

Install Node.js LTS from https://nodejs.org if `node -v` fails. Then:

```powershell
cd "C:\Users\abhin\OneDrive\Documents\Project\NIYAM\frontend\web-app"
npm install
Copy-Item .env.example .env
```

## 2. Allow the web app to call the backend (CORS)

Browsers block calls from `localhost:5173` to `127.0.0.1:8000` unless the backend allows it.
If `backend\api.py` does not already have CORS, add this right after `app = FastAPI(...)`:

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
```

## 3. Optional: show real documents on the Knowledge Base page

Add to `api.py` (set the folder to your real PDF folder; only file names are returned, never paths):

```python
from pathlib import Path

@app.get("/documents")
def list_documents():
    kb = Path(__file__).parent / "knowledge_base"   # <- change to your PDF folder
    return [{"name": p.stem, "type": "PDF"} for p in sorted(kb.glob("*.pdf"))]
```

## 4. Run

Terminal 1 (backend):
```powershell
cd "C:\Users\abhin\OneDrive\Documents\Project\NIYAM\backend"
uvicorn api:app --host 0.0.0.0 --port 8000
```

Terminal 2 (frontend):
```powershell
cd "C:\Users\abhin\OneDrive\Documents\Project\NIYAM\frontend\web-app"
npm run dev
```

Open http://localhost:5173 in Chrome or Edge (needed for voice input).

## Notes
- `/ask` is called with `{"question": "..."}` and the app reads the `answer` field. If the backend also returns a `sources` list, it is shown under "Sources & References"; nothing is invented.
- The backend answers one question at a time. Chat history is kept in the browser only; "Regenerate" re-sends the last question.
- Voice uses the browser Web Speech API (not Gemini Live). Quality for Indian languages depends on the browser and installed voices.
- Change the backend address with `VITE_API_URL` in `.env`. Never put the Gemini key there.
- Production build: `npm run build` (output in `dist\`).
