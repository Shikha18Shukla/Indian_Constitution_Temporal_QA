# Application integration and deployment readiness

## Verified in repository

- FastAPI routes `/api/health`, `/api/compare`, and `/api/history` have automated endpoint coverage in `tests/test_web_api.py`; those cases pass within the 142/142 Python 3.10.9 project suite.
- The React/TypeScript frontend points to the real backend API and renders returned system results, citations, evidence, System C version/coverage metadata, errors and abstention states. It does not synthesize answers locally.
- `npm run build` completed with TypeScript and Vite 6.4.5. The built JS is about 187 kB (58 kB gzip); CSS about 32 kB (7.4 kB gzip).
- `render.yaml` specifies `python deploy/start_backend.py`, `/api/health`, a persistent `/var/data` disk, secret `GEMINI_API_KEY` with `sync: false`, the shared Gemini model `gemini-3.5-flash-lite`, timeout/retry settings, persistent history and FastEmbed cache paths, and `processed/canonical/article_versions_verified.json` for System C.
- `deploy/start_backend.py` checks that the configured/frozen SQLite index exists and exits instead of rebuilding or substituting it. The frontend Vercel rewrite provides SPA routing; `VITE_API_BASE_URL` is a deployment variable.

## Runtime checks not completed

An attempted local Uvicorn process did not expose `http://127.0.0.1:8000/api/health` to this environment. A Vite server was already occupying port 5173, but the browser timed out loading it. Thus the React application could not be visually checked for question entry, date selection, A/B/C selection, citations, errors, mobile breakpoints, or history in this session. Endpoint behavior is supported by automated tests, but that does not substitute for a live browser walkthrough.

No Render or Vercel provider credentials, deployed service URL, or final frontend origin are available in repository configuration. Deployment cannot be claimed complete. `CORS_ORIGINS` remains the explicit placeholder `https://YOUR-PROJECT.vercel.app`; the owner must replace it with the exact deployed Vercel origin and configure `VITE_API_BASE_URL` to the Render `/api` URL. The owner must add the Gemini API key in the Render secret panel. No key was inspected or printed.

The pinned `PYTHON_VERSION=3.10.9` uses the fully qualified patch-version form Render documents; its current Python runtime guide lists versions from 3.7.3 onward as supported. This verifies configuration compatibility only, not a successful hosted deployment ([Render Python version guidance](https://render.com/docs/python-version)).

## Safe next runtime check

From the repository root, start the backend in one PowerShell window:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m uvicorn webapp.app:app --host 127.0.0.1 --port 8000
```

In another PowerShell window:

```powershell
Set-Location frontend
npm run dev -- --host 127.0.0.1
```

Then open Vite's printed local URL. First verify `/api/health`, select A/B/C separately and together, inspect an Article 174 date on each side of 1951-06-18 and a date beyond 2026-05-01, then inspect citation expansion, errors, abstention, history, export and narrow-screen layout. Do not use a real Gemini key in browser configuration; it belongs only in the backend process environment.
