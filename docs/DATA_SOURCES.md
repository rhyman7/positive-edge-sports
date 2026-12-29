# Source register · 13 December 2026

The only public input approved for the bundled historical page is a hand-entered record of historical facts. No provider payloads, team logos, commentary, odds or player data. Review rights again before commercialization.

| Source | Scope, access and rights | Cadence, cost and failure policy |
|---|---|---|
| [NFL records](https://static.www.nfl.com/league/apps/league-site/media-guides/2025/GB.pdf#page=308) and [CFP results](https://collegefootballplayoff.com/sports/2019/5/22/history) | Independent transcription of dates, teams and scores for the 2024 playoffs. Link back in UI. [Facts](https://www.copyright.gov/help/faq/faq-protect.html) only. No license assumed for the underlying publications. | Fixed archive, manual verification, no API, limits or fees. Correct via new version. Reject partial bracket. |
| +EDGE holding page | Owner's existing public wordmark from github.io eebd4d0. Brand use only. | Local asset, no remote dependency. |
| [nflverse](https://github.com/nflverse/nflverse-data) | CC BY 4.0 repository. Verify specific release lineage, exclusions, attribution and modification notice before importing. No approval inferred for joined feeds. | Candidate batch input. Pin hashes and test dates and schema first. |
| [CFBD](https://collegefootballdata.com/terms) | API key. Commercial use allowed subject to terms, including restrictions on raw redistribution. Never expose key or raw responses. | Quota shared with basketball. No account connected. Review plan and caching before use. |
| [NWS](https://www.weather.gov/documentation/services-web-api) | Candidate US forecasts, identify client, cache by grid, review attribution. | Free with undisclosed rate threshold. Back off on errors, suppress stale conditions. |
| Existing boards and external injury, availability, odds, weather and premium feeds | Mixed upstream rights. No publication, including derived forecasts, pending field-level clearance. | Disabled. No runtime fetch, no retention of raw data in this repository. |

All other providers remain deferred. Unknown coverage, retention, commercial rights, usage ceilings and future pricing block activation. Require a named owner, audit date, permitted fields and fallback before adding any source.

## Local-only season review

No rights to externally distribute the generated page are assumed. Only local analysis of selected owner dashboard outputs is enabled. The app makes no direct request to commercial data services. Refresh reads up to five sets of Git objects, with UTC timestamps and pinned revisions available. It discards temporary source files after execution. The review page persists until its owner deletes it. Never publish the assembled page without renewed field-level review.

| Input | Private use in this build | Remaining review |
|---|---|---|
| nfl and cfb | Optional NFL provider event references are checked in memory for duplicate or changed assignments and omitted from output. Season manifests, weekly outcomes and filtered team EPA summaries. NFL recent injury category counts only. | Verify attribution and rights for nflverse, cfbfastR, ESPN and downstream joins. NFL feed age alone does not verify game status. |
| fb-value-board | Current event identity, kickoff, venue type, eligible wind estimates, aggregate errors from recorded forecasts, counts of changes to archived scores, probability records and freeze times by file week. Comparison values remain in local memory. Only the kickoff and ordered team codes from a conflicting original archive entry appear in the private matchup comparison. No book-by-book quotes, stakes, player fields or upcoming probabilities. | Upstream odds, weather and private feature lineage remain separate release gates. [Open-Meteo](https://open-meteo.com/) free API is for noncommercial use. Attribute the data and review commercial access before product use. |
| nba and cbb | hoopR-derived team histories, schedule and aggregated workloads from dashboard files. No individual logs in output. | [SportsDataverse data policy](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md) covers its own processing. Preserve [hoopR](https://github.com/sportsdataverse/hoopR-nba-data/blob/main/LICENSE.md) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) credit. Check underlying provider terms separately. |

### Expansion gates

| Sport | Research candidate | Decision |
|---|---|---|
| MLB | [Baseball Savant](https://baseballsavant.mlb.com/statcast_search) | Verify MLB terms and commercial availability before collecting pitch data. |
| NHL | [MoneyPuck](https://moneypuck.com/data.htm) | Free research terms do not establish commercial permission. Request rights before commercial use. |
| WNBA | [wehoop](https://github.com/sportsdataverse/wehoop-wnba-data) | Verify upstream coverage and rights, possession definition and season calendar independently. |
| Soccer | [StatsBomb open data](https://github.com/hudl/open-data) | Review the release license, branding and competition coverage. No assumption of rights to a current commercial feed. |

No calls or new commitments to these providers. Coverage, quota, retention, cadence and price must be established separately. Until then these leagues remain disabled.
