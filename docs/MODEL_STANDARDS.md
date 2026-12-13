# Forecast gates

Freeze event ID, cutoff, model and feature versions, market time, availability, weather, uncertainty, output, coverage and lineage. Enforce latest input availability ≤ forecast time < kickoff. Corrections append. Exclude invalid builds with counts. Segregate reconstructed rows. Handle ties explicitly before defining targets.

Use walk-forward training, an untouched final holdout, simple and same-time market benchmarks and a full schedule denominator. For binary outcomes check finite probabilities in [0,1], mean squared probability error (Brier), log loss and reliability bins with uncertainty. For scores report MAE, RMSE and interval coverage. Publish negative results, drift, exceptions and sample sizes. No claims based on selected flags. See [Gneiting and Raftery](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf).
