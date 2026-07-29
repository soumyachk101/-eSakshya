# Task 005 — Frontend scaffold: Vite + Tailwind + router + typed API wrapper

Status: ACTIVE
Depends on: none
Risk: low
Estimated size: M

## Objective

Stand up the frontend per `02-TRD.md` §2: Vite + React + TypeScript, Tailwind, three empty
routes, and a typed `lib/api.ts` fetch wrapper. This is the other half of the H0-H2 gate
(`make demo` must start this process). Does not depend on the backend existing — only on the
API conventions already documented in `05-API-SPEC.md` §1.

## In scope

- Vite + React + TypeScript project under `frontend/`: `package.json`, `vite.config.ts`,
  `tsconfig.json`, `index.html`, `src/main.tsx`
- Tailwind CSS: `tailwind.config.js`, `postcss.config.js`, `src/index.css` with `@tailwind`
  directives
- `react-router-dom` wired in `src/App.tsx` with 3 routes: `/` → `ReceiverCheck`,
  `/network` → `AnalystNetwork`, `/evidence` → `EvidenceStudio`
- `src/pages/ReceiverCheck.tsx`, `src/pages/AnalystNetwork.tsx`, `src/pages/EvidenceStudio.tsx`
  — placeholder components, each rendering only a heading naming the screen
- `src/lib/api.ts` — typed generic fetch wrapper:
  `async function apiFetch<T>(path: string, init?: RequestInit): Promise<T>`, base URL from
  `import.meta.env.VITE_API_BASE` (default `http://localhost:8000`), and an `ApiError` type
  matching the error envelope in `05-API-SPEC.md` §1 (`{ error: { code, message, field? } }`),
  thrown on non-2xx responses
- `frontend/.env.example` documenting `VITE_API_BASE`

## NOT in scope

- Cytoscape.js graph rendering (H22-H28 milestone)
- Recharts metrics panel (H22-H28 milestone)
- Any real API call from a page component — `apiFetch` exists and is typed, but no route
  calls it yet
- `frontend/src/lib/types.ts` (the API-spec-mirrored types file named in CLAUDE.md) — deferred
  until a real endpoint is wired against a real type; creating it empty now is speculative
- Any real page content beyond a placeholder heading

## Acceptance criteria

- [ ] `npm install && npm run build` succeeds with zero TypeScript errors (`tsc --noEmit` clean)
- [ ] `npm run dev` serves the app; visiting `/`, `/network`, `/evidence` renders the
      corresponding placeholder heading
- [ ] A Tailwind utility class visibly applies on at least one placeholder page (not just
      present in config)
- [ ] `src/lib/api.ts` exports `apiFetch<T>` with no `any` in its signature, and an `ApiError`
      type matching the `05-API-SPEC.md` §1 error envelope shape

## Expected files

- frontend/package.json
- frontend/vite.config.ts
- frontend/tsconfig.json
- frontend/tailwind.config.js
- frontend/postcss.config.js
- frontend/index.html
- frontend/.env.example
- frontend/src/main.tsx
- frontend/src/App.tsx
- frontend/src/index.css
- frontend/src/pages/ReceiverCheck.tsx
- frontend/src/pages/AnalystNetwork.tsx
- frontend/src/pages/EvidenceStudio.tsx
- frontend/src/lib/api.ts

## Notes

- Assumption: `react-router-dom` is the router — the build plan says "router" without naming
  one; it's the boring standard choice for Vite + React and nothing in the docs contradicts it.
- Assumption: Vite dev server on its default port 5173 — task 006 (`make demo`) assumes this.
