# RUN THIS 1: PyPI trusted publishing

**Status (checked 2026-12-04): already set up. Nothing to do now.**

- https://pypi.org/project/indieward/ lists 0.1.0 and 0.1.1. Both were uploaded by `release.yml` and carry PyPI provenance.
- The GitHub environment `pypi` exists, with JEBANERD as required reviewer, and the repository variable `PYPI_PUBLISH` is `true` (set 2026-11-30).
- The v0.1.1 release run (2026-11-30) passed all three jobs, including "publish to PyPI".

What's left is one click on every release.

## Each release: approve the PyPI upload (1-2 min)

1. Push the tag as in `docs/releasing.md`.
2. Open https://github.com/JEBANERD/indieward/actions/workflows/release.yml and click the run named after the tag (for example `v0.1.2`).
3. After "attest + GitHub release" turns green, a yellow banner shows **publish to PyPI** waiting for review. Click **Review deployments**.
4. Tick **pypi**, then click **Approve and deploy**.

**Done looks like:** "publish to PyPI" turns green. Within a few minutes https://pypi.org/project/indieward/ shows the new version, and `pipx install --force "indieward[mcp]"` installs it.

## Optional: confirm the setup yourself (3 min)

1. Log in at https://pypi.org, open https://pypi.org/manage/project/indieward/settings/publishing/.
2. Under the current publishers you should see one GitHub entry: repository `JEBANERD/indieward`, workflow `release.yml`, environment `pypi`. No API tokens are needed; delete any old `indieward` token under Account settings → API tokens if you made one.
3. https://github.com/JEBANERD/indieward/settings/environments → `pypi` shows "Required reviewers: JEBANERD".

## Only if it ever has to be redone (10-15 min)

For example after deleting the publisher or renaming the repo or workflow.

1. https://pypi.org/manage/project/indieward/settings/publishing/ → **GitHub** tab. (For a project that doesn't exist on PyPI yet, use https://pypi.org/manage/account/publishing/ instead and also fill in the PyPI project name `indieward`.)
2. Fill in exactly:

   | Field | Value |
   | --- | --- |
   | Owner | `JEBANERD` |
   | Repository name | `indieward` |
   | Workflow name | `release.yml` |
   | Environment name | `pypi` |

3. Click **Add**. The publisher appears in the list above the form.
4. GitHub: https://github.com/JEBANERD/indieward/settings/environments → **New environment** → name `pypi` → **Configure environment** → tick **Required reviewers**, add `JEBANERD` → **Save protection rules**.
5. GitHub: https://github.com/JEBANERD/indieward/settings/variables/actions → **New repository variable** → name `PYPI_PUBLISH`, value `true` → **Add variable**.

PyPI's own guide: https://docs.pypi.org/trusted-publishers/
