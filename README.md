# Manifest Check

Automated bill of lading verification for a team, with a central
audit trail. Two parts:

```
bl-checker/
  backend/          FastAPI + PostgreSQL — runs once, centrally
  desktop-client/    Electron + React — installed on each teammate's machine
```

The desktop app never talks to Claude directly and never holds the API key.
It sends documents to your backend; the backend does extraction, runs the
rule checks, stores the result, and returns it.

---

## 1. Run the backend

You need one machine/server/VM reachable by your whole team (an office
server, a company VPS, or a small cloud instance all work).

```bash
cd backend
cp .env.example .env
# edit .env: set ANTHROPIC_API_KEY, a real JWT_SECRET, and DATABASE_URL

docker compose up -d --build
```

This starts Postgres and the API on port 8000. Check it's alive:

```bash
curl http://your-server:8000/health
# {"status":"ok"}
```

The first account anyone registers through the desktop app becomes an
`admin`; everyone after that is an `operator`. Adjust `main.py` if you want
a different onboarding flow (e.g. invite-only, SSO).

**Before going further:** verify `ANTHROPIC_MODEL` in `.env` against
docs.claude.com — model names change periodically and this is set to a
best-known-current default (`claude-sonnet-5`).

## 2. Run the desktop client (development)

```bash
cd desktop-client
npm install
npm run dev
```

This opens the Electron window pointed at your Vite dev server. On first
launch, sign in and enter your backend's address (e.g. `http://your-server:8000`)
— it's remembered locally after that.

## 3. Build real installers

```bash
cd desktop-client
npm run build:win     # produces an .exe (NSIS installer) in release/
npm run build:mac     # produces a .dmg in release/ (must be run on macOS)
```

Distribute the installer from `release/` to your team. For production you'll
want to also:
- Code-sign the installer (Windows: Authenticode cert; macOS: Apple Developer ID + notarization) so it doesn't get flagged by SmartScreen/Gatekeeper.
- Point `CORS_ORIGINS` in the backend `.env` at the app's actual origin instead of `*`, once you've confirmed what Electron sends.
- Put the backend behind HTTPS (e.g. a reverse proxy like Caddy or nginx with a certificate) rather than plain HTTP, since credentials and documents cross the network.

## What's already implemented

- Login / registration against the central database
- Four-document check (paste text or upload scan/PDF/image) — draft B/L required, others optional
- Server-side extraction via Claude, server-side rule engine:
  - ISO 6346 container check-digit validation
  - Container weight sum vs. declared total
  - Draft vs. invoice field cross-checks
  - Draft vs. container/seal list reconciliation (missing/extra containers, seal mismatches)
  - Draft vs. previous B/L informational diffing
- Every run stored in Postgres with the operator, timestamp, verdict, and full result — visible to the whole team under "History"

## Natural next steps

- Role-based permissions (e.g. only admins can override a HOLD verdict)
- Auto-updater for the desktop app (electron-updater, pointed at your own release server)
- Pulling documents automatically from a shared inbox/drive instead of manual paste/upload
- Configurable rule tolerances (weight rounding %, which fields are hard errors vs. warnings) exposed in an admin settings screen instead of hardcoded in `rules_engine.py`
