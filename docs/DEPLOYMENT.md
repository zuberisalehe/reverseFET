# Deployment Guide

## Current deployment scope

The repository can be deployed to Vercel as a static, browser-only application. The timetable UI, client-side solver, CSV import/export, printable HTML, and timetable XML/XHTML export run in the browser. Vercel serves `atc-fet-7-14-2-ui.html` at the site root through `vercel.json`.

The Python/Flask API is deployed as a Vercel Function and uses Neon PostgreSQL through the server-only `DATABASE_URL` environment variable. Local development can continue to use the H2 file database. Vercel serves the HTML from Flask, and the project API is on the same origin.

## Deploy through the Vercel dashboard

1. Push this repository to GitHub.
2. In Vercel, create a project and import `zuberisalehe/reverseFET`.
3. Use the repository root as the project root.
4. Vercel detects the Flask framework from the Python project settings.
5. Set `DATABASE_URL`, `ATC_ADMIN_USERNAME` (optional; default `admin`), `ATC_ADMIN_PASSWORD`, and `ATC_SESSION_SECRET` as sensitive environment variables. The environment-seeded administrator can create teacher and student accounts from Users & access after signing in.
6. Deploy. Flask serves the UI at `/` and the project database API under `/api`.

## Deploy with the Vercel CLI

From the repository root, run:

```sh
vercel
```

Follow the prompts to link the project, then run:

```sh
vercel --prod
```

## Using the app after deployment

- When Neon environment variables are configured and the admin signs in, project data is stored in Neon and restored for the shared workspace.
- Without Neon configuration, the app keeps using browser storage.
- Use the app's project backup export and import to move data between browsers or devices.
- Timetable generation and timetable exports remain available in the browser.
- `/api/health`, `/api/session`, `/api/login`, and `/api/project` are served by the Vercel Flask function.

## Neon Free database setup

The Neon Free plan includes a PostgreSQL database with a 1 GB storage allowance and 100 compute-hours per project per month. Compute scales to zero after 5 minutes without use, then wakes on the next request. Neon may suspend database compute after the monthly allowance is exhausted. See [Neon plan limits](https://neon.com/docs/introduction/plans).

The Vercel/Neon integration provisions a database and stores its pooled connection string as `DATABASE_URL`; the password stays in Vercel environment variables and is never placed in the HTML. The API requires `ATC_ADMIN_PASSWORD` and `ATC_SESSION_SECRET`; it refuses database reads and writes if either is missing. Keep JSON project backups as a recovery path. Neon Free is a usage-limited free plan, not a time-limited trial.

For local development with Flask and H2, follow [the backend README](../backend/README.md).
