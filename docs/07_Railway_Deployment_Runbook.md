# Railway Deployment Runbook (Story 0.3)

Everything code-side for this story is built and verified locally (see Story 0.3's test
report). What's left requires your actual Railway and GitHub accounts — Claude can't click
through a dashboard or hold real credentials. This runbook is the exact, ordered sequence
to follow so you don't hit the URL chicken-and-egg problem (the backend needs to know the
frontend's origin for CORS; the frontend needs to know the backend's URL to call it — but
neither exists until each service is deployed once).

Do these in order.

## 1. Create the Railway project + Postgres

1. [railway.app](https://railway.app) → New Project → **Provision PostgreSQL**
2. Once it's up, open the Postgres service → **Variables** tab → confirm `DATABASE_URL` exists
   (Railway generates this automatically — you don't set it yourself)

## 2. Create the backend service

1. In the same Railway project → **New → GitHub Repo** → select this repo
2. Service **Settings → Root Directory** → set to `backend`
3. Service **Settings → Variables**, add:

   | Variable | Value |
   |---|---|
   | `DATABASE_URL` | `${{Postgres.DATABASE_URL}}` (Railway's variable-reference syntax — links to the Postgres service from step 1) |
   | `SECRET_KEY` | generate one: `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` — **never reuse your local dev key** |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `.up.railway.app` (see the comment in `settings.py` — this wildcard avoids needing to know your exact subdomain in advance) |
   | `CORS_ALLOWED_ORIGINS` | leave blank for now — comes back in step 6 |

4. Deploy. Railway auto-detects Python via `requirements.txt` (Nixpacks) and uses
   `backend/railway.json`'s `startCommand` (`bash bin/start.sh` — collectstatic, migrate,
   gunicorn, in that order).
5. Once deployed, **Settings → Networking → Generate Domain** — note this URL. This is your
   backend staging URL, e.g. `campususa-backend-production.up.railway.app`.
6. Verify: `curl https://<your-backend-url>/api/health/` → should return
   `{"status": "ok", "service": "campususa-pipeline-tracker-api"}`.

## 3. Create the frontend service

1. Same Railway project → **New → GitHub Repo** → same repo again
2. Service **Settings → Root Directory** → set to `frontend`
3. Service **Settings → Variables**, add:

   | Variable | Value |
   |---|---|
   | `VITE_API_BASE_URL` | the backend URL from step 2.5, e.g. `https://campususa-backend-production.up.railway.app` |

   **This must be set before the build runs** — Vite bakes env vars into the JS bundle at
   *build* time, not runtime. If you add this variable after a build has already happened,
   you need to trigger a new deploy for it to take effect.
4. Deploy. `railway.json` runs `npm ci && npm run build`, then serves `dist/` via `serve -s`
   (the `-s` flag enables SPA fallback routing, needed for React Router).
5. Once deployed, **Settings → Networking → Generate Domain** — note this URL too.

## 4. Close the loop: tell the backend about the frontend's real origin

1. Back on the **backend** service → **Variables** → set:

   | Variable | Value |
   |---|---|
   | `CORS_ALLOWED_ORIGINS` | your frontend URL from step 3.5, e.g. `https://campususa-frontend-production.up.railway.app` |

2. Redeploy the backend service (Railway does this automatically when you change a variable).

## 5. Verify the full stack, live

1. Open the frontend URL in a browser.
2. You should see "CampusUSA Pipeline Tracker" with a green **Backend health check: ok** —
   the same thing you saw locally in Story 0.1, now running on Railway.
3. Open browser dev tools → Network tab → confirm the `/api/health/` request has no CORS
   error and returns 200.

## 6. Tighten CORS once the frontend URL is confirmed stable

`CORS_ALLOWED_ORIGIN_REGEXES` in `settings.py` exists as a staging convenience for exactly
this bootstrapping problem, but it's currently unset (empty) in this runbook — step 4 uses
the exact-match `CORS_ALLOWED_ORIGINS` instead, which is already the tighter, preferred
option. No further action needed unless you later attach a custom domain, at which point
update `CORS_ALLOWED_ORIGINS` to the new exact domain.

## 7. Connect GitHub auto-deploy (Story 0.3-T4)

If you created both services via "New → GitHub Repo" in steps 2-3, auto-deploy on push to
`develop` is already configured — Railway does this automatically for that flow. Confirm:

1. Each service's **Settings → Source** shows the correct repo and **Branch: develop**
2. Push a trivial commit to `develop` and confirm a new deployment starts automatically in
   the Railway dashboard

## Rollback

Railway keeps deployment history per service. **Deployments tab → previous deployment →
Redeploy** — no CLI or extra tooling needed.

## What's already verified vs. what only this runbook proves

| Verified locally (Claude has already run and confirmed this) | Verified only by actually completing this runbook |
|---|---|
| `bin/start.sh` runs collectstatic → migrate → gunicorn cleanly with `DEBUG=False` | Railway's Nixpacks build actually succeeds on Railway's infrastructure |
| Static files (incl. Django admin CSS) collected and served correctly | The generated Railway domain resolves and serves traffic |
| `VITE_API_BASE_URL` correctly bakes into the built JS bundle at build time | GitHub → Railway auto-deploy trigger actually fires |
| `serve -s dist` correctly serves the SPA with client-side routing fallback | Live cross-service CORS between two real Railway URLs |
