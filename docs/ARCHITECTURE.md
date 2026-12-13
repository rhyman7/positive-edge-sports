# Architecture

The local compiler validates two first-party CSVs, checks elimination order, sorts dates and embeds an explicit schema into a single offline document. JavaScript derives earlier-game statistics on selection. Notes stay in the browser. No network service, remote analytics, database or persistent server.

The separate preflight CLI reads existing weekly manifests and emits counts only. Never point the browser at a provider or include raw files in build inputs. Future private ingestion should normalize provider IDs to league, season, event, venue, team and player IDs. Append source observations with observed, available and fetched timestamps, schema version, correction parent and input digest. Deduplicate by source, key, observation time and digest. Quarantine failed batches, show delayed status and retry transient failures with bounded backoff. Require a reviewed allowlist between private processing and public snapshots.

Store statistics, player roles, injuries, weather, lines and feature sets as typed observations. Link model versions and frozen forecasts to those observations. Keep outcomes, grading revisions, evaluation cohorts and saved user research separate. Introduce indexed storage when history no longer fits a small static bundle.

## Implemented local path

refresh.py obtains one SHA per repository in disposable, shallow Git repositories without a working tree. It reads data files through a path allowlist. season.py handles football, basketball.py handles possession metrics and evaluation.py scores archived football records. The output has normalized matchup, team and dated result data plus aggregate evaluations. The browser uses a hash-authorized script and local storage. No player log, raw forecast row, market feed or credential is intended to enter the page.

Historical playoff codes and season codes are deliberately separate. For current football games the join requires a unique code-to-key mapping learned from weekly results and a corresponding team label in the board. Ambiguous aliases fail closed. A postseason college game can be board-only if both teams match. A missing historical key is never invented from a name. NBA and CBB matching uses source team IDs. Never apply football EPA to basketball.
