# Local and hosted deployment

The three research systems remain the existing A/B/C implementations. The expanded current-text index is a separate, unverified extraction-candidate index. The web application, System B CLI, and benchmark runner use the frozen `processed/static_rag/index.sqlite3` by default. `SYSTEM_B_INDEX_PATH` is an explicit override only. System C continues to load the canonical version file and admit only verified records with matching legal intervals and evidence coverage.

## Local development

PowerShell, from the project root:

```powershell
Copy-Item .env.example .env
# Edit .env and set GEMINI_API_KEY locally. Do not commit .env.
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m uvicorn webapp.app:app --host 127.0.0.1 --port 8000
```

In another PowerShell window:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm run dev -- --host 127.0.0.1
```

The default local frontend API base is `/api`; Vite proxies it to `http://127.0.0.1:8000`. For a separate origin, set `VITE_API_BASE_URL` to an absolute API URL and include the frontend origin in `CORS_ORIGINS`.

## Separate current-text candidate index

The index is not committed and is not the frozen Static RAG snapshot. The first build downloads the existing CPU FastEmbed BGE model (about 67 MB) into `processed/full_corpus/embedding_model_cache/`, which is ignored by Git, then writes the SQLite index and manifest under `processed/full_corpus/`:

```powershell
& 'C:\Users\shikh\AppData\Local\Programs\Python\Python310\python.exe' -m systems.current_text_index --batch-size 64
```

The web app does not select this index automatically. Set `SYSTEM_B_INDEX_PATH` explicitly to use it for current-text retrieval diagnostics. This corpus contains extraction candidates from the current consolidated edition, not fully legally or visually validated provisions. The app returns extraction/verification metadata. Use it for current-text retrieval diagnostics; do not treat the output as a verified legal answer set or as historical proof. The frozen CLI/benchmark path and snapshot remain intact.

## Vercel frontend + Render backend

1. Push the project to a private or public Git repository. Ensure `processed/full_corpus/provision_inventory.jsonl`, `processed/canonical/article_versions_verified.json`, `processed/canonical/article_versions_pilot.json`, the tracked frozen `processed/static_rag/index.sqlite3`, Python source, and frontend files are included. Do not commit `.env`, API keys, model cache, the separate candidate SQLite index, or result JSONL files.
2. Create the backend from `render.yaml`. In Render, enter `GEMINI_API_KEY` as a secret. Replace `CORS_ORIGINS` with the exact production Vercel origin, such as `https://your-project.vercel.app`. Keep `TEMPORAL_DATASET_PATH` set to `processed/canonical/article_versions_verified.json`; the six-record pilot file does not include Article 85.
3. Render mounts a persistent disk at `/var/data` for BGE weights and comparison history. The backend uses the frozen SQLite snapshot included in the project and never builds or replaces an index during startup. First use may download BGE weights and needs outbound access to the model host.
4. Create a Vercel project rooted at `frontend/`. Set `VITE_API_BASE_URL` to `https://<render-service>.onrender.com/api`, then deploy. The frontend's `vercel.json` provides SPA routing.
5. Check `https://<render-service>.onrender.com/api/health`. A degraded status identifies missing local prerequisites; health does not call Gemini. In the Vercel site, verify health, submit one non-sensitive question, and inspect citations and temporal status.

### Deployment limits and manual steps

- The Gemini key and Vercel/Render accounts must be configured by the project owner in provider dashboards.
- The frozen static index must be present in the deployed project. Do not rebuild or replace it during deployment. If the frozen file is unavailable, startup exits with an explicit error instead of silently substituting another corpus.
- System C's temporal corpus remains the small canonical dataset. Article 21A and Article 45 remain partially verified; extraction candidates and current consolidated text never enter its answer evidence.
- The corpus inventory is extraction-derived. 13 current Article candidates have no operative text. This index build found no U+FFFD replacement characters, but a text-layer check does not verify visual fidelity; human legal review is still required before making legal-correctness claims.
