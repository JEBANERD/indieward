# RUN THIS 2: guide site on Cloudflare Pages

**Time:** 15-25 min (add 5 min if you need a Cloudflare account).
**Why:** `.github/workflows/site.yml` builds the guide site on every push to `main`. It deploys to the Cloudflare Pages project `indieward`, but only once the repo has the two secrets below. Until then each run says "deploy skipped".
**Status (checked 2026-12-14):** no Cloudflare secrets in the repo; https://indieward.pages.dev doesn't resolve yet.

Click paths follow Cloudflare's docs, re-checked 2026-12-14 with no change ("Direct Upload" and "Use Direct Upload with continuous integration"). If a button name has moved, the same steps are in https://developers.cloudflare.com/pages/get-started/direct-upload/.

## A. Build the site folder (3 min)

In PowerShell, from the repo folder:

```powershell
python -m pip install "markdown-it-py>=3"
python site/build.py --out site/dist
```

**Done looks like:** `site\dist` holds `index.html`, `guide.html`, `spec.html` and `style.css`. (`site/dist` is gitignored.)

## B. Create the Pages project (5 min)

The workflow deploys into an existing project; it doesn't create one.

1. Log in at https://dash.cloudflare.com and go to **Workers & Pages**: https://dash.cloudflare.com/?to=/:account/workers-and-pages
2. Click **Create application** → **Get started** next to the Pages option → **Drag and drop your files**. (If you land on a Workers screen, look for the **Pages** tab or the "Looking to deploy Pages?" link.)
3. Project name: `indieward`, exactly. The workflow uses this name.
4. Drag the `site\dist` folder into the upload box, then click **Deploy site**.

**Done looks like:** a "Success" page with a link to `https://indieward.pages.dev` (if that subdomain is taken, Cloudflare adds a few characters; the project name stays `indieward`, which is all the workflow needs). Opening the link shows the IndieWard guide home page.

## C. Create the API token (5 min)

1. Go to **Account API tokens**: https://dash.cloudflare.com/?to=/:account/api-tokens
2. Click **Create Token**. Under **Custom Token**, click **Get started**.
3. **Token name:** `indieward-github-pages`
4. **Permissions:** one row: `Account` · `Cloudflare Pages` · `Edit`. Nothing else.
5. **Account Resources** (if shown): `Include` · your account.
6. Click **Continue to summary** → **Create Token**.
7. Copy the token now. Cloudflare shows it only once. Keep the tab open until step E.

## D. Copy the account ID (1 min)

On the **Workers & Pages** page, find **Account Details** and click the copy button next to **Account ID**. (Or press Ctrl+K anywhere in the dashboard, type `Copy account ID` and pick the result.)

## E. Add the two GitHub secrets (3 min)

1. Open https://github.com/JEBANERD/indieward/settings/secrets/actions
2. **New repository secret** → Name `CLOUDFLARE_API_TOKEN`, Secret: the token from C → **Add secret**.
3. **New repository secret** → Name `CLOUDFLARE_ACCOUNT_ID`, Secret: the ID from D → **Add secret**.

(Same thing from a terminal: `gh secret set CLOUDFLARE_API_TOKEN -R JEBANERD/indieward`, then `gh secret set CLOUDFLARE_ACCOUNT_ID -R JEBANERD/indieward`. Each one asks for the value, so it doesn't land in your shell history.)

## F. Let GitHub deploy it (3 min)

1. Open https://github.com/JEBANERD/indieward/actions/workflows/site.yml
2. Click **Run workflow** → Branch `main` → **Run workflow**.
3. Open the new run once it finishes (about 1 min).

**Done looks like:** the run is green, and the step **Deploy to Cloudflare Pages** ran (the "Deploy skipped" step was skipped). In Cloudflare, **Workers & Pages → indieward → Deployments** shows a new production deployment from a few minutes ago. From now on every push to `main` that touches the README, `docs/` or `site/` redeploys by itself.

## If it fails

- "Authentication error" / code 10000: the token is missing the `Cloudflare Pages · Edit` permission or belongs to another account. Make a new token (C) and replace the secret.
- "Project not found": the project name in B isn't exactly `indieward`.
- Paste the failing step's log into a Claude session in this repo.
