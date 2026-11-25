# WarshipX-Web

A small single-page site listing the team's WarshipX work. It is served by `nginx:1.27-alpine` on port 80 (see `Dockerfile` and `nginx.conf`) and deployed with Dokploy.

Routes (client-side, History API; nginx sends every non-file path to `index.html`):

- `/` home with the two cards
- `/adi` Adi's work
- `/jd` JD's work
- `/jd/clan-house`, `/jd/saint-seller`, `/jd/pirate-shack`, `/jd/brigantine`, `/jd/sloop`, `/jd/shallop`, `/jd/arsenal` JD's projects
- `/adi/looty-island` the Looty Island status page
- `/naim` Naim's work, `/naim/main-menu` the main menu and the captain's look
- anything else shows the in-app "not found" view

Files: `index.html` (shell and one `<template>` per view), `assets/app.js` (router), `assets/theme.js` (Tailwind theme), `assets/site.css`, `looty-island/img/`, `jd-img/` and `naim-img/` (pictures).

## Refresh the Looty Island page

1. Run, from this folder:
   ```sh
   python tools/make_looty_fragment.py <path to WarshipX>/docs/design/looty_island/status_site
   ```
   It copies the status page's `index.html` content into the `view-looty` template (image paths made absolute, the "Adi's work" back link added) and its `img/` folder to `looty-island/img/`.
2. Commit and push to `main`.
3. Redeploy the `warshipx-web` application in Dokploy.

## Refresh JD's pages

1. Edit `PROJECTS` in `tools/make_jd_pages.py` (a new project also needs its route in `assets/app.js`).
2. Run `python tools/make_jd_pages.py <path to WarshipX>` (needs Pillow; a second folder may hold pictures that are still on an open pull request, at the same paths). It rebuilds `jd-img/` and the JD templates in `index.html`.
3. Commit, push and redeploy as above.

## Refresh Naim's pages

1. Edit `PROJECTS` in `tools/make_naim_pages.py` (a new project needs no new route: `/naim/<slug>` is found from its template).
2. Run `python tools/make_naim_pages.py <screenshots folder>` (Pillow if installed, otherwise Windows' own imaging). It rebuilds `naim-img/` and the Naim templates in `index.html` (between `NAIM:START` and `NAIM:END`), and touches nothing of Adi's or JD's.
3. Commit, push and redeploy as above.

## Run locally

```sh
docker build -t warshipx-web . && docker run --rm -p 8080:80 warshipx-web
```
