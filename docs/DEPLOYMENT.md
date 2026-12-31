# Deployment Guide

## Current deployment scope

The repository can be deployed to Vercel as a static, browser-only application. The timetable UI, client-side solver, CSV import/export, printable HTML, and timetable XML/XHTML export run in the browser. Vercel serves `atc-fet-7-14-2-ui.html` at the site root through `vercel.json`.

The Python/Flask API and H2 database are separate from this Vercel static deployment. A Render Docker service definition is included to run the API with Java 17 and H2 on a mounted persistent disk. The UI accepts an API base URL in its `atc-api-base` meta tag; it is blank by default, so the current Vercel deployment continues to use browser storage until a backend URL is configured.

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

The repository includes a `Dockerfile` and `render.yaml` for a Render web service. The blueprint mounts a 1 GB persistent disk at `/var/data`; H2 is configured to write its database there. Render persistent disks require a paid web service, and disk capacity is billed separately. Check [Render disk documentation](https://render.com/docs/disks) and [current pricing](https://render.com/pricing) before creating the service. A free service without a persistent disk would lose H2 changes after restarts or deploys.

Before connecting the public Vercel UI, add user authentication to the API. The current project API allows reads and writes without login; CORS restricts browser origins but is not authentication. After authentication and backend deployment, set the `atc-api-base` meta tag to the backend HTTPS origin and set `ATC_FRONTEND_ORIGIN` on the API service to `https://reversefet-atc.vercel.app`, then redeploy the frontend. Keep JSON project backups as a recovery path.

For local development with Flask and H2, follow [the backend README](../backend/README.md).
