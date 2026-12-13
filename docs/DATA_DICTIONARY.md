# Postseason v1

teams.csv maps globally unique archive codes to league and display name. playoffs-v1.csv uses league prefix and two digits as immutable event ID. Date is the Eastern calendar date, round runs from 1 to 4. a and b indicate display order, never home advantage. pa and pb are final points including overtime. No ties in this bracket.

For team T, include games involving T strictly earlier than the selected date. Scored and allowed are arithmetic means over those games. Margin averages scored minus allowed before rounding to one decimal. No earlier observation means unavailable. Team statistics use all rounds. No adjustment for strength, home field, possession count or playoff selection. The bracket itself reveals advancement, so this is retrospective research only.
