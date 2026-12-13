# Architecture

The local compiler validates two first-party CSVs, checks elimination order, sorts dates and embeds an explicit schema into a single offline document. JavaScript derives earlier-game statistics on selection. Notes stay in the browser. No network service, remote analytics, database or persistent server.

The separate preflight CLI reads existing weekly manifests and emits counts only. Never point the browser at a provider or include raw files in build inputs. Future private ingestion should normalize provider IDs to league, season, event, venue, team and player IDs. Append source observations with observed, available and fetched timestamps, schema version, correction parent and input digest. Deduplicate by source, key, observation time and digest. Quarantine failed batches, show delayed status and retry transient failures with bounded backoff. Require a reviewed allowlist between private processing and public snapshots.

Store statistics, player roles, injuries, weather, lines and feature sets as typed observations. Link model versions and frozen forecasts to those observations. Keep outcomes, grading revisions, evaluation cohorts and saved user research separate. Introduce indexed storage when history no longer fits a small static bundle.
