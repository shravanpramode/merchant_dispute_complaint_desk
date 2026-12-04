# Fendr web app

The responsive web app for the desk (landing page, case queue, case detail, approvals, intake, agent payments, rules).
It holds no business logic: every page calls the desk's REST API, which Next.js forwards from `/api/desk/...` to
FastAPI's `/v1/...` (see `next.config.ts`). Prototype on synthetic data; no production users.

Run (two terminals, from the project folder):

```
.venv\Scripts\python -m uvicorn api.main:app
npm.cmd --prefix web run dev
```

Then open http://localhost:3000. Set `DESK_API_URL` if the API runs somewhere other than http://127.0.0.1:8000.
