# Local and hosted deployment

The three research systems remain the existing A/B/C implementations. The expanded current-text index is a separate, unverified extraction-candidate index. In the web application, System B automatically uses `processed/full_corpus/current_text_candidates.sqlite3` if that file exists; otherwise it falls back to the frozen `processed/static_rag/index.sqlite3`. Set `SYSTEM_B_INDEX_PATH=processed/static_rag/index.sqlite3` to explicitly use the frozen index in the app. The System B CLI and benchmark runner retain their original frozen-index default. System C continues to load the canonical version file and admit only verified records with matching legal intervals and evidence coverage.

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

The web app selects this index automatically when it exists. This corpus contains extraction candidates from the current consolidated edition, not fully legally or visually validated provisions. The app returns extraction/verification metadata. Use it for current-text retrieval diagnostics; do not treat the output as a verified legal answer set or as historical proof. The frozen CLI/benchmark path and snapshot remain intact.

## Vercel frontend + Render backend

1. Push the project to a private or public Git repository. Ensure `processed/full_corpus/provision_inventory.jsonl`, `processed/canonical/article_versions_pilot.json`, Python source, and frontend files are included. Do not commit `.env`, API keys, model cache, SQLite indexes, or result JSONL files.
2. Create the backend from `render.yaml`. In Render, enter `GEMINI_API_KEY` as a secret. Replace `CORS_ORIGINS` with the exact production Vercel origin, such as `https://your-project.vercel.app`.
3. Render mounts a persistent disk at `/var/data`. On the first start, `deploy/start_backend.py` builds the separate candidate index there and downloads BGE weights to `/var/data/fastembed-cache`; later starts reuse both. First boot can take several minutes and needs outbound access to the model host. The disk also holds comparison history. If the inventory is missing from the deployed commit, startup exits with an explicit error.
4. Create a Vercel project rooted at `frontend/`. Set `VITE_API_BASE_URL` to `https://<render-service>.onrender.com/api`, then deploy. The frontend's `vercel.json` provides SPA routing.
5. Check `https://<render-service>.onrender.com/api/health`. A degraded status identifies missing local prerequisites; health does not call Gemini. In the Vercel site, verify health, submit one non-sensitive question, and inspect citations and temporal status.

### Deployment limits and manual steps

- The Gemini key and Vercel/Render accounts must be configured by the project owner in provider dashboards.
- The static index is not built on Render by this configuration. To preserve the frozen benchmark behavior there, deploy its exact SQLite file and set `SYSTEM_B_INDEX_PATH` to it instead of the current-text candidate index. Do not rebuild the frozen index. If the frozen file is unavailable to the deployment, System B must report unavailable; this is preferable to silently substituting another corpus.
- System C's temporal corpus remains the small canonical dataset. Article 21A and Article 45 remain partially verified; extraction candidates and current consolidated text never enter its answer evidence.
- The corpus inventory is extraction-derived. 13 current Article candidates have no operative text. This index build found no U+FFFD replacement characters, but a text-layer check does not verify visual fidelity; human legal review is still required before making legal-correctness claims.
