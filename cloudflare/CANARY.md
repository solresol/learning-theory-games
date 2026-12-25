# Cloudflare static assets canaries

Nothing in this change replaces the push-to-main Merah workflow. The manual canary
has no production routes or custom domains and runs on a GitHub-hosted Ubuntu runner.
The default manual input validates the build and Wrangler configuration without
deploying. No credential is needed until the deploy step is explicitly selected. Branch pushes validate but never deploy. The transformed MovieLens data are redistributed for this existing noncommercial educational demo under the linked original conditions; attribution is visible in the game.

## Build and validation

From a clean checkout, with Python 3.10+, Pandoc and Node 22:

```sh
python3 scripts/build-cloudflare-canary.py
npx --yes wrangler@4.135.0 deploy --dry-run --config cloudflare/learning-canary.toml
npx --yes wrangler@4.135.0 deploy --dry-run --config cloudflare/p3-canary.toml
```

Staging takes seven named games, CSS, a Pandoc-built index, and revision JSON for
learning-theory. The P3 staging serves the checked-in, embedded MovieLens game at
both / and /p3-recommendation-engine.html (no dataset download required). Production
vhost inventory maps p3.symmachus.org to this repo but the exact current vhost URL
inventory should be compared against the canary before migration. Generated files
are ignored; remove only the generated "dist/cloudflare" tree to rebuild locally.
The index template, repository source, scripts, instructions and metadata are not
public assets. Three chart-driven games still use existing third-party Chart.js CDN
dependencies. They must be smoke-tested in a normal internet-connected browser.
Verify that MovieLens attribution/licensing and the current public content match
before promoting a canary.

## Deployment and promotion (later)

1. Review/merge the canary workflow before first GitHub manual dispatch; GitHub
   requires the dispatch workflow on the default branch. Merge alone still runs
   the unchanged existing production workflow. Do not merge or deploy during
   the current preparation.
2. In the intended account, verify the two explicit canary Worker names are unused
   or owned by this migration and the account supports workers.dev. Add only the
   scoped account Workers deploy token and account ID to GitHub Actions as
   CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID. Do not use DNS-edit or global
   tokens here. No raw values in commands, repository or documentation.
3. Dispatch with deploy=false first; after that green run and independent
   authorization for public canaries, use deploy=true. Check each reported
   workers.dev URL follows redirects for /, /build.json, all seven learning game
   paths, /index-style.css, and the P3 root plus original .html path. Compare full
   revision JSON to the intended Git revision. Verify HTML, CSS and JSON MIME,
   unknown paths 404, interactive canvas and P3 game, and CDN chart initialization.
   Cloudflare's normal HTML handling redirects .html URLs to their extensionless
   path; validate existing bookmarks end-to-end before promotion. Check source
   file links and any additional current production paths.
4. Do not alter existing live DNS until a separate verified cutover. Record exact
   current records, proxy settings, TTL and routes (learning-theory.arithmetic.guru
   and p3.symmachus.org only); bind only those two custom domains after validation.
   Maintain the Merah publishing workflow and origin files during observation.
   Validate HTTPS, MIME, revision and legacy URLs on the actual domains from an
   external connection. Only after both are stable may a reviewed update retire
   this repository's Merah publishing path.

Rollback: before promotion, leave the production DNS and workflow unchanged; roll
back a canary version or remove the canary Worker only. After a later promotion,
remove only the new custom-domain binding and restore the exact recorded DNS
record/route (including proxy/TTL); verify existing Merah origin content and public
HTTPS when it is available. No other hostname or records are touched.
