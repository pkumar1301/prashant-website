# prashant-website

Personal site of Prashant Kumar, served at https://www.pkumarpmleader.com (the bare
domain pkumarpmleader.com redirects to www). It is also where his NFC business card
points, so the URL must not change.

Plain static files, no framework and no build on the server: `index.html`,
one folder per page, `styles.css`, `main.js` and the images under `assets/`.

Pages: Home (`/`), `/work/`, `/about/`, `/experience/`, `/portfolio/`,
`/mit-sloan/`, `/teaching/`, `/contact/`, plus the hand-written `/articles/`.

## Run it locally

```sh
python3 -m http.server 4173
# open http://localhost:4173
```

## Change content

- All page text lives in `content/site.json`. Edit it, then run
  `python3 scripts/build-pages.py` and commit the regenerated pages. Do not edit
  the generated `index.html` files by hand; the next build overwrites them.
- Keep new claims to what he has published or approved.
- Portfolio builds are the `portfolio` list in `site.json`. A build with an
  `image` gets a picture card (960x720 `.webp` in `assets/`); one without goes
  under "Teaching tools and prototypes". Left out on purpose: Jungle Soldier 3D,
  and the Financial Accounting Game and Cohort career platform (they use
  proprietary data).
- The downloadable CV is `assets/cv/Prashant-Kumar-CV.pdf`: the executive search
  ("Agreed Format") CV with the phone number removed. Replace the file to update it.
- Articles are hand-written HTML in `articles/`; their nav matches the generated pages.
- Contact details for "Save contact" live in `scripts/build-vcard.mjs`. After
  editing them, run `node scripts/build-vcard.mjs` and commit the new
  `prashant-kumar.vcf`. The phone number is left out on purpose.
- No work-authorization line on the site, on purpose.

## Hosting (AWS Amplify)

- Amplify app connected to this repo, branch `main`. `amplify.yml` copies the
  site into `public/` (a new page folder must be added to its `cp` line) and publishes it; `customHttp.yml` sets security headers
  and serves the `.vcf` as `text/vcard`.
- Custom domain `pkumarpmleader.com` with the `www` subdomain (Amplify Console,
  Hosting, Custom domains). The bare domain redirects to `www` with a 301 set in
  Spaceship, where both domains are registered.
- `pkumarpmlead.com` was the first domain bought by mistake. It is not attached
  to Amplify: a 301 URL redirect in Spaceship sends it, with or without `www`,
  to `https://www.pkumarpmleader.com/`.
- Rewrite for unknown paths: `/<*>` to `/404.html` with status 404.

## Photo credits

The panel photo in Talks, press and writing is from EL ESPAÑOL's VI Observatorio
5G (Madrid, July 2025).
