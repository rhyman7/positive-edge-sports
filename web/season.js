"use strict";
const $ = (id) => document.getElementById(id);
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const zone = "America/New_York";
// Reuse the Eastern formatters across rows and filter changes. Keep the
// instant in the input so daylight saving offsets still apply per game.
const easternDay = new Intl.DateTimeFormat("sv-SE", { timeZone: zone });
const easternDate = new Intl.DateTimeFormat("en-US", {
  timeZone: zone,
  weekday: "short",
  month: "short",
  day: "numeric",
});
const easternTime = new Intl.DateTimeFormat("en-US", {
  timeZone: zone,
  hour: "numeric",
  minute: "2-digit",
});
function easternText(formatter, value) {
  const date = new Date(value);
  return Number.isFinite(date.getTime())
    ? formatter.format(date)
    : "Invalid Date";
}
const day = (s) => (s.length === 10 ? s : easternText(easternDay, s));
const dateText = (s) =>
  easternText(easternDate, s.length === 10 ? s + "T12:00Z" : s);
const time = (s) => easternText(easternTime, s);
const stamp = (s) => dateText(s) + " · " + time(s) + " ET";
const val = (v, n = 3) => (Number.isFinite(v) ? v.toFixed(n) : "—");
const pct = (v) => val(v * 100, 1) + "%";
const titles = {
  Board: "Matchup center",
  Teams: "Team rankings",
  Lab: "Research lab",
  Saved: "Notebook",
  Health: "Data health",
  Performance: "Model performance",
  Odds: "Probability lab",
};
const options = (items) =>
  items
    .map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`)
    .join("");
const table = (headers, rows, label = headers.join(", ")) =>
  `<div class="scroll" tabindex="0" role="region" aria-label="${esc(label)}"><table><thead><tr>${headers.map((h) => '<th scope="col">' + esc(h) + "</th>").join("")}</tr></thead><tbody>${rows.map((row) => "<tr>" + row.map((v, i) => (i ? "<td>" + v + "</td>" : '<th scope="row">' + v + "</th>")).join("") + "</tr>").join("")}</tbody></table></div>`;
let league = "nfl",
  page = "Board",
  selected = "",
  auditReturn = null,
  d,
  football,
  metrics,
  local = true,
  notes = {},
  query = {},
  dirty = false;
const storage = "pes-research-v2";
try {
  const parsed = JSON.parse(localStorage.getItem(storage) || "{}");
  if (parsed && typeof parsed === "object" && !Array.isArray(parsed))
    notes = parsed;
} catch {
  local = false;
}
function persist() {
  try {
    localStorage.setItem(storage, JSON.stringify(notes));
  } catch {
    local = false;
  }
}
function reviewClock(deviceTime = Date.now()) {
  const built = preciseInstant(data.built);
  const device = preciseInstant(new Date(deviceTime).toISOString());
  return built > device ? built : device;
}
function stale(at, hours = 24, now = reviewClock()) {
  const expires = preciseInstant(at, hours);
  return !expires || now > expires;
}
const key = (g) => [league, d.season, g.id].join("/");
const name = (t) => esc(t);
const rank = (t) => "#" + d.teams[t][1];
const display = (v, i) =>
  val(v, football && ![6, 11].includes(i) ? 3 : 1) +
  ([6, 11].includes(i) && v != null ? "%" : "");
function configure() {
  if (page !== "Board" || auditReturn?.league !== league) auditReturn = null;
  d = data.leagues[league];
  football = !!d.evaluation;
  metrics = football
    ? [
        "Net EPA",
        "Rank",
        "Raw offense",
        "Adjusted offense",
        "Pass EPA",
        "Rush EPA",
        "Success rate",
        "Raw allowed",
        "Adjusted allowed",
        "Pass allowed",
        "Rush allowed",
        "Success allowed",
      ]
    : [
        "Adjusted net",
        "Rank",
        "Offense",
        "Adjusted offense",
        "Pace",
        "Turnover %",
        "Effective FG",
        "Defense",
        "Adjusted defense",
        "Off. rebound %",
        "Def. rebound %",
        "Opponent eFG",
      ];
  $("sports").innerHTML = Object.keys(data.leagues)
    .map(
      (k) =>
        `<button data-league="${k}" aria-pressed="${k === league}">${k.toUpperCase()}</button>`,
    )
    .join("");
  const source = $("scheduleSource");
  const age = $("kickoffAge");
  age.hidden = source.hidden = !football || page !== "Board";
  if (!source.hidden) {
    const counts = { matched: 0, weekly: 0, board: 0 };
    const cards = matchupList();
    age.innerHTML = kickoffAgeOptions(cards);
    for (const game of cards) counts[cardSource(game)]++;
    source.innerHTML = options([
      ["", `All sources (${cards.length})`],
      ["matched", `Board and weekly (${counts.matched})`],
      ["weekly", `Schedule only (${counts.weekly})`],
      ["board", `Board only (${counts.board})`],
    ]);
  }
  source.value = source.dataset.applied = "";
  age.value = age.dataset.applied = "";
  $("date").innerHTML = options([
    ["", "All dates"],
    ...[...new Set(matchupList().map((g) => day(g.time)))].map((s) => [
      s,
      dateText(s),
    ]),
  ]);
  $("sort").innerHTML = options(
    metrics.flatMap((m, i) => (i === 1 ? [] : [[i, m]])),
  );
  const hint =
    page === "Saved"
      ? "Find a team on the board"
      : football && page === "Board"
        ? "Team, code or event ID"
        : "Find a team";
  $("search").placeholder = hint;
  $("search").setAttribute("aria-label", hint);
  $("search").value = "";
  render();
}
function coverage() {
  return football
    ? `Week ${d.week} · ${d.plays.toLocaleString("en-US")} filtered plays`
    : `Through ${d.through} · ${d.count.toLocaleString("en-US")} games`;
}
function method() {
  return football
    ? "EPA is the estimated change in expected points per play. Adjusted ratings account for opponents and home field using ridge regression. Passing and rushing ratings are adjusted. Success rate uses the source’s play labels. Lower allowed values are better. NFL excludes extreme win probabilities. College filters by score and quarter."
    : "Efficiency is points per 100 possessions. Adjusted ratings account for opponents and home court. Pace estimates possessions per game. Effective field goal percentage gives made threes extra weight. Lower defensive efficiency is better.";
}
function evidence(g) {
  const a = d.teams[g.away],
    b = d.teams[g.home];
  const leader = (k, low) =>
    a[k] === b[k] ? null : a[k] > b[k] !== low ? g.away : g.home;
  const offense = leader(3, false),
    defense = leader(8, true);
  const line =
    offense && offense === defense
      ? name(offense) + " leads on both adjusted offense and defense."
      : (offense
          ? name(offense) + " leads on adjusted offense."
          : "Adjusted offenses are level.") +
        " " +
        (defense
          ? name(defense) + " leads on adjusted defense."
          : "Adjusted defenses are level.");
  const flipped = Math.sign(a[2] - b[2]) * Math.sign(a[3] - b[3]) < 0;
  return `<div class="finding summary">${line} ${flipped ? "Opponent adjustment reverses the raw offensive ranking." : ""}</div>`;
}
function profile(t) {
  const values = Object.values(d.teams).map((r) => r[0]);
  const v = d.teams[t][0];
  const result =
    (100 *
      (values.filter((x) => x < v).length +
        values.filter((x) => x === v).length / 2)) /
    values.length;
  return (
    '<div class="dist"><span>' +
    name(t) +
    '</span><progress max="100" value="' +
    result +
    '" aria-label="' +
    name(t) +
    ' percentile"></progress><b>' +
    val(result, 0) +
    "%</b></div>"
  );
}
function details(g, overlap) {
  const id = key(g),
    saved = Object.hasOwn(notes, id);
  const scheduleWarning = entryScheduleWarning(notes[id], g);
  const pairing = [g.away, g.home];
  const compare = (indices) =>
    indices
      .map(
        (i) =>
          `<div class="compare"><b>${display(d.teams[g.away][i], i)}</b><span>${metrics[i]}</span><b>${display(d.teams[g.home][i], i)}</b></div>`,
      )
      .join("");
  const context = football
    ? '<div role="status"><p id="windStatus"></p><p id="injuryStatus"></p></div><div id="injuryCounts"></div>'
    : "<p>Rest days · " +
      pairing.map((t, i) => name(t) + " " + val(g.rest[i], 0)).join(" / ") +
      "</p>";
  return `<article id="match" tabindex="-1">
    <div class="row"><small>${stamp(g.time)}${g.neutral ? " · Neutral site" : ""}</small><button id="save" aria-pressed="${saved}">${saved ? "★ Saved" : "☆ Save"}</button></div>
    <small id="matchTiming" role="status" class="warning" data-timing="${esc(g.id)}"></small>
    ${idOverlapWarning(overlap)}
    ${archiveStartWarning(g)}
    ${football && g.matched ? matchScoreButton : ""}
    <div class="versus">${pairing.map((t) => `<div><strong>${name(t)}</strong><p>${rank(t)} · ${metrics[0]} ${display(d.teams[t][0], 0)}</p></div>`).join("<em>vs</em>")}</div>
    ${ratingCoverage(pairing)}
    ${evidence(g)}
    <section><h2>${football ? "EPA per play" : "Possession efficiency"}</h2>
    <p>${coverage()}</p>${compare([3, 8, 6, 11])}
    <p>Season averages describe past play. They cannot account for every injury, lineup change or opponent.</p></section>
    <details><summary>League percentiles</summary>${pairing.map(profile).join("")}<p>Adjusted net efficiency among ${Object.keys(d.teams).length} rated teams. Each bar shows the share below the team plus half the share tied. This is a descriptive rank, not a win probability.</p></details>
    <details><summary>Raw vs. adjusted statistics</summary>${compare([2, 3, 7, 8, 4, 5, 9, 10])}<p>${method()}</p></details>
    <details id="gameContext"><summary>Game context</summary>${context}<p>${g.matched ? `Weekly schedule from ${stamp(g.weeklyAt)} and board agree on teams and kickoff.` : "Single schedule source. Verify timing before use."}</p></details>
    ${
      football
        ? ""
        : "<details><summary>Rotation workload</summary>" +
          table(
            ["Team", "Top five share", "Season min", "Recent min"],
            pairing.map((t) => [
              name(t),
              ...(d.rotation[t] || [null, null, null]).map(
                (v, i) => val(v, 1) + (i === 0 && v != null ? "%" : ""),
              ),
            ]),
          ) +
          "<p>Five players with the most minutes per team. Share uses minutes in the supplied player logs. Minutes average each player’s season and last five appearances, excluding zero-minute games. This cannot confirm availability.</p></details>"
    }
    ${adjacentStarts(g.id, g.away, g.home)}
    ${football ? commonOpponentHistory(g.away, g.home, day(data.built)) : ""}
    <details><summary>Recent results</summary>${pairing.map((t) => logs(t, 5)).join("")}</details>
    <details id="entry" ${saved ? "open" : ""}><summary>Research notes and paper forecast</summary>
    ${scheduleWarning}
    <label>Estimated chance that ${name(g.home)} wins (%)<input type="number" id="chance" ${scheduleWarning ? 'aria-describedby="originalEstimate"' : ""} min="0" max="100" step="0.1" placeholder="Optional"></label>
    <textarea id="note" aria-label="Research note" ${scheduleWarning ? 'aria-describedby="savedSchedule"' : ""} maxlength="1500" placeholder="What could change this comparison?"></textarea>
    <button id="write">Save entry</button><span role="status" id="message"></span>
    <p>Browser storage only. Personal estimates are editable and excluded from model evaluation.</p></details>
    <p class="tiny">${football ? "" : "Ratings generated " + stamp(d.ratedAt) + " · "}<button data-page="Health">Sources and limits ↗</button></p></article>`;
}
function startPassed(time, now = reviewClock()) {
  const start = preciseInstant(time);
  return !start || start <= now;
}
function scheduleLabel(g, now = reviewClock()) {
  if (g.scheduleOnly) {
    if (startPassed(g.time, now))
      return "Schedule only · Start time passed · result unknown";
    return stale(g.weeklyAt, 24, now)
      ? "Schedule only · Weekly file over 24 hours old"
      : "Schedule only · Verify kickoff";
  }
  if (startPassed(g.time, now)) return "Start time passed · result unknown";
  const warnings = [];
  if (stale(d.generated, 24, now))
    warnings.push(
      football ? "Board over 24 hours old" : "Schedule over 24 hours old",
    );
  if (football) {
    if (!g.matched) warnings.push("Board only · verify kickoff");
    else if (stale(g.weeklyAt, 24, now))
      warnings.push("Weekly file over 24 hours old");
  }
  return warnings.join(" · ");
}
// Filter by age at the scheduled kickoff. Device time only affects warnings.
function scheduleLimits(g) {
  const limits = [];
  if (!g.scheduleOnly)
    limits.push({ key: "board", source: "Board", limit: preciseInstant(d.generated, 24) });
  if (g.scheduleOnly || g.matched)
    limits.push({ key: "weekly", source: "Weekly file", limit: preciseInstant(g.weeklyAt, 24) });
  return limits;
}

function kickoffAges(g) {
  const start = preciseInstant(g.time);
  const limits = scheduleLimits(g);
  if (!start || limits.some(({ limit }) => !limit)) return ["unknown"];
  const old = limits.filter(({ limit }) => limit < start);
  return old.length ? ["old", ...old.map(({ key }) => key)] : ["recent"];
}

function kickoffAgeOptions(cards) {
  const counts = { old: 0, board: 0, weekly: 0, recent: 0, unknown: 0 };
  for (const game of cards)
    for (const group of kickoffAges(game)) counts[group]++;
  return options([
    ["", `All ages at kickoff (${cards.length})`],
    ["old", `Any over 24h (${counts.old})`],
    ["board", `Board over 24h (${counts.board})`],
    ["weekly", `Weekly file over 24h (${counts.weekly})`],
    ["recent", `All within 24h (${counts.recent})`],
    ...(counts.unknown ? [["unknown", `Age unknown (${counts.unknown})`]] : []),
  ]);
}

// Keep the list compact. Only the selected game shows future deadlines.
function matchupTiming(g, now) {
  const current = scheduleLabel(g, now);
  const start = preciseInstant(g.time);
  if (!football || !start || start <= now) return current;
  const deadlines = scheduleLimits(g).filter(
    ({ limit }) => limit && now <= limit && limit < start,
  );
  if (!deadlines.length) return current;
  deadlines.sort((a, b) => a.limit.localeCompare(b.limit));
  const reminders = deadlines.map(
    ({ source, limit }) =>
      `${source} reaches 24 hours ${stamp(limit)} (${bookUTC(limit)})`,
  );
  return [current, "Recheck before kickoff", ...reminders].filter(Boolean).join("\n");
}

// The board can remain open past kickoff. Match against the full weekly
// index because some cards start beyond the seven-day coverage window.
function weeklyMatchupEvent(g) {
  if (!football || !(g?.matched || g?.scheduleOnly)) return null;
  const check = d.notebookChecks?.[g.id];
  if (
    !check ||
    check.reason !== "Awaiting kickoff" ||
    check.overdue !== false ||
    check.time !== g.time ||
    check.updated !== g.weeklyAt ||
    !sameBookTeams(g, check.pair) ||
    d.outcomes?.[g.id] ||
    !Array.isArray(d.audit?.gaps) ||
    d.audit.gaps.some((row) => row.id === g.id)
  )
    return null;
  const index = reminderIndex();
  const event = index?.games.get(g.id);
  if (
    event?.missingWindow !== "Before kickoff" ||
    event.start !== g.time ||
    index.weeks.get(event.week)?.updatedText !== g.weeklyAt ||
    !sameBookTeams(event, g.codes)
  )
    return null;
  return event;
}

function matchupScoreTime(g) {
  const event = weeklyMatchupEvent(g);
  return event && scoreCheckTime(event.start, event.result, preciseInstant(data.built));
}

function updateMatchupTiming(label, g, now) {
  if (label.id !== "matchTiming") return setTiming(label, scheduleLabel(g, now));
  let message = matchupTiming(g, now);
  const button = $("matchScore");
  if (button) {
    const due = startPassed(g.time, now) ? matchupScoreTime(g) : null;
    if (due) {
      const status = now >= due ? " due now" : "";
      message += `\nSix-hour score check${status} · ${stamp(due)} (${bookUTC(due)})`;
      message += "\nCheck a newer review for a final or a changed kickoff.";
    } else if (button === document.activeElement) $("match").focus();
    button.hidden = !due;
  }
  setTiming(label, message);
}

function setTiming(label, text) {
  // Avoid repeated live-region announcements when no threshold was crossed.
  if (label.textContent !== text) label.textContent = text;
}
function windMessage(g, now) {
  if (startPassed(g.time, now))
    return "Pregame wind hidden because the scheduled start has passed.";
  if (g.wind == null) return "No forecast wind available for this matchup.";
  if (stale(d.generated, 6, now))
    return `Wind hidden because the board update from ${stamp(d.generated)} is over six hours old.`;
  return `Forecast wind ${val(g.wind, 1)} mph · Board updated ${stamp(d.generated)}.`;
}

function reportWarning(g, now) {
  if (league !== "nfl" || !d.reportTime) return "No injury report available.";
  if (startPassed(g.time, now))
    return "Pregame listings hidden because the scheduled start has passed.";
  if (stale(d.reportTime, 24, now))
    return `Injury report from ${stamp(d.reportTime)} is over 24 hours old.`;
  if (preciseInstant(g.time) >= preciseInstant(d.reportTime, 7 * 24))
    return "Kickoff is at least seven days after the injury report.";
  if (![g.away, g.home].some((t) => Object.hasOwn(d.injuries, t)))
    return "No injury listings available for either team.";
  return "";
}

function updateContext(g, now) {
  setTiming($("windStatus"), windMessage(g, now));
  const warning = reportWarning(g, now);
  const counts = $("injuryCounts");
  const message = warning
    ? warning + " Missing information does not mean players are healthy."
    : `Injury listings for the seven days ending ${stamp(d.reportTime)}. Counts do not confirm game availability. A dash means the team was missing from the report.`;
  setTiming($("injuryStatus"), message);
  if (warning) {
    if (counts.contains(document.activeElement))
      $("gameContext").querySelector("summary").focus({ preventScroll: true });
    if (counts.firstChild) counts.replaceChildren();
  } else if (!counts.firstChild) {
    counts.innerHTML = table(
      ["Team", "Out", "Doubtful", "Questionable"],
      [g.away, g.home].map((t) => [
        name(t),
        ...(Object.hasOwn(d.injuries, t) ? d.injuries[t] : ["—", "—", "—"]),
      ]),
    );
  }
}

const scoreGroups = {
  "": "All reminders",
  exact: "Exact matchup",
  revised: "Revised matchup",
  outside: "Outside sample",
};

function frozenGroup(roster, id, event) {
  const entry = roster.get(id);
  if (!entry) return "outside";
  return scheduleDifferences(entry.row, event).length ? "revised" : "exact";
}

// Key by the displayed item, since even duplicate weekly IDs must remain
// searchable when the frozen roster cannot be validated.
const reminderRows = new WeakMap();

// Validate weekly evidence independently of frozen membership. This covers
// games outside the sample without borrowing a clock from a forecast.
function reminderIndex() {
  if (!d.audit.inventory) return null;
  try {
    const built = reviewTime(data.built);
    const games = weeklyMap(d, league, built);
    const weeks = weekCounts(d, games, built);
    d.audit.inventory.weeks.forEach(({ week }, index) => {
      weeks.get(week).index = index;
    });
    return { games, weeks };
  } catch {
    return null;
  }
}

function reminderFiles() {
  return reminderIndex()?.weeks ?? null;
}

const checkWindows = [
  ["", "All check times"],
  ["soon", "Within one hour"],
  ["later", "More than one hour"],
  ["next", "Next check"],
];

const scoreFileAges = [
  ["", "All file ages"],
  ["old", "Over 24 hours now"],
  ["expiring", "Recent now, over 24 hours at check"],
  ["recent", "Within 24 hours at check"],
];

const reminderFileAges = [
  ["", "All file ages"],
  ["old", "Over 24 hours at check"],
  ["since", "Recent at check, over 24 hours now"],
  ["recent", "Within 24 hours now"],
];

function scoreFileAge(limit, now, check, early) {
  if (!limit) return "";
  if (!early) {
    if (check > limit) return "old";
    return now > limit ? "since" : "recent";
  }
  if (now > limit) return "old";
  return check > limit ? "expiring" : "recent";
}

// A board commit can contain a live update even when the weekly result is
// still missing. Keep that timing visible beside the reminder and fail closed
// when the review did not record a commit timestamp.
function scoreCommitTiming(start, check) {
  const audit = d.audit ?? {};
  const hasSnapshot = Object.prototype.hasOwnProperty.call(audit, "boardDataGeneratedAt");
  const rawGenerated = audit.boardDataGeneratedAt;
  const commit = preciseInstant(d.audit?.boardCommittedAt);
  const generated = preciseInstant(rawGenerated);
  const boardGenerated = preciseInstant(d.generated);
  const built = preciseInstant(data.built);
  const kickoff = preciseInstant(start);
  const due = preciseInstant(check);
  if (
    !commit ||
    !kickoff ||
    !due ||
    (hasSnapshot &&
      (!generated || !boardGenerated || !built || boardGenerated !== generated || generated > built || generated > commit))
  )
    return "Timing unavailable";
  if (commit < kickoff) return "Before kickoff";
  if (commit === kickoff) return "At kickoff";
  return commit < due ? "After kickoff, before score check" : "At or after score check";
}

// A later board commit can carry non-forecast files. Keep the forecast
// snapshot clock visible separately so freshness is not overstated.
function scoreDataTiming(start, check) {
  const rawGenerated = d.audit?.boardDataGeneratedAt;
  const rawCommit = d.audit?.boardCommittedAt;
  const generated = preciseInstant(rawGenerated);
  const boardGenerated = preciseInstant(d.generated);
  const built = preciseInstant(data.built);
  const commit = preciseInstant(rawCommit);
  const kickoff = preciseInstant(start);
  const due = preciseInstant(check);
  if (
    !generated ||
    !boardGenerated ||
    !built ||
    !kickoff ||
    !due ||
    (rawCommit != null && !commit) ||
    boardGenerated !== generated ||
    (built && generated > built) ||
    (commit && generated > commit)
  )
    return "Timing unavailable";
  if (generated < kickoff) return "Before kickoff";
  if (generated === kickoff) return "At kickoff";
  return generated < due ? "After kickoff, before score check" : "At or after score check";
}

// Keep the destination search intact until the reader asks to follow the
// event. Only an indexed weekly listing can offer an exact shortcut.
function movedReminder(exactId) {
  const button = $("movedReminder");
  const item = exactId && [...$("scoreChecks").querySelectorAll("li")].find(row =>
    String(reminderRows.get(row).reminder.id).toLowerCase() === exactId);
  if (button) {
    const record = reminderRows.get(item);
    const id = record?.indexed && record.reminder.id;
    if (!id && button === document.activeElement) $("nextScoreCheck").focus();
    button.hidden = !id;
    if (id) {
      button.dataset.event = id;
      setTiming(button, "Show reminder for event " + id);
    } else delete button.dataset.event;
  }
  return Boolean(item);
}

function filterScoreChecks(prefix = "score") {
  const early = prefix === "earlyScore";
  const windowFilter = early && $("earlyScoreWindow");
  const ageFilter = $(prefix + "Age");
  const ageOptions = early ? scoreFileAges : reminderFileAges;
  const ages = { old: 0, expiring: 0, since: 0, recent: 0 };
  const timing = $(prefix + "Timing").value;
  const archive = $(prefix + "Archive").value;
  const forecast = $(prefix + "Forecast")?.value;
  const commit = $(prefix + "Commit")?.value;
  const dataTiming = $(prefix + "Data")?.value;
  const filter = $(prefix + "Frozen");
  const invalid = filter?.closest("label").hidden;
  const group = !invalid && filter?.value;
  const input = $(prefix + "Query");
  const query = input.value.trim().toLowerCase();
  const exactId = exactEventId(query);
  const panel = $(prefix + "Checks");
  const items = panel.querySelectorAll("li");
  const evidence = { weekly: 0, both: 0, unknown: 0 };
  let soon = 0,
    next = 0;
  let nextLimit = "";
  let shown = 0,
    matched = 0;
  for (const item of items) {
    const { reminder, revision } = reminderRows.get(item);
    const bucket = early && (reminder.check <= panel.dataset.nextHour ? "soon" : "later");
    const limit = item.dataset.fileLimit;
    const age = scoreFileAge(limit, panel.dataset.now, reminder.check, early);
    if (!early && age === "recent" && (!nextLimit || limit < nextLimit))
      nextLimit = limit;
    if (age) ages[age]++;
    const atNext = early && reminder.check === panel.dataset.nextCheck;
    if (bucket === "soon") soon++;
    if (atNext) next++;
    const found = matchesWeeklyEvent(reminder, revision, query, exactId);
    if (found) matched++;
    const hidden =
      !found ||
      Boolean(ageFilter.value && ageFilter.value !== age) ||
      (windowFilter?.value === "next"
        ? !atNext
        : Boolean(windowFilter?.value && windowFilter.value !== bucket)) ||
      Boolean(group && item.dataset.group !== group) ||
      Boolean(archive && item.dataset.archive !== archive) ||
      (forecast === "checked"
        ? !item.dataset.forecast
        : Boolean(forecast && item.dataset.forecast !== forecast)) ||
      Boolean(commit && item.dataset.commitTiming !== commit) ||
      Boolean(dataTiming && item.dataset.dataTiming !== dataTiming) ||
      Boolean(timing && item.dataset.timingGroup !== timing);
    if (!early && hidden && !item.hidden && item.contains(document.activeElement))
      ageFilter.focus();
    item.hidden = hidden;
    if (!hidden) {
      shown++;
      const label = item.dataset.archive;
      if (archiveLabels.has(label)) evidence[gapEvidence({ final: false, archive: label })]++;
      else evidence.unknown++;
    }
  }
  if (!early) panel.dataset.nextLimit = nextLimit;
  const count = items.length;
  for (const [index, [key, label]] of ageOptions.entries())
    setTiming(ageFilter.options[index], `${label} (${key ? ages[key] : count})`);
  if (early) {
    const totals = { "": count, soon, later: count - soon, next };
    for (const [index, [key, label]] of checkWindows.entries())
      setTiming(windowFilter.options[index], `${label} (${totals[key]})`);
    setTiming(
      panel.querySelector("summary"),
      `First six hours · ${count} awaiting a weekly score · ${soon} due within one hour`,
    );
  }
  let status = `${shown} of ${items.length} ${early ? "games" : "reminders"} shown`;
  if (shown) {
    status += " · At build";
    if (evidence.weekly || evidence.both)
      status += ` · ${evidenceLabels.weekly} (${evidence.weekly}) · ${evidenceLabels.both} (${evidence.both})`;
    if (evidence.unknown)
      status += ` · Archive status unavailable (${evidence.unknown})`;
  }
  const moved = early && movedReminder(matched ? null : exactId);
  if (query && !shown) {
    if (matched)
      status +=
        " · Matching " +
        (early ? "games" : "reminders") +
        " are hidden by the selected filters.";
    else if (moved)
      status += " · This event reached six hours. Check the score reminders.";
    else
      status += early
        ? " · No game matches in the first six hours."
        : " · No reminder matches this search yet.";
  }
  if (invalid)
    status +=
      " · Frozen roster could not be validated. Searching weekly listings only.";
  $(early ? "clearEarlyScoreQuery" : "clearScoreQuery").hidden = !input.value;
  updateRecentReturn(prefix, exactId);
  const back = $(prefix + "ArchiveBack");
  if (back) {
    const id = exactId?.toUpperCase();
    back.hidden = !id || !$("archive-check-" + id);
    if (back.hidden) delete back.dataset.returnArchiveCheck;
    else back.dataset.returnArchiveCheck = id;
  }
  setTiming($(prefix + "CheckCount"), status);
}

// An offline clock can prompt a fresh review. Only a build can record a gap.
function scoreCheckTime(start, result, built) {
  if (result !== null || !start) return null;
  const check = preciseInstant(start, 6);
  return check && check > built ? check : null;
}

// A device clock can request a new snapshot, never establish a missing
// result. Keep the evidence and the build-time status intact in open dialogs.
function weeklyCheckNotice(start, updated) {
  const due = scoreCheckTime(start, null, preciseInstant(data.built));
  if (!due) return "";
  const age = stale(updated, 24, due) ? "over 24 hours old" : "within 24 hours";
  return `<span data-weekly-check="${due}" hidden><br>Six-hour check · ${bookUTC(due)} (${stamp(due)})
    <br>Weekly file ${age} at check if unchanged<span class="warning" role="status"></span></span>`;
}

function updateWeeklyChecks(now) {
  for (const label of document.querySelectorAll("[data-weekly-check]")) {
    const due = label.dataset.weeklyCheck;
    const hidden = now < preciseInstant(due, -6);
    if (label.hidden !== hidden) label.hidden = hidden;
    setTiming(label.querySelector(".warning"), now >= due
      ? " · Score check due. Check a newer review for a final or a changed kickoff."
      : "");
  }
}

function reminderId(button) {
  return button?.dataset.scoreEvent ?? button?.dataset.scoreRevision;
}

function focusReminder(id) {
  const panel = $("scoreChecks");
  if (panel.hidden) {
    $("nextScoreCheck").focus();
    return;
  }
  const target = [...panel.querySelectorAll("button")].find(
    (button) => reminderId(button) === id && !button.closest("li").hidden,
  );
  const filter = $("scoreFrozen");
  (
    target ||
    (filter && !filter.closest("label").hidden
      ? filter
      : panel.querySelector("summary"))
  ).focus();
}

function sameOriginal(row, saved) {
  return (
    row.weeklyAt === saved.weeklyAt &&
    row.time === saved.time &&
    row.away === saved.away &&
    row.home === saved.home
  );
}

function openScoreReview(button, reminder, original) {
  const revised = original.status === "Schedule changed";
  if (
    !button.isConnected ||
    reminderId(button) !== reminder.id ||
    (!revised && !canMove())
  )
    return;
  // Recheck both the weekly listing and the frozen roster. A matching ID
  // alone cannot justify a shortcut after the clock or evidence changes.
  const roster = performanceRoster();
  const entry = roster.get(reminder.id);
  const listing = revised && entry && changedListing(entry.row);
  const check = revised
    ? scoreCheckTime(
        entry?.event?.start,
        entry?.event?.result,
        preciseInstant(data.built),
      )
    : frozenScoreTimes(roster).get(reminder.id);
  if (
    !entry?.event ||
    !sameListing(entry.event, reminder) ||
    !sameOriginal(entry.row, original) ||
    (revised && !listing) ||
    check !== reminder.check ||
    reminder.check > reviewClock()
  ) {
    updateTimes();
    setTiming(
      $("scoreCheckCount"),
      "This reminder could not be confirmed. Check a newer review.",
    );
    return;
  }
  if (revised) {
    showSchedule(button, entry.row, listing);
    return;
  }
  const group = $("scoreFrozen").value;
  const search = $("scoreQuery").value;
  const timing = $("scoreTiming").value;
  const age = $("scoreAge").value;
  const archive = $("scoreArchive").value;
  const forecast = $("scoreForecast")?.value;
  const commit = $("scoreCommit")?.value;
  const dataTiming = $("scoreData")?.value;
  page = "Performance";
  configure();
  $("forwardAudit").open = true;
  $("auditQuery").value = "Event " + reminder.id;
  auditFilter();
  const back = document.createElement("button");
  back.textContent = "Back to score reminders";
  back.addEventListener("click", () => {
    page = "Health";
    configure();
    const panel = $("scoreChecks");
    if (!panel.hidden) {
      panel.open = true;
      const filter = $("scoreFrozen");
      if (filter && !filter.closest("label").hidden) filter.value = group;
      $("scoreQuery").value = search;
      if (!$("scoreAge").closest("label").hidden) $("scoreAge").value = age;
      if (!$("scoreTiming").closest("label").hidden)
        $("scoreTiming").value = timing;
      if (
        [...$("scoreArchive").options].some(
          (option) => option.value === archive,
        )
      )
        $("scoreArchive").value = archive;
      const control = $("scoreForecast");
      if (forecast && control && [...control.options].some(o => o.value === forecast))
        control.value = forecast;
      const commitControl = $("scoreCommit");
      if (commit && commitControl && [...commitControl.options].some(o => o.value === commit))
        commitControl.value = commit;
      const dataControl = $("scoreData");
      if (dataTiming && dataControl && [...dataControl.options].some(o => o.value === dataTiming))
        dataControl.value = dataTiming;
      filterScoreChecks();
    }
    focusReminder(reminder.id);
  });
  $("auditRows").after(back);
  $("auditRows").querySelector(".scroll").focus();
}

function scoreCheckItem(reminder, files, early) {
  const { id, week, away, home, start, check } = reminder;
  const item = document.createElement("li");
  item.textContent = `Week ${week} · ${away || "Unknown"} vs ${home || "Unknown"} · ${id} · Kickoff ${stamp(start)} · Check from ${bookUTC(check)}`;
  const commitTiming = scoreCommitTiming(start, check);
  item.dataset.commitTiming = commitTiming;
  item.append(" · Review commit · " + commitTiming);
  const dataTiming = scoreDataTiming(start, check);
  item.dataset.dataTiming = dataTiming;
  item.append(" · Data snapshot · " + dataTiming);
  if (!files) {
    item.append(" · Weekly file time unavailable");
    return item;
  }
  const file = files.get(week);
  const timing = kickoffTiming(reviewTime(start), file.updated);
  item.dataset.timingGroup = timing;
  const age = document.createElement("span");
  age.dataset.fileAge = file.index;
  let archive;
  try {
    // Both lists exclude games already overdue when the review was built.
    archive = archiveLabel(
      d.notebookChecks,
      id,
      { week, start, overdue: false, result: null },
      files,
      reviewTime(data.built),
    );
  } catch {
    archive = "Status unavailable";
  }
  item.dataset.archive = archive;
  item.append(
    document.createElement("br"),
    `Weekly file · ${timing} · ${bookUTC(file.updatedText)} · `,
    age,
    ` · Scheduled kickoff ${bookUTC(start)} · Archive · ${archive}`,
  );
  const limit = preciseInstant(file.updatedText, 24);
  item.dataset.fileLimit = limit;
  item.append(" · " + resultFileLimit(limit));
  if (check > limit)
    item.append(early ? " · Over 24 hours at check if unchanged" : " · Over 24 hours at check");
  if (archive === "Score recorded")
    item.append(" · Check for a matching weekly final in a newer review.");
  return item;
}

// Cache validated groups for this rendered panel only. The clock can move
// in either direction without changing a weekly result or a forecast.
const weeklyScorePlans = new WeakMap();

function weeklyScoreGroups() {
  const index = reminderIndex();
  if (!index) return [];
  const built = preciseInstant(data.built);
  const groups = new Map();
  for (const { week, start, result } of index.games.values()) {
    const due = scoreCheckTime(start, result, built);
    if (!due) continue;
    const key = due + "/" + week;
    if (!groups.has(key)) {
      const limit = preciseInstant(index.weeks.get(week).updatedText, 24);
      groups.set(key, { due, week, start: preciseInstant(start), old: due > limit, count: 0 });
    }
    groups.get(key).count++;
  }
  return [...groups.values()].sort((a, b) => a.due.localeCompare(b.due) || a.week - b.week);
}

// Only use starts linked to a weekly file by the schedule review. Invalidate
// the score list when that file enters the daily plan or its deadline passes.
function scoreRefreshDeadlines(plan, now, through) {
  const starts = d.audit.starts;
  const deadlines = new Map();
  for (const { key, indexes } of scheduleGroups.get(starts)?.files || []) {
    if (key === -1) continue;
    for (const i of indexes) {
      const at = preciseInstant(starts[i].time);
      if (!at || at <= now) continue;
      const change = at > through ? preciseInstant(at, -24) : at;
      if (change < plan.until) plan.until = change;
      if (at <= through && (!deadlines.has(key) || at < deadlines.get(key)))
        deadlines.set(key, at);
    }
  }
  // The schedule planner also withholds its advice for unknown assignments.
  return deadlines.has(null) ? new Map() : deadlines;
}

function updateWeeklyScorePlan(now) {
  const panel = $("weeklyScorePlan");
  if (!panel) return;
  if (!weeklyScorePlans.has(panel))
    weeklyScorePlans.set(panel, { groups: weeklyScoreGroups() });
  const plan = weeklyScorePlans.get(panel);
  if (now >= plan.from && now < plan.until) return;
  const through = preciseInstant(now, 24);
  const rows = [];
  let total = 0, old = 0;
  plan.from = now;
  plan.until = through;
  const deadlines = scoreRefreshDeadlines(plan, now, through);
  for (const { due, week, start, count, old: stale } of plan.groups) {
    if (due <= now) continue;
    if (due > through) {
      const entry = preciseInstant(due, -24);
      if (entry < plan.until) plan.until = entry;
      break;
    }
    const change = start > now ? start : due;
    if (change < plan.until) plan.until = change;
    total += count;
    if (stale) old += count;
    const deadline = deadlines.get(week);
    const phase = due < deadline ? "Before" : due === deadline ? "At" : "After";
    const timing = deadline
      ? `<br>${phase} weekly refresh deadline · ${bookUTC(deadline)}${due >= deadline ? " · Separate check needed" : ""}`
      : "";
    rows.push(`<li><strong>${stamp(due)}</strong> · ${bookUTC(due)}<br>Week ${week} · ${count} due · ${start <= now ? "Kickoff reached" : "Upcoming kickoff"} · ${stale ? "Over 24h" : "Within 24h"} at check${timing}</li>`);
  }
  if (!total && panel.contains(document.activeElement))
    ($("scoreChecks").hidden ? $("nextScoreCheck") : $("scoreChecks").querySelector("summary")).focus();
  panel.hidden = !total;
  if (!total) return;
  setTiming(panel.querySelector("summary"),
    `Weekly score checks in next 24h · ${total} ${total === 1 ? "game" : "games"} · ${old} with weekly file over 24h at check if unchanged`);
  panel.querySelector("ol").innerHTML = rows.join("");
}

function updateScoreChecks(now) {
  const built = preciseInstant(data.built);
  const due = [];
  const early = [];
  let next = null,
    nextCount = 0;
  for (const [id, week, away, home, start, result] of d.weeklyV1 || []) {
    const check = scoreCheckTime(start, result, built);
    if (!check) continue;
    if (check <= now) due.push({ id, week, away, home, start, check });
    else {
      if (!next || check < next) {
        next = check;
        nextCount = 1;
      } else if (check === next) nextCount++;
      if (preciseInstant(start) <= now)
        early.push({ id, week, away, home, start, check });
    }
  }
  const count = due.length;
  const title = count
    ? `Recheck ${count} game${count === 1 ? "" : "s"} in a newer review`
    : "";
  setTiming($("scoreReminder"), title ? " · " + title : "");
  const panel = $("scoreChecks");
  if (!panel) return;
  setTiming(
    $("nextScoreCheck"),
    next
      ? `Next six-hour score check · ${stamp(next)} · ${bookUTC(next)} · ${nextCount} game${nextCount === 1 ? "" : "s"}`
      : "",
  );
  const list = panel.querySelector("ol");
  const earlyPanel = $("earlyScoreChecks");
  const waiting = earlyPanel.querySelector("ol");
  // Keep the filter on the same clock as list membership between ticks.
  const { now: previous, nextLimit } = panel.dataset;
  panel.dataset.now = now;
  earlyPanel.dataset.now = now;
  earlyPanel.dataset.nextHour = preciseInstant(now, 1);
  earlyPanel.dataset.nextCheck = next || "";
  // In a fixed snapshot a check can leave the early list at the same
  // instant another enters. The due count catches that replacement.
  const dueChanged = list.childElementCount !== count;
  // A weekly file can pass 24 hours after its reminder has appeared.
  if (!dueChanged && count && (now < previous || (nextLimit && now > nextLimit)))
    filterScoreChecks();
  if (!dueChanged && waiting.childElementCount === early.length) {
    // A file can age out or a game can enter the last hour without a list change.
    if (early.length) filterScoreChecks("earlyScore");
    updateWeeklyScorePlan(now);
    return;
  }
  const focusedId = reminderId(document.activeElement);
  if (!count && panel.contains(document.activeElement))
    $("nextScoreCheck").focus();
  panel.hidden = !count;
  setTiming(panel.querySelector("summary"), title);
  const filter = $("scoreFrozen");
  const roster = filter && currentFrozenRoster(reviewTime(data.built));
  const index = reminderIndex();
  const files = index?.weeks;
  const forecasts = reminderForecasts(index);
  const byCheck = (a, b) => a.check.localeCompare(b.check);
  if (!early.length && earlyPanel.contains(document.activeElement)) {
    // The last early check can move while the reviewer is using its controls.
    // Return to the same game without replacing a different reminder search.
    const recent = $("earlyScoreRecentBack")?.dataset.returnRecent;
    const archive = document.activeElement?.dataset?.returnArchiveCheck;
    const withdrawn = $("earlyScoreWithdrawalBack")?.dataset.returnWithdrawal;
    if (!focusArchiveCheck(archive) && !focusWithdrawal(withdrawn) && (!recent || !focusRecentEvent(recent)))
      (count ? panel.querySelector("summary") : $("nextScoreCheck")).focus();
  }
  earlyPanel.hidden = !early.length;
  if (!early.length) {
    $("earlyScoreWindow").value = "";
    $("earlyScoreAge").value = "";
  }
  const validated = roster ? performanceRoster(roster) : new Map();
  // Refresh reminders first so an exact early search can identify a game
  // that crossed six hours on this clock tick.
  if (dueChanged) {
    renderScoreList("score", due.sort(byCheck), files, roster, validated, forecasts);
    if (focusedId) focusReminder(focusedId);
  }
  renderScoreList("earlyScore", early.sort(byCheck), files, roster, validated, forecasts);
  updateWeeklyScorePlan(now);
}

// These labels describe the original weekly snapshot. Crossing kickoff on
// the device cannot attach a forecast to a game that was upcoming at build.
function reminderForecasts(index) {
  if (d.audit.pendingForecasts === undefined) return;
  try {
    if (!index) throw Error();
    const built = reviewTime(data.built);
    const labels = gapLabels(d, index.games, index.weeks, built);
    if (!labels || d.audit.gaps.some(row => !labels.has(row.id))) throw Error();
    const checked = checkedPendingForecasts(index, labels, built);
    return new Map([...checked].filter(([id]) =>
      index.games.get(id).missingWindow === "First six hours"));
  } catch {
    return null;
  }
}

function reminderForecastFilter(prefix, rows, forecasts) {
  const control = $(prefix + "Forecast");
  if (!control) return;
  const help = $(prefix + "ForecastHelp");
  const selected = control.value;
  control.closest("label").hidden = !forecasts?.size;
  help.hidden = !forecasts?.size && forecasts !== null;
  if (!forecasts?.size) {
    control.replaceChildren();
    if (forecasts === null)
      setTiming(help, "Forecast checks unavailable. Check the weekly and archive evidence.");
    return;
  }
  setTiming(help, "These checks describe the archive and live log for games in their first six hours at build time. They cannot verify a result or establish publication time.");
  // Keep zero-count choices as games move between the two lists.
  const counts = new Map([...new Set(forecasts.values())].sort().map(label => [label, 0]));
  let total = 0;
  for (const row of rows) {
    const label = forecasts.get(row.id);
    if (label) {
      counts.set(label, counts.get(label) + 1);
      total++;
    }
  }
  control.replaceChildren(
    new Option(`All games (${rows.length})`, ""),
    new Option(`With a forecast check (${total})`, "checked"),
    ...[...counts].map(([label, n]) => new Option(`${label} (${n})`, label)),
  );
  if (selected === "checked" || counts.has(selected)) control.value = selected;
}

function renderScoreList(prefix, rows, files, roster, validated, forecasts) {
  const early = prefix === "earlyScore";
  const list = $(prefix + "Checks").querySelector("ol");
  const count = rows.length;
  reminderForecastFilter(prefix, rows, forecasts);
  if (!count) {
    list.replaceChildren();
    if (early) movedReminder(exactEventId($("earlyScoreQuery").value.trim().toLowerCase()));
    return;
  }
  const filter = $(prefix + "Frozen");
  const checks = early ? null : frozenScoreTimes(validated);
  const archives = new Map();
  const times = new Map([["", count]]);
  const commits = new Map();
  const dataTimings = new Map();
  const totals = { "": count, exact: 0, revised: 0, outside: 0 };
  list.replaceChildren(
    ...rows.map((reminder) => {
      const { id, check } = reminder;
      const item = scoreCheckItem(reminder, files, early);
      const forecast = forecasts?.get(id);
      if (forecast) {
        item.dataset.forecast = forecast;
        item.append(" · Ungraded forecast · " + forecast);
      }
      const archive = item.dataset.archive;
      if (archive) archives.set(archive, (archives.get(archive) || 0) + 1);
      const commitTiming = item.dataset.commitTiming;
      if (commitTiming) commits.set(commitTiming, (commits.get(commitTiming) || 0) + 1);
      const dataTiming = item.dataset.dataTiming;
      if (dataTiming) dataTimings.set(dataTiming, (dataTimings.get(dataTiming) || 0) + 1);
      const timing = item.dataset.timingGroup;
      if (timing) times.set(timing, (times.get(timing) || 0) + 1);
      const searchRow = { reminder, indexed: Boolean(files) };
      reminderRows.set(item, searchRow);
      if (roster) {
        const group = frozenGroup(roster, id, reminder);
        totals[group]++;
        item.dataset.group = group;
        item.append(" · " + scoreGroups[group]);
        const row = validated.get(id)?.row;
        const revision = group === "revised" && row && changedListing(row);
        if (revision || checks?.get(id) === check) {
          const original = { ...row };
          if (revision) {
            searchRow.revision = { original, changes: revision.changes };
            item.append(" · " + revision.changes.join(" · "));
          }
          if (early) return item;
          const button = document.createElement("button");
          if (revision) {
            button.dataset.scoreRevision = id;
            button.setAttribute("aria-haspopup", "dialog");
          } else button.dataset.scoreEvent = id;
          button.textContent = revision
            ? "Compare schedules"
            : "Review forecast";
          button.setAttribute(
            "aria-label",
            button.textContent + " for event " + id,
          );
          button.addEventListener("click", () =>
            openScoreReview(button, reminder, original),
          );
          item.append(" ", button);
        }
      }
      return item;
    }),
  );
  const age = $(prefix + "Age");
  age.closest("label").hidden = !files;
  if (!files) age.value = "";
  const archiveFilter = $(prefix + "Archive");
  const selected = archiveFilter.value;
  archiveFilter.closest("label").hidden = !files;
  archiveFilter.replaceChildren(
    new Option(`All archive statuses (${count})`, ""),
  );
  // Retain an empty selection when the last game in that group moves.
  if (files) {
    for (const label of [...archiveLabels, "Status unavailable"]) {
      if (!archives.has(label) && selected !== label) continue;
      archiveFilter.add(
        new Option(`${label} (${archives.get(label) || 0})`, label),
      );
    }
    archiveFilter.value = selected;
  }
  const commitFilter = $(prefix + "Commit");
  if (commitFilter) {
    const selectedCommit = commitFilter.value;
    commitFilter.replaceChildren(new Option(`All review commits (${count})`, ""));
    for (const label of ["Before kickoff", "At kickoff", "After kickoff, before score check", "At or after score check", "Timing unavailable"]) {
      if (!commits.has(label) && selectedCommit !== label) continue;
      commitFilter.add(new Option(`${label} (${commits.get(label) || 0})`, label));
    }
    commitFilter.value = selectedCommit;
  }
  const dataControl = $(prefix + "Data");
  if (dataControl) {
    const selectedData = dataControl.value;
    dataControl.replaceChildren(new Option(`All data snapshots (${count})`, ""));
    for (const label of ["Before kickoff", "At kickoff", "After kickoff, before score check", "At or after score check", "Timing unavailable"]) {
      if (!dataTimings.has(label) && selectedData !== label) continue;
      dataControl.add(new Option(`${label} (${dataTimings.get(label) || 0})`, label));
    }
    dataControl.value = selectedData;
  }
  const timingFilter = $(prefix + "Timing");
  timingFilter.closest("label").hidden = !files;
  $(prefix + "TimeHelp").hidden = !files;
  $(prefix + "TimeMissing").hidden = !!files;
  if (!files) timingFilter.value = "";
  for (const option of timingFilter.options) {
    const key = option.value;
    setTiming(option, `${key || "All file times"} (${times.get(key) || 0})`);
  }
  if (filter) {
    filter.closest("label").hidden = !roster;
    $(prefix + "FrozenHelp").hidden = !roster;
    for (const option of filter.options) {
      const key = option.value;
      const label = early && !key ? "All games" : scoreGroups[key];
      setTiming(option, `${label} (${totals[key]})`);
    }
  }
  filterScoreChecks(prefix);
}

// The next kickoff is beyond the 24-hour mark only once every earlier
// kickoff through that mark has passed. Compute this interval once per file.
function refreshPlans() {
  const files = reminderFiles();
  const plans = new Map();
  if (!files) return plans;
  const built = preciseInstant(data.built);
  for (const [week, file] of files) {
    const limit = preciseInstant(file.updatedText, 24);
    if (limit >= built)
      plans.set(week, { week, limit, from: built, games: [] });
  }
  for (const [id, week, away, home, start, result] of d.weeklyV1) {
    const plan = plans.get(week);
    if (!plan || !start || result !== null) continue;
    const time = preciseInstant(start);
    if (time <= plan.limit) {
      if (time > plan.from) plan.from = time;
    } else plan.games.push({ id, away, home, time });
  }
  for (const { games } of plans.values())
    games.sort(
      (a, b) => a.time.localeCompare(b.time) || a.id.localeCompare(b.id),
    );
  return plans;
}

function refreshPlan() {
  const rows = [...refreshPlans().values()]
    .filter((plan) => plan.games.length)
    .sort((a, b) => a.limit.localeCompare(b.limit) || a.week - b.week);
  if (!rows.length) return "";
  const built = preciseInstant(data.built);
  const later = rows.filter(({ from }) => from > built);
  function item({ week, from, limit, games }, advance) {
    const next = games[0].time;
    return `<li hidden data-from="${from}" data-limit="${limit}" data-next="${next}" data-count="${games.length}">Week ${week} · Reaches 24 hours ${stamp(limit)} · ${bookUTC(limit)}<br>${advance ? "First affected kickoff" : "Next kickoff"} ${stamp(next)} · ${bookUTC(next)}
      <br><button data-recheck-week="${week}" aria-haspopup="dialog">Review ${games.length} game${games.length === 1 ? "" : "s"} for week ${week}</button></li>`;
  }
  return `<div id="refreshPlan" hidden>
    <strong>Weekly files to recheck before kickoff</strong>
    <p>These files are at most 24 hours old. Without an update, each would be over 24 hours old at its next timed kickoff. Build a new review to check for updates.</p>
    <ul>${rows.map((row) => item(row, false)).join("")}</ul>
  </div>${
    later.length
      ? `<div id="laterRecheck" hidden>
        <strong>Plan ahead for later kickoffs</strong>
        <p>The next game in each week starts within 24 hours of the file update. Without a refresh, the file would be over 24 hours old for the games listed here.</p>
        <p role="status"></p>
        <ul>${later.map((row) => item(row, true)).join("")}</ul>
      </div>`
      : ""
  }`;
}

// A week's shortcut can change groups while the dialog is open or focused.
function focusRecheck(button) {
  const week = button.dataset.recheckWeek;
  const active = document.querySelector(
    `li:not([hidden]) > [data-recheck-week="${week}"]`,
  );
  (active || document.querySelector("#weekInventory summary")).focus();
}

function recheckVisible({ from, limit }, now, advance) {
  return now <= limit && (advance ? now < from : now >= from);
}

function reviewRecheck(button) {
  const week = Number(button.dataset.recheckWeek);
  const plan = refreshPlans().get(week);
  const { from, limit, next, count } = button.closest("li").dataset;
  const advance = Boolean(button.closest("#laterRecheck"));
  const now = reviewClock();
  if (
    !plan ||
    plan.from !== from ||
    plan.limit !== limit ||
    plan.games[0]?.time !== next ||
    plan.games.length !== Number(count) ||
    !recheckVisible(plan, now, advance)
  ) {
    updateRefreshPlan(now);
    return;
  }
  const end = preciseInstant(data.built, 7 * 24);
  const dialog = document.createElement("dialog");
  dialog.id = "recheckReview";
  dialog.dataset.limit = limit;
  dialog.setAttribute("aria-labelledby", "recheckTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="recheckTitle">Week ${week} schedule recheck</h2>
      <button autofocus>Close</button></div>
    <p>File reaches 24 hours at ${stamp(limit)} · ${bookUTC(limit)}. These timed listings start after that mark. Windows are measured from the original build. A scheduled kickoff cannot confirm a result.</p>
    <p id="recheckStatus" role="status"></p>
    <ol>${plan.games
      .map(
        ({ id, away, home, time }) =>
          `<li><strong>${schedulePair(away, home)}</strong>${unresolvedTeams(away, home) ? " · Opponent pending" : ""}
        <br>Event ${esc(id)} · ${time <= end ? "7-day window" : "Beyond 7 days"}
        <br>${stamp(time)} · ${bookUTC(time)} · <span data-recheck-time="${time}"></span></li>`,
      )
      .join("")}</ol>`;
  document.body.append(dialog);
  showReview(dialog, button);
}

function updateRefreshPlan(now) {
  const panel = $("refreshPlan");
  if (!panel) return;
  const focused = document.activeElement;
  function updateGroup(group, advance) {
    let total = 0;
    for (const item of group.querySelectorAll("li")) {
      item.hidden = !recheckVisible(item.dataset, now, advance);
      if (!item.hidden) total += Number(item.dataset.count);
    }
    group.hidden = !total;
    if (advance)
      setTiming(
        group.querySelector('[role="status"]'),
        `${total} later game${total === 1 ? "" : "s"} would need a refresh`,
      );
  }
  updateGroup(panel, false);
  const later = $("laterRecheck");
  if (later) updateGroup(later, true);
  if (
    focused?.hasAttribute("data-recheck-week") &&
    focused.closest("li[hidden]")
  )
    focusRecheck(focused);

  // Keep the list stable while the file ages or a kickoff passes.
  const dialog = $("recheckReview");
  if (!dialog) return;
  let upcoming = 0;
  for (const label of dialog.querySelectorAll("[data-recheck-time]")) {
    const future = now < label.dataset.recheckTime;
    if (future) upcoming++;
    setTiming(label, future ? "Upcoming" : "Kickoff reached");
  }
  setTiming(
    $("recheckStatus"),
    `${upcoming} upcoming · ${now > dialog.dataset.limit ? "File over 24 hours old" : "File at most 24 hours old"}`,
  );
}

function addOlderStart(groups, week, start) {
  const time = preciseInstant(start);
  if (!time) return;
  const row = groups.get(week) ?? { count: 0, first: time, tied: 0 };
  row.count++;
  if (time < row.first) {
    row.first = time;
    row.tied = 0;
  }
  if (time === row.first) row.tied++;
  groups.set(week, row);
}

function showNextOlder(label, name, groups) {
  label.hidden = !groups.size;
  if (!groups.size) {
    setTiming(label, "");
    return;
  }
  const ordered = [...groups].sort(([a], [b]) => a - b);
  const first = ordered.reduce(
    (time, [, row]) => (row.first < time ? row.first : time),
    ordered[0][1].first,
  );
  const next = ordered.filter(([, row]) => row.first === first);
  const weeks = next.map(([week]) => week);
  const count = next.reduce((sum, [, row]) => sum + row.tied, 0);
  setTiming(
    label,
    `${name} · ${count} game${count === 1 ? "" : "s"} at ${stamp(first)} · ${bookUTC(first)} · Week${weeks.length === 1 ? "" : "s"} ${weeks.join(", ")}`,
  );
}

// The two shortcuts count only starts that can still be reviewed as upcoming.
// Their destinations stay tied to the original build window as time moves.
function updateOlderWeeks(inWindow, beyond) {
  const summary = $("olderUpcoming");
  if (!summary) return;
  let total = 0;
  for (const button of document.querySelectorAll(
    "#weekInventory [data-older-window], #weekInventory [data-older-later]",
  )) {
    const { olderWindow, olderLater } = button.dataset;
    const week = olderWindow ?? olderLater;
    const current = olderWindow !== undefined;
    const row = (current ? inWindow : beyond).get(Number(week));
    const count = row?.count || 0;
    total += count;
    if (count)
      setTiming(
        button,
        `Week ${week} · ${current ? "7-day window" : "Beyond 7 days"} · ${count} upcoming · Next ${stamp(row.first)}`,
      );
    else if (button === document.activeElement)
      document.querySelector("#weekInventory summary").focus();
    if (button.hidden !== !count) button.hidden = !count;
  }
  showNextOlder($("nextOlderWindow"), "7-day window", inWindow);
  showNextOlder($("nextOlderLater"), "Beyond 7 days", beyond);
  $("nextOlder").hidden = !total;
  setTiming(summary, ` · ${total} upcoming from files over 24 hours old`);
  summary.classList.toggle("warning", total > 0);
}

// The weekly index stays fixed. Only the device's view of kickoff times moves.
function updatePendingAges(weekAges) {
  const filter = $("pendingFreshness");
  if (!filter) return;
  const counts = { "": 0, recent: 0, old: 0 };
  const weeks = d.audit.inventory.weeks;
  for (const { week, undated } of weeks) {
    if (!undated) continue;
    counts[""] += undated;
    counts[weekAges.get(week)] += undated;
  }
  updateAgeCounts(filter, counts);
  setTiming($("pendingOld"), ` · ${counts.old} from files over 24 hours old`);
  if (!$("pendingStarts").open) return;

  // Week and search already narrowed the rows. Preserve their DOM on ticks.
  const rows = $("pendingRows");
  let shown = 0;
  for (const label of rows.querySelectorAll("[data-file-age]")) {
    const age = weekAges.get(weeks[label.dataset.fileAge].week);
    const row = label.closest("tr");
    row.hidden = Boolean(filter.value && filter.value !== age);
    if (!row.hidden) shown++;
  }
  const count = $("pendingCount");
  setTiming(count, `${shown} of ${count.dataset.total} games`);
  $("pendingEmpty").hidden = shown > 0;
  const table = rows.querySelector(".scroll");
  if (table) {
    if (!shown && table === document.activeElement) filter.focus();
    table.hidden = !shown;
  }
}

function updateCoverage(now, weekAges, olderWindow) {
  const olderLater = new Map();
  const end = d.audit.end ? reviewTime(d.audit.end) : null;
  const horizon = now + weeklyWindow;
  const preview = $("browseEntries");
  const inPreview = (kickoff) =>
    kickoff > horizon && kickoff <= horizon + 86400 * 1_000_000;
  const phase = (start) =>
    start <= now ? "passed" : start <= horizon ? "soon" : "later";
  const expired = end !== null && now >= end;
  const ageFilter = $("laterFreshness");
  const totals = { "": 0, recent: 0, old: 0 };
  let entering = 0;
  let enteringOld = 0;
  let previewCount = 0;
  if (end !== null && (ageFilter || preview || horizon > end)) {
    for (const [, week, , , start, result] of d.weeklyV1 || []) {
      if (!start || result !== null) continue;
      const kickoff = reviewTime(start);
      if (kickoff <= end) continue;
      const age = weekAges.get(week);
      totals[""]++;
      totals[age]++;
      if (age === "old" && kickoff > now && ageFilter)
        addOlderStart(olderLater, week, start);
      if (inPreview(kickoff)) previewCount++;
      if (phase(kickoff) === "soon") {
        entering++;
        if (age === "old") enteringOld++;
      }
    }
  }
  if (ageFilter) updateAgeCounts(ageFilter, totals);
  updateOlderWeeks(olderWindow, olderLater);
  const notices = [];
  if (expired)
    notices.push(
      "Coverage window expired. Build a new review to check the schedule.",
    );
  if (entering)
    notices.push(
      `${entering} weekly start${entering === 1 ? "" : "s"} now within 7 days but outside the original window`,
    );
  if (enteringOld) notices.push(`${enteringOld} from files over 24 hours old`);
  setTiming($("windowAge"), notices.length ? " · " + notices.join(" · ") : "");
  const shortcut = $("browseSoon");
  if (shortcut) {
    if (!entering && shortcut === document.activeElement)
      (
        $("browseLater") || document.querySelector("#laterStarts summary")
      )?.focus();
    shortcut.hidden = !entering;
  }

  if (preview) {
    if (previewCount)
      setTiming(preview, `Preview 7-day window entries in the next 24 hours (${previewCount})`);
    else if (preview === document.activeElement)
      (entering ? shortcut : $("browseLater") || document.querySelector("#laterStarts summary"))?.focus();
    if (preview.hidden !== !previewCount) preview.hidden = !previewCount;
  }

  const timing = $("laterTiming");
  let shown = 0;
  let fallback = timing;
  for (const label of document.querySelectorAll("[data-later-start]")) {
    const kickoff = Number(label.dataset.laterStart);
    const state = phase(kickoff);
    setTiming(
      label,
      state === "passed"
        ? " · Start passed · result unknown"
        : state === "soon" && end !== null && kickoff > end
          ? " · Within 7 days · outside original window"
          : inPreview(kickoff) && label.dataset.entryText
            ? label.dataset.entryText
            : "",
    );
    const row = label.closest("#laterRows tr");
    if (!row) continue;
    const age = weekAges.get(Number(label.dataset.startWeek));
    const matchesTime =
      !timing.value ||
      timing.value === state ||
      (timing.value === "entry" && inPreview(kickoff)) ||
      (timing.value === "upcoming" && state !== "passed");
    const excludedBy = !matchesTime
      ? timing
      : ageFilter.value && ageFilter.value !== age
        ? ageFilter
        : null;
    if (excludedBy) {
      if (!row.hidden) fallback = excludedBy;
      if (row.contains(document.activeElement)) excludedBy.focus();
      row.dataset.hiddenBy = excludedBy.id;
    } else {
      delete row.dataset.hiddenBy;
      shown++;
    }
    row.hidden = Boolean(excludedBy);
  }
  if (timing && $("laterStarts").open) {
    const count = $("laterCount");
    setTiming(
      count,
      `${shown} of ${count.dataset.total} games` +
        (shown ? "" : ". No games match these filters."),
    );
    const table = $("laterRows").querySelector(".scroll");
    if (table) {
      if (!shown && table === document.activeElement) fallback.focus();
      table.hidden = !shown;
    }
  }
}

function updateTimes() {
  const deviceTime = Date.now();
  const now = reviewClock(deviceTime);
  const lookup = new Map(matchupList().map((g) => [g.id, g]));
  if ($("windStatus")) updateContext(lookup.get(selected), now);
  for (const label of document.querySelectorAll("[data-timing]")) {
    const g = lookup.get(label.dataset.timing);
    if (g) updateMatchupTiming(label, g, now);
  }
  setTiming(
    $("scheduleAge"),
    stale(d.generated, 24, now)
      ? football
        ? "Board over 24 hours old · "
        : "Schedule over 24 hours old · "
      : "",
  );
  if ($("bookRefresh")) updateBookRefresh(now);
  if ($("pendingRecheck") || $("auditScoreChecks")) updateAuditChecks(now);
  if (!d.audit) return;
  updateWeeklyChecks(now);
  if ($("excludedTiming")) filterExcluded(now);
  if ($("resultGaps")?.open) {
    filterGaps({ clockTick: true, now });
    const weeks = $("overdueWeeks");
    if (weeks) updateGapLabels(weeks, gapFileAgeAt(now));
  } else updateGapLabels(document, gapFileAgeAt(now));
  updateScoreChecks(now);
  updateRefreshPlan(now);
  const { starts } = d.audit;
  updateMatchShortcuts(now);
  const olderWindow = updateStartAges(now);
  const weekAges = new Map(
    (d.audit.inventory?.weeks || []).map(({ week, updated }) => [
      week,
      stale(updated, 24, now) ? "old" : "recent",
    ]),
  );
  for (const label of document.querySelectorAll("[data-file-age]")) {
    const row = d.audit.inventory.weeks[label.dataset.fileAge];
    const age = weekAges.get(row.week);
    setTiming(label, startAgeLabels[age]);
    label.classList.toggle("warning", age === "old" && row.missing > 0);
  }
  updatePendingAges(weekAges);
  updateCoverage(
    Math.max(deviceTime * 1000, reviewTime(data.built)),
    weekAges,
    olderWindow,
  );
  for (const label of document.querySelectorAll("[data-start-index]")) {
    setTiming(
      label,
      startPassed(starts[label.dataset.startIndex].time, now)
        ? " · Start passed"
        : "",
    );
  }
}
function startTeams(row) {
  if (!row.weeklyAt)
    return { names: [row.away, row.home], codes: row.codes || [] };
  // Withheld board rows can disagree on identity. Only use the weekly mapping.
  const check = d.notebookChecks?.[row.id];
  return {
    names: check?.time === row.time && check.pair ? check.pair : [],
    codes: [row.away, row.home],
  };
}

const startAgeLabels = {
  "": "All ages",
  recent: "Within 24 hours",
  old: "Over 24 hours",
  unlisted: "No weekly listing",
};

function updateAgeCounts(filter, counts) {
  for (const option of filter.options) {
    const key = option.value;
    setTiming(option, `${startAgeLabels[key]} (${counts[key]})`);
  }
}

function updateStartAges(now = reviewClock()) {
  const { starts, expected } = d.audit;
  // Count the entire build window, including rows hidden by other filters.
  const counts = { "": starts.length, recent: 0, old: 0, unlisted: 0 };
  const ages = starts.map((row) => {
    const age = !row.weeklyAt
      ? "unlisted"
      : stale(row.weeklyAt, 24, now)
        ? "old"
        : "recent";
    counts[age]++;
    return age;
  });
  const summary = $("weeklyAge");
  setTiming(
    summary,
    expected
      ? ` · ${counts.old} of ${expected} weekly starts from files over 24 hours old`
      : "",
  );
  summary.classList.toggle("warning", counts.old > 0);
  const olderWindow = new Map();
  const filter = $("startFreshness");
  if (!filter) return olderWindow;
  updateAgeCounts(filter, counts);
  for (const label of document.querySelectorAll("[data-weekly-age]")) {
    const index = label.dataset.weeklyAge;
    const age = ages[index];
    const week = Number(label.dataset.windowWeek);
    if (
      age === "old" &&
      Number.isInteger(week) &&
      !startPassed(starts[index].time, now)
    )
      addOlderStart(olderWindow, week, starts[index].time);
    setTiming(label, startAgeLabels[age]);
    label.classList.toggle("warning", age !== "recent");
  }
  updateSharedStarts(now);
  filterStarts(ages, now);
  return olderWindow;
}

const priorityLabels = {
  "": "All starts",
  upcoming: "All upcoming unmatched",
  next: "Next unmatched kickoff",
  day: "Unmatched in next 24 hours",
  refreshNext: "Next kickoff needing refresh",
  refreshDay: "Affected kickoffs in next 24h",
  refreshEntry: "Next to enter 24h refresh plan",
  matchStale: "Matches · Stale now",
  matchLimit: "Matches · Next 24-hour file limit",
  matchExpiring: "Matches · Expiring by kickoff in next 24h",
};

function unmatchedStart(row) {
  return ["Absent", "Withheld", "Board only"].includes(row.status);
}

// Select ties across the entire source list before applying any search filters.
function kickoffGroups(starts, now, include) {
  const through = preciseInstant(now, 24);
  const groups = { upcoming: new Set(), next: new Set(), day: new Set(), passed: new Set() };
  let first;
  starts.forEach((row, i) => {
    if (include && !include(row)) return;
    const at = preciseInstant(row.time);
    if (!at) return;
    if (at <= now) {
      groups.passed.add(i);
      return;
    }
    groups.upcoming.add(i);
    if (at <= through) groups.day.add(i);
    if (!first || at < first) {
      first = at;
      groups.next.clear();
    }
    if (at === first) groups.next.add(i);
  });
  return { first, groups };
}

function updateKickoffOptions(select, labels, groups) {
  for (const option of select.options) {
    const key = option.value;
    if (key) setTiming(option, `${labels[key]} (${groups[key].size})`);
  }
  return groups[select.value];
}

// The weekly time governs a withheld start, even when the board differs.
function unmatchedStarts(starts, now) {
  const { first, groups } = kickoffGroups(starts, now, unmatchedStart);
  let hidden = 0;
  let board = 0;
  for (const i of groups.next) {
    if (starts[i].hidden) hidden++;
    else if (starts[i].status === "Board only") board++;
  }
  const schedule = groups.next.size - hidden - board;
  const summary = first
    ? `Next unmatched kickoff · ${stamp(first)} (${bookUTC(first)}) · ${schedule} schedule only, ${hidden} hidden, ${board} board only. ${groups.day.size} unmatched in the next 24 hours.`
    : "No upcoming unmatched kickoffs remain in this build window.";
  return { groups, summary };
}

// Use the same file ages as the board status column. Hidden starts use
// only the weekly listing, even if the rejected board time was earlier.
function refreshSource(row, age) {
  if (age === "gap-expiring" || age === "gap-stale")
    return row.status === "Board only" ? "board" : "weekly";
  if (age === "matched-weekly") return "weekly";
  if (age === "matched-board") return "board";
  if (age === "matched-both") return "both";
}

// A match leaves the recent group only after the older file passes
// 24 hours. Group tied limits before filtering, regardless of kickoff order.
function matchedPriorities(starts, now) {
  const matchStale = new Set(), matchLimit = new Set(), matchExpiring = new Set();
  const old = { weekly: 0, board: 0, both: 0 };
  const board = preciseInstant(d.generated, 24);
  const through = preciseInstant(now, 24);
  let first, firstStart;
  const sources = new Set();
  starts.forEach((row, i) => {
    if (row.status !== "Shown" || row.hidden) return;
    const at = preciseInstant(row.time);
    const weekly = preciseInstant(row.weeklyAt, 24);
    if (!at || !weekly || !board || at <= now) return;
    const limit = weekly < board ? weekly : board;
    if (at <= limit) return;
    if (limit < now) {
      matchStale.add(i);
      old[weekly < now && board < now ? "both" : weekly < now ? "weekly" : "board"]++;
      return;
    }
    if (at <= through) matchExpiring.add(i);
    if (!first || limit < first) {
      first = limit;
      firstStart = at;
      matchLimit.clear();
      sources.clear();
    }
    if (limit === first) {
      matchLimit.add(i);
      if (at < firstStart) firstStart = at;
      if (weekly === limit) sources.add("weekly file");
      if (board === limit) sources.add("board");
    }
  });
  const source = sources.size === 2 ? "board and weekly file" : [...sources][0];
  return { groups: { matchStale, matchLimit, matchExpiring }, old, first, firstStart, source };
}

function updateRefreshDayShortcut(button, now) {
  const { starts } = d.audit;
  const { refresh } = scheduleSources(d.audit);
  const { groups, first } = kickoffGroups(starts, now, (row) => refresh.has(row));
  if (groups.day.size) {
    setTiming(button, `Refresh needed for kickoffs in next 24h (${groups.day.size}) · First ${stamp(first)}`);
    if (button.hidden) button.hidden = false;
    return true;
  }
  if (document.activeElement === button) $("browseStarts").focus();
  if (!button.hidden) button.hidden = true;
  return false;
}

function updateMatchShortcuts(now) {
  const dayButton = $("browseRefreshDay");
  if (dayButton) updateRefreshDayShortcut(dayButton, now);
  const staleButton = $("browseStaleMatches");
  const nextButton = $("browseMatchLimit");
  if (!staleButton || !nextButton) return;
  const { groups, first, source } = matchedPriorities(d.audit.starts, now);
  const staleCount = groups.matchStale.size;
  if (staleCount) setTiming(staleButton, `Review stale matches (${staleCount})`);
  if (first) {
    setTiming(nextButton, `Next 24-hour limit · ${source} · ${stamp(first)} · Review matches (${groups.matchLimit.size})`);
    if (nextButton.dataset.limit !== first) nextButton.dataset.limit = first;
  }
  if (staleCount && staleButton.hidden) staleButton.hidden = false;
  if (first && nextButton.hidden) nextButton.hidden = false;
  if ((!staleCount && document.activeElement === staleButton) ||
      (!first && document.activeElement === nextButton))
    (staleCount ? staleButton : first ? nextButton : $("browseStarts")).focus();
  if (!staleCount && !staleButton.hidden) staleButton.hidden = true;
  if (!first && !nextButton.hidden) nextButton.hidden = true;
}

// Use the same source assignments as the current plan. An earlier board
// time on a withheld game must not move a weekly listing into this group.
function nextRefreshEntry(starts, affected, files) {
  const indexes = new Set();
  let kickoff;
  for (const i of affected.upcoming) {
    if (affected.day.has(i)) continue;
    const at = preciseInstant(starts[i].time);
    if (!kickoff || at < kickoff) {
      kickoff = at;
      indexes.clear();
    }
    if (at === kickoff) indexes.add(i);
  }
  if (!kickoff) return { indexes };
  const entry = preciseInstant(kickoff, -24);
  const sources = [];
  for (const file of files) {
    const count = file.indexes.filter((i) => indexes.has(i)).length;
    if (!count) continue;
    if (file.key === null)
      return { indexes, summary: "Check weekly file assignments before planning the next refresh." };
    sources.push(`${file.source} (${count})`);
  }
  return {
    indexes,
    summary: `Next entry into 24h refresh plan · ${stamp(entry)} (${bookUTC(entry)}). Kickoff · ${stamp(kickoff)} (${bookUTC(kickoff)}) · ${indexes.size} ${indexes.size === 1 ? "start" : "starts"} · ${sources.join(", ")}.`,
  };
}

function startPriorities(starts, now, refresh, files) {
  const groups = {};
  const summaries = [];
  if (starts.some(unmatchedStart)) {
    const unmatched = unmatchedStarts(starts, now);
    Object.assign(groups, unmatched.groups);
    summaries.push(unmatched.summary);
  }
  if (refresh?.size) {
    const { first, groups: affected } = kickoffGroups(starts, now, (row) => refresh.has(row));
    groups.refreshNext = affected.next;
    groups.refreshDay = affected.day;
    const counts = { weekly: 0, board: 0, both: 0 };
    for (const i of affected.next) counts[refresh.get(starts[i])]++;
    summaries.push(first
      ? `Next kickoff needing refresh · ${stamp(first)} (${bookUTC(first)}) · Weekly file alone (${counts.weekly}), board alone (${counts.board}), both files (${counts.both}). Affected kickoffs in the next 24 hours (${affected.day.size}).`
      : "No upcoming starts need a file refresh in this build window.");

    const preview = nextRefreshEntry(starts, affected, files);
    groups.refreshEntry = preview.indexes;
    if (preview.summary) summaries.push(preview.summary);

    const { groups: matched, old, first: limit, firstStart, source } = matchedPriorities(starts, now);
    Object.assign(groups, matched);
    if (limit)
      summaries.push(`Next 24-hour limit for matches · ${source} · ${stamp(limit)} (${bookUTC(limit)}) · ${groups.matchLimit.size} affected. First affected kickoff · ${stamp(firstStart)} (${bookUTC(firstStart)}).`);
    if (groups.matchStale.size || groups.matchExpiring.size)
      summaries.push(`Upcoming matches · Stale now (${groups.matchStale.size}) · weekly file alone (${old.weekly}), board alone (${old.board}), both files (${old.both}). Still recent but expiring by kickoff in the next 24 hours (${groups.matchExpiring.size}).`);
  }
  return { groups, summary: summaries.join(" ") };
}

// Index the whole build window once. Keep the choices stable as games
// enter and leave the rolling day, even when the selected count reaches zero.
function refreshFiles(starts, refresh, weeks) {
  const files = new Map();
  function add(key, i) {
    const file = files.get(key) || {
      key, id: key === -1 ? "refreshBoard" : "refreshWeek" + key,
      source: key === -1 ? "Board" : "Week " + key, indexes: [],
    };
    file.indexes.push(i);
    files.set(key, file);
  }
  starts.forEach((row, i) => {
    const source = refresh.get(row);
    if (source === "board" || source === "both") add(-1, i);
    if (source === "weekly" || source === "both") {
      const week = weeks[i];
      add(Number.isInteger(week) && week >= 0 && week <= 99 ? week : null, i);
    }
  });
  return [...files.values()].sort((a, b) => a.key - b.key);
}

// The device clock can advance reminders, never confirm missing results.
// Keep the schedule deadline strict even for a check exactly at kickoff.
function refreshScoreWindows(checks, first, now, minimum, overdue) {
  if (!checks.length) return "";
  const through = preciseInstant(now, 24);
  let count = 0, reached = 0, next, last, separate = 0, followUp;
  for (const group of checks) {
    if (group.due > through) break;
    if (group.due >= first) {
      separate += group.count;
      followUp ??= group;
      continue;
    }
    count += group.count;
    if (group.due <= now) reached += group.count;
    else next ??= group;
    last = group.due;
  }
  let note = "";
  if (count) {
    note += ` ${count} score ${count === 1 ? "check" : "checks"} before this deadline.`;
    if (reached) note += ` ${reached} reached since build. Recheck in a newer review.`;
    if (next) {
      note += ` Next check · ${stamp(next.due)} (${bookUTC(next.due)}) · ${next.count} due.`;
      if (last !== next.due) note += ` Last check before kickoff · ${stamp(last)} (${bookUTC(last)}).`;
    }
    // As later starts enter the rolling day, their schedule minimum can
    // overtake even the last reminder that passed since the review was built.
    const target = minimum > last ? minimum : last;
    const total = count + overdue;
    note += ` Combined file window · ${total} ${total === 1 ? "check" : "checks"}${overdue ? " including overdue" : ""} · generated at or after ${bookUTC(target)}, obtained before ${bookUTC(first)}.`;
  }
  if (followUp) {
    const collision = followUp.due === first ? " at the refresh deadline" : "";
    note += ` Separate score checks in next 24h · ${separate} ${separate === 1 ? "game" : "games"}. First · ${stamp(followUp.due)} (${bookUTC(followUp.due)}) · ${followUp.count} due${collision}.`;
  }
  return note;
}

// A repository can advance without regenerating the relevant file.
function commitReached(clock, generated, target) {
  const commit = preciseInstant(clock);
  const built = preciseInstant(data.built);
  if (commit && built && generated && target && generated < target && target <= commit && commit <= built)
    return commit;
}

// Equal timestamps alone cannot establish byte equality. The collector
// compares the populated files at the two selected schedule commits.
function identicalWeeklyFile(audit, week, updated, commit) {
  const summary = audit.scheduleComparison;
  const proof = summary?.identicalFiles;
  if (!proof || !commit || !updated || !Array.isArray(proof.weeks) ||
      !proof.weeks.includes(week) || !Array.isArray(summary.conflicts) ||
      !Number.isInteger(summary.same) || proof.weeks.length + summary.conflicts.length > summary.same) return;
  const previous = preciseInstant(proof.previous);
  if (!previous || !previous.endsWith(".000000000Z") || previous >= commit ||
      !commit.endsWith(".000000000Z") || updated.slice(0, 19) > previous.slice(0, 19)) return;
  const inventory = audit.inventory?.weeks;
  if (!Array.isArray(inventory) || !proof.weeks.every((w, i) =>
      Number.isInteger(w) && w >= 0 && w <= 99 && (!i || w > proof.weeks[i - 1]) &&
      !summary.conflicts.includes(w))) return;
  const file = inventory.find(r => r.week === week);
  if (preciseInstant(file?.updated) === updated) return previous;
}

// The source filters and the replacement deadlines use exactly the same rows.
function refreshFilePlan(starts, files, groups, now) {
  const due = [];
  let missing = false;
  for (const { key, id, source, indexes } of files) {
    const selected = new Set(indexes.filter((i) => groups.refreshDay.has(i)));
    if (key === null) {
      missing ||= selected.size > 0;
      continue;
    }
    groups[id] = selected;
    if (!selected.size) continue;
    const times = [...selected].map((i) => preciseInstant(starts[i].time)).sort();
    // Every linked weekly start has the same indexed file timestamp.
    const file = key === -1 ? d.generated : starts[indexes[0]].weeklyAt;
    due.push({ key, source, first: times[0], last: times.at(-1), count: selected.size, file });
  }
  if (missing) return "Check weekly file assignments before refreshing.";
  return due
    .sort((a, b) => a.first.localeCompare(b.first) || a.key - b.key)
    .map(({ key, source, first, last, count, file }) => {
      const minimum = preciseInstant(last, -24);
      const clock = key === -1 ? d.audit.boardCommittedAt : d.audit.scheduleCommittedAt;
      const commit = commitReached(clock, preciseInstant(file), minimum);
      let lag = "";
      if (commit) {
        lag = ` Repository updated at ${bookUTC(commit)}. The file generated at ${bookUTC(file)} still predates the schedule minimum.`;
        const previous = identicalWeeklyFile(d.audit, key, preciseInstant(file), commit);
        if (previous) lag += ` The weekly file was identical at this commit and the one at ${bookUTC(previous)}.`;
      }
      const plan = `${source} · ${count} ${count === 1 ? "start" : "starts"} · Refresh before ${stamp(first)} (${bookUTC(first)}).`;
      const schedule = scheduleGroups.get(starts);
      const shared = schedule?.shared?.get(key);
      const reminders = lag + refreshScoreWindows(
        schedule?.checks?.get(key) || [], first, now, minimum, shared?.overdue ?? 0,
      );
      if (!shared?.latestCheck) return `${plan} Use a file generated at or after ${bookUTC(minimum)}.${reminders}`;
      const target = shared.latestCheck > minimum ? shared.latestCheck : minimum;
      const checks = shared.overdue === 1 ? "1 overdue score check" : shared.overdue + " overdue score checks";
      return `${plan} Schedule minimum · ${bookUTC(minimum)}. For the schedule and ${checks} at build, use a file generated at or after ${bookUTC(target)}.${reminders}`;
    }).join("\n");
}

// Only reminders strictly inside the window can raise the generation
// minimum. A check at the deadline cannot use a pregame file.
function laterScoreWindow(checks, minimum, first) {
  let count = 0, next, last, tied = 0;
  for (const { due, count: games } of checks) {
    if (due <= minimum) continue;
    if (due >= first) {
      if (due === first) tied = games;
      break;
    }
    next ??= due;
    last = due;
    count += games;
  }
  let note = "";
  if (count) {
    note = ` ${count} score ${count === 1 ? "check" : "checks"} after the schedule minimum. First due · ${bookUTC(next)}. To cover the schedule and these checks, use a file generated at or after ${bookUTC(last)} and obtained before ${bookUTC(first)}.`;
  }
  if (tied) note += ` Score ${tied === 1 ? "check" : "checks"} · ${tied} due at the deadline. Plan a separate score review.`;
  return note;
}

// Canonical UTC instants have nine fractional digits. Subtract whole seconds
// first so the difference within a single day stays an exact integer.
function remainingNanos(start, end) {
  const seconds = t => Date.parse(t.slice(0, 19) + "Z") / 1000;
  const fraction = t => Number(t.slice(20, 29));
  return (seconds(end) - seconds(start)) * 1e9 + fraction(end) - fraction(start);
}

function refreshSplit(times, now) {
  let split = null, best = -1;
  const minimum = preciseInstant(times.at(-1), -24);
  for (let k = 1; k < times.length; k++) {
    if (times[k - 1] === times[k]) continue;
    const earlier = preciseInstant(times[k - 1], -24);
    const room = Math.min(
      remainingNanos(earlier > now ? earlier : now, times[0]),
      remainingNanos(minimum > now ? minimum : now, times[k]),
    );
    // On a tie, allow more time before the second deadline.
    if (room >= best) {
      best = room;
      split = k;
    }
  }
  return split;
}

function splitSchedule(times, now, minimum, checks) {
  const k = refreshSplit(times, now);
  if (k === null) return "";
  const earlier = preciseInstant(times[k - 1], -24);
  const second = times[k];
  let note = `\nSplit schedule · first ${k} · Use a file generated at or after ${stamp(earlier)} (${bookUTC(earlier)}) and obtained before ${bookUTC(times[0])}.`;
  note += `\nFor the remaining ${times.length - k}, use the original schedule minimum (${bookUTC(minimum)}) and obtain the file before ${stamp(second)} (${bookUTC(second)}).`;
  let count = 0, last, tied = 0;
  for (const group of checks || []) {
    if (group.due < times[0]) continue;
    if (group.due >= second) {
      if (group.due === second) tied = group.count;
      break;
    }
    count += group.count;
    last = group.due;
  }
  if (count)
    note += ` For ${count} score ${count === 1 ? "check" : "checks"} between deadlines, use a second file generated at or after ${stamp(last)} (${bookUTC(last)}).`;
  if (tied)
    note += ` Score ${tied === 1 ? "check" : "checks"} · ${tied} due at the second deadline. Plan a separate score review.`;
  return note;
}

// Group by elapsed time, keeping the first affected kickoff as a strict
// deadline. Windows entirely inside the rolling day already have a plan.
function refreshWindowText(starts, files, now) {
  const through = preciseInstant(now, 24);
  const windows = [];
  for (const { key, source, indexes } of files) {
    const times = indexes.map(i => preciseInstant(starts[i].time)).filter(t => t && t > now).sort();
    if (key === null && times.length) return "Check weekly file assignments before planning later refreshes.";
    for (let i = 0; i < times.length;) {
      const first = times[i];
      const limit = preciseInstant(first, 24);
      let j = i + 1;
      while (j < times.length && times[j] < limit) j++;
      const last = times[j - 1];
      if (last > through) {
        const today = times.slice(i, j).filter(t => t <= through).length;
        const minimum = preciseInstant(last, -24);
        const checks = scheduleGroups.get(starts)?.checks?.get(key);
        const note = checks ? laterScoreWindow(checks, minimum, first) : "";
        const split = splitSchedule(times.slice(i, j), now, minimum, checks);
        windows.push({ first, key, source, minimum, count: j - i, today, split, note });
      }
      i = j;
    }
  }
  if (!windows.length) return "No later refresh windows remain in this review.";
  return windows.sort((a, b) => a.first.localeCompare(b.first) || a.key - b.key)
    .map(({ source, first, minimum, count, today, split, note }) =>
      `${source} · ${count} ${count === 1 ? "start" : "starts"} · ${today} in next 24h. Generated at or after ${stamp(minimum)} (${bookUTC(minimum)}). Obtain before ${stamp(first)} (${bookUTC(first)}).${note}${split}`)
    .join("\n\n");
}

function startFilterFocus() {
  const priority = $("startPriority");
  (priority?.value ? priority : $("startFreshness")).focus();
}

function filterStarts(ages, now) {
  const upcoming = $("startUpcoming")?.value;
  const back = $("returnDueStarts");
  if (back) back.hidden = !upcoming || !$("due-starts-" + upcoming);
  const freshness = $("startFreshness");
  const q = $("startQuery").value.trim().toLowerCase();
  const exactId = exactEventId(q);
  const date = $("startDate").value;
  const status = $("startStatus").value;
  const frozen = $("startFrozen")?.value;
  const missing = $("onlyMissing")?.checked;
  let count = 0;
  const starts = d.audit.starts;
  const { revisions, conflicts, sourceAges, refresh, files = [], labels } = scheduleGroups.get(starts) || {};
  const priority = $("startPriority");
  let selectedStarts;
  if (priority) {
    const { groups, summary } = startPriorities(starts, now, refresh, files);
    setTiming($("startPriorityHelp"), summary);
    const text = refreshFilePlan(starts, files, groups, now);
    const windows = $("startRefreshWindows");
    if (windows) {
      const lines = refreshWindowText(starts, files, now);
      if (windows.textContent !== lines)
        windows.innerHTML = lines.split("\n\n").map(line => `<li>${esc(line)}</li>`).join("\n\n");
    }
    const plan = $("startRefreshFiles");
    if (plan) {
      setTiming(plan, text);
      plan.parentElement.hidden = !text;
    }
    selectedStarts = updateKickoffOptions(priority, labels || priorityLabels, groups);
  }
  // Keep the original indexes so age and kickoff labels stay linked.
  document.querySelectorAll("#scheduleStarts tbody tr").forEach((tr, i) => {
    const row = starts[i];
    const { names, codes } = startTeams(row);
    const hide = Boolean(
      (selectedStarts && !selectedStarts.has(i)) ||
      (freshness.value && ages[i] !== freshness.value) ||
      (upcoming &&
        (tr.querySelector("[data-weekly-age]").dataset.windowWeek !==
          upcoming ||
          startPassed(row.time, now))) ||
      (missing && !row.hidden) ||
      (status && status !== row.status && status !== sourceAges?.[i]) ||
      (frozen &&
        tr.querySelector("[data-start-group]")?.dataset.startGroup !==
          frozen) ||
      (date && day(row.time) !== date) ||
      (exactId
        ? row.id?.toLowerCase() !== exactId
        : q &&
          ![
            row.id,
            ...names,
            ...codes,
            ...revisionTerms(revisions?.get(row.id)),
            ...(conflicts?.[i]?.terms || []),
          ].some((v) =>
            String(v ?? "")
              .toLowerCase()
              .includes(q),
          )),
    );
    if (hide && tr.contains(document.activeElement)) startFilterFocus();
    if (tr.hidden !== hide) tr.hidden = hide;
    if (!hide) count++;
  });
  setTiming(
    $("startCount"),
    count +
      " of " +
      starts.length +
      " starts shown" +
      (count ? "" : ". Clear filters to see all starts."),
  );
}

// A kickoff or team name alone can match several games. Recheck the actual
// card and its source before allowing navigation from the coverage audit.
function startCard(row) {
  if (!row?.id || row.hidden !== false) return;
  const matches = [...d.games, ...(d.weeklyListings || [])].filter(
    (g) => g.id === row.id,
  );
  if (matches.length !== 1) return;
  const [g] = matches;
  const { names, codes } = startTeams(row);
  const status = g.scheduleOnly ? "Absent" : g.matched ? "Shown" : "Board only";
  if (
    row.status === status &&
    g.time === row.time &&
    g.weeklyAt === row.weeklyAt &&
    names.length === 2 &&
    names[0] === g.away &&
    names[1] === g.home &&
    codes.length === 2 &&
    codes.every((c, i) => c && c === g.codes?.[i])
  )
    return g;
}

function openStart(index) {
  const game = startCard(d.audit.starts[index]);
  if (!game) return;
  const scroll = $("scheduleStarts").querySelector(".scroll");
  auditReturn = {
    league,
    index,
    search: $("startQuery").value,
    date: $("startDate").value,
    status: $("startStatus").value,
    priority: $("startPriority")?.value,
    freshness: $("startFreshness").value,
    frozen: $("startFrozen")?.value,
    upcoming: $("startUpcoming")?.value,
    top: scroll.scrollTop,
    left: scroll.scrollLeft,
  };
  openMatchupCard(game);
}

function openMatchupCard(game) {
  selected = game.id;
  page = "Board";
  configure();
  $("match").focus();
  $("match").scrollIntoView({ block: "start" });
}

function returnToStarts() {
  const previous = auditReturn;
  page = "Health";
  configure();
  showStarts(previous.search, previous.date, previous);
  const scroll = $("scheduleStarts").querySelector(".scroll");
  scroll.scrollTo(previous.left, previous.top);
  const link = scroll.querySelector(`[data-open-start="${previous.index}"]`);
  if (link && !link.closest("tr").hidden) link.focus();
  else startFilterFocus();
}

function showStarts(
  search = "",
  date = "",
  { status = "", freshness = "", frozen = "", upcoming = "", priority = "" } = {},
) {
  $("scheduleStarts").open = true;
  $("startQuery").value = search;
  const dates = $("startDate");
  // The board can include dates beyond the seven-day audit.
  if (date && !Array.from(dates.options).some((o) => o.value === date))
    dates.add(new Option(dateText(date) + " · No starts in window", date));
  dates.value = date;
  $("startStatus").value = status;
  if ($("startPriority")) $("startPriority").value = priority;
  $("startFreshness").value = freshness;
  if ($("startFrozen")) $("startFrozen").value = frozen;
  if ($("startUpcoming")) $("startUpcoming").value = upcoming;
  if ($("onlyMissing")) $("onlyMissing").checked = false;
  updateStartAges();
  if (priority) startFilterFocus();
  else $(upcoming ? "startUpcoming" : "startQuery").focus();
}

const startGroups = {
  ...scoreGroups,
  "": "All starts",
  unresolved: "Unresolved teams",
};

// The seven-day table renders once per audit. Later rows are rebuilt on
// search, so keep their validated groups with the mounted filter controls.
const scheduleGroups = new WeakMap();

function revisionTerms(revision) {
  return revision
    ? [revision.original.away, revision.original.home, ...revision.changes]
    : [];
}

function revisionLabel(id, revision) {
  if (!revision) return "";
  return `<br><span data-revised-event="${esc(id)}">${esc(revision.changes.join(" · "))}${scheduleLink(id)}</span>`;
}

const revisionHelp =
  "<p>Search by original team code or change, such as “kickoff changed”. Select <strong>Compare schedules</strong> to see both listings.</p>";

// Classify each complete list before filtering. Board-only rows store
// display names in away/home, so compare their ordered codes instead.
function frozenStarts(starts) {
  if (!d.forward) return null;
  const roster = currentFrozenRoster(reviewTime(data.built), {
    checkWindow: true,
  });
  if (!roster) return null;
  const counts = new Map([["", starts.length]]);
  const groups = new Map();
  const revisions = new Map();
  for (const row of starts) {
    const [away, home] =
      row.status === "Board only" ? row.codes : [row.away, row.home];
    const group =
      roster.has(row.id) && unresolvedTeams(away, home)
        ? "unresolved"
        : frozenGroup(roster, row.id, {
            away,
            home,
            start: row.time ?? row.start,
          });
    counts.set(group, (counts.get(group) || 0) + 1);
    groups.set(row.id, group);
    if (group !== "revised" || row.status === "Board only") continue;
    // Copy both schedules. The ID alone cannot prove a button still
    // describes the same matchup when the reviewer activates it.
    const { row: original, event } = roster.get(row.id);
    revisions.set(row.id, {
      original: { ...original },
      event: { ...event },
      changes: scheduleDifferences(original, event),
    });
  }
  const choices = Object.entries(startGroups)
    .filter(([key]) => counts.has(key))
    .map(([key, label]) => [key, `${label} (${counts.get(key)})`]);
  return { groups, choices, revisions };
}

// Compare the current board with the weekly row independently of any
// frozen forecast. Only the weekly kickoff determines window membership.
function boardConflict(row, week) {
  const board = row.boardMatchup;
  if (
    !board ||
    !Number.isInteger(week) ||
    week < 0 ||
    week > 99 ||
    row.status !== "Withheld" ||
    row.hidden !== true ||
    !["Kickoffs differ", "Teams or order differ"].includes(row.reason) ||
    ![row.away, row.home, board.away, board.home].every(
      (code) => typeof code === "string" && code.trim() && code.length <= 40,
    )
  )
    return null;
  try {
    const built = reviewTime(data.built);
    const kickoff = reviewTime(row.time);
    const other = reviewTime(board.time);
    const weeklyAt = reviewTime(row.weeklyAt);
    const boardAt = reviewTime(d.generated);
    if (
      kickoff <= built ||
      kickoff > reviewTime(d.audit.end) ||
      other <= built ||
      weeklyAt > built ||
      boardAt > built ||
      (row.reason === "Kickoffs differ") !== (other !== kickoff)
    )
      return null;
    const changes = teamDifferences(row, board);
    if (other !== kickoff)
      changes.push(
        other < kickoff ? "Board kickoff earlier" : "Board kickoff later",
      );
    if (!changes.length) return null;
    const updateOrder =
      boardAt === weeklyAt
        ? "Same file time"
        : boardAt > weeklyAt
          ? "Board file newer"
          : "Weekly file newer";
    return {
      terms: [board.away, board.home, ...changes, updateOrder],
      html: `<details class="boardConflict">
        <summary>Compare board and week ${week} · Event ${esc(row.id)}</summary>
        <p>${changes.join(" · ")}</p>
        <p><strong>Weekly</strong> · ${schedulePair(row.away, row.home)}<br>
        Kickoff · ${bookUTC(row.time)}<br>Updated · ${bookUTC(row.weeklyAt)}</p>
        <p><strong>Board</strong> · ${schedulePair(board.away, board.home)}<br>
        Kickoff · ${bookUTC(board.time)}<br>Updated · ${bookUTC(d.generated)}</p>
        <p>${updateOrder}. File timing alone cannot confirm the schedule.</p>
      </details>`,
    };
  } catch {
    return null;
  }
}

const matchedAgeLabels = {
  "matched-recent": "Both within 24h",
  "matched-weekly": "Only weekly file over 24h",
  "matched-board": "Only board over 24h",
  "matched-both": "Both over 24h",
};

// File age at the scheduled start is fixed for this review. Keep it
// separate from the weekly age filter, which follows the device clock.
function matchedSourceAges(starts, matched) {
  const counts = new Map();
  let recent = 0;
  const built = preciseInstant(data.built);
  const groups = starts.map((row) => {
    if (row.status !== "Shown" || row.hidden) return null;
    const card = { matched: true, weeklyAt: row.weeklyAt, time: row.time };
    const [state, ...old] = kickoffAges(card);
    if (state === "unknown") return null;
    if (!stale(d.generated, 24, built) && !stale(row.weeklyAt, 24, built))
      recent++;
    const key = "matched-" + (old.length === 2 ? "both" : old[0] || state);
    counts.set(key, (counts.get(key) || 0) + 1);
    return key;
  });
  if (!matched || groups.filter(Boolean).length !== matched)
    return { summary: "", choices: "" };
  const choices = Object.entries(matchedAgeLabels)
    .filter(([key]) => counts.has(key))
    .map(([key, label]) => [key, label + " (" + counts.get(key) + ")"]);
  return {
    groups,
    summary: `<p>${recent} of ${matched} ${matched === 1 ? "match" : "matches"} had both files within 24 hours at build. Without updates, ${counts.get("matched-recent") || 0} of ${matched} would meet that limit at kickoff. Use Board status to review matches by file age at kickoff.</p>`,
    choices: `<optgroup label="Matched games at kickoff">${options(choices)}</optgroup>`,
  };
}

const unmatchedAgeLabels = {
  "gap-stale": "Over 24h at build",
  "gap-expiring": "Expires before kickoff",
  "gap-recent": "Within 24h at kickoff",
};

function unmatchedSourceAges(starts) {
  const built = preciseInstant(data.built);
  const counts = new Map();
  const groups = starts.map((row) => {
    if (!unmatchedStart(row)) return null;
    // A conflicting board entry cannot refresh the weekly listing.
    const board = row.status === "Board only";
    const updated = preciseInstant(board ? d.generated : row.weeklyAt);
    const limit = preciseInstant(updated, 24);
    const start = preciseInstant(row.time);
    if (!built || !limit || updated > built || !start || start <= built)
      return null;
    const key = limit < built ? "gap-stale" : limit < start ? "gap-expiring" : "gap-recent";
    counts.set(key, (counts.get(key) || 0) + 1);
    const source = board ? "Board" : "Weekly file";
    return {
      key,
      label: `<br>${source} · ${unmatchedAgeLabels[key]}<br>24-hour limit · ${bookUTC(limit)}`,
    };
  });
  const choices = Object.entries(unmatchedAgeLabels)
    .filter(([key]) => counts.has(key))
    .map(([key, label]) => [key, label + " (" + counts.get(key) + ")"]);
  return {
    groups,
    choices: choices.length
      ? `<optgroup label="Unmatched starts by file age">${options(choices)}</optgroup>`
      : "",
  };
}

function scheduleSources({ starts, matched }) {
  const ages = matchedSourceAges(starts, matched);
  const unmatched = unmatchedSourceAges(starts);
  const sourceAges = unmatched.groups.map((group, i) => group?.key ?? ages.groups?.[i]);
  const refresh = new Map();
  starts.forEach((row, i) => {
    const source = refreshSource(row, sourceAges[i]);
    if (source) refresh.set(row, source);
  });
  return { ages, unmatched, sourceAges, refresh };
}

function startTable({ starts, hidden, matched }) {
  if (!starts.length) return "";
  const dates = [...new Set(starts.map((r) => day(r.time)))];
  const statuses = [...new Set(starts.map((r) => r.status))];
  // A board-only start has no source week. Link a weekly row only
  // when a unique indexed listing agrees with its identity and file.
  const files = new Map(
    (d.audit.inventory?.weeks || []).map((w) => [w.week, w.updated]),
  );
  const byId = new Map();
  for (const [id, week, away, home, start, result] of d.weeklyV1 || [])
    byId.set(
      id,
      byId.has(id) || result !== null ? null : { week, away, home, start },
    );
  const weeks = starts.map((row) => {
    const game = byId.get(row.id);
    return row.weeklyAt &&
      game &&
      game.start === row.time &&
      game.away === row.away &&
      game.home === row.home &&
      files.get(game.week) === row.weeklyAt
      ? game.week
      : null;
  });
  const choices = [...new Set(weeks.filter(Number.isInteger))].sort(
    (a, b) => a - b,
  );
  const frozen = frozenStarts(starts);
  const conflicts = starts.map((row, i) => boardConflict(row, weeks[i]));
  const { ages, unmatched, sourceAges, refresh } = scheduleSources({ starts, matched });
  const hasGaps = starts.some(unmatchedStart);
  const shared = sharedWeeklyStarts(starts);
  const refreshList = refreshFiles(starts, refresh, weeks);
  const checks = new Map();
  if (refreshList.some(({ key }) => key !== null && key >= 0)) {
    for (const group of weeklyScoreGroups()) {
      if (!checks.has(group.week)) checks.set(group.week, []);
      checks.get(group.week).push(group);
    }
  }
  const fileChoices = refreshList.filter((file) => file.key !== null)
    .map(({ id, source }) => [id, `${source} · Refresh in next 24h`]);
  const labels = { ...priorityLabels, ...Object.fromEntries(fileChoices) };
  const hasMatchRefresh = starts.some((row) => row.status === "Shown" && refresh.has(row));
  const through = preciseInstant(data.built, 24);
  const hasPreview = [...refresh.keys()].some((row) => preciseInstant(row.time) > through);
  const priorities = Object.entries(priorityLabels).filter(([key]) => {
    if (key === "refreshEntry") return hasPreview;
    if (key.startsWith("match")) return hasMatchRefresh;
    return !key || (key.startsWith("refresh") ? refresh.size : hasGaps);
  });
  scheduleGroups.set(starts, { ...frozen, conflicts, sourceAges, shared, checks, refresh, files: refreshList, labels });
  return `${ages.summary}${priorities.length > 1 ? '<p id="startPriorityHelp" role="status"></p>' : ""}
  ${hasPreview ? `<details><summary>Later refresh windows for the seven-day schedule</summary>
    <p>Each line groups starts one file could cover, including at least one beyond the next 24 hours. Starts in the next 24 hours also appear in the daily plan. Keep the earlier deadline and refresh separately if the shared window is too short.</p>
    <ul id="startRefreshWindows"></ul>
    <p>The split option keeps tied games together and gives the shorter of the two schedule windows as much time as possible. Score checks due at the first deadline can use the second update. Checks at the second deadline need another review. Keep each reminder and verify scores against the archive even when the file is recent. The list uses all remaining starts from this review, regardless of filters.</p>
  </details>` : ""}
  <details id="scheduleStarts"><summary>Review ${starts.length} scheduled starts and source ages</summary>
    ${priorities.length > 1 ? "<p>Kickoff priority counts use the whole build window before filters and advance with the device clock.</p>" : ""}
    ${refresh.size ? "<p>A start needs a refresh if a schedule file would be over 24 hours old at kickoff without an update. Games needing both files count once. Check the board status column for the affected source.</p>" : ""}
    ${hasPreview ? "<p><strong>Next to enter 24h refresh plan</strong> previews the first affected games beyond the next 24 hours. A file generated before the entry time will be too old at that kickoff. Keep earlier refresh deadlines.</p>" : ""}
    ${hasMatchRefresh ? "<p><strong>Next 24-hour file limit</strong> shows which matches will go stale first if the files stay unchanged. A file is still recent at exactly 24 hours. Games starting at that instant are excluded.</p><p><strong>Stale now</strong> includes upcoming matches anywhere in this window with either file over 24 hours old. <strong>Expiring by kickoff</strong> includes only matches in the next 24 hours where both files are still recent and at least one will exceed the limit by kickoff.</p>" : ""}
    ${refresh.size ? `<div hidden>
      <strong>Files to refresh in the next 24 hours</strong>
      <p id="startRefreshFiles"></p>
      <p>Choose a file under <strong>Kickoff priority</strong> to see its affected starts. A game needing both files appears under each. Counts and deadlines include starts hidden by other filters. Refresh the schedule first if the combined window is too short. Checks at or after the deadline need a separate review. File age alone cannot verify a schedule or score.</p>
    </div>` : ""}
    ${hasGaps ? "<p>Unmatched kickoffs include schedule-only cards, hidden weekly starts and board-only games.</p>" : ""}
    ${unmatched.choices ? "<p>Under Board status, unmatched starts use the weekly file for schedule-only and hidden games, and the board for board-only games. <strong>Expires before kickoff</strong> means the file was within 24 hours at build but would exceed that limit by kickoff without an update.</p>" : ""}
    <p>Kickoffs and board status reflect the seven-day window at build time. Weekly file ages use the device clock and update while this review is open. Age counts include all starts in this window. A recent file cannot guarantee a correct kickoff.</p>
    ${
      frozen
        ? `<p id="startFrozenHelp">An exact matchup shares the frozen event ID, team order and kickoff. A revised matchup shares the ID but differs in teams or kickoff. Board-only games still lack weekly confirmation. Counts cover all starts in this window.</p>`
        : d.forward
          ? "<p>Frozen matchup unavailable. The roster or schedule could not be validated.</p>"
          : ""
    }
    ${frozen?.revisions.size ? revisionHelp : ""}
    ${conflicts.some(Boolean) ? "<p>Open <strong>Compare board and week</strong> on a withheld game for both schedules, away team first. Search either team code or a difference such as “board kickoff later”. The date filter uses the weekly kickoff for these games.</p>" : ""}
    <div class="startFilters">
    <label>Team name, code or event ID<input type="search" id="startQuery"></label>
    <label>Kickoff date (ET)<select id="startDate">${options([["", "All dates"], ...dates.map((s) => [s, dateText(s)])])}</select></label>
    <label>Board status<select id="startStatus">${options([["", "All statuses"], ...statuses.map((s) => [s, s])])}${ages.choices}${unmatched.choices}</select></label>
    ${priorities.length > 1 ? `<label class="startGroupFilter">Kickoff priority<select id="startPriority" aria-describedby="startPriorityHelp">${options(priorities)}${fileChoices.length ? `<optgroup label="Files needed in next 24 hours">${options(fileChoices)}</optgroup>` : ""}</select></label>` : ""}
    ${frozen ? `<label class="startGroupFilter">Frozen matchup in schedule<select id="startFrozen" aria-describedby="startFrozenHelp">${options(frozen.choices)}</select></label>` : ""}
    ${choices.length ? `<label>Weekly kickoffs<select id="startUpcoming">${options([["", "All starts"], ...choices.map((w) => [w, "Week " + w + " · upcoming"])])}</select></label>` : ""}
    <label>Weekly file age<select id="startFreshness">${options(Object.entries(startAgeLabels))}</select></label>
    <button id="clearStarts">Clear filters</button></div>
    ${hidden ? `<label class="missingStarts"><input id="onlyMissing" type="checkbox"> Show only starts missing from Matchups (${hidden})</label>` : ""}
    ${shared?.size ? '<button type="button" id="returnDueStarts" hidden>Back to overdue scores by week</button>' : ""}
    <p id="startCount" role="status">${starts.length} of ${starts.length} starts shown</p>
    ${table(
      [
        "Teams and event ID",
        "Board status and reason",
        "Kickoff",
        "Weekly update",
        "Weekly file age",
      ],
      starts.map((row, i) => {
        const { names, codes } = startTeams(row);
        const labels = [names, codes]
          .filter((pair) => pair.length)
          .map((pair) => pair.map((t) => esc(t || "?")).join(" vs "));
        if (row.id) labels.push("Event " + esc(row.id));
        if (frozen) {
          const group = frozen.groups.get(row.id);
          labels.push(
            `<span data-start-group="${group}">Frozen sample · ${startGroups[group]}</span>` +
              revisionLabel(row.id, frozen.revisions.get(row.id)),
          );
        }
        const age = matchedAgeLabels[ages.groups?.[i]];
        const timing = age
          ? "<br>At kickoff if unchanged · " + age
          : unmatched.groups[i]?.label || "";
        const card = startCard(row);
        if (card)
          labels.push(
            `<button data-open-start="${i}" aria-label="Open game ${esc(row.id)}, ${name(card.away)} vs ${name(card.home)}">Open game</button>`,
          );
        return [
          labels.join("<br>"),
          `<span class="${row.hidden ? "warning" : ""}">${esc(row.status)}</span><br>${esc(row.reason)}${timing}${conflicts[i]?.html || ""}`,
          stamp(row.time) +
            `<span class="warning" data-start-index="${i}"></span>`,
          row.weeklyAt ? stamp(row.weeklyAt) : "—",
          `<span data-weekly-age="${i}"${weeks[i] !== null ? ` data-window-week="${esc(weeks[i])}"` : ""}></span>`,
        ];
      }),
    )}</details>`;
}
// Only the current private build supplies archive schedule evidence.
// Earlier uploads and the frozen roster keep their independent status labels.
function archiveDifference(row) {
  const other = row.archiveMatchup;
  if (row.archive !== "Different kickoff or teams" || !other) return "";
  if (
    !other.time ||
    unresolvedTeams(row.away, row.home) ||
    unresolvedTeams(other.away, other.home)
  )
    return "Incomplete matchup";
  const moved = reviewTime(row.time) !== reviewTime(other.time);
  const teams = row.away !== other.away || row.home !== other.home;
  if (moved) return teams ? "Kickoff and team codes" : "Kickoff only";
  return teams ? "Team codes only" : "";
}

const scoredMismatchLabel = "Score on a different matchup";

function scoredArchiveMismatch(row) {
  if (row.archiveMatchupScored !== true || row.archive !== "Different kickoff or teams")
    return false;
  try {
    const other = conflictSchedule(row);
    return !!other && preciseInstant(other.time) < preciseInstant(data.built);
  } catch {
    return false;
  }
}

function archiveFreezeTiming(row) {
  const label = row.archiveFreezeTiming;
  if (!label || !scoredArchiveMismatch(row)) return "";
  const other = row.archiveMatchup;
  if (other.away !== row.away || other.home !== row.home) return "";
  const earlier = reviewTime(other.time) < reviewTime(row.time) ? "archive" : "weekly";
  return [
    "Before both kickoffs",
    "At or after both kickoffs",
    `At or after ${earlier} kickoff only`,
    "Flagged freeze",
    "Freeze time unavailable",
  ].includes(label) ? label : "";
}

function archiveWeekLabel(row) {
  if (row.archive !== "No entry") return "";
  switch (row.archiveWeek) {
    case "absent":
      return "Week file absent";
    case "present":
      return "Week file present";
    case "reconstructed":
      return "Reconstructed week file";
    case "uncertain":
      return "Week mapping uncertain";
    default:
      return "";
  }
}

// Only the active review can supply duplicate evidence. Recheck on activation.
function linkedDuplicate(id) {
  if (typeof id !== "string" || !id.trim()) return;
  const groups = d.audit?.archiveDuplicates?.filter((row) => row.id === id);
  const gaps = d.audit?.gaps?.filter((row) => row.id === id);
  const listings = d.weeklyV1?.filter(([key]) => key === id);
  if (groups?.length !== 1 || gaps?.length !== 1 || listings?.length !== 1)
    return;
  const group = groups[0];
  const gap = gaps[0];
  const [, week, away, home, time, result] = listings[0];
  if (
    gap.archive !== "Ambiguous event identity" ||
    typeof gap.final !== "boolean" ||
    (gap.final && gap.reason !== gap.archive) ||
    result !== (gap.final ? "unverified" : null) ||
    !time ||
    ![gap, group.weekly].every(
      (row) =>
        row &&
        row.week === week &&
        row.away === away &&
        row.home === home &&
        row.time === time,
    ) ||
    !Array.isArray(group.entries) ||
    group.entries.length < 2
  )
    return;
  return group;
}

function reviewDuplicate(button) {
  const group = linkedDuplicate(button.dataset.duplicateEvent);
  if (!group) return;
  const dialog = document.createElement("dialog");
  dialog.id = "duplicateReview";
  dialog.setAttribute("aria-labelledby", "duplicateTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="duplicateTitle">Duplicate schedules for event ${esc(group.id)}</h2>
    <button autofocus>Close</button></div>
    <p>All entries remain excluded. A matching schedule alone cannot verify a result.</p>
    ${duplicateScheduleTable([group])}`;
  document.body.append(dialog);
  showReview(dialog, button);
}

function archiveDetails(row) {
  if (row.archive === "Ambiguous event identity") {
    if (!linkedDuplicate(row.id))
      return "<br><small>Duplicate comparison unavailable</small>";
    return `<br><button aria-haspopup="dialog" data-duplicate-event="${esc(row.id)}" aria-label="Compare duplicates for event ${esc(row.id)}">Compare duplicates</button>`;
  }
  const week = archiveWeekLabel(row);
  if (week) return `<br><small>${week}</small>`;
  const difference = archiveDifference(row);
  if (!difference) return "";
  const other = row.archiveMatchup;
  const notes = [];
  if (
    unresolvedTeams(row.away, row.home) ||
    unresolvedTeams(other.away, other.home)
  )
    notes.push("Team identity unresolved");
  else notes.push(...teamDifferences(row, other));
  if (!other.time) notes.push("Archive kickoff unavailable");
  else {
    const delta = reviewTime(other.time) - reviewTime(row.time);
    if (delta)
      notes.push(
        delta < 0 ? "Archive kickoff earlier" : "Archive kickoff later",
      );
  }
  const matchup = (game) =>
    schedulePair(game.away, game.home) + "<br>" + exactKickoff(game.time);
  const freeze = archiveFreezeTiming(row);
  const warning = scoredArchiveMismatch(row) ? `<br><strong class="warning">${scoredMismatchLabel}</strong>` : "";
  return `${warning}<details class="archiveDifference"><summary>${difference}</summary>
    <p>${notes.join(" · ")}</p>
    <p>Weekly · ${matchup(row)}</p>
    <p>Archive · ${matchup(other)}</p>
    ${freeze ? `<p>Archive freeze · ${esc(freeze)}. This check cannot establish when the forecast was published or qualify it for grading.</p>` : ""}
    <p>A shared ID cannot confirm this result. Check both schedules for a correction.</p></details>`;
}

const arrivalLabel = (week) => "Added in archive week " + week;

// Attach only current-build additions. Never infer membership from a week
// number, the archive label alone or an earlier uploaded review.
function archiveGapIndex(audit = d.audit) {
  const links = audit?.archiveArrivalGaps;
  if (!links || typeof links !== "object" || Array.isArray(links) ||
      !Array.isArray(audit.archiveArrivals) || !Array.isArray(audit.gaps)) return;
  const remaining = new Map();
  for (const { week, conflict, overdue } of audit.archiveArrivals) {
    if (!Number.isInteger(week) || week < 0 || week > 99 || remaining.has(week) ||
        !Number.isInteger(conflict) || !Number.isInteger(overdue)) return;
    remaining.set(week, { conflict, weekly: overdue });
  }
  const pending = new Map(Object.entries(links));
  const labels = new Map();
  for (const gap of audit.gaps) {
    if (!Object.hasOwn(links, gap.id)) continue;
    const week = pending.get(gap.id);
    const counts = remaining.get(week);
    if (!counts || typeof gap.id !== "string" || !gap.id.trim() ||
        gap.archive !== "Score recorded" || gap.final !== (gap.reason === "Score conflict")) return;
    counts[gapEvidence(gap)]--;
    pending.delete(gap.id);
    labels.set(gap, arrivalLabel(week));
  }
  if (!labels.size || pending.size || [...remaining.values()].some((r) => r.weekly || r.conflict)) return;
  return labels;
}

// A modified archive can leave a specific game unscored. Require a link
// checked across both revisions, even for games sharing the same kickoff.
function changedArchiveIndex(audit = d.audit) {
  const comparison = audit?.changedArchiveGaps;
  if (!comparison) return;
  const { files } = comparison;
  const previous = preciseInstant(comparison.previous);
  const current = preciseInstant(audit.boardCommittedAt);
  const built = preciseInstant(data.built);
  if (!previous || !current || !built || previous >= current || current > built ||
      !Array.isArray(audit.gaps) || !files || typeof files !== "object" || Array.isArray(files)) return;
  const remaining = new Map(Object.entries(files));
  const index = new Map();
  for (const gap of audit.gaps) {
    if (!Object.hasOwn(files, gap.id)) continue;
    const week = remaining.get(gap.id);
    const due = preciseInstant(gap.time, 6);
    if (!Number.isInteger(week) || week < 0 || week > 99 || !due || due > current ||
        gap.archive !== "No score" || Object.hasOwn(audit.sameScoreFiles?.files || {}, gap.id)) return;
    const already = due <= previous;
    const label = "No score at either commit · " + (already ? "already due" : "newly due");
    index.set(gap, { label, week, previous, current, already });
    remaining.delete(gap.id);
  }
  if (index.size && !remaining.size) return index;
}

function changedArchiveNote(link) {
  if (!link) return "";
  return `<details><summary>${link.label}</summary>
    <p>Archive week ${link.week} changed between ${bookUTC(link.previous)} and ${bookUTC(link.current)}.
    This game had no score in either version. The six-hour check was ${link.already ? "already due at the earlier commit" : "due between these commits"}.</p></details>`;
}

function archiveFilter(id, rows) {
  const counts = new Map();
  const differences = new Map();
  const freezes = new Map();
  const weeks = new Map();
  const additions = new Map();
  const linked = id === "gapArchive" ? archiveGapIndex() : null;
  const pending = id === "gapArchive" ? changedArchiveIndex() : null;
  const missing = new Map();
  for (const row of rows) {
    const unscored = pending?.get(row)?.label;
    if (unscored) missing.set(unscored, (missing.get(unscored) || 0) + 1);
    const added = linked?.get(row);
    if (added) additions.set(added, (additions.get(added) || 0) + 1);
    const week = archiveWeekLabel(row);
    if (week) weeks.set(week, (weeks.get(week) || 0) + 1);
    counts.set(row.archive, (counts.get(row.archive) || 0) + 1);
    const label = archiveDifference(row);
    if (label) differences.set(label, (differences.get(label) || 0) + 1);
    const freeze = id === "gapArchive" && archiveFreezeTiming(row);
    if (freeze) freezes.set(freeze, (freezes.get(freeze) || 0) + 1);
    if (id === "gapArchive" && scoredArchiveMismatch(row))
      differences.set(scoredMismatchLabel, (differences.get(scoredMismatchLabel) || 0) + 1);
  }
  const choices = (items) =>
    Array.from(items, ([label, n]) => [label, label + " (" + n + ")"]);
  const group = (label, items) =>
    items.size
      ? `<optgroup label="${label}">${options(choices(items))}</optgroup>`
      : "";
  return `<label>Archive status<select id="${id}" aria-describedby="${id}Help">${options([["", "All archive statuses"], ...choices(counts)])}${group("Scores added since the previous board", additions)}${group("Changed archive files", missing)}${group("Matchup differences", differences)}${group("Archive freeze when kickoffs differ", freezes)}${group("No entry by archive week", weeks)}</select></label><p id="${id}Help">Archive status compares the original archive with the weekly matchup. A recorded archive score alone cannot verify a final or change grading.</p>`;
}
// Never infer a frozen match from team names, kickoff or an ID prefix.
function linkedGap(id) {
  if (typeof id !== "string" || !id) return;
  const frozen = d.forward?.audit.filter((r) => r.id === id);
  if (frozen?.length !== 1 || frozen[0].status !== "Unverified") return;
  const r = frozen[0];
  const gaps = d.audit?.gaps?.filter((g) => g.id === id);
  const weekly = d.weeklyV1?.filter(([key]) => key === id);
  if (
    gaps?.length !== 1 ||
    weekly?.length !== 1 ||
    !r.weeklyAt ||
    typeof r.overdue !== "boolean"
  )
    return;
  const g = gaps[0];
  const [, week, away, home, start, result] = weekly[0];
  if (
    g.week !== week ||
    g.away !== away ||
    g.home !== home ||
    g.time !== start ||
    r.away !== away ||
    r.home !== home ||
    r.time !== start ||
    r.weeklyAt !== g.updated ||
    r.archive !== g.archive ||
    r.reason !== g.reason ||
    g.final !== !r.overdue ||
    result !== (g.final ? "unverified" : null)
  )
    return;
  const index = d.audit.inventory?.weeks.findIndex(
    (w) => w.week === week && w.updated === g.updated,
  );
  if (index >= 0) return { gap: g, index };
}

function gapButton(id) {
  const link = linkedGap(id);
  if (!link) return "";
  return `<br><button aria-haspopup="dialog" data-gap-event="${esc(id)}" aria-label="Review gap for week ${link.gap.week}, event ${esc(id)}">Review gap</button>`;
}

function gapFollowUp(gap) {
  if (scoredArchiveMismatch(gap))
    return "Verify the kickoff and team order before comparing the archive score with a weekly final.";
  if (!gap.final && gap.archive === "Score recorded")
    return "Check a newer weekly file for a matching final. The archive alone cannot verify this result.";
  if (!gap.final)
    return "Check a newer weekly file for a final. The six-hour alert cannot confirm that the game ended.";
  if (gap.archive === "No entry" && gap.reason === "Archive entry missing") {
    if (gap.archiveWeek === "absent")
      return "Check for an original archive file for this week in a newer review.";
    if (gap.archiveWeek === "present")
      return "The week file is available. Check the event ID and any schedule revisions across archive weeks.";
    if (gap.archiveWeek === "reconstructed")
      return "Only reconstructed entries are in this week file. Check for an original archive record.";
    if (gap.archiveWeek === "uncertain")
      return "Check the week numbering across both schedules before investigating the missing event ID.";
  }
  if (gap.archive === "Unresolved team codes")
    return "Check both sources for two distinct team codes in away and home order before comparing scores.";
  if (gap.archive === "Invalid score" && gap.reason === "Score conflict")
    return "Check the original archive for a valid score before comparing it with the weekly final.";
  if (gap.reason === "Score conflict")
    return "Check both sources for a correction. The recorded scores disagree.";
  if (
    gap.reason === "Archive score missing" ||
    gap.reason === "Archive entry missing"
  )
    return "Check the original archive for a complete score matching the weekly final.";
  return "Check for a unique original archive entry with the same kickoff, team order and final score. Reconstructed entries remain excluded.";
}

function reviewGap(button) {
  const link = linkedGap(button.dataset.gapEvent);
  if (link) showGapReview(button, link);
}

function showGapReview(button, { gap: g, index, early }, source = "frozen") {
  const precise = source !== "frozen" || early;
  const note = source === "nearby"
    ? "This result is excluded from verified team history. Refresh the review to check for new evidence."
    : source === "notebook"
      ? "This saved estimate remains ungraded and does not affect your Brier score."
      : "This game stays in the frozen sample without a grade. Refresh the review to check for new evidence.";
  const snapshot = finalSnapshot(g);
  const formatTime = precise || snapshot ? bookUTC : stamp;
  const status = g.final
    ? "Unverified final"
    : early
      ? "At build · First six hours · No score"
      : "Overdue score";
  const dialog = document.createElement("dialog");
  dialog.id = "weeklyGap";
  dialog.setAttribute("aria-labelledby", "gapTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="gapTitle">${precise ? "Weekly evidence" : "Weekly result gap"}</h2>
    <button autofocus>Close</button></div>
    <small>Week ${g.week} · Event ${esc(g.id)}</small>
    <h3>${esc(g.away)} vs ${esc(g.home)}</h3>
    <p>Scheduled kickoff · ${formatTime(g.time)}</p>
    <p><strong>Weekly report</strong> · ${status}<br>
    Updated ${formatTime(g.updated)} · <span data-file-age="${index}"></span></p>
    ${early ? "" : snapshot ? finalSnapshotDetails(snapshot) : overdueSnapshotDetails(g)}
    ${precise || snapshot ? `<p>Review built · ${bookUTC(data.built)}</p>` : ""}
    <p><strong>Archive</strong> · ${esc(g.archive)}</p>${archiveDetails(g)}
    <p class="warning">${esc(g.reason)}</p>
    <p>${esc(gapFollowUp(g))}${early ? weeklyCheckNotice(g.time, g.updated) : ""}</p>
    <p>${note}</p>`;
  document.body.append(dialog);
  showReview(dialog, button);
}

// Membership comes from the build. A newer device clock cannot supply a score.
function gapTiming(row) {
  if (row.final) return "Unverified final";
  return weeklyFileTiming(reviewTime(row.time), reviewTime(row.updated));
}

const finalSnapshotLabels = {
  boardPregame: "At or before kickoff",
  boardBehind: "After kickoff, before weekly update",
  boardCaughtUp: "At or after weekly update",
};

function finalSnapshot(row, audit = d.audit) {
  if (!row.final || !audit?.boardCommittedAt) return;
  const board = preciseInstant(audit.boardCommittedAt);
  const generated = preciseInstant(d.generated);
  const kickoff = preciseInstant(row.time);
  const updated = preciseInstant(row.updated);
  const built = preciseInstant(data.built);
  if (!board || !generated || !kickoff || !updated || !built ||
      board < generated || board > built || updated <= kickoff || updated > built ||
      (row.archive === "Score recorded" && board <= kickoff)) return;
  const key = board <= kickoff ? "boardPregame" : board < updated ? "boardBehind" : "boardCaughtUp";
  return { key, board };
}

function finalSnapshotDetails(timing) {
  const note = timing.key === "boardCaughtUp"
    ? "The archive file can still be older than this commit. Check the original entry."
    : "Check a newer board revision for archive evidence.";
  return `<p>Board commit · ${finalSnapshotLabels[timing.key]}<br>${bookUTC(timing.board)}</p><p>${note}</p>`;
}

const overdueSnapshotLabels = {
  sixBoard: "Board commit only",
  sixWeekly: "Weekly file only",
  sixNeither: "Neither timestamp",
  sixBoth: "Both timestamps",
};

// Git dates the selected tree. An archive file may be unchanged for many commits.
function overdueSnapshot(row, audit = d.audit) {
  if (row.final || !audit?.boardCommittedAt) return;
  const board = preciseInstant(audit.boardCommittedAt);
  const generated = preciseInstant(d.generated);
  const due = preciseInstant(row.time, 6);
  const updated = preciseInstant(row.updated);
  const built = preciseInstant(data.built);
  if (!board || !generated || !due || !updated || !built ||
      board < generated || board > built || due > built || updated > built) return;
  const key = board >= due
    ? (updated >= due ? "sixBoth" : "sixBoard")
    : (updated >= due ? "sixWeekly" : "sixNeither");
  const previous = preciseInstant(audit.sameScoreFiles?.previous);
  const file = audit.sameScoreFiles?.files?.[row.id];
  const unchanged = previous && previous < due && due <= board && row.archive === "No score" &&
    Number.isInteger(file) && file >= 0 && file <= 99;
  return { key, due, board, previous, file, unchanged };
}

function weeklyLag(row, audit = d.audit) {
  if (row.final || !audit?.scheduleCommittedAt) return;
  const due = preciseInstant(row.time, 6);
  const updated = preciseInstant(row.updated);
  const commit = commitReached(audit.scheduleCommittedAt, updated, due);
  if (!commit) return;
  const previous = identicalWeeklyFile(audit, row.week, updated, commit);
  const phase = previous && (due <= previous ? "weeklyAlreadyDue" : "weeklyNewlyDue");
  return { commit, previous, phase, due };
}

function overdueSnapshotDetails(row) {
  const timing = overdueSnapshot(row);
  const lag = weeklyLag(row);
  let schedule = "";
  if (lag) {
    schedule = `<p>Schedule commit · ${bookUTC(lag.commit)}. The weekly file predates the six-hour check.`;
    if (lag.previous) {
      const phase = lag.phase === "weeklyAlreadyDue" ? "already due at the earlier commit" : "newly due since the earlier commit";
      schedule += ` The weekly file was identical at this commit and the one at ${bookUTC(lag.previous)}. The check was ${phase}.`;
    }
    schedule += "</p>";
  }
  if (!timing) return lag ? `<p>Six-hour check<br>${bookUTC(lag.due)}</p>${schedule}` : "";
  const recheck = timing.key === "sixBoard" || timing.key === "sixNeither"
    ? " Check a weekly file generated at or after the six-hour mark."
    : "";
  const archive = timing.unchanged
    ? `Archive week ${timing.file} was identical in this commit and the one at ${bookUTC(timing.previous)}. Check a newer archive.`
    : "The archive file may predate this commit.";
  return `<p>Six-hour check<br>${bookUTC(timing.due)}</p>
    <p>Board commit<br>${bookUTC(timing.board)}</p>
    ${schedule}
    <p>At or past six hours · ${overdueSnapshotLabels[timing.key]}. ${archive}${recheck}</p>`;
}

function gapStatus(row) {
  if (row.final) {
    const timing = finalSnapshot(row);
    if (!timing) return "Unverified final";
    return `Unverified final<details class="gapTiming"><summary>Board commit timing</summary>
      <p>Scheduled kickoff<br>${bookUTC(row.time)}</p>
      <p>Weekly file<br>${bookUTC(row.updated)}</p>
      ${finalSnapshotDetails(timing)}</details>`;
  }
  return `Overdue<details class="gapTiming"><summary>File · ${gapTiming(row)}</summary>
    <p>Scheduled kickoff<br>${reviewUTC(row.time)}</p>
    <p>Weekly file<br>${reviewUTC(row.updated)}</p>
    ${overdueSnapshotDetails(row)}
    <p>Review built<br>${reviewUTC(data.built)}</p></details>`;
}

// Use the stored archive check, never a device reminder or an inferred score.
function gapEvidence(row) {
  if (!row.final) return row.archive === "Score recorded" ? "weekly" : "both";
  return row.archive === "Score recorded" && row.reason === "Score conflict"
    ? "conflict"
    : "archive";
}

function gapEvidenceCounts(gaps) {
  const counts = new Map();
  for (const row of gaps) {
    const key = gapEvidence(row);
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  return counts;
}

// Only show shortcuts for recorded disagreements and overdue weekly starts.
// A device reminder cannot add a game to the saved result gaps.
function scoreGapShortcuts(audit) {
  if (!audit.gaps?.length) return "";
  const counts = gapEvidenceCounts(audit.gaps);
  if ((counts.get("weekly") || 0) + (counts.get("both") || 0) !== audit.overdue)
    return "";
  return ["conflict", "weekly", "both"]
    .filter((key) => counts.has(key))
    .map((key) => {
      const label = `${evidenceLabels[key]} (${counts.get(key)})`;
      return ` · <button type="button" id="score-gap-${key}" data-score-gap="${key}" aria-label="Review ${label} in Data health">${label}</button>`;
    })
    .join("");
}

function gapEvidenceFilter(gaps) {
  const counts = gapEvidenceCounts(gaps);
  const choices = Object.entries(evidenceLabels)
    .filter(([key]) => counts.has(key))
    .map(([key, label]) => [key, label + " (" + counts.get(key) + ")"]);
  return `<label>Evidence needed in result gaps<select id="gapEvidence" aria-describedby="gapEvidenceHelp">${options([
    ["", `All evidence (${gaps.length})`],
    ...choices,
  ])}</select></label>
  <p id="gapEvidenceHelp">Counts cover all gaps at build time. Choose <strong>Scores disagree</strong> to find games with conflicting scores for the same matchup. Invalid or incomplete archive scores still need confirmation.</p>`;
}

function resultFileLimit(limit) {
  return `24-hour limit · ${stamp(limit)} · ${bookUTC(limit)}`;
}

// Join only validated weekly starts and overdue results from this build.
// Keep the timestamps so clock ticks never have to revalidate the season.
function sharedWeeklyStarts(starts) {
  const audit = d.audit;
  if (!audit?.overdue || starts !== audit.starts || !audit.gaps?.every((r) => r.id))
    return null;
  const index = reminderIndex();
  if (!index) return null;
  const { games, weeks } = index;
  const built = reviewTime(data.built);
  const groups = new Map();
  try {
    if (!gapLabels(d, games, weeks, built)) return null;
    const coverage = boardWindow(d, games, weeks, built);
    if (!coverage) return null;
    for (const [id, row] of coverage.rows) {
      const week = games.get(id).week;
      const file = weeks.get(week);
      if (!file.overdue) continue;
      if (file.updatedText !== row.weeklyAt) return null;
      if (!groups.has(week))
        groups.set(week, { limit: preciseInstant(row.weeklyAt, 24), times: [], overdue: file.overdue });
      groups.get(week).times.push(preciseInstant(row.time));
    }
    // Score checks stay fixed to the validated build while the schedule rolls.
    for (const { week, start, overdue } of games.values()) {
      const group = groups.get(week);
      if (!overdue || !group) continue;
      const due = preciseInstant(start, 6);
      if (!group.latestCheck || due > group.latestCheck) group.latestCheck = due;
    }
  } catch {
    return null;
  }
  return groups;
}

function updateSharedStarts(now) {
  const shared = scheduleGroups.get(d.audit.starts)?.shared;
  if (!shared) return;
  for (const [week, { limit, times }] of shared) {
    const button = $("due-starts-" + week);
    if (!button) continue;
    const upcoming = times.filter((at) => at > now);
    const affected = upcoming.filter((at) => at > limit).length;
    setTiming(
      button,
      upcoming.length
        ? `Week ${week} · ${upcoming.length} upcoming · ${affected} over 24h at kickoff`
        : `Week ${week} · No upcoming starts left`,
    );
    const disabled = String(!upcoming.length);
    if (button.getAttribute("aria-disabled") !== disabled)
      button.setAttribute("aria-disabled", disabled);
  }
}

function overdueWeeks(audit, now = reviewClock()) {
  if (!audit.overdue) return "";
  const weeks = new Map();
  let total = 0;
  for (const row of audit.gaps) {
    if (row.final) continue;
    if (!Number.isInteger(row.week) || row.week < 0) return "";
    const group = weeks.get(row.week) || {
      week: row.week,
      updated: row.updated,
      earliest: row.time,
      weekly: 0,
      both: 0,
    };
    if (group.updated !== row.updated) return "";
    if (reviewTime(row.time) < reviewTime(group.earliest)) group.earliest = row.time;
    group[gapEvidence(row)]++;
    weeks.set(row.week, group);
    total++;
  }
  if (total !== audit.overdue) return "";
  const games = (n) => n + (n === 1 ? " game" : " games");
  const review = (group, key) => {
    const n = group[key];
    if (!n) return "0";
    const week = group.week;
    return `<button type="button" id="due-${week}-${key}" data-due-week="${week}" data-due-source="${key}" aria-controls="resultGaps" aria-label="Review ${games(n)} · Week ${week} · ${evidenceLabels[key]}">Review ${n}</button>`;
  };
  const shared = scheduleGroups.get(audit.starts)?.shared;
  const headers = ["Week", "Earliest kickoff", "Weekly update", evidenceLabels.weekly, evidenceLabels.both];
  if (shared?.size) headers.push("Same file in the seven-day window");
  function upcoming(week) {
    if (!shared.has(week)) return "—";
    return `<button type="button" id="due-starts-${week}" data-due-starts="${week}" aria-controls="scheduleStarts">Upcoming starts in week ${week}</button>`;
  }
  const rows = [...weeks.values()]
    .sort((a, b) => reviewTime(a.earliest) - reviewTime(b.earliest) || a.week - b.week)
    .map((group) => [
      group.week,
      stamp(group.earliest),
      gapUpdate(group.updated, stale(group.updated, 24, now) ? "old" : "recent") +
        "<br>" + resultFileLimit(preciseInstant(group.updated, 24)),
      review(group, "weekly"),
      review(group, "both"),
      ...(shared?.size ? [upcoming(group.week)] : []),
    ]);
  return `<details id="overdueWeeks"><summary>Overdue scores by week · ${games(total)}</summary>
    <p>Oldest outstanding kickoffs first. File age follows your device clock. Each game still needs a weekly final. Under <strong>Both sources needed</strong>, the archive also lacks a usable score for that matchup. Choose a count to review those games.</p>
    ${shared?.size ? "<p>Choose upcoming starts to see the remaining kickoffs in this build’s seven-day window. Counts include hidden weekly listings. The age at kickoff assumes the file stays unchanged.</p>" : ""}
    ${table(headers, rows, "Overdue scores by week at build time")}
  </details>`;
}

function gapTimingFilter(a) {
  if (!a.overdue && !a.boardCommittedAt) return "";
  const counts = new Map();
  const snapshotCounts = new Map();
  let unchanged = 0, behind = 0, already = 0, newly = 0;
  for (const row of a.gaps) {
    const label = gapTiming(row);
    counts.set(label, (counts.get(label) || 0) + 1);
    const timing = row.final ? finalSnapshot(row, a) : overdueSnapshot(row, a);
    if (timing?.unchanged) unchanged++;
    const lag = weeklyLag(row, a);
    if (lag) behind++;
    if (lag?.phase === "weeklyAlreadyDue") already++;
    if (lag?.phase === "weeklyNewlyDue") newly++;
    if (timing) snapshotCounts.set(timing.key, (snapshotCounts.get(timing.key) || 0) + 1);
  }
  const choices = (labels) => Object.entries(labels)
    .filter(([key]) => snapshotCounts.has(key))
    .map(([key, label]) => [key, `${label} (${snapshotCounts.get(key)})`]);
  const snapshots = choices(overdueSnapshotLabels);
  const finals = choices(finalSnapshotLabels);
  if (!a.overdue && !finals.length) return "";
  const kickoffOptions = [];
  if (behind) kickoffOptions.push(["sixSchedule", `Schedule commit reached six hours, weekly file did not (${behind})`]);
  if (already) kickoffOptions.push(["weeklyAlreadyDue", `Same weekly file · already due (${already})`]);
  if (newly) kickoffOptions.push(["weeklyNewlyDue", `Same weekly file · newly due (${newly})`]);
  if (unchanged) kickoffOptions.push(["sixUnchanged", `Unchanged archive file across six hours (${unchanged})`]);
  for (const [key, label] of [
    ["oldest", "Oldest overdue kickoff"],
    ["dayOld", "Overdue · 24h+ since kickoff"],
  ]) {
    const count = a.gaps.filter((row) => matchesGapTiming(row, key, a)).length;
    if (count) kickoffOptions.push([key, label + " (" + count + ")"]);
  }
  const groups = [
    "Before kickoff",
    "At kickoff",
    "First six hours",
    lateWeeklyUpdate,
    "Unverified final",
  ].filter((label) => counts.has(label));
  const before = counts.get("Before kickoff") || 0;
  const at = counts.get("At kickoff") || 0;
  const after = a.overdue - before - at;
  return `${a.overdue ? `<p><strong>Weekly files for overdue games</strong><br>
    Before kickoff · ${before} · At kickoff · ${at} · After kickoff · ${after}</p>` : ""}
    ${finals.length ? "<p>For <strong>unverified finals</strong>, compare the board commit time with kickoff and the weekly file update. The commit can include an older archive and cannot establish when a score appeared.</p>" : ""}
    <p>Open the file timing in the Status column for exact times. A later update alone cannot confirm that play ended.</p>
    ${snapshots.length ? "<p><strong>At or past six hours</strong> compares the weekly file time and board commit with each overdue game’s check time. A commit can contain an older archive. Use Evidence needed to see which scores are missing.</p>" : ""}
    ${already || newly ? "<p><strong>Same weekly file</strong> means both schedule commits contain identical file bytes. Already due checks reached six hours by the earlier commit. Newly due checks reached six hours between commits.</p>" : ""}
    <p id="gapTimingHelp">Timing filters use the review build time. ${a.overdue ? "The oldest group includes all overdue games tied for the earliest start across weeks. " : ""}File age is separate.</p>
    <label>Status and weekly file timing<select id="gapTiming" aria-describedby="gapTimingHelp">${options([
      ["", "All result gaps"],
      ...(a.overdue ? [["overdue", "All overdue (" + a.overdue + ")"]] : []),
      ...kickoffOptions,
      ...(counts.has("First six hours") && counts.has(lateWeeklyUpdate)
        ? [["after", "All after kickoff (" + after + ")"]]
        : []),
      ...groups.map((label) => [label, label + " (" + counts.get(label) + ")"]),
    ])}${snapshots.length ? `<optgroup label="At or past six hours">${options(snapshots)}</optgroup>` : ""}${finals.length ? `<optgroup label="Unverified finals · Board commit">${options(finals)}</optgroup>` : ""}</select></label>`;
}

function gapMatchup(id, match) {
  if (!id) return "";
  let text = "<br>Event " + esc(id);
  if (match && match.group !== "outside")
    text += "<br>Frozen sample · " + scoreGroups[match.group];
  if (match?.original)
    return (
      text +
      "<br>" +
      esc(match.changes.join(" · ")) +
      scheduleButton(match.original)
    );
  return text + gapButton(id);
}

// Only an explicit weekly field identifies the missing side. An absent
// team pair can also reflect ambiguous codes or incomplete ratings.
const missingKeyLabels = new Map([
  ["away", "Away only"],
  ["home", "Home only"],
  ["both", "Both teams"],
]);

function gapKeyFilter(rows) {
  const counts = new Map();
  let missing = 0;
  for (const { missingKeySide: side } of rows) {
    if (!missingKeyLabels.has(side)) continue;
    counts.set(side, (counts.get(side) || 0) + 1);
    missing++;
  }
  if (!missing) return "";
  const choices = [
    ["", "All games"],
    ["missing", `Any missing key (${missing})`],
  ];
  if (counts.size > 1)
    for (const [side, label] of missingKeyLabels)
      if (counts.has(side))
        choices.push([side, `${label} (${counts.get(side)})`]);
  if (missing < rows.length)
    choices.push([
      "other",
      `No missing key flagged (${rows.length - missing})`,
    ]);
  return `<label>Weekly team keys<select id="gapKeys" aria-describedby="gapKeyHelp">${options(choices)}</select></label>
    <p id="gapKeyHelp">A missing team key means the weekly file names a team but lacks its identifier. These games stay in this list without a team history link. Pending opponents do not count as missing keys. Archive status is checked separately.</p>`;
}

function matchesGapKeys(row, selection) {
  if (!selection) return true;
  const missing = missingKeyLabels.has(row.missingKeySide);
  if (selection === "other") return !missing;
  return (
    missing && (selection === "missing" || selection === row.missingKeySide)
  );
}

function gapKeyWarning(side) {
  if (!missingKeyLabels.has(side)) return "";
  const label =
    side === "both"
      ? "Missing team keys · Both"
      : "Missing team key · " + (side === "away" ? "Away" : "Home");
  return `<br><span class="warning">${label}</span>`;
}

// A weekly update can cover many games. Cache only for this clock reading.
function gapFileAgeAt(now) {
  const ages = new Map();
  return (updated) => {
    if (!ages.has(updated))
      ages.set(updated, stale(updated, 24, now) ? "old" : "recent");
    return ages.get(updated);
  };
}

function updateGapLabels(root, fileAge) {
  for (const label of root.querySelectorAll("[data-gap-age]")) {
    const age = fileAge(label.dataset.gapAge);
    setTiming(label, startAgeLabels[age]);
    label.classList.toggle("warning", age === "old");
  }
}

function gapUpdate(updated, age) {
  return `${stamp(updated)}<br><span data-gap-age="${esc(updated)}" class="${age === "old" ? "warning" : ""}">${startAgeLabels[age]}</span>`;
}

function gapTable(rows, label, groups, fileAge = gapFileAgeAt(reviewClock()), forecasts) {
  const additions = archiveGapIndex();
  const pending = changedArchiveIndex();
  const weekly = weeklyGapIndex();
  if (!rows.length) return "<p>No games match this filter.</p>";
  return table(
    [
      "Week",
      "Teams and event ID",
      "Kickoff",
      "Weekly update",
      "Status",
      "Reason",
      "Archive",
    ],
    rows.map((r) => [
      esc(r.week),
      esc(r.away || "?") +
        " vs " +
        esc(r.home || "?") +
        (r.pair ? "<br>" + r.pair.map(name).join(" vs ") : "") +
        gapKeyWarning(r.missingKeySide) +
        gapMatchup(r.id, groups?.get(r.id)),
      stamp(r.time),
      gapUpdate(r.updated, fileAge(r.updated)) +
        (weekly?.has(r) ? "<br><small>Added weekly score · " + arrivalTimingLabels.get(weekly.get(r)) + "</small>" : ""),
      gapStatus(r) + (forecasts?.has(r) ? "<br>Ungraded forecast · " + esc(forecasts.get(r)) : ""),
      esc(r.reason),
      esc(r.archive) + archiveDetails(r) + changedArchiveNote(pending?.get(r)) +
        (additions?.has(r) ? "<br><small>" + additions.get(r) + "</small>" : ""),
    ]),
    label,
  );
}
function matchesGapTiming(row, timing, audit = d.audit) {
  if (!timing) return true;
  if (timing === "overdue") return !row.final;
  if (timing === "sixSchedule") return !!weeklyLag(row, audit);
  if (timing === "weeklyAlreadyDue" || timing === "weeklyNewlyDue")
    return weeklyLag(row, audit)?.phase === timing;
  if (timing === "sixUnchanged") return !!overdueSnapshot(row, audit)?.unchanged;
  if (Object.hasOwn(finalSnapshotLabels, timing)) return finalSnapshot(row, audit)?.key === timing;
  if (Object.hasOwn(overdueSnapshotLabels, timing)) return overdueSnapshot(row, audit)?.key === timing;
  if (timing === "oldest")
    return !row.final && !!audit.oldestPending && row.time === audit.oldestPending;
  if (timing === "dayOld")
    return !row.final && reviewTime(data.built) - reviewTime(row.time) >= 86400 * 1_000_000;
  if (timing === "after")
    return !row.final && reviewTime(row.updated) > reviewTime(row.time);
  return timing === gapTiming(row);
}

// The review is immutable. Scope the last selection to this mounted panel
// so switching leagues or reopening Data health always starts fresh.
const displayedGaps = new WeakMap();
const frozenGapGroups = new WeakMap();
const gapPageSize = 50;
const forecastGapGroups = new WeakMap();

function gapForecasts(panel) {
  const controls = $("gapForecastControls");
  if (!controls) return;
  if (forecastGapGroups.has(panel)) return forecastGapGroups.get(panel);
  const rows = new Map();
  try {
    const index = reminderIndex();
    if (!index) throw Error();
    const built = reviewTime(data.built);
    const labels = gapLabels(d, index.games, index.weeks, built);
    const checked = checkedPendingForecasts(index, labels, built);
    const counts = new Map();
    let finals = 0;
    for (const row of d.audit.gaps) {
      if (!labels.has(row.id)) throw Error();
      if (!checked.has(row.id)) continue;
      if (row.final) finals++;
      const label = checked.get(row.id);
      rows.set(row, label);
      counts.set(label, (counts.get(label) || 0) + 1);
    }
    if (rows.size) {
      const choices = [...counts].sort(([a], [b]) => a.localeCompare(b));
      controls.innerHTML = `<label>Ungraded forecast<select id="gapForecast" aria-describedby="gapForecastHelp">${options([
        ["", "All result gaps"],
        ...(rows.size > finals ? [["checked", "All overdue forecast checks (" + (rows.size - finals) + ")"]] : []),
        ...(finals ? [["unverified", "Unverified final forecast checks (" + finals + ")"]] : []),
        ...choices.map(([label, n]) => [label, label + " (" + n + ")"]),
      ])}</select></label>
      <p id="gapForecastHelp">This filter covers overdue games and unverified finals with a matching original archive entry. The label describes the pregame record and live log. It cannot confirm a result or establish publication time.</p>`;
    }
  } catch {
    rows.clear();
    controls.textContent = "Ungraded forecast checks unavailable. Check the weekly and archive records.";
  }
  forecastGapGroups.set(panel, rows);
  return rows;
}

// Validate once when the panel opens. Legacy gaps without IDs cannot be
// linked by team or time alone, even when the rest of the review is valid.
function gapGroups(panel) {
  if (!d.forward) return null;
  if (frozenGapGroups.has(panel)) return frozenGapGroups.get(panel);
  const gaps = d.audit.gaps;
  const roster =
    gaps.every((r) => r.id) && currentFrozenRoster(reviewTime(data.built));
  const controls = $("gapFrozenControls");
  if (!roster) {
    controls.textContent =
      "Frozen matchup unavailable. The roster or gap IDs could not be validated.";
    frozenGapGroups.set(panel, null);
    return null;
  }
  const groups = new Map();
  const counts = { exact: 0, revised: 0, outside: 0 };
  for (const { id, away, home, time } of gaps) {
    const event = { away, home, start: time };
    const group = frozenGroup(roster, id, event);
    const original = group === "revised" ? roster.get(id).row : null;
    const changes = original ? scheduleDifferences(original, event) : [];
    groups.set(id, { group, original, changes });
    counts[group]++;
  }
  controls.innerHTML = `<label>Frozen matchup in result gaps<select id="gapFrozen" aria-describedby="gapFrozenHelp">${options(
    [
      ["", `All gaps (${gaps.length})`],
      ...Object.entries(counts).map(([key, count]) => [
        key,
        `${scoreGroups[key]} (${count})`,
      ]),
    ],
  )}</select></label>
  <p id="gapFrozenHelp">An exact matchup shares the original event ID, team order and kickoff. A revised matchup shares the ID but differs in teams or kickoff. Neither confirms a score.</p>
  ${counts.revised ? "<p>Search by original or current team code, or enter “kickoff changed” or “team order reversed”. Choose <strong>Compare schedules</strong> to see both listings.</p>" : ""}`;
  frozenGapGroups.set(panel, groups);
  return groups;
}

function gapRange(start, count) {
  if (start + 1 === count) return String(count);
  return `${start + 1}–${Math.min(start + gapPageSize, count)}`;
}

function renderGapPage(fileAge) {
  const panel = $("gapRows");
  const rows = displayedGaps.get(panel);
  const value = $("gapPage").value;
  const all = value === "all";
  const start = Number(value) || 0;
  const range = all ? "all " + rows.length : gapRange(start, rows.length);
  $("gapRange").textContent =
    rows.length > gapPageSize ? " · Showing " + range : "";
  panel.innerHTML = gapTable(
    all ? rows : rows.slice(start, start + gapPageSize),
    "Weekly result gaps",
    frozenGapGroups.get(panel),
    fileAge,
    forecastGapGroups.get(panel),
  );
}

function showGaps(
  week = "",
  { archive = "", keys = "", reason = "", evidence = "", timing = "", added = "" } = {},
) {
  $("resultGaps").open = true;
  $("gapWeek").value = week;
  $("gapArchive").value = archive;
  $("gapEvidence").value = evidence;
  $("gapReason").value = reason;
  $("gapAge").value = "";
  $("gapTeam").value = "";
  if ($("gapTiming")) $("gapTiming").value = timing;
  if ($("gapAdded")) $("gapAdded").value = added;
  if ($("gapForecast")) $("gapForecast").value = "";
  if ($("gapKeys")) $("gapKeys").value = keys;
  if ($("gapFrozen")) $("gapFrozen").value = "";
  filterGaps({ resetRange: true });
}

// Pasted table labels use "Event ID". Bare IDs still support partial searches.
function exactEventId(query) {
  return query.match(/^event\s+(.+)$/)?.[1];
}

function matchesWeeklyEvent(row, match, query, exactId) {
  if (!query) return true;
  if (exactId) return String(row.id ?? "").toLowerCase() === exactId;
  const terms = [row.away, row.home, row.id, ...(row.pair || [])];
  if (match?.original)
    terms.push(match.original.away, match.original.home, ...match.changes);
  return terms.some((term) =>
    String(term || "")
      .toLowerCase()
      .includes(query),
  );
}

// A result gap is only one possible status for a weekly event. Check the
// immutable weekly index once per mounted panel, using the build clock.
const gapSchedules = new WeakMap();
function outsideGapList(panel, exactId) {
  if (!gapSchedules.has(panel)) {
    try {
      const built = reviewTime(data.built);
      const games = weeklyMap(d, league, built);
      const weeks = weekCounts(d, games, built);
      if (!gapLabels(d, games, weeks, built)) throw Error();
      gapSchedules.set(panel, games);
    } catch {
      gapSchedules.set(panel, null);
    }
  }
  const games = gapSchedules.get(panel);
  const unavailable = "No matching result gap. Weekly status unavailable.";
  if (!games) return unavailable;
  const game = /^[a-z0-9_]+$/.test(exactId) && games.get(exactId.toUpperCase());
  return weeklyLookupMessage(game) || unavailable;
}

function weeklyLookupMessage(game) {
  if (!game) return "This event ID is outside this weekly schedule.";
  const prefix = `Week ${game.week} · `;
  if (Array.isArray(game.result))
    return (
      prefix +
      "Verified weekly final at build. Forecast eligibility is checked separately."
    );
  if (!game.start) return prefix + "Kickoff unknown at build.";
  if (game.missingWindow === "Before kickoff")
    return (
      prefix + "Before kickoff at build · Scheduled for " + bookUTC(game.start)
    );
  if (game.missingWindow === "First six hours")
    return (
      prefix +
      "First six hours at build · Check a newer review from " +
      bookUTC(preciseInstant(game.start, 6))
    );
}

function filterGaps({
  resetRange = false,
  reveal = false,
  clockTick = false,
  now = reviewClock(),
} = {}) {
  const panel = $("gapRows");
  const fileAge = gapFileAgeAt(now);
  const counts = { "": d.audit.gaps.length, recent: 0, old: 0 };
  for (const { updated } of d.audit.gaps) counts[fileAge(updated)]++;
  const age = $("gapAge");
  updateAgeCounts(age, counts);
  if (clockTick && !age.value) return updateGapLabels(panel, fileAge);
  const focused = document.activeElement;
  const groups = gapGroups(panel);
  const forecasts = gapForecasts(panel);
  const q = $("gapTeam").value.trim().toLowerCase();
  const exactId = exactEventId(q);
  updateRecentReturn("gap", exactId);
  const matches = q
    ? d.audit.gaps.filter((r) =>
        matchesWeeklyEvent(r, groups?.get(r.id), q, exactId),
      )
    : d.audit.gaps;
  const additions = archiveGapIndex();
  const pending = changedArchiveIndex();
  const weekly = weeklyGapIndex();
  const filters = [
    ["gapForecast", "Ungraded forecast", (r, v) => forecasts?.has(r) &&
      (v === "checked" ? !r.final : v === "unverified" ? r.final : forecasts.get(r) === v)],
    ["gapAdded", "Added weekly scores", (r, v) => weekly?.has(r) && (v === "added" || weekly.get(r) === v)],
    ["gapFrozen", "Frozen matchup", (r, v) => groups.get(r.id).group === v],
    ["gapTiming", "Status and weekly file timing", matchesGapTiming],
    ["gapEvidence", "Evidence needed", (r, v) => gapEvidence(r) === v],
    ["gapAge", "Result file age", (r, v) => fileAge(r.updated) === v],
    ["gapWeek", "Week", (r, v) => String(r.week) === v],
    ["gapKeys", "Weekly team keys", matchesGapKeys],
    [
      "gapArchive",
      "Archive status",
      (r, v) =>
        v === r.archive ||
        v === additions?.get(r) ||
        v === pending?.get(r)?.label ||
        (v === scoredMismatchLabel && scoredArchiveMismatch(r)) ||
        v === archiveFreezeTiming(r) ||
        v === archiveDifference(r) ||
        v === archiveWeekLabel(r),
    ],
    ["gapReason", "Reason", (r, v) => r.reason === v],
  ]
    .map(([id, label, test]) => {
      const value = $(id)?.value;
      return { id, label, value, matches: (row) => test(row, value) };
    })
    .filter((f) => f.value);
  // Keep compatible selections, including week zero. Never clear filters
  // based on a partial search or an ambiguous ID.
  const blocked =
    exactId && matches.length === 1
      ? filters.filter((f) => !f.matches(matches[0]))
      : [];
  if (reveal) {
    for (const f of blocked) $(f.id).value = "";
  }
  const selected = reveal
    ? filters.filter((f) => !blocked.includes(f))
    : filters;
  const rows = matches.filter((r) => selected.every((f) => f.matches(r)));
  const hidden = blocked.length > 0 && !reveal;
  let message = "";
  if (hidden)
    message = "Event hidden by " + blocked.map((f) => f.label).join(", ") + ".";
  else if (exactId && !matches.length) message = outsideGapList(panel, exactId);
  setTiming($("gapLookup"), message ? " · " + message : "");
  $("revealGap").hidden = !hidden;
  const week = $("gapWeek").value;
  const keys = $("gapKeys")?.value;
  const reason = $("gapReason").value;
  const archive = $("gapArchive").value;
  // A filter can match every row. Update its status even if the table stays put.
  const active = selected.length + Number(Boolean(q));
  const hint = active
    ? `${active} active filter${active === 1 ? "" : "s"}`
    : "No active filters";
  if ($("gapActive").textContent !== hint) $("gapActive").textContent = hint;
  const back = $("returnKeyWeek");
  if (back) {
    back.hidden = !keys || keys === "other" || !$("keyWeek" + week);
    if (!back.hidden) setTiming(back, `Back to week ${week} in weekly files`);
  }
  const source = $("gapEvidence").value;
  const scoreBack = $("returnScoreGap");
  if (scoreBack) scoreBack.hidden = !$("score-gap-" + source);
  const dueBack = $("returnOverdueWeek");
  if (dueBack) {
    dueBack.hidden = !$("due-" + week + "-" + source);
    if (!dueBack.hidden)
      setTiming(dueBack, `Back to overdue scores for week ${week}`);
  }
  const recheckBack = $("returnScoreRecheck");
  if (recheckBack) {
    recheckBack.hidden = $("gapTiming")?.value !== lateWeeklyUpdate || !$("score-recheck-" + week);
    if (!recheckBack.hidden)
      setTiming(recheckBack, `Back to weekly score rechecks for week ${week}`);
  }
  const arrivalBack = $("returnScoreArrival");
  if (arrivalBack) {
    arrivalBack.hidden = !$("arrival-" + week + "-" + source);
    if (!arrivalBack.hidden)
      setTiming(arrivalBack, `Back to added weekly scores for week ${week}`);
  }
  const addedBack = $("returnArchiveArrival");
  if (addedBack) addedBack.hidden = !archiveArrivalButton();
  const archiveBack = $("returnArchiveWeek");
  if (archiveBack) {
    archiveBack.hidden =
      archive !== "No entry" ||
      reason !== "Archive entry missing" ||
      !$("archiveWeek" + week);
    if (!archiveBack.hidden)
      setTiming(archiveBack, `Back to missing entries for week ${week}`);
  }
  const previous = displayedGaps.get(panel);
  if (
    previous?.length === rows.length &&
    rows.every((row, i) => row === previous[i])
  ) {
    if (resetRange && $("gapPage").selectedIndex > 0) {
      $("gapPage").selectedIndex = 0;
      renderGapPage(fileAge);
    } else updateGapLabels(panel, fileAge);
    return;
  }
  $("gapCount").textContent =
    rows.length + " of " + d.audit.gaps.length + " games";
  // Search always covers the season. Limit only the rows inserted into the table.
  const ranges = [];
  if (rows.length > gapPageSize) {
    for (let i = 0; i < rows.length; i += gapPageSize)
      ranges.push([i, gapRange(i, rows.length)]);
    ranges.push(["all", "Show all " + rows.length]);
  }
  const range = $("gapPage").value;
  $("gapPage").innerHTML = options(ranges);
  if (clockTick && ranges.some(([key]) => String(key) === range))
    $("gapPage").value = range;
  $("gapPages").hidden = !ranges.length;
  displayedGaps.set(panel, rows);
  renderGapPage(fileAge);
  if (
    clockTick &&
    focused &&
    (!focused.isConnected || focused.closest("[hidden]"))
  )
    age.focus();
}
// A missing archive entry can affect a whole week or a single game.
// Count only weekly finals here. Overdue starts need a weekly score first.
function missingArchiveFinals(gaps) {
  const weeks = new Map();
  let count = 0;
  for (const gap of gaps) {
    const week = gap.week;
    if (!Number.isInteger(week) || week < 0) continue;
    if (!weeks.has(week))
      weeks.set(week, { finals: 0, missing: 0, labels: new Set() });
    const group = weeks.get(week);
    if (gap.final) group.finals++;
    if (gap.archive !== "No entry") continue;
    group.labels.add(archiveWeekLabel(gap));
    if (!gap.final || gap.reason !== "Archive entry missing") continue;
    group.missing++;
    group.example = gap;
    count++;
  }
  if (!count) return "";
  const rows = [...weeks]
    .filter(([, group]) => group.missing)
    .sort(([a], [b]) => a - b)
    .map(([week, { finals, missing, labels, example }]) => {
      const label = labels.size === 1 && archiveWeekLabel(example);
      const entries = missing === 1 ? "entry" : "entries";
      return [
        week,
        `${missing} of ${finals}`,
        label || "Status unavailable",
        label
          ? esc(gapFollowUp(example))
          : "Check the archive week and file details before drawing conclusions.",
        `<button type="button" id="archiveWeek${week}" data-archive-week="${week}" aria-controls="resultGaps" aria-label="Review ${missing} missing ${entries} for week ${week}">Review ${missing}</button>`,
      ];
    });
  return `<details id="missingArchiveFinals"><summary>Missing archive entries · ${count} ${count === 1 ? "final" : "finals"} · ${rows.length} ${rows.length === 1 ? "week" : "weeks"}</summary>
    <p>Each row shows how many unverified weekly finals lack an event ID in all supplied archive files. Games still waiting for a weekly score are excluded. Week file status alone cannot verify a result.</p>
    ${table(["Week", "Missing among unverified finals", "Archive week", "Next check", "Review"], rows, "Weekly finals without archive entries")}
    </details>`;
}

function scoreFilters(prefix) {
  const early = prefix === "earlyScore";
  const period = early ? "in first six hours" : "for reminders";
  return `${
    d.forward
      ? `<label>Frozen matchup${early ? " in first six hours" : ""}<select id="${prefix}Frozen" aria-describedby="${prefix}FrozenHelp">${options(Object.entries(scoreGroups))}</select></label>
    <p id="${prefix}FrozenHelp">An exact match requires the same event ID, teams in the same order and the same kickoff. A revised matchup has the same ID but a different team, team order or kickoff. When a change is shown, search by the original team code or change.</p>`
      : ""
  }
  <div class="row">
    ${early ? `<label>Time until score check<select id="earlyScoreWindow" aria-describedby="nextScoreCheck">${options(checkWindows)}</select></label>` : ""}
    <label>Weekly file age ${period}<select id="${prefix}Age" aria-describedby="${prefix}TimeHelp">${options(early ? scoreFileAges : reminderFileAges)}</select></label>
    <label>Weekly file timing ${period}<select id="${prefix}Timing" aria-describedby="${prefix}TimeHelp">${options(["", "Before kickoff", "At kickoff", "After kickoff"].map((key) => [key, key || "All file times"]))}</select></label>
    <label>Archive status ${period}<select id="${prefix}Archive" aria-describedby="${prefix}ArchiveHelp"></select></label>
    <label>Review commit timing ${period}<select id="${prefix}Commit" aria-describedby="${prefix}CommitHelp"></select></label>
    <label>Board data timing ${period}<select id="${prefix}Data" aria-describedby="${prefix}DataHelp"></select></label>
    <label hidden>Ungraded forecast ${period}<select id="${prefix}Forecast" aria-describedby="${prefix}ForecastHelp"></select></label>
    <label>Search ${early ? "first six hours" : "score reminders"}<input type="search" id="${prefix}Query" aria-describedby="${prefix}QueryHelp"></label>
    <button type="button" id="${early ? "clearEarlyScoreQuery" : "clearScoreQuery"}" hidden>Clear ${early ? "first six hours" : "reminder"} search</button>
  </div>
  <p id="${prefix}ForecastHelp" hidden></p>
  <p id="${prefix}ArchiveHelp">Archive status compares the original archive with the weekly matchup. A recorded archive score alone cannot verify a final or change grading.</p>
  <p id="${prefix}CommitHelp">This clock dates the board review commit, which may be later than the forecast snapshot. It cannot verify a score or change grading.</p>
  <p id="${prefix}DataHelp">This clock dates the selected forecast snapshot, not later market-line or availability commits. It cannot verify a score or change grading.</p>
  <p id="${prefix}TimeHelp">Times compare the weekly update with the listed kickoff. A later file without a score cannot confirm a final.${early ? " File age at the six-hour check assumes no update. Refresh before the 24-hour limit if it comes first." : " Compare the weekly file age at the six-hour check with its age now. Exactly 24 hours still counts as recent."}</p>
  <p id="${prefix}TimeMissing" hidden>Weekly file time unavailable. This review has no validated weekly inventory.</p>
  <p id="${prefix}QueryHelp">Enter a team code or part of an event ID. For an exact match, type Event followed by a space and the full ID.</p>
  <p role="status" id="${prefix}CheckCount"></p>
  ${recentReturnButton(prefix)}
  <button type="button" id="${prefix}ArchiveBack" hidden>Back to added archive score</button>`;
}

function recentReturnButton(prefix) {
  return `<button type="button" id="${prefix}RecentBack" hidden>Back to recent kickoff</button>
    <button type="button" id="${prefix}WithdrawalBack" hidden>Back to withdrawn score</button>`;
}

function focusWithdrawal(id) {
  const source = id && $("withdrawal-event-" + id);
  if (!source) return false;
  $("weeklyRevision").open = true;
  source.focus();
  return true;
}

function focusRecentEvent(id) {
  const source = $("recent-event-" + id);
  if (!source) return false;
  $("recentResults").open = true;
  source.closest("details").open = true;
  source.focus();
  return true;
}

function updateRecentReturn(prefix, exactId) {
  const id = exactId?.toUpperCase();
  const target = prefix === "gap" ? "gap" : "check";
  for (const [kind, source, label] of [
    ["Recent", "recent", "recent kickoff"],
    ["Withdrawal", "withdrawal", "withdrawn score"],
  ]) {
    const back = $(prefix + kind + "Back");
    if (!back) continue;
    const link = id && $(source + "-event-" + id);
    back.hidden = link?.dataset.recentTarget !== target;
    if (back.hidden) delete back.dataset["return" + kind];
    else {
      back.dataset["return" + kind] = id;
      setTiming(back, "Back to " + label + " for event " + id);
    }
  }
}

// Older reviews may lack either set. Validate each recorded set against
// its own weekly status before combining the checks for display.
function checkedPendingForecasts({ games, weeks }, labels, built, snapshot = d) {
  const forecastLabels = new Set([
    "Earlier live match", "Same-minute live match", "Latest live matchup differs",
    "Invalid freeze time", "Missing freeze", "Freeze at or after kickoff", "Flagged freeze",
    "No eligible live entry", "Live teams or kickoff differ",
    "First matching live entry after freeze", "Invalid probability",
  ]);
  const checked = new Map();
  for (const [status, records] of [
    [null, snapshot.audit.pendingForecasts],
    ["unverified", snapshot.audit.unverifiedForecasts],
  ]) {
    if (records === undefined) continue;
    if (!records || typeof records !== "object" || Array.isArray(records)) throw Error();
    let count = 0;
    for (const [id, game] of games) {
      if (game.result !== status || !game.start || reviewTime(game.start) > built) continue;
      const archive = labels.get(id) ?? archiveLabel(snapshot.notebookChecks, id, game, weeks, built);
      if (!["Results unavailable", "No score", "Incomplete score", "Invalid score", "Score recorded"].includes(archive))
        continue;
      if (unresolvedTeams(game.away, game.home) || !Object.hasOwn(records, id) || !forecastLabels.has(records[id]))
        throw Error();
      checked.set(id, records[id]);
      count++;
    }
    if (!count || count !== Object.keys(records).length) throw Error();
  }
  return checked;
}

// Use the build clock throughout. Only the separate reminders follow the
// device clock, which cannot change a game's verification or overdue status.
function recentResultGroups(index, built) {
  const { games, weeks } = index;
  const labels = gapLabels(d, games, weeks, built);
  if (!labels || d.audit.gaps.some((row) => !labels.has(row.id))) throw Error();
  const gaps = new Map(d.audit.gaps.map((row) => [row.id, row]));
  const groups = new Map();
  const counts = { verified: 0, unverified: 0, overdue: 0, early: 0 };
  const pending = checkedPendingForecasts(index, labels, built);
  for (const [id, game] of games) {
    const { start, week, result, overdue } = game;
    if (!start) continue;
    const at = reviewTime(start);
    if (at > built || built - at >= 86400 * 1_000_000) continue;
    const key = at + "/" + week;
    if (!groups.has(key))
      groups.set(key, { at, start, week, file: weeks.get(week), entries: [], waiting: 0 });
    const group = groups.get(key);
    let status, evidence = "", action = "";
    if (Array.isArray(result)) {
      counts.verified++;
      status = result[0] === result[1] ? "Verified tie" : "Verified final";
    } else {
      const gap = gaps.get(id);
      const archive = labels.get(id) ?? archiveLabel(d.notebookChecks, id, game, weeks, built);
      if (result === "unverified") {
        counts.unverified++;
        status = "Unverified final";
      } else {
        counts[overdue ? "overdue" : "early"]++;
        group.waiting++;
        status = overdue ? "Overdue" : "First six hours";
        group.overdue = overdue;
      }
      const needed = gapEvidence(gap ?? { final: false, archive });
      evidence = ` · ${evidenceLabels[needed]}<br>Archive · ${esc(archive)}`;
      if (gap?.final) evidence += `<br>${esc(gapFollowUp(gap))}`;
      if (pending.has(id)) evidence += `<br>Ungraded forecast · ${esc(pending.get(id))}`;
      action = resultReviewButton(id, gap, "recent");
    }
    group.entries.push(`<li><strong>${schedulePair(game.away, game.home)}</strong>
      · Event ${esc(id)}<br>${status}${evidence}${action}</li>`);
  }
  const ordered = [...groups.values()].sort((a, b) => a.at - b.at || a.week - b.week);
  return { ordered, counts };
}

function recentKickoff({ week, at, start, file, entries, waiting, overdue }) {
  const deadline = waiting
    ? `<br><span class="warning">${waiting} awaiting a weekly final · ${overdue ? "Overdue since" : "Check from"} ${bookUTC(preciseInstant(start, 6))}</span>`
    : "";
  return `<details><summary>Week ${week} · ${stamp(start)} · ${entries.length} ${entries.length === 1 ? "game" : "games"}
    <br><small>${bookUTC(start)}</small>${deadline}</summary>
    <p>Weekly file · ${kickoffTiming(at, file.updated)} · ${bookUTC(file.updatedText)}</p>
    <ul>${entries.join("")}</ul></details>`;
}

function recentResults() {
  if (!d.weeklyV1 || !d.audit.inventory) return "";
  const index = reminderIndex();
  const unavailable = '<p class="warning">Recent kickoff review unavailable. Check the weekly files and result evidence.</p>';
  if (!index) return unavailable;
  let review;
  try {
    review = recentResultGroups(index, reviewTime(data.built));
  } catch {
    return unavailable;
  }
  const { ordered, counts } = review;
  if (!ordered.length) return "";
  const total = ordered.reduce((sum, group) => sum + group.entries.length, 0);
  return `<details id="recentResults"><summary>Weekly kickoffs in past 24h · ${total} ${total === 1 ? "start" : "starts"}</summary>
    <p><strong>${counts.verified} verified · ${counts.unverified} unverified final${counts.unverified === 1 ? "" : "s"} · ${counts.overdue} overdue · ${counts.early} in first six hours</strong></p>
    <p>Scheduled starts in the 24 hours ending at ${bookUTC(data.built)}. Open a kickoff to see each game’s status at build time. A six-hour check cannot establish that play ended. Verification and forecast grading are separate.</p>
    ${d.audit.pendingForecasts || d.audit.unverifiedForecasts ? `<p>Ungraded forecast checks compare original probability records with the live log.
      A match means the same teams in order and the same kickoff at or before the freeze. The latest entry can differ even if an earlier one matched.
      These checks cannot establish publication time or verify a result.</p>` : ""}
    ${ordered.map(recentKickoff).join("")}</details>`;
}

function weeklyEventTable(rows) {
  if (!rows.length) return "";
  const cells = rows.map((r) => [
    esc(r.week),
    `New · ${esc(r.listed)}<br>Missing · ${esc(r.missing)}<br>Moved · ${esc(r.moved)}`,
    `Unscored · ${esc(r.schedule)}<br>With score · ${esc(r.different)}`,
    `Added · ${esc(r.arrived)}<br>Withdrawn · ${esc(r.withdrawn)}<br>Revised · ${esc(r.revised)}`,
  ]);
  return `${table(["Week", "Listing IDs", "Matchup checks", "Weekly scores"], cells, "Weekly changes since the earlier schedule")}
    <p>Changes appear under the earlier week. New IDs use their current week. A shared ID that moved weeks can also have another change. A replacement ID counts separately as missing and new.</p>
    <p>Matchup checks cover changes to teams, kickoff or source references. With score means either file had a score and the matchup could not be confirmed across both. Compare the files before treating a change as a correction.</p>
    <p>Weekly score changes require the same ID and matching teams, references and kickoff. Only the current weekly and archive evidence can verify a result.</p>`;
}

function resultReviewButton(id, gap, source) {
  const label = gap ? "Review result gap" : "Find score check";
  return ` <button type="button" id="${source}-event-${esc(id)}" data-recent-event="${esc(id)}" data-recent-target="${gap ? "gap" : "check"}"
    aria-controls="${gap ? "resultGaps" : "earlyScoreChecks scoreChecks"}" aria-label="${label} for event ${esc(id)}">${label}</button>`;
}

function withdrawalTable(summary) {
  const links = d.audit?.weeklyWithdrawals;
  if (links === undefined || summary !== d.audit.scheduleComparison) return "";
  const unavailable = '<p class="warning">Withdrawn score details unavailable. Check the weekly files.</p>';
  try {
    const { games, weeks } = reminderIndex();
    const built = reviewTime(data.built);
    const labels = gapLabels(d, games, weeks, built);
    if (!labels || d.audit.gaps.some((r) => !labels.has(r.id)) || !links ||
        typeof links !== "object" || Array.isArray(links)) return unavailable;
    const remaining = new Map();
    for (const { week, moved, withdrawn } of summary.events) {
      if (remaining.has(week) || ![week, moved, withdrawn].every(n => Number.isInteger(n) && n >= 0))
        return unavailable;
      remaining.set(week, { moved, withdrawn });
    }
    const cells = [];
    for (const [id, origin] of Object.entries(links)) {
      const row = remaining.get(origin);
      const game = games.get(id);
      if (!row || !game?.start || game.result !== null || reviewTime(game.start) >= built)
        return unavailable;
      row.withdrawn--;
      if (origin !== game.week) row.moved--;
      if (row.withdrawn < 0 || row.moved < 0) return unavailable;
      const archive = labels.get(id) ?? archiveLabel(d.notebookChecks, id, game, weeks, built);
      const needed = evidenceLabels[gapEvidence({ final: false, archive })];
      cells.push([
        `${origin} → ${game.week}<br>${schedulePair(game.away, game.home)}<br>Event ${esc(id)}`,
        `${game.missingWindow}<br>Check from ${bookUTC(preciseInstant(game.start, 6))}`,
        `${needed}<br>Archive · ${esc(archive)}<br>${resultReviewButton(id, game.overdue, "withdrawal")}`,
      ]);
    }
    if (!cells.length || [...remaining.values()].some(r => r.withdrawn)) return unavailable;
    return `<h4>Withdrawn weekly scores</h4>
      <p>The current weekly file no longer reports a final for the same game. The earlier score stays out of grading.</p>
      ${table(["Earlier → current week", "At build", "Evidence needed"], cells, "Withdrawn weekly scores by game")}`;
  } catch {
    return unavailable;
  }
}

function scoreRevisionTable(rows) {
  if (!rows?.length) return "";
  const changes = new Map([
    ["winner_reversed", "Winner reversed"],
    ["became_tie", "Became a tie"],
    ["tie_removed", "Tie removed"],
    ["same_winner", "Same winner"],
    ["tie_score_changed", "Still tied"],
  ]);
  const cells = rows.map((r) => [
    esc(r.previous_week) + " → " + esc(r.week),
    changes.get(r.change) || "Change unavailable",
    esc(r.verified), esc(r.unconfirmed), esc(r.conflict),
  ]);
  return `<h4>Revised weekly scores</h4>
    <p>Each row compares two weekly scores for the same matchup. The last three columns check the current score against the original archive. A change in the reported winner does not establish a change in forecast grades.</p>
    ${table(["Earlier → current week", "Weekly change", "Verified", evidenceLabels.archive, evidenceLabels.conflict], cells, "Revised weekly scores by week and current evidence")}`;
}

function scoreRecheckTable(rows, gaps) {
  if (!rows.length) return "";
  const counts = new Map();
  for (const gap of gaps) {
    if (gapTiming(gap) === lateWeeklyUpdate)
      counts.set(gap.week, (counts.get(gap.week) || 0) + 1);
  }
  const cells = rows.map(({ week, crossed, repeated, arrived }) => {
    const n = counts.get(week);
    const link = n && (crossed || repeated)
      ? `<button type="button" id="score-recheck-${esc(week)}" data-score-recheck="${esc(week)}" aria-controls="resultGaps" aria-label="Review all ${n} missing weekly scores in week ${esc(week)} with files updated at least six hours after kickoff">Review all ${n}</button>`
      : "—";
    return [esc(week), esc(crossed), esc(repeated), esc(arrived), link];
  });
  return `<h4>Weekly score rechecks</h4>
    <p>These matchups had no score in the earlier file. The newer file was updated at least six hours after kickoff. A score can still be missing even when the file is fresh.</p>
    ${table(["Current week", "Missing · only newer file reached 6h", "Missing · both files reached 6h", "Score added after a 6h gap", "Current gaps"], cells, "Weekly score rechecks by current week")}
    <p><strong>Review all</strong> shows every missing weekly score in that week with an update at least six hours after kickoff, including listings outside the comparison. Check the archive before treating an added score as verified.</p>`;
}

const arrivalTimingLabels = new Map([
  ["before_kickoff", "Before kickoff"],
  ["at_kickoff", "At kickoff"],
  ["first_six_hours", "After kickoff, under 6 hours"],
  ["six_hours_or_later", "6+ hours after kickoff"],
  ["current_not_newer", "Current file time did not advance"],
]);

// A weekly addition is a subset of current gaps. Never infer it from file age
// or a week total, and do not trust a partial set of links from another review.
function weeklyGapIndex(audit = d.audit) {
  const links = audit?.weeklyArrivalGaps;
  const summary = audit?.scheduleComparison;
  if (!links || typeof links !== "object" || Array.isArray(links) ||
      !Array.isArray(audit.gaps) || !Array.isArray(summary?.scoreArrivals) ||
      !Array.isArray(summary.scoreArrivalTiming)) return;
  const expected = new Map();
  const timed = new Map();
  for (const row of [...summary.scoreArrivals, ...summary.scoreArrivalTiming]) {
    if (!Number.isInteger(row?.week) || row.week < 0 || row.week > 99 ||
        ![row.unconfirmed, row.conflict].every(n => Number.isSafeInteger(n) && n >= 0)) return;
  }
  for (const row of summary.scoreArrivals) {
    if (expected.has(row.week)) return;
    expected.set(row.week, { archive: row.unconfirmed, conflict: row.conflict });
  }
  for (const row of summary.scoreArrivalTiming) {
    if (!arrivalTimingLabels.has(row.timing) || !expected.has(row.week)) return;
    const key = row.week + "/" + row.timing;
    if (timed.has(key)) return;
    timed.set(key, { archive: row.unconfirmed, conflict: row.conflict });
  }
  const pending = new Map(Object.entries(links));
  const index = new Map();
  for (const row of audit.gaps) {
    if (!Object.hasOwn(links, row.id)) continue;
    const timing = pending.get(row.id);
    if (!arrivalTimingLabels.has(timing) || typeof row.id !== "string" || !row.id.trim() ||
        row.final !== true || !archiveLabels.has(row.archive) ||
        (row.archive === "Score recorded") !== (row.reason === "Score conflict")) return;
    const counts = expected.get(row.week);
    const group = timed.get(row.week + "/" + timing);
    const kind = gapEvidence(row);
    if (!counts?.[kind] || !group?.[kind]) return;
    counts[kind]--;
    group[kind]--;
    pending.delete(row.id);
    index.set(row, timing);
  }
  if (!index.size || pending.size || [...expected.values(), ...timed.values()].some(r => r.archive || r.conflict)) return;
  return index;
}

function weeklyAdditionFilter(audit) {
  const index = weeklyGapIndex(audit);
  if (!index) return "";
  const counts = new Map();
  for (const timing of index.values()) counts.set(timing, (counts.get(timing) || 0) + 1);
  return `<label>Added weekly scores<select id="gapAdded" aria-describedby="gapAddedHelp">${options([
    ["", "All result gaps"], ["added", "New weekly scores (" + index.size + ")"],
    ...[...arrivalTimingLabels].filter(([key]) => counts.has(key))
      .map(([key, label]) => [key, label + " (" + counts.get(key) + ")"]),
  ])}</select></label>
  <p id="gapAddedHelp">Only unverified additions appear here. Timing refers to the earlier weekly file unless the current file time did not advance.</p>`;
}

function scoreArrivalTable(rows, gaps) {
  if (!rows.length) return "";
  const linked = rows === d.audit?.scheduleComparison?.scoreArrivals && gaps === d.audit.gaps && weeklyGapIndex();
  const counts = new Map();
  for (const gap of gaps) {
    if (!gap.final) continue;
    const key = gap.week + "-" + gapEvidence(gap);
    counts.set(key, (counts.get(key) || 0) + 1);
  }
  const review = (week, kind, count) => {
    const key = week + "-" + kind;
    const n = counts.get(key);
    if (!count || !n) return esc(count);
    const label = linked ? "Review added " + count : "Review all " + n;
    return `${esc(count)} <button type="button" id="arrival-${esc(key)}" data-score-arrival="${esc(week)}" data-arrival-source="${kind}"${linked ? " data-added-only" : ""} aria-controls="resultGaps" aria-label="${evidenceLabels[kind]} · ${label} in week ${esc(week)}">${label}</button>`;
  };
  const cells = rows.map(({ week, verified, unconfirmed, conflict }) => [
    esc(week), esc(verified), review(week, "archive", unconfirmed), review(week, "conflict", conflict),
  ]);
  return `<h4>Added weekly scores</h4>
    <p>These matchups had no weekly score in the earlier revision. Verification requires matching scores for the same game in the current weekly file and original archive. A verified score alone does not qualify a forecast for grading.</p>
    ${table(["Current week", "Verified", evidenceLabels.archive, evidenceLabels.conflict], cells, "Added weekly scores by current week")}
    ${linked
      ? "<p><strong>Review added</strong> opens only new scores needing that evidence. Choose All result gaps under Added weekly scores to include earlier cases.</p>"
      : "<p><strong>Review all</strong> opens every game in that week needing the selected evidence, including scores present before the comparison.</p>"}`;
}

// The earlier file identifies an addition but can never supply a score.
// Hide the whole list if it cannot explain both sets of verified totals.
function verifiedArrivalTable(summary) {
  if (!Object.hasOwn(summary, "verifiedArrivals")) return "";
  const unavailable = '<p class="warning">Verified additions unavailable. Check the weekly comparison.</p>';
  const rows = summary.verifiedArrivals;
  const index = reminderIndex();
  if (!index || !Array.isArray(rows) || !rows.length ||
      !Array.isArray(summary.scoreArrivals) || !Array.isArray(summary.scoreArrivalTiming)) return unavailable;
  const remaining = new Map();
  for (const group of [summary.scoreArrivals, summary.scoreArrivalTiming]) {
    for (const row of group) {
      if (!index.weeks.has(row?.week) || !Number.isSafeInteger(row.verified) || row.verified < 0) return unavailable;
      const timed = group === summary.scoreArrivalTiming;
      if (timed && !arrivalTimingLabels.has(row.timing)) return unavailable;
      const key = timed ? row.week + "/" + row.timing : row.week;
      if (remaining.has(key)) return unavailable;
      remaining.set(key, row.verified);
    }
  }
  const seen = new Set();
  const cells = [];
  for (const row of rows) {
    const game = index.games.get(row?.id);
    if (!Array.isArray(game?.result) || seen.has(row.id) ||
        !Number.isInteger(row.previous_week) || row.previous_week < 0 || row.previous_week > 99 ||
        d.audit.gaps.some(gap => gap.id === row.id)) return unavailable;
    seen.add(row.id);
    const { week, start, away, home, result } = game;
    const outcome = d.outcomes?.[row.id], note = d.notebookChecks?.[row.id];
    // A verified final may have no team mapping. Keep the weekly codes in that case.
    if (outcome) {
      if (note || !Array.isArray(outcome) || outcome.length !== 5 || outcome[0] !== start ||
          outcome[3] !== result[0] || outcome[4] !== result[1]) return unavailable;
    } else if (note?.pair !== null || note.time !== start || note.archive !== "Score recorded" ||
               note.updated !== index.weeks.get(week).updatedText) return unavailable;
    let prior;
    try {
      prior = reviewTime(row.previous_updated);
    } catch {
      return unavailable;
    }
    if (prior > reviewTime(data.built)) return unavailable;
    const file = index.weeks.get(week);
    const kickoff = reviewTime(start);
    const timing = prior >= file.updated ? "current_not_newer"
      : prior < kickoff ? "before_kickoff" : prior === kickoff ? "at_kickoff"
      : scoreWindow(kickoff, prior) === "Overdue" ? "six_hours_or_later" : "first_six_hours";
    for (const key of [week, week + "/" + timing]) {
      if (!remaining.get(key)) return unavailable;
      remaining.set(key, remaining.get(key) - 1);
    }
    cells.push({ kickoff, id: row.id, values: [
      schedulePair(away, home) + "<br>Event " + esc(row.id),
      result.join("–"),
      exactKickoff(start),
      "Week " + row.previous_week + "<br>" + exactKickoff(row.previous_updated) + "<br>" + arrivalTimingLabels.get(timing),
      "Week " + week + "<br>" + exactKickoff(file.updatedText),
    ] });
  }
  if ([...remaining.values()].some(n => n !== 0)) return unavailable;
  cells.sort((a, b) => a.kickoff - b.kickoff || a.id.localeCompare(b.id));
  return `<details><summary>Verified additions · ${cells.length}</summary>
    <p>These weekly scores agree with the original archive. Teams and scores are in away–home order. File times show when each weekly file was generated. They cannot establish when a game ended or whether a forecast qualified for grading.</p>
    ${table(["Weekly matchup", "Final", "Kickoff", "Earlier file", "Current file"], cells.map(r => r.values), "Verified weekly additions")}</details>`;
}

function scoreArrivalTimingTable(rows) {
  if (!rows?.length) return "";
  const cells = rows.map((row) => [
    esc(row.week),
    arrivalTimingLabels.get(row.timing) || "Timing unavailable",
    esc(row.verified),
    esc(row.unconfirmed),
    esc(row.conflict),
  ]);
  return `<details><summary>File timing for added weekly scores</summary>
    <p>These are the same additions grouped by when the earlier weekly file was generated. The 6+ hours group matches the added scores in Weekly score rechecks. A game could already be overdue when you opened an older file generated before kickoff.</p>
    ${table(["Current week", "File timing", "Verified", evidenceLabels.archive, evidenceLabels.conflict], cells, "Added weekly scores by file timing")}
    <p>If the current file has the same or an older timestamp, the game appears separately and does not count as a recheck. File times cannot establish when a game ended or when a score first became available.</p></details>`;
}

function weekMoveWarnings(rows) {
  if (!rows.length) return "";
  const cells = rows.map((row) => [
    `Week ${esc(row.previous_week)} to ${esc(row.week)}`,
    row.file_time === "older" ? "Older" : "Unchanged",
    esc(row.games), esc(row.matchup), esc(row.scores),
  ]);
  return `<h4>Week moves needing timestamp review</h4>
    <p class="warning">Check both weeks before relying on these listings. The new file is older than the game’s previous file, or the listing changed at the same file time.</p>
    ${table(["Move", "File time", "Affected", "Matchup checks", "Score changes"], cells, "Week moves needing timestamp review")}
    <p>File time follows the game ID across weeks. Matchup checks include changes to teams, source references or kickoff and score edits with unresolved teams. Score changes count only matching games. An older file can trigger a warning even if nothing else changed.</p>`;
}

function missingListingTable(rows) {
  if (!rows?.length) return "";
  const board = new Map([
    ["upcoming", "Upcoming kickoff"],
    ["elapsed", "Kickoff reached"],
    ["untimed", "Time pending"],
    ["absent", "ID absent"],
  ]);
  const cells = rows.map(row => {
    const candidates = row.overlaps === null ? "Cannot compare"
      : row.overlaps.length ? row.overlaps.map(other =>
          "Week " + esc(other.week) + " · Event " + esc(other.id)).join("<br>")
      : "None found";
    return [
      "Week " + esc(row.week) + " · Event " + esc(row.id) + "<br>" + schedulePair(row.away, row.home),
      exactKickoff(row.time),
      row.hadScore ? "Score present" : "No score",
      board.get(row.board) || "Unknown",
      candidates,
    ];
  });
  return `<h4>Missing weekly IDs · ${rows.length}</h4>
    <p>These IDs disappeared from all indexed weeks. The board column checks only the earlier ID.
    Other IDs share the same weekly team codes in away–home order and the exact kickoff.
    A missing time or unresolved team code prevents comparison.</p>
    ${table(["Earlier listing", "Earlier kickoff", "Earlier weekly score", "Current board", "Other weekly IDs"], cells, "Missing weekly IDs")}
    <p class="warning">Check the source files before treating a game as canceled or relisted. Earlier scores and possible replacements cannot supply a result for a missing ID.</p>`;
}

function lostKickoffTable(rows) {
  if (!rows.length) return "";
  const cells = rows.map((row) => [
    esc(row.id),
    "Week " + esc(row.previous_week),
    exactKickoff(row.previous_start),
    `<button data-pending-week="${esc(row.week)}" data-pending-event="${esc(row.id)}"
      aria-label="Review week ${esc(row.week)} for event ${esc(row.id)}">Review week ${esc(row.week)}</button>`,
  ]);
  return `<h4>Removed weekly kickoff times · ${rows.length}</h4>
    <p class="warning">These IDs still appear in the weekly schedule without a confirmed time. Check the current teams and week. The earlier kickoff cannot establish a cancellation or start a score deadline.</p>
    ${table(["Event ID", "Earlier week", "Earlier kickoff", "Current listing"], cells, "Removed weekly kickoff times")}`;
}

function shiftedKickoffTable(rows) {
  if (!rows.length) return "";
  const files = new Map(d.audit.inventory.weeks.map((file) => [file.week, file.updated]));
  const cells = rows.map((row) => {
    const previous = reviewTime(row.previous_start);
    const current = reviewTime(row.current_start);
    const updated = files.get(row.week);
    const clock = reviewTime(updated);
    const timing = clock < Math.min(previous, current)
      ? "Before both"
      : clock < Math.max(previous, current) ? "First kickoff reached" : "Both kickoffs reached";
    return [
      esc(row.id),
      current < previous ? "Earlier" : "Later",
      "Week " + esc(row.previous_week) + "<br>" + exactKickoff(row.previous_start),
      "Week " + esc(row.week) + "<br>" + exactKickoff(row.current_start),
      timing + "<br>" + exactKickoff(updated),
    ];
  });
  return `<h4>Changed weekly kickoff times · ${rows.length}</h4>
    <p class="warning">Check the teams and forecast timing for each ID. The last column shows how many scheduled times had arrived when the current weekly file was generated. Only the current kickoff sets the weekly score deadline.</p>
    ${table(["Event ID", "Shift", "Previous kickoff", "Current kickoff", "Current file time"], cells, "Changed weekly kickoff times")}`;
}

function weeklyRevisionPanel(summary, gaps = []) {
  if (!summary) return "";
  const { previous, added, newer, same, conflicts, events = [], scoreRechecks = [] } = summary;
  const { scoreArrivals = [], moveWarnings = [], lostKickoffs = [] } = summary;
  const shifted = shiftedKickoffTable(summary.shiftedKickoffs || []);
  const pending = shifted || lostKickoffs.length || moveWarnings.length
    || scoreRechecks.some((r) => r.crossed || r.repeated)
    || scoreArrivals.some((r) => r.unconfirmed || r.conflict);
  const review = events.filter((r) => r.missing || r.different || r.withdrawn || r.revised);
  const warning = conflicts.length
    ? `<p class="warning">Weekly records changed without a newer timestamp in weeks ${conflicts.map(esc).join(", ")}. Compare listings, teams, kickoffs and scores with the earlier files before relying on them.</p>`
    : "";
  return `<details${warning || review.length || pending ? " open" : ""} id="weeklyRevision"><summary>Weekly schedule since revision ${esc(previous)}</summary>
    <p>Newly indexed weeks · ${esc(added)} · Newer file times · ${esc(newer)} · Same file times · ${esc(same)}</p>
    ${warning}
    ${review.length ? `<p class="warning">Check missing listings or changed score evidence in these weeks · ${review.map((r) => esc(r.week)).join(", ")}.</p>` : ""}
    ${weeklyEventTable(events)}
    ${missingListingTable(summary.missingListings)}
    ${scoreRevisionTable(summary.scoreRevisions)}
    ${withdrawalTable(summary)}
    ${lostKickoffTable(lostKickoffs)}
    ${shifted}
    ${weekMoveWarnings(moveWarnings)}
    ${scoreRecheckTable(scoreRechecks, gaps)}
    ${scoreArrivalTable(scoreArrivals, gaps)}
    ${verifiedArrivalTable(summary)}
    ${scoreArrivalTimingTable(summary.scoreArrivalTiming)}
    <p>Counts compare file update times across the same season. A newer commit alone cannot make a file fresh or confirm a result.</p></details>`;
}

function archiveArrivalButton() {
  const row = d.audit.archiveArrivals?.find((r) => arrivalLabel(r.week) === $("gapArchive").value);
  return row && $("archive-arrival-" + row.week + "-" + $("gapEvidence").value);
}

// Only the current build can link a new archive score to a weekly reminder.
// The clock may move the reminder between lists without changing this evidence.
function archiveWaitingIndex() {
  const links = d.audit?.archiveWaiting;
  if (!links || typeof links !== "object" || Array.isArray(links) || !Array.isArray(d.audit.archiveArrivals)) return;
  const index = reminderIndex();
  if (!index) return;
  const remaining = new Map();
  for (const { week, waiting } of d.audit.archiveArrivals) {
    if (!Number.isInteger(week) || week < 0 || week > 99 || remaining.has(week) ||
        !Number.isInteger(waiting) || waiting < 0) return;
    remaining.set(week, waiting);
  }
  const built = reviewTime(data.built);
  const groups = new Map();
  for (const [id, file] of Object.entries(links)) {
    const game = index.games.get(id);
    if (!remaining.get(file) || game?.missingWindow !== "First six hours" || reviewTime(game.start) >= built) return;
    try {
      if (archiveLabel(d.notebookChecks, id, game, index.weeks, built) !== "Score recorded") return;
    } catch {
      return;
    }
    remaining.set(file, remaining.get(file) - 1);
    if (!groups.has(file)) groups.set(file, []);
    groups.get(file).push({ id, game, due: preciseInstant(game.start, 6) });
  }
  if ([...remaining.values()].some(Boolean)) return;
  return groups;
}

function focusArchiveCheck(id) {
  const source = id && $("archive-check-" + id);
  if (!source) return false;
  $("archiveRevision").open = true;
  source.focus();
  return true;
}

function archiveCheckLinks(entries) {
  if (!entries) return "";
  return entries.sort((a, b) => a.due.localeCompare(b.due) || a.id.localeCompare(b.id))
    .map(({ id, game, due }) => `<br><button type="button" id="archive-check-${esc(id)}" data-archive-check="${esc(id)}"
      aria-controls="earlyScoreChecks scoreChecks">Find score check<br>Week ${esc(game.week)} · ${schedulePair(game.away, game.home)}
      <br>Event ${esc(id)}<br>${stamp(due)}<br>${bookUTC(due)}</button>`).join("");
}

function archiveArrivalTable(rows) {
  if (!rows.length) return "";
  const linked = rows === d.audit?.archiveArrivals && archiveGapIndex();
  const waiting = rows === d.audit?.archiveArrivals ? archiveWaitingIndex() : null;
  const review = (week, kind, n) => !linked || !n ? esc(n) :
    `<button type="button" id="archive-arrival-${week}-${kind}" data-archive-arrival="${week}" data-arrival-source="${kind}" aria-controls="resultGaps" aria-label="Review ${n} · Archive week ${week} · ${evidenceLabels[kind]}">Review ${n}</button>`;
  const cells = rows.map((r) => [
    esc(r.week),
    `Verified · ${esc(r.verified)}<br>Scores disagree · ${review(r.week, "conflict", r.conflict)}`,
    `First six hours · ${esc(r.waiting)}${archiveCheckLinks(waiting?.get(r.week))}<br>Overdue · ${review(r.week, "weekly", r.overdue)}`,
    `No listing · ${esc(r.missing)}<br>Kickoff or teams differ · ${esc(r.different)}<br>Ambiguous ID · ${esc(r.ambiguous)}`,
  ]);
  return `<h4>Added archive scores</h4>
    <p>Each added record counts once under its archive file week. The weekly listing may be in another week. Status is fixed when the review is built.</p>
    ${table(["File week", "Weekly final", "Awaiting weekly final", "Check identity"], cells, "Added archive scores against current weekly evidence")}
    <p>${linked ? "Choose Review to see only the affected games across schedule weeks." : "For overdue matches, check <strong>Weekly final needed</strong> in result gaps."} Verify missing listings, team order, kickoff and duplicate IDs before using a score. A verified score alone does not qualify a forecast for grading.</p>`;
}

function exclusionFreezes(flags) {
  const { through, liveMinutes, liveRows, freezeMinutes, freezeRecords, sharedMinutes, sameMatchup, ambiguousRecords } = flags;
  const counts = [through, liveMinutes, liveRows, freezeMinutes, freezeRecords, sharedMinutes, sameMatchup, ambiguousRecords];
  if (!counts.every(n => Number.isSafeInteger(n) && n >= 0) ||
      liveMinutes > liveRows || Boolean(liveMinutes) !== Boolean(liveRows) ||
      freezeMinutes > freezeRecords || Boolean(freezeMinutes) !== Boolean(freezeRecords) ||
      (sameMatchup && !sharedMinutes) ||
      sameMatchup > Math.min(freezeRecords - freezeMinutes, liveRows - liveMinutes) + sharedMinutes ||
      sharedMinutes > Math.min(liveMinutes, freezeMinutes) ||
      liveMinutes + freezeMinutes - sharedMinutes > through || (ambiguousRecords && !through)) return "";
  return `<dt>Matching freeze minutes in previous archive</dt><dd>${freezeMinutes}</dd>
      <dt>Original forecast records at those minutes</dt><dd>${freezeRecords}</dd>
      <dt>Minutes in both the log and archive</dt><dd>${sharedMinutes}</dd>
      <dt>Same matchup at the freeze minute</dt><dd>${sameMatchup}</dd>
      <dt>Ambiguous records counted separately</dt><dd>${ambiguousRecords}</dd>`;
}

function exclusionPanel(flags) {
  if (!flags) return "";
  const freezes = exclusionFreezes(flags);
  return `<details open><summary>New forecast exclusions since the previous board</summary>
    <p class="warning">This league has newly flagged UTC minutes. Check the earlier live log and archive freezes before comparing grades.</p>
    <dl>
      <dt>Through previous commit</dt><dd>${esc(flags.through)}</dd>
      <dt>Later minutes</dt><dd>${esc(flags.later)}</dd>
      <dt>Matching live minutes in previous log</dt><dd>${esc(flags.liveMinutes)}</dd>
      <dt>Live rows at those minutes</dt><dd>${esc(flags.liveRows)}</dd>
      ${freezes}
    </dl>
    ${freezes ? `<p>Archive counts cover complete original pregame forecasts with unique event IDs, including games awaiting scores. Same matchup requires a live row with the same board ID, kickoff and ordered teams at the freeze minute.</p>` : ""}
    <p>One minute can cover several games. A match alone cannot establish that a row was eligible or that a grade changed. Reconstructed rows are excluded from these counts.</p></details>`;
}

function archiveOriginPanel(rows) {
  if (!rows?.length) return "";
  const direction = (original, rebuilt) =>
    `Now original · ${esc(original)}<br>Now reconstructed · ${esc(rebuilt)}`;
  const cells = rows.map((r) => [
    esc(r.week),
    direction(r.toOriginal, r.toReconstructed),
    direction(r.unmatchedToOriginal, r.unmatchedToReconstructed),
  ]);
  return `<details open><summary>Archive origin changes since the previous board</summary>
    <p class="warning">The archive changed how it labels these records. Check both revisions and the live log before relying on a forecast. An original label alone cannot prove pregame availability.</p>
    ${table(["File week", "Same matchup", "Different or incomplete matchup"], cells, "Archive origin changes by file week")}
    <p>Each record shares a file and game key across both boards. A matching schedule also requires the same event ID, kickoff and teams in order. These counts can overlap score or forecast changes and do not affect grades.</p></details>`;
}

function archiveScorePanel(rows, arrivals = []) {
  if (!rows?.length) return "";
  const attention = rows.some((r) => r.lost || r.revised || r.differentMatchup)
    || arrivals.some((r) => r.conflict || r.overdue || r.missing || r.different || r.ambiguous);
  const cells = rows.map((r) => [r.week, r.added, r.lost, r.revised, r.differentMatchup].map(esc));
  return `<details${attention ? " open" : ""} id="archiveRevision"><summary>Archive score changes since the previous board</summary>
    ${attention ? '<p class="warning">Check the affected archive weeks against the weekly results before relying on a score.</p>' : ""}
    ${table(["File week", "Added", "Lost", "Revised", "Different matchup"], cells, "Changes to original archive score rows")}
    <p>Each row compares the same archive file and game key across two boards. Revised means the score changed for the same event, kickoff and team order. A different matchup takes precedence over a score change.</p>
    <p>Added and lost count complete scores with a known kickoff and team codes in original records. A move between files or keys can count both ways. These counts cannot verify a result or change a grade.</p>
    ${archiveArrivalTable(arrivals)}</details>`;
}

function forecastKickoffChanges(rows) {
  const changes = rows.filter((r) => r.differentMatchup && r.changedIdentity !== undefined);
  if (!changes.length) return "";
  const cells = changes.map((r) => [
    esc(r.week),
    `Changed event ID or teams · ${esc(r.changedIdentity)}`,
    `Earlier · ${esc(r.kickoffEarlier)}<br>Previous freeze at or after new kickoff · ${esc(r.oldFreezeAtOrAfterNewStart)}`,
    `Later · ${esc(r.kickoffLater)}<br>New freeze at or after previous kickoff · ${esc(r.newFreezeAtOrAfterOldStart)}`,
  ]);
  return `<h4>Review changed kickoffs and identities</h4>
    <p>These counts explain the <strong>Different matchup</strong> column. When the event ID or team order changes, only the identity change counts. Each forecast was frozen before the kickoff listed in its own snapshot.</p>
    ${table(["File week", "Identity", "Moved earlier", "Moved later"], cells, "Forecast freezes across changed kickoffs")}
    <p>Freeze counts are part of each move total. Check the schedule history and live log to establish which kickoff applied when the forecast was recorded. A schedule change alone cannot establish when play began.</p>`;
}

function forecastEditTiming(rows) {
  const entries = [];
  let crossed = false;
  for (const r of rows) {
    if (r.revisedBefore === undefined || !(r.crossedKickoff || r.bothAtOrAfter)) continue;
    if (r.bothBefore)
      entries.push([r.week, "Both before kickoff", r.revisedBefore, r.retimedBefore, r.bothEditedBefore].map(esc));
    if (r.crossedKickoff) {
      crossed = true;
      entries.push([r.week, "Crossed kickoff", r.revisedCrossed, r.retimedCrossed, r.bothEditedCrossed].map(esc));
    }
    if (r.bothAtOrAfter)
      entries.push([r.week, "Both at or after kickoff", r.revisedAtOrAfter, r.retimedAtOrAfter, r.bothEditedAtOrAfter].map(esc));
  }
  if (!entries.length) return "";
  return `<h4>Forecast edits by commit timing</h4>
    <p>These weeks include edits where the newer board reached or passed scheduled kickoff. Each edit to the same matchup counts once in this table.</p>
    ${table(["File week", "Board commits", "Probabilities only", "Freeze time only", "Both"], entries, "Forecast edits by commit timing")}
    ${crossed ? "<p>When the comparison crosses kickoff, the edit could have happened on either side. Compare the last pregame commit with the next one and check the live log before drawing conclusions.</p>" : ""}`;
}

function forecastFreezeMoves(rows) {
  const entries = [];
  for (const r of rows) {
    if (r.freezeEarlier === undefined) continue;
    if (r.retimed)
      entries.push([r.week, "Freeze time only", r.freezeEarlier, r.freezeLaterThrough, r.freezeLaterAfter].map(esc));
    if (r.retimedAndRevised)
      entries.push([r.week, "Freeze and probabilities", r.revisedEarlier, r.revisedLaterThrough, r.revisedLaterAfter].map(esc));
  }
  if (!entries.length) return "";
  return `<h4>Freeze movement for the same matchup</h4>
    <p>Earlier and later compare the new freeze minute with the old one. The checkpoint is the previous board commit. <strong>Through checkpoint</strong> includes later freezes up to and including that commit’s UTC minute.</p>
    ${table(["File week", "Change", "Earlier", "Later · Through checkpoint", "Later · After checkpoint"], entries, "Freeze movement for the same matchup")}
    <p>These rows break down the freeze changes above. Check the live log for any revised freeze at or before the checkpoint. A recorded minute cannot establish when a forecast became available.</p>`;
}

function archiveKickoffPanel(rows) {
  if (!rows?.length) return "";
  const entries = rows.map(r => [r.week, r.records, r.unchanged, r.edited, r.earlierOnly, r.laterOnly, r.neither].map(esc));
  return `<details><summary>Forecasts across kickoff</summary>
    <p>The earlier board commit was before kickoff and the later one was at or after it. Counts include original records in both snapshots with the same file, key, event, ordered teams and kickoff. A game can have multiple records.</p>
    <p>Unchanged means the three probabilities and pregame freeze minute matched. Edited means at least one differed. Earlier only, later only and neither tell you which snapshots had a complete pregame forecast.</p>
    ${table(["File week", "Records", "Unchanged", "Edited", "Earlier only", "Later only", "Neither"], entries, "Forecasts across kickoff by file week")}
    <p>These snapshots cannot establish publication time, when an edit occurred or whether a record qualifies for grading.</p></details>`;
}

function archiveForecastPanel(rows) {
  if (!rows?.length) return "";
  const timed = rows.some((r) => r.bothBefore !== undefined);
  const timing = (before, crossed, after) => {
    if (before === undefined) return "Unavailable";
    return `Both before · ${esc(before)}<br>Crossed kickoff · ${esc(crossed)}<br>Both at or after · ${esc(after)}`;
  };
  const changes = [];
  for (const r of rows) {
    if (r.addedBefore === undefined) continue;
    if (r.added || r.addedAfterStart)
      changes.push([esc(r.week), "Added", timing(r.addedBefore, r.addedCrossedKickoff, r.addedAfterStart)]);
    if (r.lost)
      changes.push([esc(r.week), "Lost", timing(r.lostBefore, r.lostCrossedKickoff, r.lostAtOrAfter)]);
  }
  const attention = rows.some((r) =>
    r.lost || r.addedAfterStart || r.addedCrossedKickoff || r.revised || r.retimed || r.retimedAndRevised || r.differentMatchup);
  const cells = rows.map((r) => [
    esc(r.week),
    `Added · ${esc(r.added)}<br>Late additions · ${esc(r.addedAfterStart)}<br>Lost · ${esc(r.lost)}`,
    `Probabilities only · ${esc(r.revised)}<br>Freeze time only · ${esc(r.retimed)}<br>Both · ${esc(r.retimedAndRevised)}`,
    ...(timed ? [timing(r.bothBefore, r.crossedKickoff, r.bothAtOrAfter)] : []),
    esc(r.differentMatchup),
  ]);
  return `<details${attention ? " open" : ""}><summary>Archive forecast changes since the previous board</summary>
    ${attention ? '<p class="warning">Compare the archive revisions and live log before interpreting retrospective performance.</p>' : ""}
    ${table(["File week", "Forecast records", "Same matchup", ...(timed ? ["Same matchup by commit time"] : []), "Different matchup"], cells, "Changes to original archive forecasts")}
    ${forecastEditTiming(rows)}
    ${forecastFreezeMoves(rows)}
    ${forecastKickoffChanges(rows)}
    ${changes.length ? `<h4>Additions and losses by commit time</h4>
      <p>This table groups all additions, including late additions, by the new record’s kickoff. It groups losses by the earlier record’s kickoff. When an addition crosses kickoff, check for independent evidence that the forecast existed before the game.</p>
      ${table(["File week", "Change", "Board commits relative to kickoff"], changes, "Additions and losses by commit time")}` : ""}
    ${timed ? "<p>Timing counts describe the same records using the two board commit times. Crossed kickoff means the earlier commit preceded kickoff and the later one was at or after kickoff. Do not add these counts to the change totals.</p>" : ""}
    <p>Each record needs a pregame freeze time and all three probabilities. A final score is optional. A new file or game key can appear as a loss and an addition.</p>
    <p>Late additions are counted separately when the earlier board commit was already at or past kickoff. These two snapshots cannot establish when a forecast first existed.</p>
    <p>Changes to the event ID, team order or kickoff take precedence over probability and freeze changes. Counts do not change grades or the original prospective sample.</p></details>`;
}

function sameMinutePanel(changes) {
  if (!changes) return "";
  const entries = (rows, label) => rows.map(({ id, away, home, time }) => [
    label,
    id === null ? "ID unavailable" : eventList([id]),
    schedulePair(away, home),
    time === null ? "Kickoff unavailable" : bookUTC(time),
  ]);
  return `<details open><summary>Different schedules at the same timestamp</summary>
    <p class="warning">Both boards show ${bookUTC(d.generated)}. Check the differing rows against the weekly schedule before relying on a matchup.</p>
    <p>The full schedules differ by ${changes.previous.length} previous and ${changes.current.length} current rows, including games without kickoff times. A rescheduled game can appear twice. Verify cancellations or replacements separately.</p>
    ${table(["Board", "Event ID", "Away vs home", "Kickoff"], [
      ...entries(changes.previous, "Previous"), ...entries(changes.current, "Current"),
    ], "Schedule differences at the same board time")}</details>`;
}

function missingPreviousPanel(rows) {
  if (!rows?.length) return "";
  const built = preciseInstant(data.built);
  const entries = rows.map(({ id, times }) => [
    eventList([id]),
    times.map(bookUTC).join("<br>"),
    preciseInstant(times.at(-1)) <= built ? "Elapsed" : "Upcoming",
  ]);
  return `<details><summary>Previous board IDs absent from both schedules · ${rows.length}</summary>
    <p>These IDs appeared on the earlier board and are missing from the current board and all indexed weeks. Check for a new ID or a schedule change. The latest listed time sets the status at build time. A missing ID cannot confirm a cancellation or a result.</p>
    ${table(["Earlier ID", "Earlier kickoff times", "At build"], entries, "Earlier starts missing from both schedules")}</details>`;
}

function untimedPreviousPanel(rows) {
  if (!rows?.length) return "";
  const built = preciseInstant(data.built);
  const entries = rows.map(({ id, times, board, week }) => [
    eventList([id]),
    [board && "Board", week !== null && "Week " + esc(week)].filter(Boolean).join(" and "),
    times.map(bookUTC).join("<br>"),
    preciseInstant(times.at(-1)) <= built ? "Elapsed" : "Upcoming",
  ]);
  return `<details open><summary>Previous board IDs now without kickoff times · ${rows.length}</summary>
    <p class="warning">These IDs are still listed, but neither current schedule gives a kickoff. Check for a rescheduled game before using the earlier time.</p>
    <p>Elapsed and upcoming refer to the latest earlier kickoff at build time. These times cannot confirm a start or a result.</p>
    ${table(["Event ID", "Still listed in", "Earlier kickoff times", "Earlier status"], entries, "Earlier starts with no current kickoff")}</details>`;
}

function recentBoardPanel(rows, untimed = false) {
  if (!rows?.length) return "";
  const built = preciseInstant(data.built);
  const missing = untimed ? "kickoff times" : "listings";
  const status = untimed
    ? "the weekly files listed these IDs without kickoff times"
    : "these board IDs had no weekly listing";
  let due = 0;
  const entries = rows.map(({ id, times, week }) => {
    const deadline = preciseInstant(times.at(-1), 6);
    const ready = deadline <= built;
    if (ready) due++;
    return [
      eventList([id]),
      ...(untimed ? ["Week " + esc(week)] : []),
      times.map(bookUTC).join("<br>"),
      (ready ? "Due since " : "Check from ") + bookUTC(deadline),
    ];
  });
  const headers = ["Board ID", ...(untimed ? ["Weekly file"] : []), "Board kickoff times", "Schedule check"];
  return `<details><summary>Board starts without weekly ${missing} in past 24h · ${rows.length} ${rows.length === 1 ? "ID" : "IDs"} · ${due} due</summary>
    <p>At ${bookUTC(data.built)}, ${status}. Recheck the schedule six hours after the latest board time. A board time cannot confirm that a game took place. These IDs stay outside the weekly results.</p>
    ${table(headers, entries, "Recent board starts without weekly " + missing)}</details>`;
}

function archiveSchedulePanel(rows) {
  if (!rows?.length) return "";
  const built = preciseInstant(data.built);
  let missing = 0, due = 0;
  const entries = rows.map(({ id, time, week, archiveWeek }) => {
    const deadline = preciseInstant(time, 6);
    const ready = deadline <= built;
    if (ready) due++;
    if (week === null) missing++;
    return [
      eventList([id]),
      (archiveWeek === null ? "File week uncertain" : "File week " + esc(archiveWeek)) + "<br>" + bookUTC(time),
      week === null ? "No listing" : "Week " + esc(week) + " · Kickoff missing",
      (ready ? "Due since " : "Check from ") + bookUTC(deadline),
    ];
  });
  return `<details${due ? " open" : ""}><summary>Archive scores without weekly starts · ${missing} missing listings · ${rows.length - missing} untimed · ${due} due</summary>
    <p class="warning">These original archive records have scores but lack a timed weekly listing. Check the event ID and kickoff in the weekly source. The archive alone cannot verify a result.</p>
    <p>Checks are due six hours after the archived kickoff. Status is fixed at build time. A game may also appear in a board or frozen forecast alert.</p>
    ${table(["Event ID", "Archive kickoff", "Weekly schedule", "Schedule check"], entries, "Archive scores without a timed weekly listing")}</details>`;
}

function archiveStartDifference(row) {
  if (!row.codesDiffer) return "Kickoff differs";
  return preciseInstant(row.time) === preciseInstant(row.archiveTime)
    ? "Team codes or order differ"
    : "Kickoff and ordered team codes differ";
}

function archiveStartPanel(rows) {
  if (!rows?.length) return "";
  const entries = rows.map((row) => [
    eventList([row.id]) + "<br>" + archiveStartDifference(row),
    (row.archiveWeek === null ? "File week uncertain" : "File week " + esc(row.archiveWeek)) + "<br>" + bookUTC(row.archiveTime),
    "Week " + esc(row.week) + "<br>" + bookUTC(row.time),
    preciseInstant(row.time) > preciseInstant(data.built) ? "Upcoming" : "First six hours",
  ]);
  return `<details open><summary>Archive score identity conflicts · ${rows.length}</summary>
    <p class="warning">The archive has a score under the same ID, but the kickoff, teams or team order differ. Verify the listing before using a forecast. No result is confirmed.</p>
    <p>Status is fixed at build time. Check the regular results review once a weekly final arrives or six hours pass after the weekly kickoff.</p>
    ${table(["Event ID", "Archive kickoff", "Weekly kickoff", "At build"], entries, "Weekly starts conflicting with archive scores")}</details>`;
}

function resultSummary(a) {
  const finals = d.evaluation.finals;
  const reasons = new Map();
  for (const row of a.gaps)
    reasons.set(row.reason, (reasons.get(row.reason) || 0) + 1);
  return `<h3>Weekly results across the season</h3>
  ${recentResults()}
  ${archiveSchedulePanel(a.archiveScheduleGaps)}
  ${archiveStartPanel(a.archiveStartConflicts)}
  ${recentBoardPanel(a.recentBoardOnly)}
  ${recentBoardPanel(a.recentBoardUntimed, true)}
  <p id="nextScoreCheck" tabindex="-1"></p>
  <details id="weeklyScorePlan" hidden><summary></summary>
    <p>These checks fall six hours after scheduled kickoff. They include all timed weekly games without a weekly final, even outside the frozen sample. Times follow your device clock. File ages assume no updates. Check a newer review for schedule changes and results.</p>
    <ol></ol>
  </details>
  <details id="earlyScoreChecks" hidden><summary></summary>
  <p>These games have no weekly score in this file. The device clock places them between scheduled kickoff and the six-hour check. Choose <strong>Next check</strong> to see games due at the earliest check time. The selection advances as each deadline passes. Check a newer review at the listed time. Archive evidence alone cannot confirm a final.</p>
  ${scoreFilters("earlyScore")}
  <ol></ol></details>
  <button type="button" id="movedReminder" aria-controls="scoreChecks" hidden></button>
  <details id="scoreChecks" hidden><summary></summary>
  <p>These weekly games had no score in this file. According to this device’s clock, each game reached six hours past scheduled kickoff after this review was built. Check a newer snapshot for schedule changes or results. Archive evidence, overdue counts and grades stay fixed at build time.</p>
  ${scoreFilters("score")}
  <ol></ol></details>
  <p>${finals ? `${a.verified} of ${finals} weekly finals verified against the archive · ${finals - a.verified} unverified.` : "No finals reported in the weekly files."} Verification checks the matchup, kickoff and score. Verified finals include ties and games without eligible forecasts.</p>
  <p>At build time, ${a.overdue} additional weekly games had no reported score six hours or more after kickoff. ${a.oldestPending ? "Earliest outstanding start · " + stamp(a.oldestPending) + ". " : ""}Missing results can reflect delays or postponements. They never count as losses.</p>
  ${a.gaps.some(scoredArchiveMismatch) ? `<p class="warning">An archive score shares an event ID with a different kickoff or team listing. Choose <strong>${scoredMismatchLabel}</strong> under Archive status below. These games remain unverified.</p>` : ""}
  ${overdueWeeks(a)}
  ${missingArchiveFinals(a.gaps)}
  ${
    a.gaps.length
      ? `<details id="resultGaps"><summary>Review ${a.gaps.length} unverified finals and overdue games</summary>
    <p>Newest starts first, in Eastern time. Games absent from the weekly schedule are outside this list. Check Performance for frozen games without a weekly listing.</p>
    <p>Archive status checks the weekly matchup independently. A recorded score can still disagree with the weekly file.</p>
    ${a.gaps.some(archiveWeekLabel) ? "<p>No entry means the event ID was absent across all supplied archive files. Week file status refers to the same numbered week in this review. A reconstructed week file contains only reconstructed entries. Uncertain means the schedules could not be aligned reliably. File availability alone cannot verify a result.</p>" : ""}
    ${d.forward ? '<div id="gapFrozenControls"></div>' : ""}
    ${(a.overdue && a.pendingForecasts) || a.unverifiedForecasts ? '<div id="gapForecastControls"></div>' : ""}
    ${gapEvidenceFilter(a.gaps)}
    ${weeklyAdditionFilter(a)}
    ${gapTimingFilter(a)}
    <label>Result file age<select id="gapAge" aria-describedby="gapAgeHelp">${options(["", "recent", "old"].map((key) => [key, startAgeLabels[key]]))}</select></label>
    <p id="gapAgeHelp">Counts include all games in this list. Age tracks the weekly update against the device clock, starting at review time. A recent file can still predate kickoff. Results stay fixed until a new review.</p>
    <label>Week<select id="gapWeek">${options([["", "All weeks"], ...[...new Set(a.gaps.map((r) => r.week))].sort((x, y) => x - y).map((w) => [w, "Week " + w])])}</select></label>
    ${gapKeyFilter(a.gaps)}
    ${archiveFilter("gapArchive", a.gaps)}
    <label>Reason<select id="gapReason">${options([["", "All reasons"], ...Array.from(reasons, ([r, n]) => [r, r + " (" + n + ")"])])}</select></label>
    <label>Find a team code, mapped name or event ID<input type="search" id="gapTeam" aria-describedby="gapSearchHelp"></label>
    <p id="gapSearchHelp">Enter Event followed by a space and the full ID to find a gap or check the weekly status at build time. If filters hide the event, choose Show this event to clear only those filters.</p>
    <button type="button" id="revealGap" hidden aria-controls="gapRows" aria-describedby="gapStatusText">Show this event</button>
    <button type="button" id="clearGaps" aria-controls="gapRows" aria-describedby="gapStatusText">Clear result filters</button>
    <p role="status" aria-atomic="true" id="gapStatusText"><span id="gapCount">${a.gaps.length} of ${a.gaps.length} games</span> · <span id="gapActive">No active filters</span><span id="gapRange"></span><span id="gapLookup"></span></p>
    <label id="gapPages" hidden>Result range<select id="gapPage" aria-controls="gapRows" aria-describedby="gapStatusText"></select></label>
    <div id="gapRows"></div>
    ${recentReturnButton("gap")}
    <button type="button" id="returnScoreGap" hidden>Back to score alert</button>
    <button type="button" id="returnOverdueWeek" hidden>Back to overdue scores</button>
    <button type="button" id="returnScoreRecheck" hidden>Back to weekly score rechecks</button>
    <button type="button" id="returnScoreArrival" hidden>Back to added weekly scores</button>
    <button type="button" id="returnArchiveArrival" hidden>Back to added archive scores</button>
    <button type="button" id="returnArchiveWeek" hidden>Back to missing entries</button>
    <button type="button" id="returnKeyWeek" hidden>Back to weekly files</button></details>`
      : ""
  }
  `;
}
// Keep membership fixed at build time, even when an offline review ages.
function listingRows(kind) {
  if (!d.audit.inventory || !d.weeklyV1) return [];
  const later = kind === "later";
  const end = later ? reviewTime(d.audit.end) : null;
  const rows = [];
  for (const [id, week, away, home, start, result] of d.weeklyV1) {
    if (result !== null) continue;
    if (later ? start === null : start !== null) continue;
    const kickoff = later ? reviewTime(start) : null;
    if (later && kickoff <= end) continue;
    rows.push({
      id,
      week,
      away,
      home,
      start,
      kickoff,
      check: d.notebookChecks[id],
    });
  }
  return rows.sort((a, b) => {
    const order = later ? a.kickoff - b.kickoff : a.week - b.week;
    return order || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
  });
}

function listingPanel(kind, rows, counts) {
  if (!rows.length) return "";
  const later = kind === "later";
  const title = later
    ? "Weekly games beyond seven days"
    : "Weekly games without a kickoff time";
  const dates = later ? [...new Set(rows.map((r) => day(r.start)))] : [];
  const choices = [...counts]
    .sort(([a], [b]) => a - b)
    .map(([week, n]) => [week, "Week " + week + " (" + n + ")"]);
  const ages = options(["", "recent", "old"].map((key) => [key, startAgeLabels[key]]));
  return `<details id="${kind}Starts"><summary>${title} · ${rows.length}${later ? "" : '<span id="pendingOld"></span>'}</summary>
    <p>${later ? "These weekly starts fell after the seven-day window when the review was built. Check for schedule changes before using them. Board status reflects the original snapshot. This list provides no forecasts." : "These listings span the season. They stay outside the seven-day window and overdue counts until a weekly file supplies a kickoff."} File updates are shown in ET.</p>
    <label>Week<select id="${kind}Week">${options([["", "All weeks"], ...choices])}</select></label>
    ${
      later
        ? `<div id="laterBoardControls"></div>
    <label>Kickoff date (ET)<select id="laterDate">${options([["", "All dates"], ...dates.map((s) => [s, dateText(s)])])}</select></label>
    <label>Kickoff timing on this device<select id="laterTiming" aria-describedby="entryHelp">${options([
      ["", "All starts"],
      ["upcoming", "All upcoming"],
      ["soon", "Within 7 days"],
      ["entry", "Entering 7-day window in next 24h"],
      ["later", "More than 7 days away"],
      ["passed", "Start passed"],
    ])}</select></label>
    <p id="entryHelp">Entry is seven days before kickoff. The preview shows games entering in the next 24 hours on this device. File ages at entry assume no updates. The weekly file age filter uses the current clock.</p>
    <label>Weekly file age<select id="laterFreshness">${ages}</select></label>
    ${d.forward ? '<div id="laterFrozenControls"></div>' : ""}
    <p>Age counts cover all games beyond the original window. File ages and kickoff timing update on this device.</p>`
        : `<label>Weekly file age<select id="pendingFreshness" aria-describedby="pendingAgeHelp">${ages}</select></label>
    <p id="pendingAgeHelp">Age counts cover all weekly games without a kickoff time and update on this device. An older file does not make a score overdue.</p>`
    }
    <label>Find a team or event ID<input type="search" id="${kind}Query" maxlength="60"></label>
    ${later ? '<button id="clearLater" aria-controls="laterRows">Clear later game filters</button>' : '<button id="clearPending" aria-controls="pendingRows">Clear unknown kickoff filters</button>'}
    <p role="status" id="${kind}Count" data-total="${rows.length}"></p>
    ${later ? "" : '<p id="pendingEmpty" hidden>No games match these filters.</p>'}
    <div id="${kind}Rows"></div></details>`;
}

// Keep validation and group counts local to the open review. Searches and
// clock updates must not recheck every week or reset the selected matchup.
function laterBoardGames(listings) {
  const controls = $("laterBoardControls");
  if (scheduleGroups.has(controls)) return scheduleGroups.get(controls);
  let index;
  try {
    const built = reviewTime(data.built);
    const weekly = weeklyMap(d, league, built);
    const weeks = weekCounts(d, weekly, built);
    const board = boardWindow(d, weekly, weeks, built);
    const timed = timedBoardIndex(d, weekly, built, board);
    index = laterBoardIndex(timed, weekly, weeks, board);
    if (!index) throw Error();
  } catch {
    controls.textContent = "Board coverage unavailable. Weekly listings are still shown.";
    scheduleGroups.set(controls, null);
    return null;
  }
  const counts = new Map([["Matched", 0], ["Withheld", 0], ["No upcoming entry", 0]]);
  for (const { status } of index.values()) counts.set(status, counts.get(status) + 1);
  controls.innerHTML = `<label>Board coverage in later games<select id="laterBoard" aria-describedby="laterBoardHelp">${options([
    ["", `All weekly starts (${listings.length})`],
    ...[...counts].map(([key, n]) => [key, `${key} (${n})`]),
  ])}</select></label>
  <p id="laterBoardHelp">Counts cover all later weekly starts at build time. Search by team code or exclusion reason. Matched games have the same event ID, teams in order and kickoff on the board. Withheld games show the board listing and the first failed check. No upcoming entry means the board had no future timed game with that ID.</p>`;
  scheduleGroups.set(controls, index);
  return index;
}

function laterBoardCell({ status, exclusion }) {
  if (!exclusion) return status;
  const { reason, away, home, time } = exclusion;
  return `Withheld · ${esc(reason)}<br>Board · ${schedulePair(away, home)}<br>${bookUTC(time)}`;
}

function frozenLaterGames(listings) {
  const controls = $("laterFrozenControls");
  if (!controls) return null;
  if (scheduleGroups.has(controls)) return scheduleGroups.get(controls);
  const frozen = frozenStarts(listings);
  if (!frozen) {
    controls.textContent =
      "Frozen matchup unavailable. The roster or schedule could not be validated.";
    scheduleGroups.set(controls, null);
    return null;
  }
  controls.innerHTML = `<label>Frozen matchup in later games<select id="laterFrozen" aria-describedby="laterFrozenHelp">${options(frozen.choices)}</select></label>
      <p id="laterFrozenHelp">An exact matchup shares the frozen event ID, team order and kickoff. A revised matchup shares the ID but differs in teams or kickoff. Counts cover all later games at build time.</p>`;
  if (frozen.revisions.size)
    controls.insertAdjacentHTML("beforeend", revisionHelp);
  scheduleGroups.set(controls, frozen);
  return frozen;
}

// A weekly listing can enter the window without a matching board card.
// Calculate its entry once per render, keeping sub-second precision across DST.
function entryPreviewText(start, updated, boardStatus) {
  const entry = preciseInstant(start, -7 * 24);
  if (!entry) return "";
  const when = `Enters 7-day window ${stamp(entry)} (${bookUTC(entry)})`;
  const matched = boardStatus === "Matched";
  const weekly = preciseInstant(updated, 24);
  const board = matched && preciseInstant(d.generated, 24);
  if (!weekly || (matched && !board)) return when + " · File age unavailable";
  const oldWeekly = weekly < entry;
  const oldBoard = matched && board < entry;
  const source =
    matched && oldWeekly === oldBoard
      ? "Weekly file and board"
      : oldBoard
        ? "Board"
        : "Weekly file";
  const age = oldWeekly || oldBoard ? "over" : "within";
  return `${when} · ${source} ${age} 24 hours at entry if unchanged`;
}

function filterListings(kind) {
  const later = kind === "later";
  const week = $(kind + "Week").value;
  const date = later ? $("laterDate").value : "";
  const query = $(kind + "Query")
    .value.trim()
    .toLowerCase();
  const weeks = d.audit.inventory.weeks;
  const indexes = new Map(weeks.map((file, i) => [file.week, i]));
  const exactId = exactEventId(query);
  const listings = listingRows(kind);
  const board = later ? laterBoardGames(listings) : null;
  const selectedBoard = board && $("laterBoard").value;
  const frozen = later ? frozenLaterGames(listings) : null;
  const groups = frozen?.groups;
  const selectedGroup = groups && $("laterFrozen").value;
  const rows = [];
  for (const {
    id,
    week: number,
    away,
    home,
    start,
    kickoff,
    check,
  } of listings) {
    const entry = board?.get(id);
    if (selectedBoard && entry.status !== selectedBoard) continue;
    if (selectedGroup && groups.get(id) !== selectedGroup) continue;
    if ((week && String(number) !== week) || (date && day(start) !== date))
      continue;
    const revision = frozen?.revisions.get(id);
    const terms = [
      id,
      away,
      home,
      ...(check.pair || []),
      entry?.exclusion?.reason,
      entry?.exclusion?.away,
      entry?.exclusion?.home,
      ...revisionTerms(revision),
    ];
    if (
      exactId
        ? id.toLowerCase() !== exactId
        : !terms.some((value) =>
            String(value || "")
              .toLowerCase()
              .includes(query),
          )
    )
      continue;
    const i = indexes.get(number);
    rows.push([
      number,
      ...(later
        ? [
            (entry?.exclusion ? exactKickoff(start) : stamp(start)) +
              `<span class="warning" data-later-start="${kickoff}" data-start-week="${number}" data-entry-text="${esc(entryPreviewText(start, weeks[i].updated, entry?.status))}"></span>` +
              (canCompareListing(check, start)
                ? `<br><button aria-haspopup="dialog" data-history-event="${esc(id)}" aria-label="Compare histories for ${check.pair.map(name).join(" vs ")} · ${stamp(start)}">Compare histories</button>`
                : ""),
          ]
        : []),
      esc(id),
      ...(entry ? [laterBoardCell(entry)] : []),
      ...(groups
        ? [startGroups[groups.get(id)] + revisionLabel(id, revision)]
        : []),
      esc(away || "?") + " vs " + esc(home || "?"),
      check.pair ? check.pair.map(name).join(" vs ") : esc(check.reason),
      stamp(weeks[i].updated) + `<br><span data-file-age="${i}"></span>`,
    ]);
  }
  $(kind + "Rows").innerHTML = rows.length
    ? table(
        [
          "Week",
          ...(later ? ["Kickoff (ET)"] : []),
          "Event ID",
          ...(board ? ["Board at build"] : []),
          ...(groups ? ["Frozen sample"] : []),
          "Team codes",
          "Team mapping",
          "Weekly update",
        ],
        rows,
        later
          ? "Weekly games beyond seven days"
          : "Weekly games without a kickoff time",
      )
    : "";
  updateTimes();
}

function canCompareListing(check, start) {
  const pair = check.pair;
  return (
    check.time === start &&
    Array.isArray(pair) &&
    pair.length === 2 &&
    pair[0] !== pair[1] &&
    pair.every(
      (t) =>
        Object.hasOwn(d.teams, t) &&
        Object.hasOwn(d.history, t) &&
        Array.isArray(d.history[t]),
    )
  );
}

function weeklyHistoryListing(card) {
  if (!card?.scheduleOnly || !weeklyCoverageRow(card)) return;
  const event = weeklyMatchupEvent(card);
  if (!event || !canCompareListing(d.notebookChecks[card.id], event.start)) return;
  return {
    id: card.id,
    week: event.week,
    start: event.start,
    check: d.notebookChecks[card.id],
  };
}

function compareListing(button) {
  const weeklyId = button.dataset.weeklyHistory;
  const fromCard = weeklyId !== undefined;
  if (fromCard && (page !== "Board" || selected !== weeklyId)) return;
  const game = fromCard
    ? weeklyHistoryListing(d.weeklyListings?.find((g) => g.id === weeklyId))
    : listingRows("later").find((r) => r.id === button.dataset.historyEvent);
  if (!game || !canCompareListing(game.check, game.start)) return;
  const {
    id,
    week,
    start,
    kickoff,
    check: { pair },
  } = game;
  const [first, second] = pair;
  const index = d.audit.inventory.weeks.findIndex((r) => r.week === week);
  const cutoff = day(data.built);
  const dialog = document.createElement("dialog");
  dialog.id = "listingHistory";
  dialog.setAttribute("aria-labelledby", "historyTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="historyTitle">${name(first)} vs ${name(second)}</h2>
    <button id="closeHistory" autofocus>Close</button></div>
    <small>Week ${week} · ${stamp(start)} · Event ${esc(id)}</small>
    ${fromCard
      ? `<p class="warning" role="status" data-timing="${esc(id)}"></p>
        ${idOverlapWarning(d.audit.idOverlaps?.find((group) => group.weekly.includes(id)))}`
      : `<span class="warning" data-later-start="${kickoff}"></span>`}
    <p>Weekly file updated ${stamp(d.audit.inventory.weeks[index].updated)} · <span data-file-age="${index}"></span></p>
    <p>Verified history as of ${stamp(data.built)}. Coverage can be incomplete. Past results do not predict this matchup.</p>
    ${fromCard ? "" : adjacentStarts(id, first, second)}
    ${meetingHistory(first, second, cutoff)}
    ${commonOpponentHistory(first, second, cutoff)}
    <label>Games per team<select id="historySample">${options([
      ["5", "Last 5"],
      ["10", "Last 10"],
      ["season", "Full season"],
    ])}</select></label>
    <div id="historyLogs"></div>`;
  document.body.append(dialog);
  const sample = $("historySample");
  function show() {
    const size = sample.value === "season" ? Infinity : Number(sample.value);
    $("historyLogs").innerHTML = pair
      .map((t) => `<div>${logs(t, size, cutoff)}</div>`)
      .join("");
  }
  sample.addEventListener("change", show);
  show();
  showReview(dialog, button);
}
function showReview(dialog, button) {
  dialog
    .querySelector("button[autofocus]")
    .addEventListener("click", (event) => {
      // Closing evidence must not reach the navigation handler and save a draft.
      event.stopPropagation();
      dialog.close();
    });
  dialog.addEventListener(
    "close",
    () => {
      dialog.remove();
      const hidden = button.closest("#laterRows tr[hidden]");
      // A due-time filter may have replaced the row while the dialog was open.
      if (button.dataset.earlyEvent && !button.isConnected)
        (earlyTrigger(button.dataset.earlyEvent) || $("auditFilter"))?.focus();
      else if (button.dataset.scoreRevision)
        focusReminder(button.dataset.scoreRevision);
      else if (
        button.hasAttribute("data-recheck-week") &&
        button.closest("li[hidden]")
      )
        focusRecheck(button);
      else if (hidden) $(hidden.dataset.hiddenBy).focus();
      else if (button.closest("#bookRows tr[hidden]") && $("bookRefresh"))
        $("bookRefresh").focus();
      else if (button.closest("#scheduleStarts tr[hidden]"))
        startFilterFocus();
      else button.focus({ preventScroll: true });
    },
    { once: true },
  );
  updateTimes();
  dialog.showModal();
}

function openListings(
  kind,
  week,
  { query = "", timing = "", freshness = "" } = {},
) {
  $(kind + "Starts").open = true;
  $(kind + "Week").value = week;
  $(kind + "Query").value = query;
  $(kind + "Freshness").value = freshness;
  if (kind === "later") {
    $("laterDate").value = "";
    $("laterTiming").value = timing;
    if ($("laterBoard")) $("laterBoard").value = "";
    if ($("laterFrozen")) $("laterFrozen").value = "";
  }
  filterListings(kind);
  $(kind + (timing ? "Timing" : week ? "Week" : "Query")).focus();
}

function duplicateScheduleReview(rows) {
  if (rows === null)
    return '<p class="warning">Duplicate schedule comparison unavailable. Check archive filenames and week headers.</p>';
  if (!rows?.length) return "";
  const count = rows.reduce((total, row) => total + row.entries.length, 0);
  return `<details id="duplicateSchedules"><summary>Compare duplicate archive entries · IDs ${rows.length} · Entries ${count}</summary>
    <p>Each row compares one archive entry with the weekly listing for the same ID. Entries can repeat within a week. All remain excluded even when the team order and kickoff match. Entry numbers indicate display order only.</p>
    ${duplicateScheduleTable(rows)}
  </details>`;
}

function duplicateScheduleTable(rows) {
  const kickoff = (game) => {
    try {
      return reviewTime(game.time);
    } catch {
      return null;
    }
  };
  const schedule = (game, instant) =>
    `Week ${esc(game.week)} · ${schedulePair(game.away, game.home)}<br>${instant === null ? "Kickoff unavailable" : exactKickoff(game.time)}`;
  const body = rows.flatMap(({ id, weekly, entries }) =>
    entries.map((entry, i) => {
      const teams =
        unresolvedTeams(weekly.away, weekly.home) ||
        unresolvedTeams(entry.away, entry.home)
          ? "Team identity unresolved"
          : teamDifferences(weekly, entry).join(" · ") || "Team order matches";
      let timing = "Kickoff comparison unavailable";
      const start = kickoff(weekly);
      const archived = kickoff(entry);
      if (start !== null && archived !== null) {
        const delta = archived - start;
        timing =
          delta === 0
            ? "Kickoff matches"
            : delta < 0
              ? "Archive kickoff earlier"
              : "Archive kickoff later";
      }
      return [
        esc(id) + "<br>Entry " + (i + 1) + " of " + entries.length,
        schedule(weekly, start),
        (entry.reconstructed ? "Reconstructed" : "Original") +
          "<br>" +
          schedule(entry, archived),
        teams + "<br>" + timing,
      ];
    }),
  );
  return table(
    ["Event ID", "Weekly listing", "Archive entry", "Schedule comparison"],
    body,
    "Duplicate archive schedules by event ID",
  );
}

function archiveWeekReview(a) {
  const rows = a.archiveWeekDifferences;
  if (rows === null)
    return '<p class="warning">Archive week comparison unavailable. Check archive filenames and week headers.</p>';
  if (!rows?.length) return "";
  const weeks = new Set();
  const duplicates = rows.filter((row) => row.files.length > 1).length;
  const body = rows.map((row) => {
    weeks.add(row.week);
    const entries = row.files.map((file) => {
      weeks.add(file.week);
      const source = file.reconstructed ? "Reconstructed" : "Original";
      const detail =
        file.gameWeek === file.week
          ? ""
          : file.gameWeek === null
            ? " · Game week unavailable"
            : " · Game says week " + esc(file.gameWeek);
      return "Week " + esc(file.week) + " · " + source + detail;
    });
    return [
      esc(row.id),
      esc(row.week),
      entries.join("<br>"),
      entries.length > 1 ? "Duplicate ID · Ambiguous" : "Single entry",
    ];
  });
  const counts = new Map();
  for (const gap of a.gaps) {
    if (
      weeks.has(gap.week) &&
      archiveWeekLabel(gap) === "Week mapping uncertain"
    )
      counts.set(gap.week, (counts.get(gap.week) || 0) + 1);
  }
  const links = [...counts]
    .sort(([a], [b]) => a - b)
    .map(
      ([week, n]) =>
        `<button data-uncertain-week="${esc(week)}">Week ${esc(week)} · Review uncertain gaps (${n})</button>`,
    );
  return `<details id="archiveWeekReview"><summary>Archive week differences · Event IDs ${rows.length} · Duplicate IDs ${duplicates}</summary>
    <p>Each weekly ID below appears in at least one differently numbered archive file. All occurrences are shown. Duplicate IDs remain excluded. Week numbers alone cannot establish a reschedule or change a grade.</p>
    ${table(["Event ID", "Weekly listing week", "Archive files", "Identity"], body, "Weekly listings and archive file weeks")}
    ${links.length ? "<p>Other IDs missing from the archive have uncertain week mappings in these weeks.</p>" + links.join(" ") : ""}
  </details>`;
}

function weekInventory(inventory, laterCounts, resultGaps) {
  if (!inventory) return "";
  const { weeks, gaps, unlisted, lastStart, nextStart, pendingRounds } = inventory;
  // Count affected games, not individual keys. These are a subset of
  // unverified finals and overdue starts, never additional results.
  const missingByWeek = new Map();
  let affected = 0;
  for (const gap of resultGaps) {
    if (!matchesGapKeys(gap, "missing")) continue;
    missingByWeek.set(gap.week, (missingByWeek.get(gap.week) || 0) + 1);
    affected++;
  }
  const games = (n) => n + (n === 1 ? " game" : " games");
  return `<h3>Weekly schedule files</h3>
    <p id="weekRange">At build time · ${nextStart ? "Next listed start " + stamp(nextStart) : "No later timed start listed"} · ${lastStart ? "Latest listed start " + stamp(lastStart) : "No confirmed start times"}. The index can omit games or entire weeks.</p>
    ${pendingRounds?.length ? `<p>NFL playoff weeks awaiting listings · ${pendingRounds.map(esc).join(", ")}. These files have no games yet. Refresh after matchups are announced.</p>` : ""}
    ${unlisted.length ? `<p class="warning">Files outside the season index · ${unlisted.map((n) => esc(n) + ".json").join(", ")}. Their contents are excluded from schedules and grading.</p>` : ""}
    ${gaps.length ? `<p class="warning">Week numbers with no index entry or file · ${gaps.map(esc).join(", ")}. A numbering gap alone cannot establish whether games were scheduled.</p>` : ""}
    <div id="nextOlder" hidden>
      <strong>Next kickoffs from weekly files over 24 hours old</strong>
      <p id="nextOlderWindow" hidden></p>
      <p id="nextOlderLater" hidden></p>
    </div>
    ${refreshPlan()}
    <details id="weekInventory"><summary>Review ${weeks.length} indexed weekly files${pendingRounds?.length ? " with games" : ""}<span id="olderUpcoming"></span>${affected ? " · " + games(affected) + " with missing team keys" : ""}</summary>
    <p>Each game counts once under verified, unverified final or no score. Overdue games are part of the no-score count. File age updates on this device. Upcoming counts use the clock on this device and exclude unknown or elapsed kickoffs. For files over 24 hours old, choose a count to review those games in their original window.</p>
    ${affected ? "<p>In the Review column, choose <strong>Missing team keys</strong> to see just those result gaps. Each affected game counts once in the week’s review total, even if both keys are missing.</p>" : ""}
    ${table(
      [
        "Week",
        "File updated",
        "Latest start",
        "Games",
        "Verified",
        "Unverified finals",
        "No score",
        "Review",
      ],
      weeks.map((r, i) => {
        const count = r.unverified + r.overdue;
        const missing = missingByWeek.get(r.week);
        const week = esc(r.week);
        return [
          esc(r.week),
          stamp(r.updated) +
            `<br><span data-file-age="${i}"></span>
          <button hidden data-older-window="${esc(r.week)}" aria-controls="scheduleStarts"></button>
          <button hidden data-older-later="${esc(r.week)}" aria-controls="laterStarts"></button>`,
          (r.lastStart ? stamp(r.lastStart) : "Unknown") +
            (r.undated
              ? `<br><button data-pending-week="${r.week}" aria-label="Time unknown · ${r.undated} · Review week ${r.week}">Time unknown · ${r.undated}</button>`
              : "") +
            (laterCounts.has(r.week)
              ? `<br><button data-later-week="${r.week}" aria-label="Beyond 7 days · ${laterCounts.get(r.week)} · Review week ${r.week}">Beyond 7 days · ${laterCounts.get(r.week)}</button>`
              : ""),
          esc(r.games),
          esc(r.verified),
          esc(r.unverified),
          esc(r.missing) +
            (r.overdue
              ? `<br><span class="warning">Overdue · ${esc(r.overdue)}</span>`
              : ""),
          count
            ? `<button data-review-week="${week}" aria-label="Review ${esc(count)} results for week ${week}">Review ${esc(count)}</button>` +
              (missing
                ? `<button type="button" id="keyWeek${week}" data-key-week="${week}" aria-controls="resultGaps" aria-label="Missing team keys · ${games(missing)} in week ${week}">Missing team keys · ${missing}</button>`
                : "")
            : "—",
        ];
      }),
      "Weekly file coverage and results",
    )}</details>`;
}

// The board can exclude an entry even when its weekly kickoff is unknown,
// already past or outside the seven-day window.
function excludedEntries() {
  const rows = d.audit?.excludedBoard;
  if (!football || !Array.isArray(rows) || rows.length !== d.conflicts)
    return [];
  return rows;
}

const excludedTimingLabels = {
  "": "All exclusions",
  upcoming: "Upcoming",
  next: "Next excluded kickoff",
  day: "Next 24 hours",
  passed: "Kickoff reached",
};

function excludedBoardPanel() {
  const rows = excludedEntries();
  if (!rows.length) return "";
  let games, weeks;
  try {
    const built = reviewTime(data.built);
    games = weeklyMap(d, league, built);
    weeks = weekCounts(d, games, built);
  } catch {
    games = null;
  }
  function weeklyCell(id) {
    if (!games) return "Weekly status unavailable";
    const game = games.get(id);
    if (!game) return "No weekly listing";
    const updated = weeks.get(game.week)?.updatedText;
    return `Week ${game.week} · ${schedulePair(game.away, game.home)}<br>
      ${exactKickoff(game.start)}${updated ? "<br>Updated " + stamp(updated) : ""}`;
  }
  return `<p id="excludedNext" role="status"></p>
    <details id="excludedBoard"><summary>Excluded board games · ${rows.length}</summary>
    <p>Matchups left out these games scheduled after the build. Compare the board with the weekly listing for the same event ID, away team first. The reason shows the first failed check. This list can overlap seven-day coverage.</p>
    <div class="startFilters">
      <label>Board team code, event ID or reason<input type="search" id="excludedQuery"></label>
      <label>Excluded board kickoff<select id="excludedTiming" aria-describedby="excludedNext">${options(Object.entries(excludedTimingLabels))}</select></label>
      <button id="clearExcluded">Clear filters</button>
    </div>
    <p>Timing counts use all excluded board times before search. They update with the device clock. A weekly listing can have a different kickoff or none at all.</p>
    <p id="excludedCount" role="status">${rows.length} of ${rows.length} exclusions shown</p>
    ${table(
      ["Event ID", "Reason", "Board at build", "Weekly schedule"],
      rows.map((row) => [
        "Event " + esc(row.id),
        esc(row.reason),
        schedulePair(row.away, row.home) + "<br>" + exactKickoff(row.time),
        weeklyCell(row.id),
      ]),
      "Excluded football board games",
    )}</details>`;
}

function filterExcluded(now = reviewClock()) {
  const q = $("excludedQuery").value.trim().toLowerCase();
  const exact = exactEventId(q);
  const rows = excludedEntries();
  const { first, groups } = kickoffGroups(rows, now);
  const selectedRows = updateKickoffOptions($("excludedTiming"), excludedTimingLabels, groups);
  const age = first && stale(d.generated, 24, first) ? "over" : "at most";
  setTiming(
    $("excludedNext"),
    first
      ? `Next excluded board kickoff · ${stamp(first)} (${bookUTC(first)}) · ${groups.next.size} at that time · ${groups.day.size} in the next 24 hours. The board would be ${age} 24 hours old at that kickoff without an update.`
      : "No upcoming excluded board kickoffs remain in this review.",
  );
  let count = 0;
  document.querySelectorAll("#excludedBoard tbody tr").forEach((tr, i) => {
    const { id, away, home, reason } = rows[i];
    const matches = exact
      ? id.toLowerCase() === exact
      : [id, away, home, reason].some((term) =>
          (term || "").toLowerCase().includes(q),
        );
    const hide = !matches || Boolean(selectedRows && !selectedRows.has(i));
    if (tr.hidden !== hide) tr.hidden = hide;
    if (!hide) count++;
  });
  setTiming($("excludedCount"), `${count} of ${rows.length} exclusions shown`);
}

function showExcluded(query) {
  if (page !== "Health") {
    page = "Health";
    configure();
  }
  $("excludedBoard").open = true;
  $("excludedQuery").value = query;
  $("excludedTiming").value = "";
  filterExcluded();
  $("excludedQuery").focus();
}

// These groups come only from the current build. They identify schedule
// similarities, never a join key for results, forecasts or notebook entries.
function eventList(ids) {
  return ids.map((id) => "Event " + esc(id)).join(", ");
}

function archiveStartWarning(game, compact = false) {
  if (!football) return "";
  const sameId = (row) => row.id === game.id;
  const conflict = d.audit?.archiveStartConflicts?.find(sameId);
  const time = conflict?.archiveTime ?? d.audit?.archiveScheduleGaps?.find(sameId)?.time;
  if (!time) return "";
  if (compact) return '<span class="warning">Check archive score</span>';
  const issue = conflict ? archiveStartDifference(conflict) : "There is no timed weekly listing";
  return `<p class="warning">Archive score under this ID for a kickoff at ${bookUTC(time)}. ${issue}. Verify the event before using a forecast. No result is confirmed.</p>`;
}

function idOverlapWarning(group) {
  if (!group) return "";
  return `<p class="warning idOverlapWarning">Same team codes and kickoff under different event IDs. Verify the listing before using it.<br>
    Board only · ${eventList(group.board)}<br>Weekly · ${eventList(group.weekly)}</p>`;
}

function idOverlapPanel() {
  const groups = d.audit?.idOverlaps;
  if (!groups?.length) return "";
  const weeks = new Map(d.weeklyV1.map(([id, week]) => [id, week]));
  const updates = new Map(d.audit.inventory.weeks.map((w) => [w.week, w.updated]));
  function weekly(id) {
    const week = weeks.get(id);
    return `Event ${esc(id)} · Week ${esc(week)}<br>Updated ${reviewUTC(updates.get(week))}`;
  }
  return `<details id="idOverlaps">
    <summary class="warning">Possible duplicate listings · ${groups.length}</summary>
    <p>Each group shares the same team codes in the same order and the same kickoff. Check the source files before counting separate games. Coverage, grades and notes stay separate by ID.</p>
    <p>Includes later kickoffs and weekly listings unavailable in Matchups. Board updated ${reviewUTC(d.generated)}.</p>
    ${table(
      ["Teams and kickoff", "Board only", "Weekly schedule"],
      groups.map((group) => [
        schedulePair(group.away, group.home) + "<br>" + exactKickoff(group.time),
        eventList(group.board),
        group.weekly.map(weekly).join("<br>"),
      ]),
      "Different event IDs with the same teams and kickoff",
    )}</details>`;
}

function scheduleSummary() {
  const a = d.audit;
  if (!a) return "";
  const gaps = a.absent + a.withheld;
  const later = listingRows("later");
  const laterCounts = new Map();
  for (const { week } of later)
    laterCounts.set(week, (laterCounts.get(week) || 0) + 1);
  const pendingCounts = new Map(
    a.inventory?.weeks.filter((r) => r.undated).map((r) => [r.week, r.undated]),
  );
  return `<section><h3>Seven-day coverage at build time</h3>
  <p>From ${stamp(data.built)} through ${stamp(a.end)}. Only games with scheduled starts in that window count.</p>
  <div class="finding">${a.expected ? `${a.matched} of ${a.expected} weekly games matched to the board` : "No weekly games available for comparison"} · ${a.onlyBoard} board-only games</div>
  <p>${gaps ? `${a.absent} absent from the timed board · ${a.withheld} withheld after identity or timing checks.` : a.expected ? "All indexed weekly starts in this window match the board." : "Weekly coverage cannot be established."} Board-only games have a single schedule source. The files may omit games entirely.</p>
  ${d.weeklyListings?.length ? "<p>Matchups also lists weekly games with two identified teams and no board entry. These schedule-only listings stay outside the board match count.</p>" : ""}
  ${a.hidden ? `<p class="warning">${a.hidden} of ${a.expected} weekly starts unavailable in Matchups. Review the first failed check for each start below.</p>` : ""}
  ${sameMinutePanel(a.sameMinuteChanges)}
  ${missingPreviousPanel(a.missingPreviousStarts)}
  ${untimedPreviousPanel(a.untimedPreviousStarts)}
  ${startTable(a)}
  ${weeklyRevisionPanel(a.scheduleComparison, a.gaps)}
  ${weekInventory(a.inventory, laterCounts, a.gaps)}
  ${exclusionPanel(a.newExclusions)}
  ${archiveOriginPanel(a.archiveOriginChanges)}
  ${archiveScorePanel(a.archiveScoreChanges, a.archiveArrivals)}
  ${archiveKickoffPanel(a.archiveKickoffs)}
  ${archiveForecastPanel(a.archiveForecastChanges)}
  ${archiveWeekReview(a)}
  ${duplicateScheduleReview(a.archiveDuplicates)}
  ${listingPanel("later", later, laterCounts)}
  ${listingPanel("pending", listingRows("pending"), pendingCounts)}
  ${weeklyPanel()}
  ${resultSummary(a)}
  <p>Unconfirmed start times excluded · ${a.undated} weekly entries and ${d.undatedBoard} board entries.</p></section>`;
}

function cardSource(game) {
  if (game.scheduleOnly) return "weekly";
  return game.matched ? "matched" : "board";
}

function matchupList() {
  if (page !== "Board" || !d.weeklyListings?.length) return d.games;
  return [...d.games, ...d.weeklyListings].sort((a, b) =>
    preciseInstant(a.time).localeCompare(preciseInstant(b.time)),
  );
}

// Compare actual elapsed time between weekly kickoffs, including across
// changes in Eastern offset. Do not round a partial minute up to a full one.
function kickoffSpacing(micros) {
  const minutes = Math.floor(micros / 60_000_000);
  if (!minutes) return "Less than 1 min";
  const hours = Math.floor(minutes / 60);
  return [hours && hours + " hr", minutes % 60 && minutes % 60 + " min"]
    .filter(Boolean).join(" ");
}

// A previous listing can be absent from the frozen sample and notebook.
// Check its own weekly evidence again when the reader opens the dialog.
function nearbyEvidence(match, team, id) {
  const rows = d.adjacent?.byGame[match]?.[team]?.before?.filter(([key]) => key === id);
  const check = d.notebookChecks?.[id];
  if (rows?.length !== 1 || !Array.isArray(check?.pair) ||
      !archiveLabels.has(check.archive) || d.outcomes?.[id]) return;
  const opponent = rows[0][1];
  const [away, home] = check.pair;
  if (!((away === team && home === opponent) || (home === team && away === opponent))) return;
  const start = preciseInstant(check.time);
  const built = preciseInstant(data.built);
  const anchors = d.weeklyV1.filter(([key]) => key === match);
  if (!start || start >= built || anchors.length !== 1 ||
      preciseInstant(anchors[0][4]) <= built || anchors[0][5] !== null) return;
  const link = weeklyResultEvidence(id, { away, home, start }, check);
  if (!link || (!link.gap.final && check.reason !== bookMissingReason(check.updated, start))) return;
  return link;
}

function adjacentStarts(id, away, home) {
  if (!football || !d.adjacent) return "";
  const context = d.adjacent.byGame[id];
  if (!context?.[away] || !context[home])
    return '<p class="warning">No matching weekly start with two confirmed teams. Nearby games unavailable.</p>';
  const { weeks, gaps, unlisted } = d.audit.inventory;
  const indexes = new Map(weeks.map((w, i) => [w.week, i]));
  const events = new Map();
  for (const row of d.weeklyV1)
    events.set(row[0], events.has(row[0]) ? null : row);
  const anchor = events.get(id);
  if (!anchor?.[4]) return '<p class="warning">Weekly kickoff unavailable. Check the schedule in Data health.</p>';
  const selectedStart = reviewTime(anchor[4]);
  function listing([key, opponent], team) {
    const row = events.get(key);
    if (!row?.[4] || !indexes.has(row[1]))
      return '<p class="warning">Nearby listing unavailable. Check the schedule in Data health.</p>';
    const [, week, , , start, result] = row;
    const delta = reviewTime(start) - selectedStart;
    const spacing = kickoffSpacing(Math.abs(delta)) + (delta < 0 ? " before" : " after");
    const link = delta < 0 ? nearbyEvidence(id, team, key) : null;
    const review = link ? `<br>Archive · ${esc(link.gap.archive)}
      <button type="button" aria-haspopup="dialog" data-nearby-event="${esc(key)}"
        data-nearby-match="${esc(id)}" data-nearby-team="${esc(team)}"
        aria-label="Review result evidence for ${name(team)}, event ${esc(key)}">Review result evidence</button>` : "";
    const i = indexes.get(week);
    let status = '<span class="warning"> · Result status unavailable</span>';
    if (Array.isArray(result) && result.length === 2 &&
        result.every(n => Number.isInteger(n) && n >= 0 && n <= 150) &&
        preciseInstant(start) < preciseInstant(data.built) && !d.notebookChecks?.[key])
      status = " · Verified final";
    else if (result === "unverified")
      status = '<span class="warning"> · Unverified final</span>';
    else if (result === null)
      status = link
        ? `<span class="warning"> · ${link.early ? "First six hours" : "Overdue"} at build · No weekly score</span>`
        : `<span class="warning" data-later-start="${reviewTime(start)}"></span>`;
    return `<p>vs ${name(opponent)} · Week ${week} · ${stamp(start)}<br>${spacing} this matchup${status}${review}
       <span class="fileInfo">Event ${esc(key)}<br>Updated ${stamp(weeks[i].updated)} · <span data-file-age="${i}"></span></span></p>`;
  }
  function group(label, rows, team) {
    if (!rows.length) return `<p>No ${label.toLowerCase()} start listed.</p>`;
    return `<strong>${label} start</strong>${rows.length > 1 ? '<span class="warning"> · Multiple listings at this time</span>' : ""}${rows.map(row => listing(row, team)).join("")}`;
  }
  function team(t) {
    const { before, after, overlap, undated } = context[t];
    return `<section><h3>${name(t)}</h3>
      ${overlap ? `<p class="warning">Same kickoff as the selected game · ${overlap} other ${overlap === 1 ? "listing" : "listings"}</p>` : ""}
      ${undated ? `<p class="warning">Kickoff pending · ${undated} excluded from the timeline</p>` : ""}
      ${group("Earlier", before, t)}${group("Later", after, t)}</section>`;
  }
  return `<details id="adjacentStarts"><summary>Nearby weekly starts</summary>
    <p>Times are Eastern. Intervals between listed kickoffs use elapsed hours and whole minutes. Listings can be incomplete and cannot confirm games played or days of rest.</p>
    ${gaps.length || unlisted.length ? '<p class="warning">Check weekly file gaps in Data health.</p>' : ""}
    ${d.adjacent.unmapped ? `<p class="warning">Unmapped games excluded · ${d.adjacent.unmapped} league-wide</p>` : ""}
    <div class="nearbyTeams">${team(away)}${team(home)}</div></details>`;
}

function weeklyCoverageRow(g) {
  const rows = d.audit?.starts.filter((r) => r.id === g.id);
  return rows?.length === 1 && startCard(rows[0]) === g;
}

const matchScoreButton =
  '<button type="button" id="matchScore" hidden>Review score check in Data health</button>';

function weeklyDetails(g, overlap) {
  return `<article id="match" tabindex="-1">
    <small>${stamp(g.time)}</small>
    <h2>${name(g.away)} vs ${name(g.home)}</h2>
    <p id="matchTiming" role="status" class="warning" data-timing="${esc(g.id)}"></p>
    ${idOverlapWarning(overlap)}
    ${archiveStartWarning(g)}
    ${matchScoreButton}
    <p>Weekly schedule updated ${stamp(g.weeklyAt)}. This event ID is missing from the board. Confirm the kickoff before using it.</p>
    <p>No game forecast, weather, injury report or paper estimate is available here.</p>
    ${adjacentStarts(g.id, g.away, g.home)}
    ${weeklyHistoryListing(g)
      ? `<button aria-haspopup="dialog" data-weekly-history="${esc(g.id)}">Compare histories</button>`
      : ""}
    <button id="weeklyLab">Open Research lab</button>
    ${weeklyCoverageRow(g)
      ? '<button id="weeklyCoverage">Check coverage for this game</button>'
      : '<button data-page="Health">Check coverage</button>'}
  </article>`;
}

function matchupButton(r, overlap) {
  const teams = [r.away, r.home]
    .map(
      (t) =>
        `<strong>${name(t)}</strong><i>${r.scheduleOnly ? "" : rank(t)}</i>`,
    )
    .join("");
  const saved = !r.scheduleOnly && Object.hasOwn(notes, key(r));
  return `<button ${r.scheduleOnly ? "data-weekly-game" : "data-game"}="${esc(r.id)}" aria-pressed="${selected === r.id}"><span>${stamp(r.time)} ${saved ? "★" : ""}</span>
    <span class="warning" data-timing="${esc(r.id)}"></span>${overlap ? `<span class="warning">Event ${esc(r.id)} · Check event IDs</span>` : ""}${archiveStartWarning(r, true)}${teams}</button>`;
}

// The weekly listing can explain a missing card, but never authorizes one.
function locateBoardEvent(exactId) {
  const unavailable = {
    message: "Weekly status unavailable. Check a newer review.",
  };
  try {
    if (!/^[a-z0-9_]{1,40}$/.test(exactId)) return unavailable;
    const id = exactId.toUpperCase();
    const built = reviewTime(data.built);
    const games = weeklyMap(d, league, built);
    const weeks = weekCounts(d, games, built);
    const labels = gapLabels(d, games, weeks, built);
    if (!labels || !d.audit.inventory) return unavailable;
    const game = games.get(id);
    if (!game || Array.isArray(game.result))
      return { message: weeklyLookupMessage(game) };
    if (game.overdue || game.result === "unverified") {
      if (!labels.has(id) || !d.audit.gaps.some((row) => row.id === id))
        return unavailable;
      return {
        message: `Week ${game.week} · ${game.overdue ? "Score overdue" : "Unverified final"} at build.`,
        target: "gap",
      };
    }
    if (game.missingWindow === "First six hours")
      return { message: weeklyLookupMessage(game), target: "check" };
    if (!game.start || reviewTime(game.start) > built + weeklyWindow) {
      if (
        reviewTime(d.audit.end) !== built + weeklyWindow ||
        d.notebookChecks?.[id]?.time !== game.start
      )
        return unavailable;
      return game.start
        ? {
            message: `Week ${game.week} · Beyond seven days at build · ${bookUTC(game.start)}`,
            target: "later",
          }
        : { message: weeklyLookupMessage(game), target: "pending" };
    }
    const row = boardWindow(d, games, weeks, built)?.rows.get(id);
    if (!row?.hidden) return unavailable;
    return {
      message: `Week ${game.week} · ${row.status} · ${row.reason}`,
      target: "starts",
    };
  } catch {
    return unavailable;
  }
}

function openBoardEvent() {
  const exactId = exactEventId($("search").value.trim().toLowerCase());
  if (!exactId || !football || page !== "Board") return;
  const { target } = locateBoardEvent(exactId);
  if (!target) return render();
  const id = exactId.toUpperCase();
  const query = "Event " + id;
  page = "Health";
  configure();
  if (target === "starts") return showStarts(query);
  if (target === "pending" || target === "later")
    return openListings(target, "", { query });
  if (target === "gap") {
    $("resultGaps").open = true;
    $("gapTeam").value = query;
    filterGaps({ resetRange: true });
    $("gapTeam").focus();
    return;
  }
  showScoreCheck(id);
}

function showScoreCheck(id) {
  // The device clock may cross six hours between searching and opening.
  const prefix = ["earlyScore", "score"].find((key) =>
    [...$(key + "Checks").querySelectorAll("li")].some(
      (item) => reminderRows.get(item).reminder.id === id,
    ),
  );
  if (!prefix) return $("nextScoreCheck").focus();
  $(prefix + "Checks").open = true;
  // Direct navigation can reuse a list already filtered for another game.
  for (const suffix of ["Timing", "Archive", "Frozen", "Age", "Window", "Forecast", "Commit"]) {
    const control = $(prefix + suffix);
    if (control) control.value = "";
  }
  $(prefix + "Query").value = "Event " + id;
  filterScoreChecks(prefix);
  $(prefix + "Query").focus();
}

function board() {
  const q = $("search").value.toLowerCase().trim(),
    date = $("date").value;
  const exactId = football && page === "Board" && exactEventId(q);
  const cards = matchupList();
  const matches = cards.filter(
    (g) =>
      (!date || day(g.time) === date) &&
      (page !== "Saved" || Object.hasOwn(notes, key(g))) &&
      (exactId
        ? g.id.toLowerCase() === exactId
        : [
            g.away,
            g.home,
            ...(g.codes || []),
            ...(football ? [g.id] : []),
          ].some((t) => String(t).toLowerCase().includes(q))),
  );
  const source = $("scheduleSource").value;
  const age = $("kickoffAge").value;
  const bySource = (g) => !source || cardSource(g) === source;
  const byAge = (g) => !age || kickoffAges(g).includes(age);
  const shown = matches.filter((g) => bySource(g) && byAge(g));
  if (!shown.length && matches.length) {
    if (matches.some(bySource))
      return '<article><h2>Games hidden by age at kickoff</h2><button id="clearKickoffAge">Show all ages for this search, date and source</button></article>';
    if (matches.some(byAge))
      return '<article><h2>Games hidden by schedule source</h2><button id="clearSource">Show all sources for this search and date</button></article>';
    return '<article><h2>Games hidden by schedule source and age at kickoff</h2><button id="clearCardFilters">Show all sources and ages for this search and date</button></article>';
  }
  if (!shown.length && exactId) {
    const card = cards.find((g) => g.id.toLowerCase() === exactId);
    if (date && card) {
      const blocked = ["date"];
      if (!bySource(card)) blocked.push("schedule source");
      if (!byAge(card)) blocked.push("age at kickoff");
      if (blocked.length > 1)
        return `<article><h2>Game hidden by ${blocked.join(" and ")}</h2><button id="clearEventFilters" data-source="${!bySource(card)}" data-age="${!byAge(card)}">Clear blocking filters for this game</button></article>`;
      return '<article><h2>Game hidden by date</h2><button id="clearEventDate">Show this game on all dates</button></article>';
    }
    const { message, target } = locateBoardEvent(exactId);
    const excluded = excludedEntries().find(
      (r) => r.id.toLowerCase() === exactId,
    );
    return `<article><h2>No matching games</h2><p role="status">${esc(message)}</p>
      ${target ? '<button id="locateEvent">Find this event in Data health</button>' : ""}
      ${excluded ? `<p>Board game excluded · ${esc(excluded.reason)}</p>
        <button id="openExcluded">Review board exclusion</button>` : ""}
      <button data-page="Board">All games</button></article>`;
  }
  if (!shown.length)
    return '<article><h2>No matching games</h2><p>Check the date, league and team filters. The notebook shows saved games on this snapshot.</p><button data-page="Board">All games</button></article>';
  const g = shown.find((g) => g.id === selected) || shown[0];
  selected = g.id;
  const overlaps = new Map();
  for (const group of d.audit?.idOverlaps || [])
    for (const id of [...group.board, ...group.weekly]) overlaps.set(id, group);
  const unit = shown.some((row) => overlaps.has(row.id)) ? "LISTING" : "GAME";
  const overlap = overlaps.get(g.id);
  return `<div class="grid"><aside><div class="row"><h2>${league.toUpperCase()}</h2><small>${shown.length} ${unit}${shown.length === 1 ? "" : "S"}</small></div><div class="list">
    ${shown.map((row) => matchupButton(row, overlaps.get(row.id))).join("")}</div></aside>${g.scheduleOnly ? weeklyDetails(g, overlap) : details(g, overlap)}</div>`;
}
// Group by the weekly listing at build time, including games with no board
// card. A moving device clock can update warnings but cannot supply a final.
function teamScheduleRows(team) {
  const index = reminderIndex();
  if (!index || !d.notebookChecks || !Object.hasOwn(d.teams, team)) return;
  const { games, weeks } = index;
  const built = reviewTime(data.built);
  const rows = [];
  for (const [id, game] of games) {
    if (Array.isArray(game.result)) continue;
    const check = d.notebookChecks[id];
    if (!check) return;
    if (!Array.isArray(check.pair) || !check.pair.includes(team)) continue;
    const [away, home] = check.pair;
    const { week, start, result, missingWindow } = game;
    const file = weeks.get(week);
    if (!sameBookTeams({ away, home }, check.pair) ||
        !check.pair.every(t => Object.hasOwn(d.teams, t)) ||
        unresolvedTeams(game.away, game.home) || d.outcomes?.[id] ||
        check.time !== start || check.updated !== file.updatedText ||
        check.overdue !== game.overdue) return;
    const kind = !start ? "pending" : missingWindow === "Before kickoff" ? "scheduled" : "results";
    const time = start ? reviewTime(start) : null;
    let link;
    if (kind === "results" && time < built && archiveLabels.has(check.archive) &&
        (result === "unverified" || check.reason === bookMissingReason(check.updated, preciseInstant(start))))
      link = weeklyResultEvidence(id, { away, home, start }, check);
    const reminder = link?.early || (time !== null && time >= built && result === null &&
      check.reason === "Awaiting kickoff" && Array.isArray(d.audit.gaps) &&
      !d.audit.gaps.some(gap => gap.id === id));
    rows.push({ id, game, file, kind, time, away, home, link, reminder });
  }
  let coverage, timed, later;
  try {
    coverage = boardWindow(d, games, weeks, built);
    timed = timedBoardIndex(d, games, built, coverage);
    later = laterBoardIndex(timed, games, weeks, coverage);
  } catch {
    // The weekly schedule is independently usable when board checks fail.
  }
  for (const row of rows) {
    const entry = coverage?.rows.get(row.id);
    if (entry) {
      row.card = startCard(entry);
      if (entry.hidden || row.card) row.entry = entry;
    } else if (later?.has(row.id)) {
      const evidence = later.get(row.id);
      if (evidence.status === "Matched") {
        const card = timed.cards.get(row.id);
        if (!sameBookTeams(card, [row.away, row.home])) continue;
        row.card = card;
      }
      row.later = evidence;
    }
  }

  // Board-only college cards have no weekly file or score evidence. Keep
  // distinct IDs even when the same teams appear at an identical kickoff.
  if (timed) {
    for (const [id, card] of coverage.boardOnly) {
      const { away, home, codes } = card;
      if (away !== team && home !== team) continue;
      if (typeof away !== "string" || typeof home !== "string" ||
          !Object.hasOwn(d.teams, away) || !Object.hasOwn(d.teams, home) ||
          unresolvedTeams(away, home) || unresolvedTeams(...codes)) continue;
      rows.push({ id, away, home, kind: "board", time: reviewTime(card.time), card });
    }
  }
  rows.sort((a, b) => a.time - b.time || (a.game?.week ?? 0) - (b.game?.week ?? 0) ||
    a.id.localeCompare(b.id));
  return { rows, built, boardAvailable: !!timed };
}

function teamScheduleContent(team) {
  const schedule = teamScheduleRows(team);
  if (!schedule)
    return '<p class="warning">Weekly schedule unavailable. Check the weekly files and team mappings in Data health.</p>';
  const { rows, built, boardAvailable } = schedule;
  const comparisonUnavailable = "Board comparison unavailable";
  const generated = preciseInstant(d.generated);
  const boardClock = generated && generated <= preciseInstant(data.built);
  function ageAtKickoff(updated, start) {
    return stale(updated, 24, preciseInstant(start))
      ? '<span class="warning">Over 24 hours at kickoff</span>'
      : "Within 24 hours at kickoff";
  }
  function status({ id, game, time, file, kind, link, entry, card, later, reminder }) {
    if (kind === "pending") return "Kickoff unknown";
    if (kind === "results") {
      const label = game.result === "unverified" ? "Unverified final" : game.missingWindow + " at build";
      if (!link) return time === built && reminder ? label : label + " · Check evidence in Data health";
      return `${label} · ${evidenceLabels[gapEvidence(link.gap)]}<br>
        <button type="button" data-team-result="${esc(id)}" data-schedule-team="${name(team)}"
          aria-haspopup="dialog" aria-label="Review result evidence for event ${esc(id)}">Review result evidence</button>`;
    }
    const open = card ? `<br><button type="button" data-team-match="${esc(id)}"
      data-schedule-team="${name(team)}" aria-label="Open matchup for event ${esc(id)}">Open matchup</button>` : "";
    const source = kind === "board" ? "No weekly listing · Verify kickoff"
      : time > built + weeklyWindow ? "Beyond seven days · " + (later ? laterBoardCell(later) : comparisonUnavailable)
      : !entry ? comparisonUnavailable
      : entry.hidden ? esc(entry.status) + " · " + esc(entry.reason)
      : entry.status === "Shown" ? "Board and weekly" : "Schedule only";
    const weeklyAge = file ? "<br>Weekly file · " + ageAtKickoff(file.updatedText, game.start) : "";
    const boardAge = !card || card.scheduleOnly ? ""
      : "<br>Board · " + (boardClock ? ageAtKickoff(d.generated, card.time) : "Age unavailable");
    return `${source}<span class="warning" data-later-start="${time}"></span>${weeklyAge}${boardAge}${open}`;
  }
  function group(kind, title) {
    const items = rows.filter(row => row.kind === kind);
    if (!items.length) return "";
    return `<section><h3>${title} · ${items.length}</h3><ul>${items.map(row => `
      <li><strong>${schedulePair(row.away, row.home)}</strong><br>
      ${row.game ? "Week " + row.game.week + " · " : ""}Event ${esc(row.id)}<br>
      ${row.time === null ? "" : exactKickoff(row.game?.start ?? row.card.time) + "<br>"}
      ${status(row)}
      ${row.reminder ? weeklyCheckNotice(row.game.start, row.file.updatedText) : ""}
      ${row.file ? `<br>Weekly update · ${stamp(row.file.updatedText)} · <span data-file-age="${row.file.index}"></span>` : ""}</li>`).join("")}</ul></section>`;
  }
  const { gaps, unlisted } = d.audit.inventory;
  const ids = new Set(rows.map(row => row.id));
  const overlaps = (d.audit.idOverlaps || []).filter(group =>
    [...group.board, ...group.weekly].some(id => ids.has(id)));
  return `<p>Listings at ${bookUTC(data.built)} with both teams identified. Verified finals are excluded. Ages at kickoff assume no file updates.</p>
    ${boardClock ? `<p>Board update · ${gapUpdate(d.generated, stale(d.generated) ? "old" : "recent")}</p>` : '<p class="warning">Board age unavailable</p>'}
    ${!boardAvailable ? '<p class="warning">Full board comparison unavailable. Check Data health for additional games.</p>' : ""}
    ${overlaps.map(idOverlapWarning).join("")}
    ${gaps?.length || unlisted?.length ? '<p class="warning">Check weekly file gaps in Data health.</p>' : ""}
    ${rows.length ? "" : "<p>No matching weekly listings. Coverage can be incomplete.</p>"}
    ${group("scheduled", "Scheduled")}${group("board", "Board only")}${group("pending", "Kickoff pending")}${group("results", "Unresolved results")}`;
}

function openTeamSchedule(button) {
  const team = button.dataset.teamSchedule;
  if (page !== "Teams" || !football || !d.audit?.inventory || !Object.hasOwn(d.teams, team)) return;
  const dialog = document.createElement("dialog");
  dialog.id = "teamSchedule";
  dialog.setAttribute("aria-labelledby", "teamScheduleTitle");
  dialog.innerHTML = `<div class="row"><h2 id="teamScheduleTitle">${name(team)} · Weekly schedule</h2>
    <button type="button" autofocus>Close</button></div>${teamScheduleContent(team)}`;
  document.body.append(dialog);
  showReview(dialog, button);
}

// Keep the rating clock independent of the board and the device. Recheck
// the ordered matchup and source evidence before opening a result dialog.
function ratingEvidence(id, away, home, start) {
  const check = d.notebookChecks?.[id];
  const rated = preciseInstant(d.ratedAt), at = preciseInstant(start);
  if (!rated || !at || at < rated || !check || check.time !== start ||
      !archiveLabels.has(check.archive) || d.outcomes?.[id] ||
      !Object.hasOwn(d.teams, away) || !Object.hasOwn(d.teams, home)) return;
  const link = weeklyResultEvidence(id, { away, home, start }, check);
  if (link && (link.gap.final || check.reason === bookMissingReason(check.updated, at)))
    return link;
}

function ratingCoverage(teams) {
  if (!football) return "";
  const rated = preciseInstant(d.ratedAt), built = preciseInstant(data.built);
  if (!rated || !built || rated > built)
    return '<p class="warning">Ratings time unavailable.</p>';
  const heading = `<p>Ratings generated ${stamp(d.ratedAt)}</p>`;
  if (!d.audit?.inventory || !d.weeklyV1 || !d.notebookChecks || !d.outcomes) return heading;
  if (!teams.length) return heading;
  const index = reminderIndex();
  const unavailable = heading + '<p class="warning">Rating comparison unavailable. Check weekly evidence in Data health.</p>';
  if (!index) return unavailable;
  const selectedTeams = new Set(teams);
  const rows = [];
  let verified = 0;
  for (const [id, game] of index.games) {
    const { start, week, result } = game;
    const at = preciseInstant(start);
    if (!at || at < rated || at >= built) continue;
    const outcome = d.outcomes[id], check = d.notebookChecks[id];
    // A verified score can lack a team mapping. Never guess from codes.
    if (outcome && (!Array.isArray(outcome) || outcome.length !== 5)) return unavailable;
    const pair = outcome ? outcome.slice(1, 3) : check?.pair;
    if (pair === null) continue;
    if (!Array.isArray(pair)) return unavailable;
    if (!pair.some(team => selectedTeams.has(team))) continue;
    const [away, home] = pair;
    if (!sameBookTeams({ away, home }, pair) || unresolvedTeams(game.away, game.home) ||
        !pair.every(team => Object.hasOwn(d.teams, team))) return unavailable;
    let status;
    if (Array.isArray(result)) {
      if (check || !outcome || outcome[0] !== start ||
          outcome[3] !== result[0] || outcome[4] !== result[1]) return unavailable;
      verified++;
      status = (result[0] === result[1] ? "Verified tie" : "Verified final") +
        " · " + result.join("–");
    } else {
      const link = ratingEvidence(id, away, home, start);
      if (!link) return unavailable;
      const label = link.gap.final ? "Unverified final" : link.early ? "First six hours" : "Overdue score";
      status = `<span class="warning">${label}</span>
        <button type="button" aria-haspopup="dialog" data-rating-event="${esc(id)}"
          data-rating-away="${name(away)}" data-rating-home="${name(home)}" data-rating-start="${esc(start)}"
          aria-label="Review result evidence for event ${esc(id)}">Review result evidence</button>`;
    }
    rows.push({ id, at, html: `<li><strong>${schedulePair(away, home)}</strong>
      · Week ${week} · Event ${esc(id)}<br>${exactKickoff(start)}<br>${status}</li>` });
  }
  if (!rows.length) return heading;
  rows.sort((a, b) => a.at.localeCompare(b.at) || a.id.localeCompare(b.id));
  return heading + `<details><summary>Weekly starts since ratings update · ${rows.length}
    <br><small>${verified} verified · ${rows.length - verified} unresolved</small></summary>
    <p>These games were scheduled to start at or after ${bookUTC(d.ratedAt)} and before this review.
    Do not assume the ratings include these games. An earlier kickoff alone cannot confirm inclusion.
    Only games with both teams identified are shown, away team first. Status is fixed at build time.</p>
    <ul>${rows.map(row => row.html).join("")}</ul></details>`;
}

function rankings() {
  const schedules = football && d.audit?.inventory && d.weeklyV1 && d.notebookChecks;
  const field = Number($("sort").value),
    q = $("search").value.trim().toLowerCase();
  const lower = (football ? [7, 8, 9, 10, 11] : [5, 7, 8, 11]).includes(field);
  const all = Object.keys(d.teams).sort((a, b) => {
    const x = d.teams[a][field],
      y = d.teams[b][field];
    if (x == null || y == null) return Number(x == null) - Number(y == null);
    return (x - y) * (lower ? 1 : -1);
  });
  const visible = all.filter((t) => t.toLowerCase().includes(q));
  const cols = [...new Set([field, 0, 3, 8, 6, 11])];
  return `<article><h2>${metrics[field]} · ${lower ? "lowest" : "highest"} first</h2><p>${coverage()} · Rank always refers to ${metrics[0].toLowerCase()}.</p>
    ${ratingCoverage(visible)}
    ${table(
      ["Team", "Rank", ...(schedules ? ["Weekly games"] : []), ...cols.map((i) => metrics[i])],
      visible.map((t) => [
        `<button class="tableButton" data-team="${esc(t)}">${name(t)}</button>`,
        rank(t),
        ...(schedules ? [`<button type="button" class="tableButton" data-team-schedule="${name(t)}"
          aria-haspopup="dialog" aria-label="Schedule and result checks for ${name(t)}">Schedule</button>`] : []),
        ...cols.map((i) => display(d.teams[t][i], i)),
      ]),
    )}
    <p>${method()}</p></article>`;
}
function teamGaps(t, cutoff) {
  const rows = (d.audit?.gaps || []).filter(
    (r) => r.pair?.includes(t) && day(r.time) <= cutoff,
  );
  if (!rows.length) return "";
  const finals = rows.filter((r) => r.final).length;
  const scope =
    cutoff === "9999" ? "Across this season" : "Through " + dateText(cutoff);
  return `<details class="teamGaps"><summary>${name(t)} · Unverified finals excluded · ${finals} · Overdue · ${rows.length - finals}</summary>
    <p>${scope}, before score and sample filters. Only games with both teams identified appear here. Overdue games still lacked a weekly score at least six hours after kickoff. An archive score alone cannot confirm a final. Times are Eastern.</p>
    ${gapTable(rows, t + " result gaps")}</details>`;
}
function historyThrough(t, cutoff) {
  return d.history[t]
    .filter((r) => day(r[0]) <= cutoff)
    .sort((a, b) => b[0].localeCompare(a[0]));
}
function combinedPoints(row) {
  return row[2] + row[3];
}
function qualifyingHistory(history, min) {
  return history.filter((r) => combinedPoints(r) >= min);
}
function meetingHistory(first, second, cutoff, min = 0) {
  // A verified game has a row in each team's log. Use one perspective
  // throughout so meetings are counted once, even with reversed venues.
  const meetings = qualifyingHistory(historyThrough(first, cutoff), min).filter(
    ([, opponent]) => opponent === second,
  );
  return `<div id="meetings"><h3>Verified meetings this season · ${meetings.length}</h3>
    <p>All meetings through ${dateText(cutoff)} ET${min ? ` with at least ${min} combined points` : ""}. The per-team sample size applies only to the logs below.</p>
    ${
      meetings.length
        ? table(
            ["Date (ET)", first, second],
            meetings.map(([time, , a, b]) => [dateText(time), a, b]),
            "Points in verified meetings",
          )
        : "<p>No verified meetings match these filters.</p>"
    }</div>`;
}
// Match exact opponents before filtering scores. Keep both logs separate so
// two games on each side stay four observations, even with repeated scores.
function commonOpponentRows(first, second, cutoff) {
  function byOpponent(team) {
    const groups = new Map();
    for (const row of historyThrough(team, cutoff)) {
      const opponent = row[1];
      if (opponent === first || opponent === second) continue;
      if (!groups.has(opponent)) groups.set(opponent, []);
      groups.get(opponent).push(row);
    }
    return groups;
  }
  const a = byOpponent(first),
    b = byOpponent(second);
  return [...a.keys()]
    .filter((opponent) => b.has(opponent))
    .sort()
    .map((opponent) => [opponent, a.get(opponent), b.get(opponent)]);
}

function commonOpponentHistory(first, second, cutoff, min = 0) {
  const rows = commonOpponentRows(first, second, cutoff);
  function results(games) {
    const qualifying = qualifyingHistory(games, min);
    const total = qualifying.reduce((sum, r) => sum + r[2] - r[3], 0);
    const mean = qualifying.length
      ? "Mean margin " + val(total / qualifying.length, 1)
      : "No qualifying games";
    const scores = games.map((row) => {
      const [time, , scored, allowed] = row;
      const result = scored > allowed ? "W" : scored < allowed ? "L" : "T";
      const excluded = combinedPoints(row) < min ? " · Below minimum" : "";
      return `${dateText(time)} · ${result} ${scored}–${allowed}${excluded}`;
    });
    return `<b>${qualifying.length} of ${games.length} · ${mean}</b><br>${scores.join("<br>")}`;
  }
  return `<details class="commonOpponents">
    <summary>Verified common opponents · ${rows.length}</summary>
    ${
      rows.length
        ? `<p>All verified games against shared opponents through ${dateText(cutoff)} ET. Each column shows its team’s score first. Mean margin is points scored minus points allowed per game.${min ? ` Only games with at least ${min} combined points count toward each mean. Filtering by final score can distort comparisons.` : ""}</p>
          <p>Coverage may be incomplete. Samples can differ in size, date and venue. These results do not predict this matchup.</p>
          ${table(
            ["Opponent", first, second],
            rows.map(([opponent, a, b]) => [name(opponent), results(a), results(b)]),
            "Verified common opponents for " + first + " and " + second,
          )}`
        : `<p>No verified common opponents through ${dateText(cutoff)} ET. Coverage may be incomplete.</p>`
    }
  </details>`;
}

function historyLosses(games) {
  return games.filter((r) => r[2] < r[3]).length;
}

// Preserve individual results, even when dates or opponents repeat.
function leftOutGames(t, title, label, games) {
  if (!games.length) return "";
  const losses = historyLosses(games);
  return `<details class="leftOut">
    <summary>${esc(title)} · ${games.length} ${games.length === 1 ? "game" : "games"} · ${losses} ${losses === 1 ? "loss" : "losses"}</summary>
    ${table(
      ["Date", "Opponent", "For", "Against", "Total", "Margin"],
      games.map(([time, opponent, scored, allowed]) => [
        dateText(time),
        name(opponent),
        scored,
        allowed,
        scored + allowed,
        scored - allowed,
      ]),
      t + " " + label,
    )}
  </details>`;
}

// Each stage starts from the same team and date. Never use a gap or a
// missing score as a zero-margin observation.
function filterImpact(t, all, qualifying, shown, min, cutoff) {
  if (all.length === shown.length) return "";
  function stage(label, games) {
    const total = games.reduce((sum, r) => sum + r[2] - r[3], 0);
    return [
      label,
      games.length,
      historyLosses(games),
      games.length ? val(total / games.length, 1) : "—",
    ];
  }
  const scope =
    cutoff === "9999" ? "Season" : "Through " + dateText(cutoff) + " ET";
  const stages = [stage(scope, all)];
  if (min) stages.push(stage("Combined score ≥ " + min, qualifying));
  if (shown.length < qualifying.length)
    stages.push(stage("Last " + shown.length + " qualifying", shown));
  const margin = shown.length
    ? "Mean margin from " + stages[0][3] + " to " + stages.at(-1)[3]
    : "No games meet the minimum score";
  return `<details class="filterImpact">
    <summary>${name(t)} · Filter impact · ${shown.length} of ${all.length} ${all.length === 1 ? "game" : "games"} · ${margin}</summary>
    <p>Margin is points scored minus points allowed. ${min ? "The score filter applies before the sample limit. Selecting games by final score can distort the comparison." : "The recent sample can differ from the full history through the same date."}</p>
    ${table(["Sample", "Games", "Losses", "Mean margin"], stages, t + " filter impact")}
    <h4>Games left out of this sample</h4>
    ${leftOutGames(
      t,
      "Below " + min + " combined points",
      "below minimum score",
      all.filter((row) => combinedPoints(row) < min),
    )}
    ${leftOutGames(t, "Outside last " + shown.length + " qualifying games", "outside sample limit", qualifying.slice(shown.length))}
  </details>`;
}

function logs(t, n, cutoff = "9999", min = 0) {
  const all = historyThrough(t, cutoff);
  const qualifying = qualifyingHistory(all, min);
  const rows = qualifying.slice(0, n);
  const heading = `<h3>${name(t)}</h3>${football ? "<p>Only weekly finals confirmed by the archive count.</p>" + teamGaps(t, cutoff) : ""}${filterImpact(t, all, qualifying, rows, min, cutoff)}`;
  if (!rows.length)
    return heading + "<p>No eligible results. Coverage may be incomplete.</p>";
  const avg = (k) => rows.reduce((s, r) => s + r[k], 0) / rows.length;
  const margins = rows.map((r) => r[2] - r[3]);
  const total = margins.reduce((sum, x) => sum + x, 0);
  const omitted =
    margins.length > 1
      ? margins.map((x) => (total - x) / (margins.length - 1))
      : [];
  const stability =
    rows.length > 1
      ? "Removing one game at a time moves the mean margin between " +
        val(Math.min(...omitted), 1) +
        " and " +
        val(Math.max(...omitted), 1) +
        " points."
      : "One result cannot establish a trend.";
  return `${heading}<p>${rows.length} ${rows.length === 1 ? "game" : "games"} · ${val(avg(2), 1)} scored · ${val(avg(3), 1)} allowed · Margin ${val(total / rows.length, 1)} · Range ${Math.min(...margins)} to ${Math.max(...margins)}</p><p>${stability}</p>
    ${table(
      ["Date", "Opponent", "For", "Against", "Margin"],
      rows.map((r) => [dateText(r[0]), name(r[1]), r[2], r[3], r[2] - r[3]]),
      t + " game history",
    )}`;
}
function lab() {
  const teams = Object.keys(d.teams).sort(),
    opts = options(teams.map((t) => [t, t]));
  return `<article><h2>Compare team histories</h2><p>Only games with both teams identified in this dataset count. Filters can exaggerate trends. Small samples and scoring ranges do not predict future probabilities.</p>
    <fieldset><label>Team<select id="first">${opts}</select></label><label>Compare with<select id="second"><option value="">None</option>${opts}</select></label>
    <label>Through (ET)<input id="cut" type="date" value="${day(data.built)}" max="${day(data.built)}"></label>
    <label>Sample<select id="limit"><option value="5">Last 5</option><option value="10">Last 10</option><option value="999">Season</option></select></label>
    <label>Minimum combined score<input id="minimum" type="number" min="0" max="500" value="0"></label></fieldset>
    <button id="fullHistory">Show all through date</button>
    <button id="bookmark">Remember these filters</button> <button id="recall">Restore filters</button>
    <span id="labMessage" role="status"></span><div id="log"></div></article>`;
}
function updateLab() {
  $("labMessage").textContent = "";
  const [first, second, cut, limit, minimum] = [
    "first",
    "second",
    "cut",
    "limit",
    "minimum",
  ].map((k) => $(k).value);
  query = { first, second, cut, limit, minimum };
  if (!$("minimum").checkValidity() || !$("cut").checkValidity() || !cut) {
    $("log").textContent = "Choose a valid date and score.";
    return;
  }
  const teams = [...new Set([first, second])].filter(Boolean);
  // Keep the stored Season option compatible without imposing a row cap.
  const size = limit === "999" ? Infinity : Number(limit);
  const log = $("log");
  const expanded = log.querySelector(".commonOpponents[open]");
  const comparisons =
    football && teams.length === 2
      ? meetingHistory(first, second, cut, Number(minimum)) +
        commonOpponentHistory(first, second, cut, Number(minimum))
      : "";
  log.innerHTML =
    comparisons + teams.map((t) => logs(t, size, cut, Number(minimum))).join("");
  if (expanded && comparisons) log.querySelector(".commonOpponents").open = true;
}
function changedListing(row) {
  if (row.status !== "Schedule changed" || !row.id || !row.weeklyAt) return;
  const listings = d.weeklyV1?.filter(([id]) => id === row.id);
  if (
    listings?.length !== 1 ||
    d.forward.audit.filter((r) => r.id === row.id).length !== 1
  )
    return;
  const [, week, away, home, start] = listings[0];
  const event = { week, away, home, start };
  const changes = scheduleDifferences(row, event);
  const index = d.audit.inventory?.weeks.findIndex(
    (w) => w.week === week && w.updated === row.weeklyAt,
  );
  if (index >= 0 && changes.length) return { event, changes, index };
}

function scheduleButton(row) {
  return changedListing(row) ? scheduleLink(row.id) : "";
}

function scheduleLink(id) {
  return `<br><button data-schedule-event="${esc(id)}" aria-haspopup="dialog" aria-label="Compare schedules for event ${esc(id)}">Compare schedules</button>`;
}

function reviewSchedule(button) {
  if (!button.isConnected) return;
  const id = button.dataset.scheduleEvent;
  const panel = button.closest("#gapRows");
  const schedule = button.closest("#scheduleStarts, #laterRows");
  const row =
    panel || schedule
      ? currentFrozenRoster(reviewTime(data.built), {
          checkWindow: !!schedule,
        })?.get(id)?.row
      : d.forward.audit.find((r) => r.id === id);
  if (panel && row !== frozenGapGroups.get(panel)?.get(id)?.original) return;
  const listing = row && changedListing(row);
  if (!listing) return;
  if (schedule) {
    const key =
      schedule.id === "scheduleStarts"
        ? d.audit.starts
        : $("laterFrozenControls");
    const saved = scheduleGroups.get(key)?.revisions.get(id);
    if (
      !saved ||
      button.closest("[data-revised-event]")?.dataset.revisedEvent !== id ||
      !sameOriginal(row, saved.original) ||
      !sameListing(saved.event, listing.event)
    )
      return;
  }
  showSchedule(button, row, listing);
}

// Only the active review can link an archive conflict to a changed forecast.
// The archive label on the frozen row describes the original kickoff.
function scheduleArchive(row, event) {
  const entry = performanceRoster().get(row.id);
  if (
    entry?.row !== row ||
    row.status !== "Schedule changed" ||
    !entry.event ||
    !sameListing(entry.event, event)
  )
    return "";
  const gap = d.audit.gaps?.find((g) => g.id === row.id);
  if (
    gap?.archive !== "Different kickoff or teams" ||
    (gap.final && gap.reason !== unverifiedReasons.get(gap.archive))
  )
    return "";
  try {
    const other = conflictSchedule(gap);
    if (!other) return "";
    const matches =
      other.away === row.away &&
      other.home === row.home &&
      other.kickoff === reviewTime(row.time);
    const original = [
      "Results unavailable",
      "No score",
      "Incomplete score",
      "Invalid score",
      "Score recorded",
    ].includes(row.archive);
    if (matches !== original) return "";
    if (!matches && row.archive !== "Different kickoff or teams") return "";
    const note = matches
      ? "The archive matches the frozen matchup. The weekly listing differs."
      : "The archive differs from both the frozen matchup and the weekly listing.";
    return `<section class="scheduleArchive"><h3>Archive schedule</h3>
      <strong>${schedulePair(other.away, other.home)}</strong>
      <p>${exactKickoff(other.time)}</p><p>${note}</p></section>`;
  } catch {
    // Keep the two schedules usable without optional archive detail.
    return "";
  }
}

function showSchedule(button, row, { event, changes, index }) {
  const dialog = document.createElement("dialog");
  dialog.id = "scheduleReview";
  dialog.setAttribute("aria-labelledby", "scheduleTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="scheduleTitle">Schedule changed</h2>
    <button autofocus>Close</button></div>
    <small>Event ${esc(row.id)} · Away team first</small>
    <p class="warning">${changes.join(" · ")}</p>
    <div class="schedulePair">
      <section><h3>Frozen matchup</h3>
        <strong>${schedulePair(row.away, row.home)}</strong>
        <p>${exactKickoff(row.time)}</p></section>
      <section><h3>Weekly report · Week ${event.week}</h3>
        <strong>${schedulePair(event.away, event.home)}</strong>
        <p>${exactKickoff(event.start)}</p></section>
    </div>
    <p>Weekly file updated ${stamp(row.weeklyAt)} · <span data-file-age="${index}"></span></p>
    ${scheduleArchive(row, event)}
    <p>The original matchup stays in the frozen sample without a grade. A result for a different kickoff or team order cannot confirm this forecast.</p>`;
  document.body.append(dialog);
  showReview(dialog, button);
}

// Device time can prompt a new review. Only a new build can change a disposition.
const pendingFilters = {
  recheck: "Recheck pending games",
  recheckKickoff: "Pending · Kickoff reached",
  recheckOld: "Pending · File over 24h",
  recheckMissing: "Pending · No listing",
};
const pendingMessages = {
  recheckKickoff: "Kickoff reached · result unknown",
  recheckOld: "Weekly file over 24 hours old",
  recheckMissing: "No weekly listing",
};

function pendingLabel(reasons = []) {
  return reasons.map((key) => " · " + pendingMessages[key]).join("");
}

function refreshPendingChecks(now) {
  const summary = $("pendingRecheck");
  const checks = new Map();
  if (!summary) return checks;
  for (const row of d.forward.audit) {
    if (row.status !== "Pending") continue;
    const reasons = [];
    if (!row.weeklyAt) reasons.push("recheckMissing");
    else if (stale(row.weeklyAt, 24, now)) reasons.push("recheckOld");
    if (startPassed(row.time, now)) reasons.push("recheckKickoff");
    if (reasons.length) checks.set(row.id, reasons);
  }
  // Count each event once overall, even when kickoff and file warnings overlap.
  const totals = { recheck: checks.size };
  for (const reasons of checks.values()) {
    for (const reason of reasons) totals[reason] = (totals[reason] ?? 0) + 1;
  }
  for (const option of $("auditFilter").options) {
    const key = option.value;
    if (Object.hasOwn(pendingFilters, key))
      setTiming(option, `${pendingFilters[key]} (${totals[key] ?? 0})`);
  }
  const total = d.forward.counts.Pending;
  const noun = total === 1 ? "game" : "games";
  setTiming(
    summary,
    `${checks.size} of ${total} pending ${noun} to recheck in a newer review.`,
  );
  summary.classList.toggle("warning", checks.size > 0);
  return checks;
}

// No weekly ID means there is no file clock or score to inspect. Keep
// the reminder on the original schedule, even if the board also changes.
const listingDueLabel = "Missing listing · Check due";
const listingNextLabel = "Missing listing · Next check";
let auditListingTimes = new Map();
function frozenListingTimes(roster) {
  const times = new Map();
  for (const [id, { row, event }] of roster) {
    if (!event && row.weeklyAt === null && ["Pending", "Unverified"].includes(row.status))
      times.set(id, preciseInstant(row.time, 6));
  }
  return times;
}

function refreshListingChecks(now) {
  const summary = $("auditListingChecks");
  if (!summary) return {};
  const rows = Array.from(auditListingTimes, ([id, time]) => ({ id, time }));
  const { first, groups } = kickoffGroups(rows, now);
  const next = $("auditFilter").querySelector('[value="listingNext"]');
  next.dataset.deadline = first || "";
  setTiming(next, `${listingNextLabel} (${groups.next.size})`);
  setTiming($("auditFilter").querySelector('[value="listingDue"]'),
    `${listingDueLabel} (${groups.passed.size})`);
  setTiming(summary, `Frozen listing checks · ${groups.passed.size} due.` +
    (first ? ` Next check · ${stamp(first)} · ${bookUTC(first)} · ${groups.next.size} at that time.` : ""));
  summary.classList.toggle("warning", groups.passed.size > 0);
  return {
    listingNext: new Set([...groups.next].map((i) => rows[i].id)),
    listingDue: new Set([...groups.passed].map((i) => rows[i].id)),
  };
}

// Match the Data health reminders, but only for a validated original
// matchup that had no weekly score and was not overdue at build time.
const scoreDueLabel = "Six-hour checks since build";
const scoreNextLabel = "Next six-hour check";
const scoreDayLabel = "Next 24 hours · Score checks";
let auditScoreTimes = new Map();
function frozenScoreTimes(roster) {
  const times = new Map();
  const built = preciseInstant(data.built);
  for (const [id, { row, event }] of roster) {
    if (
      !["Pending", "Unverified"].includes(row.status) ||
      !event ||
      row.overdue ||
      scheduleDifferences(row, event).length
    )
      continue;
    const check = scoreCheckTime(event.start, event.result, built);
    if (check) times.set(id, check);
  }
  return times;
}

// Plan per forecast, even if an earlier game in its week starts while
// the file is still recent. Only the validated frozen roster supplies dates.
const planLabel = "Pending · Recheck before kickoff";
let auditFileLimits = new Map();
function pendingFileLimits(roster) {
  const limits = new Map();
  const built = preciseInstant(data.built);
  for (const [id, { row, event }] of roster) {
    if (
      row.status !== "Pending" ||
      !event ||
      event.result !== null ||
      scheduleDifferences(row, event).length
    )
      continue;
    const limit = preciseInstant(row.weeklyAt, 24);
    if (built <= limit && limit < preciseInstant(row.time))
      limits.set(id, limit);
  }
  return limits;
}

function refreshFilePlans(now) {
  const planned = new Set();
  const summary = $("pendingPlan");
  if (!summary) return planned;
  let first = null;
  for (const [id, limit] of auditFileLimits) {
    if (now > limit) continue;
    planned.add(id);
    if (!first || limit < first) first = limit;
  }
  const count = planned.size;
  setTiming(
    $("auditFilter").querySelector('[value="planRefresh"]'),
    `${planLabel} (${count})`,
  );
  summary.hidden = !count;
  setTiming(
    summary,
    count
      ? `Without an update, weekly files would be over 24 hours old at kickoff for ${count} pending game${count === 1 ? "" : "s"}. Next file reaches 24 hours · ${stamp(first)} · ${bookUTC(first)}`
      : "",
  );
  return planned;
}

// Only the current review can supply schedule evidence. A board-only card
// can match the frozen game even when its weekly listing is absent.
const pregameLabel = "Next frozen kickoff";
const pregameNextLabel = "Next frozen schedule recheck";
const pregameDayLabel = "Frozen rechecks in next 24h";
let auditKickoffs = new Map();
function pendingSchedules(roster) {
  const pending = new Map();
  if (!roster.size || !d.forward.counts.Pending) return pending;
  try {
    const built = reviewTime(data.built);
    if (reviewTime(d.generated) > built) return pending;
    const weekly = weeklyMap(d, league, built);
    const weeks = weekCounts(d, weekly, built);
    const coverage = boardWindow(d, weekly, weeks, built);
    const timed = timedBoardIndex(d, weekly, built, coverage);
    if (!laterBoardIndex(timed, weekly, weeks, coverage)) return pending;
    for (const [id, { row }] of roster) {
      if (row.status !== "Pending" || reviewTime(row.time) <= built) continue;
      const card = timed.cards.get(id);
      const exact =
        card &&
        card.time === row.time &&
        card.codes[0] === row.away &&
        card.codes[1] === row.home;
      pending.set(id, {
        start: preciseInstant(row.time),
        weekly: preciseInstant(row.weeklyAt, 24),
        board: exact ? preciseInstant(d.generated, 24) : null,
      });
    }
    return pending;
  } catch {
    // A bad board must not suppress the existing weekly-only checks.
    return new Map();
  }
}

function nextPregame(now) {
  const group = new Map();
  const summary = $("nextPregame");
  if (!summary) return group;
  let next = null;
  for (const [id, entry] of auditKickoffs) {
    if (entry.start <= now) continue;
    if (!next || entry.start < next) {
      next = entry.start;
      group.clear();
    }
    if (entry.start === next) group.set(id, entry);
  }
  const option = $("auditFilter").querySelector('[value="pregame"]');
  option.dataset.deadline = next || "";
  setTiming(option, `${pregameLabel} (${group.size})`);
  summary.hidden = !next;
  function counts(source, missing) {
    const limits = [...group.values()].map((entry) => entry[source]);
    const old = limits.filter((limit) => limit && limit < next).length;
    return `${limits.filter((limit) => !limit).length} ${missing}, ${old} over 24h`;
  }
  setTiming(
    summary,
    next
      ? `${pregameLabel} · ${stamp(next)} · ${bookUTC(next)} · ${group.size} pending. ` +
        `Projected file ages at kickoff if unchanged. Weekly · ${counts("weekly", "missing")}. ` +
        `Board · ${counts("board", "without exact card")}.`
      : "",
  );
  return group;
}

function pregameRechecks(now) {
  const summary = $("pregameRechecks");
  if (!summary) return {};
  const sources = new Map();
  for (const [id, { start, weekly, board }] of auditKickoffs) {
    const needWeek = !weekly || weekly < start;
    const needBoard = !board || board < start;
    if (needWeek || needBoard)
      sources.set(id, needWeek && needBoard ? "both" : needWeek ? "weekly" : "board");
  }
  const rows = d.forward.audit;
  const { first, groups } = kickoffGroups(rows, now, (row) => sources.has(row.id));
  const counts = { weekly: 0, board: 0, both: 0 };
  for (const i of groups.next) counts[sources.get(rows[i].id)]++;
  function update(key, label, indexes) {
    const option = $("auditFilter").querySelector(`[value="${key}"]`);
    // Equal counts can hide one kickoff leaving as another enters.
    option.dataset.deadline = first || "";
    setTiming(option, `${label} (${indexes.size})`);
    return new Set([...indexes].map((i) => rows[i].id));
  }
  summary.hidden = !first;
  setTiming(summary, first
    ? `${pregameNextLabel} · ${stamp(first)} · ${bookUTC(first)}. ` +
      `Weekly only ${counts.weekly}, board only ${counts.board}, both ${counts.both}. ` +
      `${groups.day.size} affected in next 24h.`
    : "");
  return {
    pregameNext: update("pregameNext", pregameNextLabel, groups.next),
    pregameDay: update("pregameDay", pregameDayLabel, groups.day),
  };
}

function pregameCell({ start, weekly, board }) {
  function age(limit, missing) {
    if (!limit) return missing;
    return (limit < start ? "over 24h" : "within 24h") +
      "<br>24h limit · " + bookUTC(limit);
  }
  return "Weekly · " + age(weekly, "no listing") +
    "<br>Board · " + age(board, "no exact card");
}

function refreshAuditChecks(now) {
  const pending = refreshPendingChecks(now);
  const due = new Set();
  const upcoming = new Set();
  const dayChecks = new Set();
  const oldAtCheck = new Set();
  const summary = $("auditScoreChecks");
  if (summary) {
    const end = preciseInstant(now, 24);
    const deadlines = new Set();
    let next = null;
    for (const [id, time] of auditScoreTimes) {
      if (time <= now) {
        due.add(id);
        continue;
      }
      if (!next || time < next) next = time;
      if (time <= end) {
        dayChecks.add(id);
        deadlines.add(time);
      }
    }
    for (const row of d.forward.audit) {
      const time = auditScoreTimes.get(row.id);
      if (!dayChecks.has(row.id) && time !== next) continue;
      if (time === next) upcoming.add(row.id);
      if (stale(row.weeklyAt, 24, time)) oldAtCheck.add(row.id);
    }
    const dayOption = $("auditFilter").querySelector('[value="scoreDay"]');
    // Equal counts can hide a departure and an arrival on the same tick.
    dayOption.dataset.deadline = dayChecks.size ? next : "";
    setTiming(dayOption, `${scoreDayLabel} (${dayChecks.size})`);
    const oldNext = [...upcoming].filter((id) => oldAtCheck.has(id)).length;
    const option = $("auditFilter").querySelector('[value="scoreNext"]');
    option.dataset.deadline = next || "";
    setTiming(option, `${scoreNextLabel} (${upcoming.size})`);
    setTiming(
      $("auditFilter").querySelector('[value="scoreDue"]'),
      `${scoreDueLabel} (${due.size})`,
    );
    setTiming(
      summary,
      `${scoreDueLabel} · ${due.size} to recheck in a newer review.` +
        (next
          ? ` Next check · ${stamp(next)} · ${bookUTC(next)} · ${upcoming.size} game${upcoming.size === 1 ? "" : "s"} · ${oldNext} with a weekly file over 24 hours old at the check if unchanged.`
          : "") +
        (deadlines.size > 1
          ? ` Next 24 hours · ${dayChecks.size} games across ${deadlines.size} deadlines.`
          : ""),
    );
    summary.classList.toggle("warning", due.size > 0);
  }
  return { pending, due, upcoming, dayChecks, oldAtCheck,
    ...refreshListingChecks(now),
    planned: refreshFilePlans(now), pregame: nextPregame(now), ...pregameRechecks(now) };
}

function scoreCheckLabel(id, checks) {
  const next = checks.upcoming?.has(id);
  if (next || checks.dayChecks?.has(id)) {
    const deadline = auditScoreTimes.get(id);
    const age = checks.oldAtCheck.has(id) ? "over 24h old" : "within 24h";
    return ` · ${next ? "Next check" : "Check"} · ${stamp(deadline)} · ${bookUTC(deadline)} · File would be ${age}`;
  }
  return checks.due?.has(id)
    ? " · Recheck score from " + bookUTC(auditScoreTimes.get(id))
    : "";
}

function earlyTrigger(id) {
  return document.querySelector(
    `#auditRows [data-early-event="${CSS.escape(id)}"]`,
  );
}

function updateAuditChecks(now) {
  const selected = $("auditFilter").selectedOptions[0];
  const previous = selected.textContent;
  const deadline = selected.dataset.deadline;
  const checks = refreshAuditChecks(now);
  // Consecutive checks can have equal counts but entirely different games.
  if (previous !== selected.textContent || deadline !== selected.dataset.deadline) {
    const scroll = $("auditRows").querySelector(".scroll");
    const focused = scroll && scroll === document.activeElement;
    const left = scroll?.scrollLeft;
    const files = () => $("auditRows").querySelectorAll("[data-audit-file]");
    const open = new Set(
      [...files()]
        .filter((file) => file.open)
        .map((file) => file.dataset.auditFile),
    );
    const active = document.activeElement?.closest(
      "#auditRows [data-audit-file]",
    )?.dataset.auditFile;
    const earlyId = document.activeElement?.dataset.earlyEvent;
    auditFilter(checks);
    if (earlyId)
      (earlyTrigger(earlyId) || $("auditFilter")).focus({
        preventScroll: true,
      });
    let restore;
    for (const file of files()) {
      if (open.has(file.dataset.auditFile)) file.open = true;
      if (file.dataset.auditFile === active)
        restore = file.querySelector("summary");
    }
    if (active) (restore || $("auditFilter")).focus({ preventScroll: true });
    const next = $("auditRows").querySelector(".scroll");
    if (focused) (next || $("auditFilter")).focus({ preventScroll: true });
    if (scroll && next) next.scrollLeft = left;
    return;
  }
  for (const label of document.querySelectorAll(
    "#auditRows [data-pending-id]",
  )) {
    setTiming(label, pendingLabel(checks.pending.get(label.dataset.pendingId)));
  }
  for (const label of document.querySelectorAll("#auditRows [data-file-plan]"))
    label.hidden = !checks.planned.has(label.dataset.filePlan);
  for (const label of document.querySelectorAll("#auditRows [data-score-due]"))
    setTiming(label, scoreCheckLabel(label.dataset.scoreDue, checks));
}

// Only compare the frozen kickoff with the file available at build time.
// A later device clock cannot make a future source usable.
function unverifiedTiming(row) {
  if (row.status !== "Unverified") return "";
  if (!row.weeklyAt) return "No weekly listing";
  const start = preciseInstant(row.time);
  const file = preciseInstant(row.weeklyAt);
  const built = preciseInstant(data.built);
  if (!start || !file || !built) return "Timing unavailable";
  if (file > built) return "After review build";
  return kickoffTiming(start, file);
}

function kickoffTiming(start, file) {
  if (file === start) return "At kickoff";
  return file < start ? "Before kickoff" : "After kickoff";
}

function auditTimingFilter(unresolved) {
  if (!unresolved.length) return "";
  const counts = new Map();
  for (const row of unresolved) {
    const timing = unverifiedTiming(row);
    counts.set(timing, (counts.get(timing) || 0) + 1);
  }
  const groups = [
    "Before kickoff",
    "At kickoff",
    "After kickoff",
    "No weekly listing",
    "After review build",
    "Timing unavailable",
  ]
    .filter((label) => counts.has(label))
    .map((label) => [label, `${label} (${counts.get(label)})`]);
  return `<label>Weekly file timing for unverified games<select id="auditTiming">${options([["", "Any file timing"], ...groups])}</select></label>`;
}

// Classify only unchanged frozen games using the evidence at build time.
// An invalid archive value is not a second score to compare.
const evidenceLabels = {
  weekly: "Weekly final needed",
  archive: "Archive confirmation needed",
  both: "Both sources needed",
  conflict: "Scores disagree",
};
let auditEvidence = new Map();

function resultEvidence(roster, unresolved) {
  const groups = new Map();
  if (!d.notebookChecks || !Array.isArray(d.audit?.gaps)) return groups;
  for (const row of unresolved) {
    const entry = roster.get(row.id);
    if (entry?.row !== row || !archiveLabels.has(row.archive)) return new Map();
    const event = entry.event;
    if (!event) {
      if (row.reason !== "No weekly listing") return new Map();
    } else if (event.result === "unverified") {
      if (
        !linkedGap(row.id)?.gap.final ||
        row.reason !== unverifiedReasons.get(row.archive)
      )
        return new Map();
    } else if (
      event.result !== null ||
      row.reason !== bookMissingReason(row.weeklyAt, preciseInstant(row.time)) ||
      !(row.overdue ? linkedGap(row.id) : auditEarly.has(row.id))
    )
      return new Map();
    const source = gapEvidence({
      final: event?.result === "unverified",
      archive: row.archive,
      reason: row.reason,
    });
    groups.set(row.id, { source, week: event?.week ?? null, row });
  }
  return groups;
}

function evidenceChoices() {
  const counts = new Map();
  for (const { source } of auditEvidence.values())
    counts.set(source, (counts.get(source) || 0) + 1);
  return Object.entries(evidenceLabels)
    .filter(([key]) => counts.has(key))
    .map(([key, label]) => [key, `${label} (${counts.get(key)})`]);
}

function auditWeekFilter() {
  const weeks = new Map();
  let missing = 0;
  for (const { week, row } of auditEvidence.values()) {
    if (week === null) {
      missing++;
      continue;
    }
    const counts = weeks.get(week) || { total: 0, overdue: 0 };
    counts.total++;
    if (row.overdue) counts.overdue++;
    weeks.set(week, counts);
  }
  if (!weeks.size) return "";
  const choices = [...weeks].sort(([a], [b]) => a - b).map(([week, counts]) =>
    [week, `Week ${week} (${counts.total}) · ${counts.overdue} overdue`]);
  if (missing) choices.push(["missing", `No weekly listing (${missing})`]);
  return `<label>Weekly file for unverified games<select id="auditWeek">${options([["", "All games"], ...choices])}</select></label>`;
}

function auditWeeklyUpdate(row, planned) {
  const listing = auditListingTimes.get(row.id);
  if (listing) return "No listing<br>Listing check · " + bookUTC(listing);
  if (!row.weeklyAt) return "No listing";
  const plannedLimit = auditFileLimits.get(row.id);
  if (plannedLimit)
    return `${stamp(row.weeklyAt)}<span data-file-plan="${esc(row.id)}" ${planned.has(row.id) ? "" : "hidden"}><br>Reaches 24 hours · ${bookUTC(plannedLimit)}<br>Kickoff · ${bookUTC(row.time)}</span>`;
  if (row.status !== "Unverified") return stamp(row.weeklyAt);
  const timing = unverifiedTiming(row);
  if (timing === "Timing unavailable") return timing;
  const evidence = auditEvidence.get(row.id);
  const limit = preciseInstant(row.weeklyAt, 24);
  const linked = evidence?.row === row && evidence.week !== null && limit;
  const age = limit < preciseInstant(data.built) ? "Over" : "Within";
  const file = linked ? `<br>Week ${evidence.week} · ${age} 24h at build` : "";
  return `${stamp(row.weeklyAt)}${file}<details class="gapTiming" data-audit-file="${esc(row.id)}"><summary>File · ${timing}</summary>
    <p>Scheduled kickoff<br>${bookUTC(row.time)}</p>
    <p>Weekly file<br>${bookUTC(row.weeklyAt)}</p>
    ${linked ? `<p>24-hour limit<br>${bookUTC(limit)}</p>` : ""}
    <p>Review built<br>${bookUTC(data.built)}</p></details>`;
}

// Keep the schedule comparison independent of the last Performance view.
const comparisonGrades = new WeakMap();
// The offline review retains the build's archive check, not a second score feed.
let auditGrades = new Map();
function performanceRoster(roster) {
  const f = d.forward;
  try {
    if (d.audit?.inventory && reviewTime(f.generated) <= reviewTime(f.cutoff))
      return roster || currentFrozenRoster(reviewTime(data.built)) || new Map();
  } catch {
    // Missing or malformed clocks cannot establish a pregame forecast.
  }
  return new Map();
}

function confirmedGrades(roster = performanceRoster()) {
  const grades = new Map();
  for (const [id, { row, event, outcome }] of roster) {
    if (
      row.status === "Graded" &&
      row.reason === "Scores agree" &&
      row.archive === "Score recorded" &&
      row.outcome === outcome
    )
      grades.set(id, { row, week: event.week, original: { ...row } });
  }
  return grades;
}

function gradeButton(row, grades = auditGrades) {
  if (grades.get(row.id)?.row !== row) return "";
  return `<br><button data-grade-event="${esc(row.id)}" aria-haspopup="dialog" aria-label="Grade evidence for event ${esc(row.id)}">Grade evidence</button>`;
}

function reviewGrade(button) {
  if (!button.isConnected) return;
  const id = button.dataset.gradeEvent;
  const comparison = button.closest("#scheduleComparison");
  const saved = (
    comparison ? comparisonGrades.get(comparison) : auditGrades
  )?.get(id);
  const grade = confirmedGrades().get(id);
  if (
    !grade ||
    !saved ||
    grade.row !== saved.row ||
    grade.week !== saved.week ||
    !sameOriginal(grade.row, saved.original) ||
    grade.row.outcome !== saved.original.outcome
  )
    return;
  const { row, week } = grade;
  const dialog = document.createElement("dialog");
  dialog.id = "gradeReview";
  dialog.setAttribute("aria-labelledby", "gradeTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="gradeTitle">Grade evidence</h2>
      <button autofocus>Close</button></div>
    <small>Week ${week} · Event ${esc(id)} · Away team first</small>
    <h3>${schedulePair(row.away, row.home)} · ${esc(row.outcome)}</h3>
    <p>The weekly final and original archive score agreed at build time. Both matched the frozen event ID, team order and scheduled kickoff.</p>
    <div class="schedulePair">
      <section><h3>Pregame forecast</h3>
        <p>Snapshot generated<br>${bookUTC(d.forward.generated)}</p>
        <p>Sample selected<br>${bookUTC(d.forward.cutoff)}</p>
        <p>Scheduled kickoff<br>${bookUTC(row.time)}</p></section>
      <section><h3>Result confirmation</h3>
        <p>Weekly file generated<br>${bookUTC(row.weeklyAt)}</p>
        <p>Review built<br>${bookUTC(data.built)}</p>
        <small>The file time does not establish when the game ended or when the archive received the score.</small></section>
    </div>
    <p>This non-tied result counts once in each of the three forecast comparisons. Filters do not change the sample.</p>`;
  document.body.append(dialog);
  showReview(dialog, button);
}

// Between kickoff and the six-hour check there is no result-gap row.
// Only the current validated weekly listing can supply this evidence.
let auditEarly = new Map();
function earlyEvidence(roster) {
  const links = new Map();
  if (!d.notebookChecks || !Array.isArray(d.audit?.gaps)) return links;
  for (const [id, { row, event }] of roster) {
    if (
      row.status !== "Unverified" ||
      event?.missingWindow !== "First six hours" ||
      !row.archive ||
      row.reason !== bookMissingReason(row.weeklyAt, preciseInstant(row.time))
    )
      continue;
    const index = d.audit.inventory.weeks.findIndex(
      (w) => w.week === event.week,
    );
    links.set(id, {
      index,
      early: true,
      gap: {
        id,
        week: event.week,
        away: event.away,
        home: event.home,
        time: event.start,
        updated: row.weeklyAt,
        reason: row.reason,
        archive: row.archive,
        final: false,
      },
    });
  }
  return links;
}

function earlyButton(id) {
  if (!auditEarly.has(id)) return "";
  return `<br><button type="button" data-early-event="${esc(id)}" aria-haspopup="dialog" aria-label="Weekly evidence for event ${esc(id)}">Weekly evidence</button>`;
}

function reviewEarly(button) {
  const link = earlyEvidence(performanceRoster()).get(
    button.dataset.earlyEvent,
  );
  if (link) showGapReview(button, link);
}

function auditTable(rows, checks = {}, showPregame = false) {
  const { pending = new Map(), planned = new Set() } = checks;
  if (!rows.length) return "<p>No games match this filter.</p>";
  return table(
    [
      "Teams and event ID",
      "Status and outcome",
      "Scheduled start (ET)",
      ...(showPregame ? ["File ages at kickoff if unchanged"] : []),
      "Reason at build",
      "Archive",
      "Weekly update (ET)",
    ],
    rows.map((r) => [
      esc(r.away) +
        " vs " +
        esc(r.home) +
        (r.id
          ? "<br>Event " +
            esc(r.id) +
            gapButton(r.id) +
            earlyButton(r.id) +
            scheduleButton(r)
          : ""),
      esc(r.status) +
        (r.status === "Pending"
          ? `<span class="warning" data-pending-id="${esc(r.id)}">${pendingLabel(pending.get(r.id))}</span>`
          : "") +
        (auditScoreTimes.has(r.id)
          ? `<span class="warning" data-score-due="${esc(r.id)}">${scoreCheckLabel(r.id, checks)}</span>`
          : "") +
        (r.outcome && r.status === "Graded"
          ? "<br>" + esc(r.outcome) + gradeButton(r)
          : "") +
        (r.overdue
          ? '<br><span class="warning">Score missing after 6+ hours</span>'
          : ""),
      stamp(r.time),
      ...(showPregame ? [pregameCell(auditKickoffs.get(r.id))] : []),
      changedListing(r)?.changes.join("<br>") ?? esc(r.reason),
      esc(r.archive),
      auditWeeklyUpdate(r, planned),
    ]),
  );
}
function scheduleMatches(row, query) {
  const listing = changedListing(row);
  if (!listing) return false;
  const { event, changes } = listing;
  return [event.away, event.home, ...changes].some((x) =>
    x?.toLowerCase().includes(query),
  );
}
function auditFilter(checks = refreshAuditChecks(reviewClock())) {
  const filter = $("auditFilter").value;
  const evidence = $("auditEvidence")?.value;
  const week = $("auditWeek")?.value;
  const timing = $("auditTiming")?.value;
  const reason = $("auditReason").value;
  const archive = $("auditArchive").value;
  const outcome = $("auditOutcome").value;
  const q = $("auditQuery").value.trim().toLowerCase();
  const exactId = exactEventId(q);
  // Check membership before applying dropdowns. A hidden game is still in the sample.
  const matches = d.forward.audit.filter((row) => {
    if (!q) return true;
    if (exactId) return row.id?.toLowerCase() === exactId;
    return (
      [row.away, row.home, row.id, row.reason].some((x) =>
        x?.toLowerCase().includes(q),
      ) || scheduleMatches(row, q)
    );
  });
  const pregame = ["pregame", "pregameNext", "pregameDay"].includes(filter);
  function matchesStatus(row) {
    if (pregame || filter === "listingDue" || filter === "listingNext")
      return checks[filter].has(row.id);
    if (filter === "planRefresh") return checks.planned.has(row.id);
    if (filter === "earlyScore") return auditEarly.has(row.id);
    if (filter === "scoreDue") return checks.due.has(row.id);
    if (filter === "scoreNext") return checks.upcoming.has(row.id);
    if (filter === "scoreDay") return checks.dayChecks.has(row.id);
    if (filter === "recheck") return checks.pending.has(row.id);
    if (Object.hasOwn(pendingMessages, filter))
      return checks.pending.get(row.id)?.includes(filter);
    if (filter === "overdue") return row.overdue;
    return !filter || row.status === filter;
  }
  const rows = matches.filter((r) => {
    const entry = auditEvidence.get(r.id);
    if (evidence && entry?.source !== evidence) return false;
    if (week && (!entry || String(entry.week ?? "missing") !== week)) return false;
    return (
      matchesStatus(r) &&
      (!timing || unverifiedTiming(r) === timing) &&
      (!reason || r.reason === reason) &&
      (!archive || r.archive === archive) &&
      (!outcome || (r.outcome || "Unconfirmed") === outcome)
    );
  });
  if (filter === "scoreDay")
    rows.sort((a, b) =>
      auditScoreTimes.get(a.id).localeCompare(auditScoreTimes.get(b.id)),
    );
  let status = rows.length + " of " + d.forward.size + " games";
  if (exactId && !rows.length)
    status += matches.length
      ? " · This event is hidden by filters."
      : " · This ID is outside this frozen sample.";
  setTiming($("auditCount"), status);
  $("auditRows").innerHTML = auditTable(rows, checks, pregame);
}
function forwardPanel(f) {
  if (!f)
    return "<article><h2>Forward test unavailable</h2><p>The required pregame snapshot is missing or outside this season.</p></article>";
  const labels = ["Raw board", "Adjusted board", "Market"];
  const roster = performanceRoster();
  auditGrades = confirmedGrades(roster);
  auditEarly = earlyEvidence(roster);
  auditListingTimes = frozenListingTimes(roster);
  auditScoreTimes = frozenScoreTimes(roster);
  auditFileLimits = pendingFileLimits(roster);
  auditKickoffs = pendingSchedules(roster);
  const outcomes = new Map();
  for (const row of f.audit) {
    const label = row.outcome || "Unconfirmed";
    outcomes.set(label, (outcomes.get(label) || 0) + 1);
  }
  const reasons = new Map();
  for (const row of f.audit)
    reasons.set(row.reason, (reasons.get(row.reason) || 0) + 1);
  const unresolved = f.audit.filter((r) => r.status === "Unverified");
  auditEvidence = resultEvidence(roster, unresolved);
  const choices = evidenceChoices();
  const recorded = unresolved.filter(
    (r) => r.archive === "Score recorded",
  ).length;
  const late = f.audit.filter((r) => r.overdue).length;
  const statuses = [...new Set(f.audit.map((r) => r.status))].map((v) => [
    v,
    v,
  ]);
  if (f.counts.Pending) statuses.push(...Object.entries(pendingFilters));
  if (auditKickoffs.size) statuses.push(
    ["pregame", pregameLabel],
    ["pregameNext", pregameNextLabel],
    ["pregameDay", pregameDayLabel],
  );
  if (auditFileLimits.size) statuses.push(["planRefresh", planLabel]);
  if (auditListingTimes.size)
    statuses.push(["listingNext", listingNextLabel], ["listingDue", listingDueLabel]);
  if (auditEarly.size)
    statuses.push([
      "earlyScore",
      `First six hours at build (${auditEarly.size})`,
    ]);
  if (auditScoreTimes.size)
    statuses.push(
      ["scoreNext", scoreNextLabel],
      ["scoreDay", scoreDayLabel],
      ["scoreDue", scoreDueLabel],
    );
  if (late)
    statuses.push(["overdue", `Score missing after 6+ hours (${late})`]);
  return `<article><small>FORWARD TEST · FIXED DEC 13, 2026 SAMPLE</small>
    <h2>${f.graded} of ${f.size} games graded</h2>
    <p>Forecast snapshot ${stamp(f.generated)} · Selected ${stamp(f.cutoff)}. Frozen prices and forecasts remain together even if the market moves.</p>
    ${
      f.graded
        ? `<p>All three sources use the same ${f.graded} verified, non-tied games. Lower scores are better. ${f.graded < f.size ? "This is a partial sample." : ""}</p>` +
          table(
            ["Source", "Brier score", "Log loss"],
            f.results.map((r, i) => [
              labels[i],
              val(r.brier, 4),
              val(r.loss, 4),
            ]),
            "Frozen prospective Brier score and log loss",
          )
        : '<div class="finding">No eligible binary results yet. This test is separate from the historical results above.</div>'
    }
    <p>${Object.entries(f.counts)
      .map(([k, v]) => esc(k) + " · " + v)
      .join(" &nbsp; / &nbsp; ")}</p>
    ${unresolved.length ? `<p>${recorded} of ${unresolved.length} unverified games have a score in a matching archive entry. Verification still requires agreement with a post-kickoff weekly file. Where available, open the file timing under Weekly update for exact UTC timestamps.</p>` : ""}
    ${choices.length ? `<section id="resultSources" aria-labelledby="sourceHeading">
      <h3 id="sourceHeading">Unverified games at build time</h3>
      <p>Each game appears once. Check for a weekly final and a valid score in a unique original archive entry. If both sources report different scores for the same matchup, check for a correction.</p>
      <p id="sourceAction">Choose a group to replace the review filters and keep your search.</p>
      ${choices.map(([key, label]) => `<button type="button" data-evidence="${key}" aria-controls="forwardAudit" aria-describedby="sourceAction">${label}</button>`).join(" ")}
    </section>` : ""}
    ${late ? `<p class="warning">${late} weekly ${late === 1 ? "listing" : "listings"} still lacked a score at least six hours after scheduled kickoff. A delay does not establish a final result.</p>` : ""}
    ${
      f.snapshotDigest
        ? `<details id="panelChanges"><summary>Compare frozen grades with an earlier review</summary>
    <p>Choose an earlier private HTML review with this feature for the same ${league.toUpperCase()} sample. Weekly listings are counted by event ID. A new listing may still have different teams or a changed kickoff. Grade changes, reversed winners and exclusion reasons are reviewed separately. Archive status changes appear when both files include that check. Score changes that leave the winner unchanged appear separately from grade changes.</p>
    <label>Earlier review (HTML)<input type="file" id="priorPanel" accept=".html,text/html"></label>
    <p>Files stay on this device. Earlier records are user supplied and cannot change these grades.</p>
    <p id="panelStatus" role="status"></p><div id="panelRows"></div></details>`
        : ""
    }
    ${f.counts.Pending ? '<p id="pendingRecheck" role="status" aria-atomic="true"></p>' : ""}
    ${auditKickoffs.size ? '<p id="nextPregame" role="status" aria-atomic="true"></p><p id="pregameRechecks" role="status" aria-atomic="true"></p>' : ""}
    ${auditFileLimits.size ? '<p id="pendingPlan" role="status" aria-atomic="true" hidden></p>' : ""}
    ${auditScoreTimes.size ? '<p id="auditScoreChecks" role="status" aria-atomic="true"></p>' : ""}
    ${auditListingTimes.size ? '<p id="auditListingChecks" role="status" aria-atomic="true"></p>' : ""}
    <details id="forwardAudit"><summary>Review all ${f.size} games</summary>
    <p>Statuses reflect the file build time, ${stamp(data.built)}. A missing weekly listing means the second source has no matching event yet. Only graded games enter the comparison.</p>
    ${auditListingTimes.size ? `<p>Choose <strong>${listingDueLabel}</strong> for games still missing from this review’s weekly files six hours after the original kickoff, or <strong>${listingNextLabel}</strong> for the next group. Your device clock advances the reminders. Check a newer schedule before looking for a result.</p>` : ""}
    ${auditKickoffs.size ? `<p>Choose <strong>${pregameLabel}</strong> for every pending game at the next scheduled start. Each source must match the frozen event ID, ordered teams and kickoff. File ages assume no updates. For missing sources or files over 24 hours old at kickoff, choose <strong>${pregameNextLabel}</strong> for the first affected start or <strong>${pregameDayLabel}</strong> for all affected games in the coming day. These groups advance on your device without changing any grade.</p>` : ""}
    ${f.counts.Pending ? "<p>Under Filter by status, choose Recheck pending games for current warnings, or select a pending group by kickoff, weekly file age or missing listing. A game can appear in two groups and counts once in the total. These reminders update on this device and cannot confirm a result.</p>" : ""}
    ${auditFileLimits.size ? `<p>Select <strong>${planLabel}</strong> for recent files that would pass 24 hours before the frozen kickoff. Only matching IDs, team order and kickoffs qualify. These games stay separate from current warnings. Rebuild the review to check for updates.</p>` : ""}
    ${auditEarly.size ? "<p>Choose <strong>First six hours at build</strong> to find games still awaiting a weekly score shortly after scheduled kickoff. Open <strong>Weekly evidence</strong> for the file time, archive status and six-hour check. The check cannot confirm a final.</p>" : ""}
    ${auditScoreTimes.size ? `<p>Select <strong>${scoreNextLabel}</strong> for all games at the next deadline, including scheduled games that have yet to start. Choose <strong>${scoreDayLabel}</strong> to see checks in deadline order through the next 24 hours. Both groups advance with your device clock. Select <strong>${scoreDueLabel}</strong> to find games whose six-hour mark has passed since this review was built. Only weekly listings matching the frozen ID, team order and kickoff qualify. These reminders exclude games already overdue at build time. Build a new review to check for scores.</p>` : ""}
    <p>The weekly update is the file generation time. A file from kickoff or earlier cannot confirm a final. A later file may still lack a score. Filter counts cover the full sample.</p>
    <p>Archive status checks the original teams and kickoff independently. A recorded score alone cannot confirm a final. The board update does not tell us when a score was added.</p>
    <p>Teams appear away first. Only verified outcomes are shown. Ties stay outside binary scoring. Filters leave the scores above unchanged.</p>
    ${f.counts["Schedule changed"] ? "<p>Choose <strong>Compare schedules</strong> to check the frozen matchup against the weekly report. Search either set of team codes or a change such as kickoff pending.</p>" : ""}
    <label>Find a team code, event ID or reason<input id="auditQuery" type="search" aria-describedby="auditSearchHelp"></label>
    <p id="auditSearchHelp">For an exact match, enter Event followed by a space and the full ID.</p>
    <label>Verified outcome<select id="auditOutcome">${options([["", "All outcomes"], ...Array.from(outcomes, ([label, n]) => [label, label + " (" + n + ")"])])}</select></label>
    <label>Filter by status<select id="auditFilter">${options([["", "All games"], ...statuses])}</select></label>
    ${choices.length ? `<label>Result checks for unverified games<select id="auditEvidence">${options([["", "All games"], ...choices])}</select></label>` : ""}
    <label>Filter by reason<select id="auditReason">${options([["", "All reasons"], ...Array.from(reasons, ([r, n]) => [r, r + " (" + n + ")"])])}</select></label>
    ${auditWeekFilter()}
    ${auditTimingFilter(unresolved)}
    ${archiveFilter("auditArchive", f.audit)}
    <button type="button" id="clearAuditFilters" aria-controls="auditRows" aria-describedby="auditCount">Clear forecast filters and keep search</button>
    <p id="auditCount" role="status" aria-atomic="true">${f.size} of ${f.size} games</p>
    <div id="auditRows">${auditTable(f.audit)}</div></details>
    <p>Refresh the file to check new finals. Missing results, changes in kickoff or team identity and ties are excluded. Small samples cannot demonstrate a lasting advantage.</p></article>`;
}
function probabilityTiming({ n, probabilityTiming: timing }) {
  if (!n || timing === undefined) return "";
  const bands = [
    ["under1", "Under 1 hour"],
    ["under6", "1 to under 6 hours"],
    ["under24", "6 to under 24 hours"],
    ["atLeast24", "24 hours or more"],
  ];
  const columns = ["sameMinute", "earlier", "latestDiffers"];
  const unavailable = "<p>Freeze timing unavailable. Check the scored game counts.</p>";
  if (!timing || typeof timing !== "object" || Array.isArray(timing)) return unavailable;
  let total = 0;
  for (const [key, group] of Object.entries(timing)) {
    if (
      !bands.some(([band]) => band === key) ||
      !group || typeof group !== "object" || Array.isArray(group)
    )
      return unavailable;
    for (const [column, count] of Object.entries(group)) {
      if (!columns.includes(column) || !Number.isSafeInteger(count) || count < 0)
        return unavailable;
      total += count;
    }
  }
  if (total !== n) return unavailable;
  return `<h4>When were the scored probabilities frozen?</h4>
    <p>Each scored game appears once. The columns compare the archived teams and kickoff with the last eligible live entry for that game ID at or before the freeze. Log and freeze times use UTC minutes.</p>
    ${table(
      ["Freeze before kickoff", "Match in freeze minute", "Earlier match", "Latest entry differs"],
      bands.map(([key, label]) => [
        label,
        ...columns.map((column) => timing[key]?.[column] ?? 0),
      ]),
      "Retrospective probability freeze timing",
    )}
    <p><strong>Latest entry differs</strong> means the last entry had different teams or kickoff. An earlier entry matched, so the game stays in the comparison. Matching schedules alone cannot confirm that forecast values were identical.</p>`;
}

function probabilityCoverage(v) {
  if (!v.probabilityExclusions) return "";
  // Count unverified games from the weekly schedule. The archive can contain
  // several entries for one event, or no entry for a reported final.
  const unavailable =
    "<p>Probability coverage unavailable. Check the weekly and scoring totals.</p>";
  if (!Array.isArray(d.audit?.gaps)) return unavailable;
  const finals = d.audit.gaps.filter((row) => row.final);
  const verified = d.audit.verified;
  const exclusions = Object.entries(v.probabilityExclusions);
  if (
    ![v.n, verified, v.finals, ...Object.values(v.probabilityExclusions)].every(
      (n) => Number.isSafeInteger(n) && n >= 0,
    ) ||
    new Set(finals.map((row) => row.id)).size !== finals.length ||
    finals.length + verified !== v.finals ||
    exclusions.reduce((n, [, count]) => n + count, v.n) !== verified
  )
    return unavailable;
  if (!v.finals) return "<p>No weekly finals available for probability scoring.</p>";
  const gaps = new Map();
  for (const { reason } of finals)
    gaps.set(reason, (gaps.get(reason) || 0) + 1);
  return `<details id="probabilityCoverage">
    <summary>Probability coverage · ${v.n} of ${v.finals} weekly finals scored</summary>
    <p>Each weekly final counts once. The archive confirmed ${verified} finals by event ID, teams, kickoff and score. Games awaiting a weekly score are outside this table.</p>
    ${table(
      ["Weekly final", "Reason", "Games"],
      [
        ...Array.from(gaps, ([reason, count]) => [
          "Unverified",
          `<button data-final-reason="${esc(reason)}" aria-label="${esc(reason)} · Review in Data health">${esc(reason)}</button>`,
          count,
        ]),
        ...exclusions.map(([reason, count]) => [
          "Verified · excluded",
          esc(reason),
          count,
        ]),
        ["Verified · scored", "Included in comparison", v.n],
      ],
      "Retrospective probability coverage by weekly final",
    )}
    <p>A freeze records the pregame forecast. Scoring requires a matching live entry at or before that freeze. Reconstructed entries, flagged timestamps and entries at or after kickoff cannot qualify. Archive and log totals below count records and can differ from game counts.</p>
    ${probabilityTiming(v)}
  </details>`;
}

function reviewFinalReason(reason) {
  page = "Health";
  configure();
  if ($("gapTiming")) $("gapTiming").value = "Unverified final";
  $("gapReason").value = reason;
  $("resultGaps").open = true;
  filterGaps({ resetRange: true });
  const back = document.createElement("button");
  back.id = "returnProbability";
  back.textContent = "Back to probability coverage";
  back.dataset.returnReason = reason;
  $("gapTeam").closest("label").before(back);
  $("gapReason").focus();
}

function pointTiming(v) {
  if (!v.pointTiming) return "";
  const { oneHour, day } = v.pointTiming;
  const headers = ["Time before kickoff", "1h cutoff", "24h cutoff"];
  const counts = (label, key, field, both = true) => [
    label,
    oneHour[field][key] ?? 0,
    both ? (day[field][key] ?? 0) : "—",
  ];
  let html = "";
  if (v.nPoint) {
    html += `<h4>When were the included forecasts recorded?</h4>
      <p>The cutoff sets the minimum lead time. Each column counts the included entries above. A dash marks a time range that cannot qualify.</p>
      ${table(
        headers,
        [
          counts("1 to under 6 hours", "under6", "lead", false),
          counts("6 to under 24 hours", "under24", "lead", false),
          counts("24 to under 48 hours", "under48", "lead"),
          counts("48 hours or more", "atLeast48", "lead"),
        ],
        "Recorded time before kickoff",
      )}`;
  }
  if (v.pointCoverage.oneHour.matchup || v.pointCoverage.day.matchup) {
    html += `<h4>Which schedule details differed?</h4>
      <p>These games are already counted under <strong>Teams or kickoff differ</strong>. Team differences include a reversal of home and away.</p>
      ${table(
        ["Mismatch", "1h cutoff", "24h cutoff"],
        [
          counts("Teams only", "teams", "mismatch"),
          counts("Kickoff only", "kickoff", "mismatch"),
          counts("Both differ", "both", "mismatch"),
        ],
        "Schedule mismatches by cutoff",
      )}`;
  }
  return html;
}

function pointCoverage(v) {
  const coverage = v.pointCoverage;
  if (!coverage) return "";
  const { verified, oneHour, day, pairs } = coverage;
  const { reused = 0, unchanged = 0, changed = 0 } = pairs;
  const total = v.revisions[0];
  return `${total ? `<p id="forecastEntries">${changed + unchanged} of ${total} comparisons used a later entry. Adjusted margin changed in ${changed} and stayed the same in ${unchanged}. Both cutoffs used the same entry for ${reused} ${reused === 1 ? "game" : "games"}.</p>` : ""}
    <details id="pointCoverage"><summary>Point forecast coverage · ${v.nPoint} of ${verified} verified finals</summary>
    <p>Start with weekly finals confirmed by the archive, including ties. The one-hour column shows which games qualify for the error table. The 24-hour column starts with those games and checks for an eligible earlier forecast.</p>
    ${table(
      ["Games", "1 hour", "24 hours"],
      [
        ["Considered", verified, v.nPoint],
        ["No eligible live entry", oneHour.missing ?? 0, day.missing ?? 0],
        ["Teams or kickoff differ", oneHour.matchup ?? 0, day.matchup ?? 0],
        ["Missing or invalid values", oneHour.invalid ?? 0, day.invalid ?? 0],
        ["Included", v.nPoint, total],
      ],
      "Verified finals by forecast cutoff",
    )}
    <p>Each cutoff uses the latest eligible live entry based on its logged kickoff. The selected teams and kickoff must match the verified game. A mismatch or invalid value excludes the game at that step without substituting an older entry. The one-hour check requires all six margin and total values. The 24-hour check uses only adjusted margin.</p>
    ${pointTiming(v)}
    <p>The log records changes. Reusing one entry at both cutoffs adds a zero to the average change. It does not tell us when the source last refreshed. Probability scoring has separate exclusions.</p></details>`;
}

function performanceView() {
  const v = d.evaluation;
  if (!v)
    return "<article><h2>Basketball forecasting is under review</h2><p>No validated basketball probabilities are included. Select NFL or CFB for the football evaluation.</p></article>";
  const labels = ["Raw board", "Adjusted board", "Market"];
  const s = v.sensitivity;
  return `<article><small>RETROSPECTIVE · ${v.start || "—"} TO ${v.end || "—"} UTC</small>
    <h2>Home win probability</h2><p>${v.n} matched games from ${v.finals} schedule finals · Last eligible frozen board before kickoff. Lower scores are better.</p>
    ${table(
      ["Source", "Brier score", "Log loss"],
      v.evaluations.map((r, i) => [labels[i], val(r.brier, 4), val(r.loss, 4)]),
      "Retrospective Brier score and log loss",
    )}
    ${probabilityCoverage(v)}
    ${s ? `<div class="finding">Adjusted minus market Brier score · ${val(s[1], 4)}. Leaving out one of ${s[0]} calendar weeks at a time gives ${val(s[2], 4)} to ${val(s[3], 4)}.</div>` : ""}
    <p>Negative differences favor the adjusted board. This sensitivity check is not a confidence interval. The forecasts use market information, can span multiple model versions and cover only part of the season. Even raw board probabilities can incorporate market inputs. These are paired comparisons, not independent market tests.</p>
    <details><summary>Calibration and definitions</summary>
    <p>Brier score averages squared probability errors. Log loss penalizes confident misses more strongly. Calibration compares average forecasts with observed home wins. Sparse bins are unstable.</p>
    ${v.evaluations
      .map(
        (e, i) =>
          "<h3>" +
          labels[i] +
          "</h3>" +
          table(
            ["Range", "Games", "Predicted", "Observed"],
            e.bins.map(([j, n, p, y]) => [
              j * 20 + "–" + (j + 1) * 20 + "%",
              n,
              pct(p),
              pct(y),
            ]),
            labels[i] + " retrospective calibration",
          ),
      )
      .join("")}</details>
    <h3>Point errors · ${v.nPoint} games</h3><p>Latest live entry at least one hour before kickoff. MAE is average absolute error. RMSE weights large misses more heavily. All values are points.</p>
    ${table(["Source", "Margin MAE", "Margin RMSE", "Total MAE", "Total RMSE"], v.point.length ? labels.map((label, i) => [label, ...[...v.point[i], ...v.point[i + 3]].map((x) => val(x, 2))]) : [])}
    ${
      v.revisions[0]
        ? `<h3>Forecast comparison · ${v.revisions[0]} games</h3>
    <p>For games eligible at both cutoffs, adjusted margin MAE was ${val(v.revisions[1], 2)} points at the 24-hour cutoff and ${val(v.revisions[2], 2)} at the one-hour cutoff. The mean absolute change was ${val(v.revisions[3], 2)} points. No cause is inferred.</p>`
        : ""
    }
    ${pointCoverage(v)}
    <details><summary>Coverage and exclusions</summary><p>Inspected ${v.archived} archive entries including upcoming games. Exclusions below apply to probability evaluation. Log rows are counted separately. No bets or selected plays enter this comparison.</p>
    ${table(["Archive exclusion", "Entries"], Object.entries(v.omitted))}${table(["Log exclusion", "Rows"], Object.entries(v.logChecks))}
    <p>Matching requires consistent score, kickoff, side IDs and pregame timing. A live record must precede or coincide with the freeze. Feature arrival times still need a separate audit.</p></details></article>${forwardPanel(d.forward)}`;
}
function health() {
  return `<article><small>STATIC SNAPSHOT · ${stamp(data.built)}</small><h2>Source coverage</h2>
    <p>${d.games.length} board games at build time${d.weeklyListings?.length ? " · " + d.weeklyListings.length + " additional schedule-only listings" : ""} · ${Object.keys(d.teams).length} rated teams · ${d.conflicts} excluded schedule entries.</p>
    <h3>Schedule · ${stamp(d.generated)}</h3><p>${football ? "Football board matched against weekly dashboard files when available. " + d.games.filter((g) => g.matched).length + " games confirmed in both. The college postseason may be board-only. " + d.unresolved + " weekly games lacked one or more team keys." : "Basketball dashboard built from hoopR schedule and team boxes. Only games with rated teams and verified times are included."}</p>
    ${idOverlapPanel()}
    ${excludedBoardPanel()}
    ${scheduleSummary()}
    <h3>Ratings · ${stamp(d.ratedAt)}</h3><p>${coverage()}. ${method()}</p>
    <p>${football ? "Football performance uses historical board archives and live forecast logs. Injury counts, when shown, summarize recent NFL feed entries. Wind comes from the board forecast." : "Basketball game histories omit opponents outside this dataset."}</p>
    <h3>Source revisions</h3><p>${
      Object.entries(d.sources || {})
        .map(([k, v]) => esc(k) + " · " + esc(v))
        .join(" / ") || "Local files without Git identifiers"
    }</p>
    <p>Team summaries and comparisons adapted from the owner’s dashboards. ${football ? 'NFL data via nflverse, college data via cfbfastR and SportsDataverse. NFL listings via ESPN. Weather data by <a href="https://open-meteo.com/">Open-Meteo</a>.' : "Basketball data via hoopR and SportsDataverse."} <a href="https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DATA-USE.md">Data use</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0 where applicable</a>.</p>
    <h3>Privacy and limits</h3><p>This file does not refresh. To build another private snapshot, run refresh.py from your project checkout. Dates and times use Eastern time unless marked UTC. Saved entries stay in this browser. No private model weights, live odds or individual player records are included. Keep this review copy private.</p>
    <button id="clear">Clear local notebook</button></article>`;
}
function render() {
  $("season").textContent =
    league.toUpperCase() + "   /   " + d.season + " SEASON";
  $("heading").textContent = titles[page];
  document
    .querySelectorAll("nav button")
    .forEach((b) => b.setAttribute("aria-pressed", b.dataset.page === page));
  $("filters").hidden = !["Board", "Saved", "Teams"].includes(page);
  $("eventHelp").hidden = !football || page !== "Board";
  if ($("eventHelp").hidden) $("search").removeAttribute("aria-describedby");
  else $("search").setAttribute("aria-describedby", "eventHelp");
  $("sort").hidden = page !== "Teams";
  $("date").hidden = page === "Teams";
  $("status").innerHTML =
    `<strong id="sessionWarning">${local ? "" : "Session only · storage unavailable. "}</strong>` +
    '<strong class="warning" id="scheduleAge"></strong>' +
    (football ? "Board as of " : "Schedule as of ") +
    stamp(d.generated) +
    " · " +
    coverage() +
    " · No live updates" +
    (d.audit
      ? "<br><strong>Next 7 days at build time</strong> · " +
        (d.audit.expected
          ? d.audit.matched +
            " of " +
            d.audit.expected +
            " weekly games matched to the board"
          : "No weekly games to compare") +
        (d.weeklyListings?.length
          ? " · Schedule only " + d.weeklyListings.length
          : "") +
        (d.audit.hidden ? ` · Unavailable in Matchups ${d.audit.hidden}` : "") +
        " · Board-only games " +
        d.audit.onlyBoard +
        '<span id="weeklyAge"></span>' +
        (page === "Board" && d.audit.matched
          ? ' <button type="button" id="browseStaleMatches" hidden></button> <button type="button" id="browseMatchLimit" hidden></button>'
          : "") +
        '<strong id="windowAge"></strong>' +
        (["Board", "Health"].includes(page) && d.audit.inventory?.lastStart
          ? ' <button id="browseSoon" aria-describedby="windowAge" hidden>Review these starts</button> <button id="browseEntries" hidden></button>'
          : "") +
        (d.audit.inventory?.unlisted.length || d.audit.inventory?.gaps.length
          ? '<strong class="warning"> · Check weekly file gaps</strong>'
          : "") +
        " · Late score reports at build time " +
        d.audit.overdue +
        scoreGapShortcuts(d.audit) +
        '<span class="warning" id="scoreReminder"></span>' +
        (page === "Board" && d.audit.starts.length
          ? ' · <button id="browseStarts">Check 7-day coverage</button> <button type="button" id="browseRefreshDay" hidden></button>'
          : ' · <button data-page="Health">Check coverage</button>') +
        (page === "Board" &&
        d.audit.inventory?.lastStart &&
        reviewTime(d.audit.inventory.lastStart) > reviewTime(d.audit.end)
          ? ' · <button id="browseLater">Browse beyond 7 days</button>'
          : "")
      : "");
  // The board and notebook share a view. Keep notebook filters local to
  // the current league and season across board edits, searches and imports.
  const priorQuery = $("bookQuery"),
    priorResult = $("bookFilter")?.value,
    priorComparison = $("bookBoardFilter")?.value,
    priorRefresh = $("bookRefresh")?.value;
  $("view").innerHTML = {
    Board: board,
    Saved: notebook,
    Odds: probabilityLab,
    Teams: rankings,
    Lab: lab,
    Performance: performanceView,
    Health: health,
  }[page]();
  if (
    priorQuery &&
    priorQuery.dataset.scope === $("bookQuery")?.dataset.scope
  ) {
    $("bookQuery").value = priorQuery.value;
    const result = $("bookFilter");
    result.value = priorResult;
    if (result.selectedIndex < 0) result.value = "";
    const comparison = $("bookBoardFilter");
    if (comparison) {
      comparison.value = priorComparison || "";
      if (comparison.selectedIndex < 0) comparison.value = "";
    }
    if ($("bookRefresh")) $("bookRefresh").value = priorRefresh || "";
    filterNotebook();
  }
  if (page === "Board" && auditReturn) {
    ($("match") || $("view")).insertAdjacentHTML(
      "afterbegin",
      '<button id="returnStarts">Back to coverage</button>',
    );
  }
  updateTimes();
  $("sports").hidden = page === "Odds";
  if (page === "Odds") priceUpdate();
  if ($("note")) {
    const saved = notes[key(d.games.find((g) => g.id === selected))];
    $("note").value = saved?.note || "";
    $("chance").value = $("originalEstimate") ? "" : (saved?.chance ?? "");
  }
  if (page === "Board" || page === "Saved") {
    const active = document.querySelector(".list button[aria-pressed=true]");
    if (active)
      active.parentNode.scrollTop =
        active.offsetTop - active.parentNode.firstElementChild.offsetTop;
  }
  if (page === "Lab") {
    for (const [k, v] of Object.entries(query)) $(k).value = v;
    updateLab();
  }
}
function save() {
  const game = d.games.find((g) => g.id === selected);
  const id = key(game);
  const previous = notes[id];
  const input = $("chance");
  const warning = $("originalEstimate");
  // Text edits must not move a note to a revised listing or redate an estimate.
  const blank = input.value === "";
  const keep =
    previous && !input.validity.badInput &&
    (previous.chance === ""
      ? blank && !$("moveNote")?.checked
      : warning
        ? blank
        : !blank && Number(previous.chance) === input.valueAsNumber);
  if (!keep && !input.reportValidity()) return false;
  const edited = new Date().toISOString();
  const estimate = keep
    ? previous
    : {
        ...identity(game),
        chance: blank ? "" : String(input.valueAsNumber),
        ...(blank ? {} : { forecastAt: edited }),
      };
  notes[id] = { ...estimate, note: $("note").value, edited };
  if (warning && !keep) {
    warning.remove();
    input.removeAttribute("aria-describedby");
    $("note").removeAttribute("aria-describedby");
  }
  persist();
  dirty = false;
  $("message").textContent = local
    ? "Saved on this device."
    : "Session only. Storage unavailable.";
  $("save").textContent = "★ Saved";
  $("save").setAttribute("aria-pressed", "true");
  const mark = document.querySelector('.list [aria-pressed="true"] span');
  if (mark && !mark.textContent.includes("★")) mark.textContent += " ★";
  if (!local)
    $("sessionWarning").textContent =
      "Session only. Browser storage unavailable. ";
  return true;
}
function canMove() {
  return !dirty || save();
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  const x = b.dataset;
  if (x.recheckWeek !== undefined) return reviewRecheck(b);
  if (x.gradeEvent !== undefined) return reviewGrade(b);
  if (x.scheduleEvent !== undefined) return reviewSchedule(b);
  if (x.duplicateEvent !== undefined) return reviewDuplicate(b);
  if (x.earlyEvent !== undefined) return reviewEarly(b);
  if (x.gapEvent !== undefined) return reviewGap(b);
  if (x.teamSchedule !== undefined) return openTeamSchedule(b);
  if (x.teamResult !== undefined || x.teamMatch !== undefined) {
    if (page !== "Teams" || !football || !d.audit?.inventory) return;
    const id = x.teamResult ?? x.teamMatch;
    const row = teamScheduleRows(x.scheduleTeam)?.rows.find(r => r.id === id);
    if (x.teamResult !== undefined) {
      if (row?.link) showGapReview(b, row.link, "nearby");
    } else if (row?.card) {
      $("teamSchedule").close();
      openMatchupCard(row.card);
    }
    return;
  }
  if (x.ratingEvent !== undefined) {
    const link = ratingEvidence(x.ratingEvent, x.ratingAway, x.ratingHome, x.ratingStart);
    if (link) showGapReview(b, link, "nearby");
    return;
  }
  if (x.nearbyEvent !== undefined) {
    const link = nearbyEvidence(x.nearbyMatch, x.nearbyTeam, x.nearbyEvent);
    if (link) showGapReview(b, link, "nearby");
    return;
  }
  if (x.bookSchedule !== undefined) return reviewBookSchedule(b);
  if (x.bookEvent !== undefined) return reviewNotebookEvidence(b);
  if (x.historyEvent !== undefined || x.weeklyHistory !== undefined)
    return compareListing(b);
  if (x.pendingWeek !== undefined)
    return openListings("pending", x.pendingWeek, {
      query: x.pendingEvent ? "Event " + x.pendingEvent : "",
    });
  if (x.olderWindow !== undefined)
    return showStarts("", "", { freshness: "old", upcoming: x.olderWindow });
  if (x.olderLater !== undefined)
    return openListings("later", x.olderLater, {
      timing: "upcoming",
      freshness: "old",
    });
  if (x.laterWeek !== undefined) return openListings("later", x.laterWeek);
  if (b.id === "movedReminder") {
    const id = x.event;
    updateScoreChecks(reviewClock());
    if (id && !b.hidden && x.event === id) showScoreCheck(id);
    return;
  }
  if (b.id === "clearScoreQuery" || b.id === "clearEarlyScoreQuery") {
    const prefix = b.id === "clearScoreQuery" ? "score" : "earlyScore";
    $(prefix + "Query").value = "";
    filterScoreChecks(prefix);
    $(prefix + "Query").focus();
    return;
  }
  if (b.id === "clearBookSearch" || b.id === "clearBookResult") {
    $(b.id === "clearBookSearch" ? "bookQuery" : "bookFilter").value = "";
    filterNotebook();
    $("bookQuery").focus();
    return;
  }
  if (b.id === "clearAuditFilters" || x.evidence !== undefined) {
    for (const select of $("forwardAudit").querySelectorAll("select"))
      select.value = "";
    if (x.evidence !== undefined) {
      $("forwardAudit").open = true;
      $("auditEvidence").value = x.evidence;
      $("auditEvidence").focus();
    }
    return auditFilter();
  }
  if (b.id === "revealGap") {
    filterGaps({ reveal: true });
    ($("gapRows").querySelector(".scroll") || $("gapTeam")).focus();
    return;
  }
  if (x.recentEvent !== undefined) {
    if (x.recentTarget === "gap") {
      $("resultGaps").open = true;
      $("gapTeam").value = "Event " + x.recentEvent;
      filterGaps({ resetRange: true, reveal: true });
      $("gapTeam").focus();
      return;
    }
    // A check can become due after the last timer tick.
    updateScoreChecks(reviewClock());
    return showScoreCheck(x.recentEvent);
  }
  if (x.returnRecent !== undefined) return focusRecentEvent(x.returnRecent);
  if (x.returnWithdrawal !== undefined) return focusWithdrawal(x.returnWithdrawal);
  if (b.id === "clearGaps") return showGaps();
  if (x.dueStarts !== undefined) {
    if (b.getAttribute("aria-disabled") !== "true")
      showStarts("", "", { upcoming: x.dueStarts });
    return;
  }
  if (b.id === "returnDueStarts") {
    $("overdueWeeks").open = true;
    $("due-starts-" + $("startUpcoming").value).focus();
    return;
  }
  if (x.archiveCheck !== undefined) {
    const id = x.archiveCheck;
    const file = d.audit.archiveWaiting?.[id];
    if (!archiveWaitingIndex()?.get(file)?.some((row) => row.id === id)) return;
    updateScoreChecks(reviewClock());
    return showScoreCheck(id);
  }
  if (x.returnArchiveCheck !== undefined) return focusArchiveCheck(x.returnArchiveCheck);
  if (x.archiveArrival !== undefined) {
    const archive = arrivalLabel(x.archiveArrival);
    const evidence = x.arrivalSource;
    const links = archiveGapIndex();
    if (!links || !d.audit.gaps.some((r) => links.get(r) === archive && gapEvidence(r) === evidence)) return;
    showGaps("", { archive, evidence });
    $("gapArchive").focus();
    return;
  }
  if (b.id === "returnArchiveArrival") {
    $("archiveRevision").open = true;
    archiveArrivalButton()?.focus();
    return;
  }
  if (x.scoreArrival !== undefined) {
    const added = x.addedOnly !== undefined;
    if (added) {
      const links = weeklyGapIndex();
      if (!$("gapAdded") || !links || ![...links.keys()].some(row =>
        String(row.week) === x.scoreArrival && gapEvidence(row) === x.arrivalSource)) return;
    }
    showGaps(x.scoreArrival, { evidence: x.arrivalSource, added: added ? "added" : "" });
    $(added ? "gapAdded" : "gapEvidence").focus();
    return;
  }
  if (b.id === "returnScoreArrival") {
    $("weeklyRevision").open = true;
    $("arrival-" + $("gapWeek").value + "-" + $("gapEvidence").value).focus();
    return;
  }
  if (x.scoreRecheck !== undefined) {
    showGaps(x.scoreRecheck, { timing: lateWeeklyUpdate });
    $("gapTiming").focus();
    return;
  }
  if (b.id === "returnScoreRecheck") {
    $("weeklyRevision").open = true;
    $("score-recheck-" + $("gapWeek").value).focus();
    return;
  }
  if (x.dueWeek !== undefined) {
    showGaps(x.dueWeek, { evidence: x.dueSource });
    $("gapEvidence").focus();
    return;
  }
  if (b.id === "returnOverdueWeek") {
    $("overdueWeeks").open = true;
    $("due-" + $("gapWeek").value + "-" + $("gapEvidence").value).focus();
    return;
  }
  if (x.keyWeek !== undefined) {
    showGaps(x.keyWeek, { keys: "missing" });
    $("gapKeys").focus();
    return;
  }
  if (x.archiveWeek !== undefined) {
    showGaps(x.archiveWeek, {
      archive: "No entry",
      reason: "Archive entry missing",
    });
    $("gapWeek").focus();
    return;
  }
  if (b.id === "returnArchiveWeek") {
    $("missingArchiveFinals").open = true;
    $("archiveWeek" + $("gapWeek").value).focus();
    return;
  }
  if (b.id === "returnKeyWeek") {
    $("weekInventory").open = true;
    $("keyWeek" + $("gapWeek").value).focus();
    return;
  }
  if (x.reviewWeek !== undefined || x.uncertainWeek !== undefined) {
    showGaps(x.uncertainWeek ?? x.reviewWeek, {
      archive: x.uncertainWeek !== undefined ? "Week mapping uncertain" : "",
    });
    $("gapWeek").focus();
    return;
  }
  if (b.id === "exportBook") {
    if (canMove()) exportBook();
    return;
  }
  if (b.id === "fullHistory") {
    $("limit").value = "999";
    $("minimum").value = "0";
    updateLab();
    $("labMessage").textContent =
      "Season selected. Minimum score reset to zero.";
    return;
  }
  if (b.id === "bookmark") {
    notes["query-" + league] = { ...query };
    persist();
    $("labMessage").textContent = local
      ? "Saved in this browser."
      : "Session only.";
    return;
  }
  if (b.id === "recall") {
    const v = notes["query-" + league];
    if (!v || !Object.hasOwn(d.teams, v.first)) {
      $("labMessage").textContent = "No matching saved filters.";
      return;
    }
    for (const k of ["first", "second", "cut", "limit", "minimum"])
      $(k).value = v[k];
    updateLab();
    $("labMessage").textContent = "Filters restored.";
    return;
  }
  if (x.remove && canMove() && confirm("Remove this entry and its note?")) {
    delete notes[x.remove];
    dirty = false;
    persist();
    render();
    return;
  }
  if (b.id === "pause") return $("break").showModal();
  if (b.id === "resume") return $("break").close();
  if (b.id === "clear") {
    if (confirm("Delete all saved entries on this device?")) {
      notes = {};
      query = {};
      persist();
      render();
    }
    return;
  }
  if (b.id === "write") {
    if (save() && page === "Saved") {
      render();
      $("message").textContent = local
        ? "Saved on this device."
        : "Session only.";
    }
    return;
  }
  if (b.id === "save") {
    const id = key(d.games.find((g) => g.id === selected));
    if (!Object.hasOwn(notes, id)) return save();
    if (confirm("Remove this saved matchup and its note?")) {
      delete notes[id];
      dirty = false;
      persist();
      render();
    }
    return;
  }
  if (!canMove()) return;
  if (x.scoreGap !== undefined) {
    if (page !== "Health") {
      page = "Health";
      configure();
    }
    showGaps("", { evidence: x.scoreGap });
    $("gapEvidence").focus();
    return;
  }
  if (b.id === "returnScoreGap") {
    $("score-gap-" + $("gapEvidence").value)?.focus();
    return;
  }
  if (x.finalReason !== undefined) return reviewFinalReason(x.finalReason);
  if (x.returnReason !== undefined) {
    page = "Performance";
    configure();
    $("probabilityCoverage").open = true;
    Array.from(document.querySelectorAll("[data-final-reason]"))
      .find((button) => button.dataset.finalReason === x.returnReason)
      ?.focus();
    return;
  }
  if (x.openStart !== undefined) return openStart(Number(x.openStart));
  if (b.id === "returnStarts" && auditReturn) return returnToStarts();
  if (b.id === "locateEvent") return openBoardEvent();
  if (b.id === "matchScore") {
    const game = matchupList().find((g) => g.id === selected);
    if (!matchupScoreTime(game) || !startPassed(game.time)) return updateTimes();
    page = "Health";
    configure();
    return showScoreCheck(game.id);
  }
  if (b.id === "openExcluded") return showExcluded($("search").value.trim());
  if (b.id === "clearExcluded") return showExcluded("");
  if ([
    "clearSource", "clearKickoffAge", "clearCardFilters", "clearEventDate", "clearEventFilters",
  ].includes(b.id)) {
    const source = $("scheduleSource");
    const age = $("kickoffAge");
    const event = b.id === "clearEventDate" || b.id === "clearEventFilters";
    if (event) $("date").value = "";
    if (b.id === "clearSource" || b.id === "clearCardFilters" || x.source === "true")
      source.value = source.dataset.applied = "";
    if (b.id === "clearKickoffAge" || b.id === "clearCardFilters" || x.age === "true")
      age.value = age.dataset.applied = "";
    render();
    (event ? $("search") : b.id === "clearKickoffAge" ? age : source).focus();
    return;
  }
  if (b.id === "weeklyCoverage") {
    const game = d.weeklyListings?.find((g) => g.id === selected);
    if (!game || !weeklyCoverageRow(game)) return render();
    page = "Health";
    configure();
    showStarts("Event " + game.id);
    return;
  }
  if (b.id === "clearStarts") return showStarts();
  if (b.id === "clearPending") return openListings("pending", "");
  if (b.id === "clearLater") return openListings("later", "");
  if (b.id === "browseSoon" || b.id === "browseEntries") {
    if (page !== "Health") {
      page = "Health";
      configure();
    }
    openListings("later", "", { timing: b.id === "browseSoon" ? "soon" : "entry" });
    return;
  }
  if (b.id === "browseRefreshDay") {
    if (!updateRefreshDayShortcut(b, reviewClock())) return;
    page = "Health";
    configure();
    showStarts("", "", { priority: "refreshDay" });
    return;
  }
  if (b.id === "browseStaleMatches" || b.id === "browseMatchLimit") {
    // A displayed limit may have passed since the last timer tick.
    const { groups, first } = matchedPriorities(d.audit.starts, reviewClock());
    const priority = b.id === "browseMatchLimit" && first === x.limit ? "matchLimit" : "matchStale";
    if (!groups[priority].size) return updateTimes();
    page = "Health";
    configure();
    showStarts("", "", { priority });
    return;
  }
  if (b.id === "browseStarts" || b.id === "browseLater") {
    const search = $("search").value,
      date = $("date").value;
    page = "Health";
    configure();
    if (b.id === "browseStarts") showStarts(search, date);
    else openListings("later", "", { query: search });
    return;
  }
  if (b.id === "weeklyLab") {
    const game = d.weeklyListings.find((g) => g.id === selected);
    query = { first: game.away, second: game.home };
    page = "Lab";
    configure();
    $("first").focus();
    return;
  }
  if (x.game || x.weeklyGame) {
    selected = x.game || x.weeklyGame;
    render();
    $("match").focus({ preventScroll: true });
    if (innerWidth <= 800) $("match").scrollIntoView();
  } else if (x.page || x.league || x.team) {
    if (x.league) {
      league = x.league;
      selected = "";
      query = {};
    }
    if (x.team) {
      query = { first: x.team };
      page = "Lab";
    }
    if (x.page) page = x.page;
    configure();
    window.scrollTo(0, 0);
  }
});
document.addEventListener(
  "toggle",
  (e) => {
    if (!e.target.open || !e.target.isConnected) return;
    if (e.target.id === "scheduleStarts") updateStartAges();
    if (e.target.id === "excludedBoard") filterExcluded();
    if (e.target.id === "pendingStarts") filterListings("pending");
    if (e.target.id === "laterStarts") filterListings("later");
    if (e.target.id === "resultGaps") filterGaps();
    if (e.target.id === "gameContext") updateTimes();
  },
  true,
);
document.addEventListener("input", (e) => {
  if (e.target.id === "startQuery") return updateStartAges();
  if (e.target.id === "excludedQuery") return filterExcluded();
  if (e.target.id === "pendingQuery") return filterListings("pending");
  if (e.target.id === "laterQuery") return filterListings("later");
  if (e.target.id === "earlyScoreQuery") return filterScoreChecks("earlyScore");
  if (e.target.id === "scoreQuery") return filterScoreChecks();
  if (e.target.id === "gapTeam") return filterGaps();
  if (e.target.id === "bookQuery") return filterNotebook();
  if (e.target.id === "auditQuery") return auditFilter();
  if (["note", "chance", "moveNote"].includes(e.target.id)) dirty = true;
  if (e.target.id === "search" && canMove()) render();
});
document.addEventListener("change", (e) => {
  if (["scheduleSource", "kickoffAge"].includes(e.target.id)) {
    const filter = e.target;
    if (!canMove()) {
      filter.value = filter.dataset.applied;
      return;
    }
    filter.dataset.applied = filter.value;
    return render();
  }
  if (e.target.id === "earlyScoreWindow")
    return filterScoreChecks("earlyScore");
  for (const prefix of ["score", "earlyScore"]) {
    if (
      ["Frozen", "Timing", "Archive", "Age", "Forecast", "Commit"].some(
        (key) => e.target.id === prefix + key,
      )
    )
      return filterScoreChecks(prefix);
  }
  if (e.target.id === "excludedTiming") return filterExcluded();
  if (e.target.id === "pendingWeek") return filterListings("pending");
  if (["laterTiming", "laterFreshness", "pendingFreshness"].includes(e.target.id))
    return updateTimes();
  if (["laterWeek", "laterDate", "laterBoard", "laterFrozen"].includes(e.target.id))
    return filterListings("later");
  if (
    [
      "onlyMissing",
      "startStatus",
      "startPriority",
      "startDate",
      "startFreshness",
      "startUpcoming",
      "startFrozen",
    ].includes(e.target.id)
  )
    return updateStartAges();
  if (["priorReview", "priorPanel"].includes(e.target.id))
    return compareReview(e.target);
  if (e.target.id === "gapPage") return renderGapPage();
  if (
    [
      "gapWeek",
      "gapReason",
      "gapArchive",
      "gapTiming",
      "gapAdded",
      "gapForecast",
      "gapEvidence",
      "gapAge",
      "gapFrozen",
      "gapKeys",
    ].includes(e.target.id)
  )
    return filterGaps();
  if (
    [
      "auditFilter",
      "auditReason",
      "auditArchive",
      "auditOutcome",
      "auditTiming",
      "auditWeek",
      "auditEvidence",
    ].includes(e.target.id)
  )
    return auditFilter();
  if (["bookFilter", "bookRefresh", "bookBoardFilter"].includes(e.target.id))
    return filterNotebook();
  if (e.target.id === "importBook") {
    importBook(e.target);
    return;
  }
  if (e.target.closest("fieldset")) updateLab();
  else if (["date", "sort"].includes(e.target.id) && canMove()) render();
});
window.addEventListener("beforeunload", (e) => {
  if (dirty) {
    e.preventDefault();
    e.returnValue = true;
  }
});
configure();
setInterval(updateTimes, 30000);
document.addEventListener("visibilitychange", updateTimes);
window.addEventListener("pageshow", updateTimes);
