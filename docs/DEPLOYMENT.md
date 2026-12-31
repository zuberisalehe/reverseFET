# Deployment Guide

## Current deployment scope

The repository can be deployed to Vercel as a static, browser-only application. The timetable UI, client-side solver, CSV import/export, printable HTML, and timetable XML/XHTML export run in the browser. Vercel serves `atc-fet-7-14-2-ui.html` at the site root through `vercel.json`.

The current Python/Flask API and H2 database are for local development. They require a persistent Java process and a writable H2 file. They are not part of this Vercel static deployment. On Vercel, the app uses its browser storage and downloadable project backups; H2-backed project sync is unavailable.

## Deploy through the Vercel dashboard

1. Push this repository to GitHub.
2. In Vercel, create a project and import `zuberisalehe/reverseFET`.
3. Use the repository root as the project root.
4. Select the **Other** framework preset.
5. Leave the build command and install command empty. No build step is needed for the static app.
6. Deploy. The rewrite in `vercel.json` serves the app at `/`.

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

- Project data is stored in the browser on that device and browser profile.
- Use the app's project backup export and import to move data between browsers or devices.
- Timetable generation and timetable exports remain available in the browser.
- `/api/health` and `/api/project` are not provided by the static Vercel deployment.

## Deploying the Python/H2 backend

Do not expose the current local Flask/H2 service directly to the public internet. It binds to loopback, has no authentication, and stores data in a local H2 file. Vercel's static deployment does not run `backend/run.ps1` or provide durable storage for that file.

To provide shared, durable project storage in production, the backend needs a production hosting target and persistent managed database. Update the API configuration and security model for that target, then point the frontend at the deployed API using HTTPS and appropriate authentication. The current Vercel deployment is frontend-only until that work is completed.

For local development with Flask and H2, follow [the backend README](../backend/README.md).
