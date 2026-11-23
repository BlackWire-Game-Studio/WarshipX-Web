# WarshipX-Web

A small single-page site listing the team's WarshipX work. It is served by `nginx:1.27-alpine` on port 80 (see `Dockerfile` and `nginx.conf`) and deployed with Dokploy.

Routes (client-side, History API; nginx sends every non-file path to `index.html`):

- `/` home with the two cards
- `/adi` Adi's work
- `/jd` JD's work
- `/adi/looty-island` the Looty Island status page
- anything else shows the in-app "not found" view

Files: `index.html` (shell and one `<template>` per view), `assets/app.js` (router), `assets/theme.js` (Tailwind theme), `assets/site.css`, `looty-island/img/` (pictures).

## Refresh the Looty Island page

1. Run, from this folder:
   ```sh
   python tools/make_looty_fragment.py <path to WarshipX>/docs/design/looty_island/status_site
   ```
   It copies the status page's `index.html` content into the `view-looty` template (image paths made absolute, the "Adi's work" back link added) and its `img/` folder to `looty-island/img/`.
2. Commit and push to `main`.
3. Redeploy the `warshipx-web` application in Dokploy.

## Run locally

```sh
docker build -t warshipx-web . && docker run --rm -p 8080:80 warshipx-web
```
