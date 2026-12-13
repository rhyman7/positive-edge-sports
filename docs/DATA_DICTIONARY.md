# Postseason v1

teams.csv maps globally unique archive codes to league and display name. playoffs-v1.csv uses league prefix and two digits as immutable event ID. Date is the Eastern calendar date, round runs from 1 to 4. a and b indicate display order, never home advantage. pa and pb are final points including overtime. No ties in this bracket.

For team T, include games involving T strictly earlier than the selected date. Scored and allowed are arithmetic means over those games. Margin averages scored minus allowed before rounding to one decimal. No earlier observation means unavailable. Team statistics use all rounds. No adjustment for strength, home field, possession count or playoff selection. The bracket itself reveals advancement, so this is retrospective research only.

## Season review

Football raw and opponent-adjusted EPA values are expected points per eligible play. Net is adjusted offense less adjusted EPA allowed. Aggregates can differ by 0.001 after source rounding. League rank uses source precision. The NFL fit filters extreme win probabilities. College uses score and period filters. Success uses upstream labels. Weekly injury counts count entries dated in the preceding seven days of a recent report. No confirmed lineup inference. Wind is suppressed for board snapshots older than six hours.

Basketball offense and defense use points per 100 estimated possessions. Net is the difference between adjusted ratings. Equal displayed net ratings share rank. Pace is possessions per game. Five-player workload is computed among reported positive-minute appearances, by total minutes. Compare the average of five individual season minute averages with their last five appearance averages. Missing appearances and rotation changes limit interpretation.

Matchup percentiles count teams below a value plus half those tied, divided by the rated pool. Research lab filters Eastern dates and combined points, then takes the most recent selected games. Leaving one observation out at a time measures influence, not prediction uncertainty. Historical logs use season identity mappings and exclude unsupported opponents. Current ratings are never presented as historical features for the selected lab date.
