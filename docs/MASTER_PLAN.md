# Positive Edge Sports · product requirements

US research platform for accessible, evidence-based football analysis. Requirements below describe intended scope. See PROGRESS.md for actual delivery.

# 9. Primary User Requirements

Design around the following 25 user requirements identified in the market research:

1. Accurate and current information.
2. Comprehensive matchup analysis.
3. Injury and lineup information.
4. Current market information and odds comparisons.
5. Reliable game and player projections.
6. Historical team and player performance.
7. Advanced statistical analysis.
8. Easy-to-understand visualizations.
9. Player usage and opportunity statistics.
10. Historical player prop performance.
11. Opening and historical line movement.
12. Opponent-specific matchup statistics.
13. Fast and intuitive navigation.
14. Transparent prediction methodologies.
15. Historical prediction accuracy.
16. Probability and uncertainty estimates.
17. Fair probability and market comparisons.
18. Customizable statistical filters.
19. Weather and environmental factors.
20. Rest, travel, and scheduling context.
21. Mobile-friendly research tools.
22. Personalized dashboards.
23. Research and performance tracking.
24. AI-assisted statistical research.
25. Public market participation information where reliable and relevant.

Treat this ranking as a research-informed product hypothesis rather than a measured customer survey.

Prioritize features that reduce research time, improve understanding, increase reliability, and provide meaningful context.

---

# 10. Target User Personas

Support multiple levels of analytical knowledge through progressive disclosure.

### Recreational users

Require accessible statistics, concise explanations, understandable charts, and intuitive navigation.

### Intermediate users

Require advanced statistics, historical trends, filters, matchup comparisons, and meaningful context.

### Advanced analytical users

Require opponent-adjusted metrics, statistical distributions, forecasting methods, historical research, and validation tools.

### Professional researchers

Require reliable historical data, documented methodologies, reproducibility, data exports where authorized, and advanced analytical functionality.

### Player-focused researchers

Require player usage, role changes, historical distributions, injuries, minutes, and opportunity metrics.

### Daily fantasy researchers

Require projected opportunity, roster context, lineup information, and historical player performance.

### Sports analytics enthusiasts

Require interactive statistics, research tools, historical data, and educational functionality.

Initially prioritize intermediate and analytically oriented users while maintaining accessibility for less experienced users.

---

# 11. Sports Coverage

Design a sport-independent core architecture that supports different sport-specific statistical systems.

Implement sports in phases rather than attempting to launch everything simultaneously.

Recommended initial order:

1. NFL
2. College football
3. NBA
4. College basketball
5. MLB
6. NHL
7. WNBA
8. Soccer

Adjust the order when existing infrastructure, seasonal timing, licensing, or customer demand supports a better decision.

Never assume that a forecasting methodology effective for one sport will be equally effective for another.

---

# 12. Sport-Specific Statistical Requirements

## NFL

Support:

- Expected points added per play
- EPA per dropback
- Rushing EPA
- Success rate
- Completion percentage over expectation
- Explosive play rates
- Pressure rates
- Sack rates
- Offensive line performance
- Defensive efficiency
- Passing and rushing efficiency
- Early-down performance
- Third-down performance
- Red-zone performance
- Neutral game-script statistics
- Special teams
- Strength of schedule
- Opponent-adjusted ratings
- Quarterback performance
- Snap share
- Target share
- Route participation
- Carries and touches
- Player availability
- Rest and travel
- Weather and stadium conditions

## College football

Support:

- Opponent-adjusted EPA
- Opponent-adjusted success rate
- Strength of schedule
- Strength of record
- Explosiveness
- Finishing drives
- Points per scoring opportunity
- Field position
- Special teams
- Quarterback efficiency
- Offensive line performance
- Conference strength
- Returning production
- Transfers
- Coaching changes
- Player availability
- Garbage-time-adjusted statistics
- Venue and environmental factors

## NBA

Support:

- Offensive rating
- Defensive rating
- Net rating
- Pace
- Effective field goal percentage
- True shooting percentage
- Turnover percentage
- Rebounding percentages
- Free throw rate
- Usage rate
- Minutes
- Touches
- Potential assists
- Shot attempts
- Player tracking where available
- On/off statistics
- Lineup combinations
- Defensive matchup context
- Injury-driven role changes
- Rest and back-to-back scheduling

## College basketball

Support:

