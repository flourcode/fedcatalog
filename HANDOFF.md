# FedCatalog — handoff notes

For whoever maintains this next: Mark, a developer, or an AI assistant given
this folder. Everything here is plain files; there is no server, database,
account or API key anywhere in the project.

## What the site is
A static website (plain HTML/CSS/JS) generated from public data about federal
software: FedRAMP Marketplace, the DoD Cyber Exchange list, GSA OneGov, and
live USAspending lookups in the browser. About 1,550 pages. Hosted by pointing
AWS Amplify at the GitHub repo; Amplify serves whatever is at the repo root.

## How it's built
`src/build.py` reads `src/data/snapshot.js` (a compact copy of FedRAMP's data,
produced by `src/build_snapshot.py`) plus the curated JSON files in `src/data`,
and writes the whole site to `dist/`. `src/verify.py` crawls the output and
fails on broken links, duplicate titles, missing canonicals or H1s.
`.github/workflows/nightly.yml` runs those three every night, copies `dist/`
to the repo root, commits if anything changed, and writes the newsletter draft
to `drafts/latest.html`. Amplify redeploys on the commit.

Rule: `src/` is the only thing anyone edits. The root is generated.

## Where each kind of change lives
See the table in README.md ("The one rule"). Short version: text in
`src/templates/*.js` and the copy blocks in `src/build.py`; facts in
`src/data/*.json`; the photo in `src/assets/`.

## Editorial rules the code enforces
No rankings, ratings, scores, sponsored placement or vendor edits to data.
No vendor logos; rows carry a single-initial monogram of the vendor name as a
visual anchor only (it is decorative, never an acronym).
Exact source status strings are preserved (FedRAMP Authorized/Ready/In
Process; DoD PA/PA-C/IATT/Suspended). "Runs on" (a FedRAMP relationship) is
kept distinct from "sold on a marketplace" (a search link unless an exact
listing is on file). USAspending figures are labeled a floor and split into
vendor-direct vs reseller. Every figure names its source and date. "Impact level" means the FedRAMP baseline an
offering was authorized against, never the FIPS-199 category of an agency system;
FedRAMP 2026 Certification Classes are a separate concept and are not mapped onto
impact levels. Charts on agency and category pages count authorization records, not
usage or spend. Keep these.

## The two FedRAMP files
`data.json` (daily) carries core information: descriptions, agencies, hosting,
contacts. `fedramp-status-changelog.json` (daily) is the authoritative status
timeline and runs a week or two ahead of `data.json` in both directions. The
build overlays the changelog's latest status onto each record (delistings and
new authorizations show up on time), adds light records for offerings the
changelog knows about but `data.json` doesn't yet (only with an event in the
last 365 days, so Initial Implementation listings appear without reviving
2018-era leftovers), flags pages where the two files disagree, and excludes
delisted offerings from lists and counts while keeping their pages.

## The changelog no longer names offerings (fixed Dec 17, 2026)
In late 2026 FedRAMP removed the vendor (`csp`) and offering (`cso`) names from `fedramp-status-changelog.json`; each row now has only the
FedRAMP ID. `build.py` crashed on that (`KeyError: 'csp'`) and the nightly job failed for weeks. Names now come from `change_names()` in
`build.py`, in this order: the daily record, FedRAMP's package file, then `src/data/changelog_names.json` (names saved from the old
changelog, plus any that `src/refresh_names.py` fetches each night from FedRAMP's `products/<ID>.json` files). An ID with no name anywhere
is left off the New page, the feed and the catalog until one appears. Nothing in the build reads `x['csp']` from the raw file any more.

## Refreshed data is saved nightly (since Dec 17, 2026)
The commit step used to restore all of `src/` from the repo before committing, which threw away each night's refreshed data: `src/data`
stayed at the September upload, and a night when FedRAMP was unreachable would have rebuilt the site from that. The job now saves five
machine-fetched files with each commit: `snapshot.js`, `changelog.json`, `fedramp-20x.json`, `changelog_names.json`, `dod_il.json`. It
saves them only after the build and link check pass. Hand-kept files (`onegov.json`, `crosswalk.json`, the `*_sites.json` files,
`marketplace_listings.json`) are never written by the job. The two `.prev.json` files are scratch copies and are not saved.

## New DoD listings in the newsletter draft cover 7 days
Each night the DoD refresh dates any row it has not seen before (`first_seen` in `dod_il.json`, set by `stamp_first_seen()` in
`build_snapshot.py`). The draft lists rows first seen in the last 7 days (`DOD_NEW_DAYS` at the top of `weekly_draft.py`), whatever
`--days` is. Rows already on the list when dating began carry an empty date and are never called new.

## The data file for QuotaBird
`build.py` (`quotabird_file()`) writes `data/quotabird.js` every night: authorized offerings, which agencies authorized them, what each
runs on, and current OneGov agreements. QuotaBird's market page loads it with a script tag to show where a product is cleared to run.
It is read by another site, so don't rename the file or its fields (`built`, `p`, `a`, `og`) without changing QuotaBird to match.

## Other generated outputs
`feed.xml` — RSS of the last 60 FedRAMP status changes (linked from every page's
head and the New page). `sitemap.xml` is an index of four sitemaps. The 20x page
reads `src/data/fedramp-20x.json` (FedRAMP's vendor-published certification
packages, refreshed nightly, keep-last-good); the parser tolerates the uneven
JSON vendors publish.

## If FedRAMP changes its data format
`data.json` is FedRAMP's "legacy" file. If it stops updating or changes shape,
`build_snapshot.py` is the only file that reads it (the `compact()` function).
The nightly job will fail and email; the site keeps serving the last good
version indefinitely. Point `SRC` at the replacement file and adjust field
names in `compact()`.

## Local rebuild (optional; the job does this nightly)
    python3 src/build_snapshot.py --refresh
    python3 src/build.py
    python3 src/verify.py
Requires Python 3 and `pip install pillow` (for the share image).

## Contacts and accounts to keep alive
Domain: fedcatalog.com (Route 53). Hosting: AWS Amplify. Email:
mark@fedcatalog.com (forwarding at the registrar). Newsletter: Kit.
Analytics: Google Analytics, ID in `src/templates/analytics.js`.
