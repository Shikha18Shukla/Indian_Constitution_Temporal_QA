# Live application connectivity report

**Date:** 2026-12-03. This was a local diagnostics pass only. No Gemini generation request was made, and no environment or deployment setting was changed.

## Findings

| Area | Observed result |
|---|---|
| Python | Project interpreter is Python 3.10.9. `webapp.app` imports successfully. |
| Backend prerequisites | Direct in-process call to `webapp.app.health()` returned `status=ok`, all A/B/C available, Gemini key configured, FastEmbed model cached, and static index available. This health-function call does not make an API generation request. |
| Gemini key | `webapp.app._api_key_is_configured()` returned `True` after invoking the repository's dotenv loader. The key value was never read into command output or printed. Process environment alone had no `GEMINI_API_KEY`; the application loader found it in its configured environment source. No `.env` file contents were displayed. |
| HTTP backend | `GET http://127.0.0.1:8000/api/health` failed with `WebException: Unable to connect to the remote server`. No listener was found on TCP port 8000. A Uvicorn launch command remained pending in the tool session but did not create an observable listener. |
| Vite frontend | Vite 6.4.5 printed that it was ready on `127.0.0.1:5174`, but requests to `http://127.0.0.1:5174/` failed with the same connection error. Port 5173 also had no observable listener during the check. The test process was stopped afterward. |
| Browser | The CUA browser inventory had no browser-provider tabs. Brave was present as a running native application, but no existing user tab was inspected or changed. Local URLs could not be reached from the browser environment on the preceding check. |
| Live compare/API | Not run, because the HTTP service could not be reached. No generation request was made. |

## Configuration trace

- `frontend/src/types.ts` uses `VITE_API_BASE_URL` when set; otherwise the application calls relative `/api` routes.
- `frontend/vite.config.ts` proxies `/api` to `VITE_BACKEND_PROXY_TARGET` or `http://127.0.0.1:8000` and binds Vite to `127.0.0.1` with `strictPort: true`.
- `frontend/.env.example` contains only the deployment placeholder `https://YOUR-BACKEND.onrender.com/api`.
- `webapp/app.py` reads allowed origins from `CORS_ORIGINS`, defaulting locally to `http://localhost:5173` and `http://127.0.0.1:5173`. Its health function reads local prerequisites without calling Gemini.
- `render.yaml` configures `python deploy/start_backend.py`, health path `/api/health`, `GEMINI_API_KEY` as a non-synchronized secret, shared model settings, persistent `/var/data`, the frozen packaged SQLite index, and `article_versions_verified.json`. The hosted CORS origin remains `https://YOUR-PROJECT.vercel.app`, so the project owner must replace it on deployment.

## Automated evidence

The project’s Python 3.10.9 suite passed 142/142 in the enclosing integration run, including mocked FastAPI route and CORS tests. The frontend production build passed TypeScript and Vite. These checks confirm the app contract/build, but they do not prove live HTTP connectivity or visual browser behavior.

## Assessment and next diagnostic

The health implementation reports healthy prerequisites, and the dotenv loader finds a configured key, while no service socket is reachable from the current command/browser environment. This points to a process/listener or sandbox network boundary, not to an observed missing model, key, or static index. The available diagnostics do not establish which process manager or host boundary prevented the listeners from appearing; no process owner could be attributed to a listener because none was visible.

From a normal interactive PowerShell session on the project machine, run the commands separately and confirm each printed address responds before testing the UI:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m uvicorn webapp.app:app --host 127.0.0.1 --port 8000
```

```powershell
Set-Location frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

Verify `Invoke-RestMethod http://127.0.0.1:8000/api/health`, then open the Vite URL printed by the second command. A live question comparison should be tested only after the health route responds; this report contains no live comparison result.