- Adjusted offensive efficiency
- Adjusted defensive efficiency
- Adjusted tempo
- Strength of schedule
- Effective field goal percentage
- Turnover rates
- Offensive rebounding
- Defensive rebounding
- Free throw rate
- Three-point attempt rate
- Experience
- Rotation depth
- Returning minutes
- Home, away, and neutral-court performance

## MLB

Support:

- FIP
- xFIP
- ERA and expected ERA
- Strikeout and walk rates
- Pitch velocity
- Pitch movement
- Spin rates
- Pitch mix
- wOBA
- xwOBA
- wRC+
- Barrel rate
- Hard-hit rate
- Exit velocity
- Launch angle
- Batter and pitcher handedness
- Pitch-type performance
- Bullpen workload
- Park factors
- Weather
- Confirmed lineups
- Projected plate appearances
- Defensive performance

## NHL

Support:

- Expected goals
- Expected goals against
- Shot-attempt share
- High-danger chances
- Goals saved above expected
- Goaltending performance
- Power play
- Penalty kill
- Ice time
- Shot attempts
- Line combinations
- Starting goalie status
- Shooting percentage
- Save percentage
- Rest and travel

## WNBA

Support:

- Offensive and defensive ratings
- Net rating
- Pace
- Player usage
- Minutes
- Shooting efficiency
- Rebounding
- On/off statistics
- Lineup performance
- Availability and injuries
- Role changes
- Scheduling and travel

## Soccer

Support:

- Expected goals
- Non-penalty expected goals
- Expected goals against
- Expected assists
- Shot quality
- Pressing metrics
- PPDA
- Field tilt
- Progressive passes
- Chance creation
- Set-piece performance
- Player minutes
- Starting lineups
- League strength
- Rest and travel

Only display metrics that are available from authorized sources and can be calculated reliably.

---

# 13. Core Application Structure

Design the application around the following major sections.

## Today

- Daily game schedule
- Research overview
- Important contextual updates
- League and date filters
- Saved matchups
- Data freshness indicators

## Sports

Dedicated research environments for each supported sport.

## Team Statistics

- Traditional statistics
- Advanced statistics
- Opponent-adjusted metrics
- Rankings
- Historical performance
- Situational analysis
- Comparative visualizations

## Matchup Center

Comprehensive team-versus-team research pages.

## Player Research

- Player statistics
- Historical game logs
- Opportunity metrics
- Role and usage changes
- Statistical distributions
- Opponent context
- Injury and availability information

## Market Data

- Opening and current lines
- Historical market movement
- Source timestamps
- Market-implied probabilities
- Cross-source comparisons where authorized
- Appropriate uncertainty and pricing context

## Projections

- Game-level forecasts
- Player-level forecasts
- Forecast distributions
- Model explanations
- Uncertainty estimates
- Model version information

## Research Lab

- Historical statistical queries
- Custom filters
- Comparison tools
- Backtesting
- Scenario analysis
- Research exports where permitted

## Performance Center

- Historical forecasts
- Statistical model evaluation
- Calibration
- Market benchmarks
- Methodologies
- Version history

## My Workspace

- Saved matchups
- Saved queries
- Research notes
- Personal preferences
- Paper research records
- Optional responsible-use controls

## Data Health Center

- Source availability
- Last successful updates
- Data delays
- Missing information
- Validation failures
- Historical corrections

---

# 14. The Matchup Center

Make the Matchup Center a flagship Positive Edge Sports feature.

Each game page should contain:

- Game overview
- Venue and schedule
- Team ratings
- Offense-versus-defense comparisons
- Advanced statistical comparisons
- Historical performance
- Recent context-adjusted performance
- Player availability
- Injuries
- Depth charts where available
- Quarterback or other key-player analysis
- Weather
- Rest and scheduling context
- Market history
- Forecast distributions
- Supporting evidence
- Conflicting evidence
- Uncertainty and limitations
- Data sources
- Last updated timestamps

Organize information into three levels:

Level 1: A concise overview that can be understood within seconds.

Level 2: Detailed statistical research and visual comparisons.

Level 3: Advanced analysis, historical datasets, methodology, and model evaluation.

Avoid presenting hundreds of statistics without explaining their relevance.

Do not present a model-market difference as proof that the market is incorrect.

---

# 15. The Evidence Engine

Develop a proprietary research presentation system called the Evidence Engine.

Its purpose is to organize, contextualize, and explain verified statistical information.

For each matchup, the system should identify:

- Supporting evidence
- Conflicting evidence
- Relevant statistical relationships
- Historical context
- Important uncertainties
- Data limitations
- Missing information
- Factors that could invalidate an interpretation

