# adviSU web app

Next.js (App Router), React, TypeScript, Tailwind. Setup and commands for the whole project:
[`../DEVELOPERS.md`](../DEVELOPERS.md). Design rules: [`../docs/design_system.md`](../docs/design_system.md).

| Command | What it does |
|---|---|
| `npm run dev` | Development server on <http://localhost:5173> |
| `npm test` | Vitest |
| `npm run typecheck` | Route types and TypeScript |
| `npm run build` | Static site in `out/` |
| `npm run preview` | Serves `out/` on port 5173 |

`NEXT_PUBLIC_API_URL` sets the API address at build time (default `http://127.0.0.1:8000`; the nginx
image uses `/api`).

## Layout

```text
src/app/            routes: one page.tsx per address; (app)/ holds the signed-in pages
src/screens/        the pages themselves
src/components/     ui/ (primitives), layout/ (frame, guards), chat/, scrum/, brand/
src/contexts/       sign-in state and interface language
src/hooks/          shared hooks; hydrated.ts reads browser state safely
src/lib/            API client and pure helpers
src/data/           content of /dev and of the technology guide on /scrum
src/localization/   resources.ts, the only translation file (Turkish and English)
src/design/         tokens.json, the source of colours, type and motion
src/test/           Vitest suite
```

## Rules that keep the build working

- The site is a static export. Every page runs in the browser with a token from the API, so there are
  no route handlers, server actions or middleware.
- A file that uses a React hook and is imported from `src/app/` needs `"use client"` at the top.
- Read the token, language and theme through `src/hooks/hydrated.ts`, not directly from
  `localStorage` during render.

## Design acknowledgement

The weekly schedule builder is an original AdviSU implementation inspired by
[aburakayaz/SUchedule](https://github.com/aburakayaz/suchedule), an MIT-licensed schedule-building
interface created for Sabancı University students. The acknowledgement is also shown as a visible
link in the schedule page header.
