# Forecast gates

Freeze event ID, cutoff, model and feature versions, market time, availability, weather, uncertainty, output, coverage and lineage. Enforce latest input availability ≤ forecast time < kickoff. Corrections append. Exclude invalid builds with counts. Segregate reconstructed rows. Handle ties explicitly before defining targets.

Use walk-forward training, an untouched final holdout, simple and same-time market benchmarks and a full schedule denominator. For binary outcomes check finite probabilities in [0,1], mean squared probability error (Brier), log loss and reliability bins with uncertainty. For scores report MAE, RMSE and interval coverage. Publish negative results, drift, exceptions and sample sizes. No claims based on selected flags. See [Gneiting and Raftery](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf).

## Implemented retrospective validation

Only archived games with a matching final in the weekly schedule, consistent side codes, exact kickoff time and matching scores can enter. Reject duplicate college event IDs across the archive, backfilled games, known-bad timestamps and unavailable outcomes. IDs and scores from two pipelines may depend on shared upstream sources.

- Probability cohort uses the recorded freeze strictly before kickoff and requires a valid live log at or before that freeze. Exclude ties and any non-finite or out-of-range probability. Score the same rows for raw, adjusted and market. Report binary Brier, natural log loss with a 1e-15 floor on the realized probability, and five equal-width calibration bins. Home denotes the designated side even at neutral venues.
- Point cohort uses the last valid live row at least one hour before kickoff. Home margin equals home points minus away points. Positive market spreads in these logs mean a home advantage. Use identical rows for raw, projected and market margin and total. Reject partial fields. The change study compares that cohort with its subset having an earlier observation at least 24 hours out.
- Calendar sensitivity omits each UTC ISO week in turn and reports the range of adjusted minus market mean Brier errors. Few weeks, correlated teams, coverage gaps, changing versions and shared market information rule out strong claims. Revisions need not correspond to every build because the source records changes.
- No refit or tuning took place. This is output replay. An independent walk-forward training audit still needs versioned raw features with actual availability times, model versions, reproducible preprocessing and an untouched holdout. Keep operational probabilities off the public page.