Every evidence statement should be traceable to an actual calculation, verified source, or documented statistical methodology.

The system must not selectively omit contradictory evidence.

Where feasible, show:

- Metric values
- League averages
- Historical percentiles
- Sample sizes
- Opponent adjustments
- Data timestamps
- Relevant uncertainty
- Source references

Distinguish descriptive statistical relationships from demonstrated predictive relationships.

Do not allow a language model to invent evidence.

---

# 16. Forecast Time Machine

Build point-in-time historical research capability into the architecture from the beginning.

Preserve immutable historical forecast snapshots containing:

- Event identifier
- Forecast generation timestamp
- Model version
- Available source data
- Relevant feature versions
- Market snapshot
- Player availability
- Weather information
- Forecast output
- Uncertainty estimates
- Data completeness

Users should eventually be able to reconstruct what the system knew before an event and understand how subsequent information changed a forecast.

Prevent retrospective editing from contaminating historical evaluation.

Provide versioned corrections rather than silently overwriting original forecasts.

This functionality should become a major transparency and credibility differentiator.

---

# 17. Trend Reliability System

Develop tools that evaluate the reliability and limitations of historical statistical trends.

Assess:

- Sample size
- Statistical stability
- Opponent quality
- Contextual relevance
- Recency
- Player role consistency
- Selection bias
- Multiple-hypothesis testing
- Out-of-sample validation
- Effect sizes
- Confidence intervals
- Regression to the mean

Do not assign arbitrary reliability scores and present them as scientifically validated.

If creating a composite Trend Reliability Score, document its construction, evaluate its usefulness, and explain its limitations.

Clearly distinguish historical hit rates from future event probabilities.

Warn users when a trend has insufficient evidence, excessive filtering, or poor historical generalization.

---

# 18. Additional Differentiating Features

Develop the following capabilities in appropriate phases.

### Injury Impact Explorer

Compare alternative player-availability scenarios using validated assumptions and historical role information.

### Model Disagreement Explorer

Compare forecasting methodologies and explain where they agree or disagree.

### Opponent Adjustment Explorer

Allow users to examine raw statistics alongside opponent-adjusted statistics.

### Prediction Change Log

Explain changes between forecast versions and identify relevant new information.

### Market vs. Model Explorer

Compare model forecasts with market-derived expectations while clearly communicating uncertainty.

### Historical Research Lab

Allow users to investigate relationships, construct historical queries, and examine out-of-sample results.

### Data Health Center

Make data reliability, missing information, update delays, and correction history visible to users.

### Statistical Education System

Provide contextual explanations of metrics, probability, uncertainty, regression, sample size, and common analytical mistakes.

These features should be integrated into the overall research workflow rather than treated as isolated gimmicks.

# 20. Market and Player Research

Design data structures capable of representing:

- Game spreads
- Moneylines
- Game totals
- Team totals
- Player markets
- Alternate thresholds
- Futures
- Live market information
- Correlated events

Support historical market research where authorized data is available.

Normalize:

- Team identifiers
- Player identifiers
- Event identifiers
- Market definitions
- Source names
- Timestamps
- Odds formats
- Settlement rules
- Pushes and cancellations

Display market information as contextual data rather than guaranteed opportunities.

Clearly explain that:

- Historical performance does not establish future profitability.
- Market prices include uncertainty and may include a margin.
- Correlated events cannot automatically be treated as independent.
- Recent statistical trends are not equivalent to future probabilities.
- Forecast precision is not necessarily forecast accuracy.

Do not execute real wagers, integrate automatic wager execution, or encourage loss chasing.

All development testing and historical performance tracking must be paper-based.

# 35. Minimum Viable Product

Initially focus on delivering an exceptional NFL and college football research experience.

The MVP should include:

- Professional responsive frontend
- Daily football game board
- NFL and CFB matchup pages
- Team statistics and rankings
- Advanced efficiency metrics
- Opponent-adjusted statistics
- Injury and availability context
- Weather context
- Historical team performance
- Existing validated forecast integration
- Authorized market context
- Evidence Engine foundation
- Public model performance
- Data freshness indicators
- Data quality status
- Statistical explanations
- Paper research functionality
- Automated testing
- Automated data validation

Do not delay the MVP by attempting to implement all eight sports, every premium feature, or an extensive AI system.

A smaller functioning application is preferable to a large collection of incomplete features.
