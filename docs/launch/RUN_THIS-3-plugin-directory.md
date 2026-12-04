# RUN THIS 3: submit the plugin to Anthropic's plugin directory

**Time:** 15-25 min.
**Why:** once it's listed, people can find and install IndieWard from inside Claude without adding the marketplace by hand.
**Status (checked 2026-12-04):** not submitted. `claude plugin validate plugin --profile directory --strict` passes with nothing to report (Claude Code 2.1.312). The engine is on PyPI, so the install line in the plugin README (`pipx install "indieward[mcp]"`) works.

The form steps below come from Anthropic's docs ("Submit a plugin", https://claude.com/docs/plugins/submit). Claude couldn't open the portal itself because it needs your login, so a label may differ slightly. The order of the steps won't.

## Before you start

- A paid claude.ai plan (Pro, Max, Team or Enterprise). Free accounts can't submit.
- Your GitHub account connected on claude.ai with push access to `JEBANERD/indieward`. The portal offers to connect it if it isn't.
- The repo is public. Nothing else needed.

## Steps

1. Open https://claude.ai/directory/manage → **Submit new** → **Plugin bundle**. (Not "MCP connector".)
2. **Source**
   - Repository: `JEBANERD/indieward`
   - Plugin path: `plugin`
   - Branch or tag: leave empty (tracks `main`)
   - Click **Validate**. Expect no blocking findings. If any appear, copy them into a Claude session in this repo, push the fix, then click **Re-validate**.
3. **Listing details**: nothing to type. The name, description and version come from `plugin/.claude-plugin/plugin.json`, and the long description from `plugin/README.md`. Check it reads "indieward", version 0.1.1, MIT.
4. **Data handling**: four questions. Answers, taken from the privacy notes in `plugin-listing.md`:

   | Question | Answer |
   | --- | --- |
   | Reads or stores personal data? | Yes, on the user's own machine only. It stores the creator's name, an optional contact email, a signing key and fingerprints of their own files in the game folder (`.indieward/`, `indieward_out/`). There's no account, server or telemetry; nothing comes to us. |
   | Sends data to services other than its declared connectors? | Yes, only when the user runs the matching step. Timestamping: a SHA-256 digest to FreeTSA and the OpenTimestamps calendars. Ownership check: one request to the store page or store API the user names. Checking a suspect: one read of the suspect's store page and up to 12 of its images. Optional `watch run`: hashes to Software Heritage, and with the user's own token and `--accept-disclosure`, trap strings to GitHub code search or npm search. Optional TrustMark backend: downloads model weights from Adobe's host. No email, forms or store contact, ever. |
   | How long is data kept? | Until the user deletes it from their own project folder. IndieWard keeps nothing anywhere else. |
   | Intended for people under 18? | No. |

   If a question only allows yes/no, pick the yes/no above and paste the sentence into any details box.
5. **Compliance**
   - Contact email: your studio address (Anthropic uses it for questions about the submission).
   - Read the four acknowledgements and tick them. They point to the Anthropic Software Directory Terms and Policy; read those yourself before ticking.
6. **Review and submit**
   - How new versions arrive: **GitHub push webhook** (the default).
   - **Auto-publish passing versions**: leave off, so a reviewer publishes each version.
   - Click **Submit for review**.

**Done looks like:** the portal's **Submissions** list shows IndieWard as **Scanning**, then **In review**. Nothing to do until it says **Needs changes** (fix and re-validate) or **Published**. "Approved" alone isn't installable yet; only "Published" is. Anthropic doesn't promise a review time. Questions go to directory@anthropic.com.

## If the form asks for more

Anthropic's docs don't list these fields, but older forms had them. Copy from `plugin-listing.md`:

- **One-line:** Prove you made your indie game, spot clones, and draft takedowns you send yourself.
- **Description:** the "Description" section of `plugin-listing.md`.
- **Category:** the closest to game development. (`.claude-plugin/marketplace.json` says `productivity`; either is fine.)
- **Keywords:** game-dev, copyright, dmca, anti-clone, watermark, indie
- **Privacy policy URL:** https://github.com/JEBANERD/indieward/blob/main/docs/launch/plugin-listing.md#privacy-notes
- **Screenshots:** the six listed under "Screenshots to capture" in `plugin-listing.md`. Use the Lantern Moth test game (`examples/lantern-moth`) so no real game, trap value or suspect shows. Allow 15-20 more minutes.
