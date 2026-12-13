# Source register · 13 December 2026

The only public input approved for this development build is a hand-entered record of historical facts. No provider payloads, team logos, commentary, odds or player data. Review rights again before commercialization.

| Source | Scope, access and rights | Cadence, cost and failure policy |
|---|---|---|
| [NFL records](https://static.www.nfl.com/league/apps/league-site/media-guides/2025/GB.pdf#page=308) and [CFP results](https://collegefootballplayoff.com/sports/2019/5/22/history) | Independent transcription of dates, teams and scores for the 2024 playoffs. Link back in UI. [Facts](https://www.copyright.gov/help/faq/faq-protect.html) only. No license assumed for the underlying publications. | Fixed archive, manual verification, no API, limits or fees. Correct via new version. Reject partial bracket. |
| +EDGE holding page | Owner's existing public wordmark from github.io eebd4d0. Brand use only. | Local asset, no remote dependency. |
| [nflverse](https://github.com/nflverse/nflverse-data) | CC BY 4.0 repository. Verify specific release lineage, exclusions, attribution and modification notice before importing. No approval inferred for joined feeds. | Candidate batch input. Pin hashes and test dates and schema first. |
| [CFBD](https://collegefootballdata.com/terms) | API key. Commercial use allowed subject to terms, including restrictions on raw redistribution. Never expose key or raw responses. | Quota shared with basketball. No account connected. Review plan and caching before use. |
| [NWS](https://www.weather.gov/documentation/services-web-api) | Candidate US forecasts, identify client, cache by grid, review attribution. | Free with undisclosed rate threshold. Back off on errors, suppress stale conditions. |
| Existing boards and external injury, availability, odds, weather and premium feeds | Mixed upstream rights. No publication, including derived forecasts, pending field-level clearance. | Disabled. No runtime fetch, no retention of raw data in this repository. |

All other providers remain deferred. Unknown coverage, retention, commercial rights, usage ceilings and future pricing block activation. Require a named owner, audit date, permitted fields and fallback before adding any source.
