// Local, user-authored research only. Imported timestamps are never trusted model evidence.
function identity(g) {
  return { away: g.away, home: g.home, start: g.time };
}
// Fixed-width UTC keys sort chronologically. Convert only whole seconds
// with Date so the browser cannot truncate a fractional kickoff or estimate.
function preciseInstant(value, addHours = 0) {
  if (typeof value !== "string" || value.length > 40) return null;
  const parts =
    /^(\d{4}-\d\d-\d\dT\d\d:\d\d)(?::(\d\d)(?:\.(\d{1,9}))?)?(Z|[+-]\d\d:\d\d)$/.exec(
      value,
    );
  if (!parts) return null;
  const [, minute, second = "00", fraction = "", zone] = parts;
  const local = minute + ":" + second;
  const calendar = Date.parse(local + "Z");
  const utc = Date.parse(local + zone);
  if (
    !Number.isFinite(calendar) ||
    !Number.isFinite(utc) ||
    new Date(calendar).toISOString().slice(0, 19) !== local
  )
    return null;
  // Elapsed hours in UTC preserve the fraction across calendar and DST changes.
  const iso = new Date(utc + addHours * 3600000).toISOString();
  if (iso.length !== 24) return null;
  return iso.slice(0, 19) + "." + fraction.padEnd(9, "0") + "Z";
}

function bookUTC(value) {
  const instant = preciseInstant(value);
  return (
    instant
      ?.replace(/0+Z$/, "Z")
      .replace(".Z", "Z")
      .replace("T", " ")
      .replace("Z", " UTC") ?? null
  );
}

function sameBookStart(saved, current) {
  const start = preciseInstant(saved);
  return start !== null && start === preciseInstant(current);
}

function entryScheduleWarning(original, game) {
  if (!original || (sameBookStart(original.start, game.time) &&
      original.away === game.away && original.home === game.home))
    return "";
  const noteOnly = original.chance === "";
  const saved = original.start
    ? `Saved · ${schedulePair(original.away, original.home)} · ${bookUTC(original.start) ?? "Unverified time"}`
    : "Saved matchup unconfirmed";
  const guidance = noteOnly
    ? "Editing text keeps the saved matchup. To use this matchup, select the checkbox or enter a new probability."
    : "Leave the field blank to keep the original estimate when editing notes. Enter a probability to replace it for this matchup.";
  return `<div id="originalEstimate" class="warning">
    <p id="savedSchedule">The saved ${noteOnly ? "note" : "estimate"} belongs to a different or unconfirmed schedule.<br>
    ${saved}<br>Current · ${schedulePair(game.away, game.home)} · ${bookUTC(game.time) ?? "Unverified time"}<br>
    ${guidance}</p>
    ${noteOnly ? '<label class="moveNote"><input type="checkbox" id="moveNote">Move this note to the current matchup on save</label>' : ""}
  </div>`;
}

function grade(record, final) {
  if (record.chance === "") return { label: "Note only" };
  const forecast = preciseInstant(record.forecastAt);
  const start = preciseInstant(record.start);
  if (!forecast || !start) return { label: "Unverified time" };
  if (forecast >= start) return { label: "After cutoff" };
  if (!final) return { label: "Awaiting result" };
  const [when, away, home, x, y] = final;
  const moved = start !== preciseInstant(when);
  if (record.away !== away || record.home !== home || moved)
    return {
      label: "Schedule changed",
      detail: moved
        ? "Result start · " + (bookUTC(when) ?? "Unverified time")
        : "Teams or order differ",
    };
  if (x === y) return { label: "Tie excluded" };
  const p = Number(record.chance) / 100;
  if (!Number.isFinite(p) || p < 0 || p > 1)
    return { label: "Invalid estimate" };
  return { label: x + "–" + y, score: (p - Number(y > x)) ** 2 };
}

function sameBookTeams(record, pair) {
  return (
    Array.isArray(pair) &&
    pair.length === 2 &&
    pair.every((team) => typeof team === "string") &&
    pair[0] === record.away &&
    pair[1] === record.home &&
    !unresolvedTeams(pair[0], pair[1])
  );
}

// Match the ordered team names and exact instant, never just an event ID.
// A missing score in the first six hours has no result-gap row yet.
function weeklyResultEvidence(game, record, check) {
  const { time, updated, reason, archive, overdue } = check;
  if (!sameBookTeams(record, check.pair) || !sameBookStart(record.start, time))
    return;
  const start = preciseInstant(time),
    built = preciseInstant(data.built),
    file = preciseInstant(updated);
  if (!built || !file || start >= built || file > built) return;
  const rows = d.weeklyV1?.filter(([id]) => id === game);
  if (rows?.length !== 1) return;
  const [, week, away, home, kickoff, result] = rows[0];
  const final = result === "unverified";
  if (
    (final && (!reason || unverifiedReasons.get(archive) !== reason)) ||
    kickoff !== time ||
    unresolvedTeams(away, home) ||
    (final ? file <= start : result !== null) ||
    overdue !== (!final && preciseInstant(time, 6) <= built)
  )
    return;
  const weeks = d.audit?.inventory?.weeks;
  if (!weeks) return;
  const index = weeks.findIndex((w) => w.week === week);
  if (
    index < 0 ||
    weeks[index].updated !== updated ||
    weeks.some((w, i) => i !== index && w.week === week)
  )
    return;

  const gaps = d.audit.gaps?.filter((g) => g.id === game);
  if (!final && !overdue) {
    if (gaps?.length !== 0) return;
    return {
      index,
      early: true,
      gap: {
        id: game,
        week,
        away,
        home,
        time,
        updated,
        reason,
        archive,
        final,
      },
    };
  }
  if (gaps?.length !== 1) return;
  const gap = gaps[0];
  if (
    sameBookTeams(record, gap.pair) &&
    gap.week === week &&
    gap.away === away &&
    gap.home === home &&
    gap.time === time &&
    gap.updated === updated &&
    gap.reason === reason &&
    gap.archive === archive &&
    gap.final === final
  )
    return { gap, index };
}

function reviewNotebookEvidence(button) {
  const game = button.dataset.bookEvent;
  const record = notes[[league, d.season, game].join("/")];
  const link = record && notebookVerdict(game, record).evidence;
  if (link) showGapReview(button, link, "notebook");
}

function reviewBookSchedule(button) {
  const game = button.dataset.bookSchedule;
  const record = notes[[league, d.season, game].join("/")];
  const current = record && notebookVerdict(game, record).revision;
  if (!current) return;

  const original = preciseInstant(record.start);
  const revised = preciseInstant(current.start);
  const noteOnly = record.chance === "";
  const saved = noteOnly ? null : preciseInstant(record.forecastAt);
  const changes =
    unresolvedTeams(current.away, current.home) ||
    unresolvedTeams(record.away, record.home)
      ? ["Team comparison unavailable"]
      : teamDifferences(record, current);
  if (!revised) changes.push("Start unavailable");
  else if (revised === original) changes.push("Same start");
  else {
    changes.push(revised < original ? "Earlier start" : "Later start");
    if (saved) {
      if (saved < revised) changes.push("Saved before the revised start");
      else if (saved === revised) changes.push("Saved at the revised start");
      else changes.push("Saved after the revised start");
    }
  }
  const matchup = (label, row) => `<section><h3>${label}</h3>
    <strong>${unresolvedTeams(row.away, row.home) ? "Teams unavailable" : schedulePair(row.away, row.home)}</strong>
    <p>${bookUTC(row.start) ?? "Start unavailable"}</p></section>`;
  const dialog = document.createElement("dialog");
  dialog.id = "bookSchedule";
  dialog.setAttribute("aria-labelledby", "bookScheduleTitle");
  dialog.innerHTML = `
    <div class="row"><h2 id="bookScheduleTitle">Schedule comparison</h2>
      <button autofocus>Close</button></div>
    <small>Event ${esc(game)} · Away team first</small>
    <p class="warning">${changes.join(" · ")}</p>
    <div class="schedulePair">
      ${matchup("Saved matchup", record)}
      ${matchup(current.source, current)}
    </div>
    ${noteOnly
      ? "<p>This note stays with the saved matchup. It has no estimate.</p>"
      : `<p>Estimate saved ${bookUTC(record.forecastAt)} · ${esc(record.chance)}% for the original second team.</p>
         <p>The saved matchup and cutoff stay unchanged. This estimate is excluded from your Brier score.</p>`}`;
  document.body.append(dialog);
  showReview(dialog, button);
}

function notebookVerdict(game, record) {
  const final = d.outcomes[game];
  const verdict = grade(record, final);
  // A note can show a revision without participating in grading.
  const noteOnly = record.chance === "";
  if (noteOnly && (!preciseInstant(record.start) || unresolvedTeams(record.away, record.home)))
    return verdict;
  if (verdict.label === "Schedule changed" || (noteOnly && final)) {
    const [start, away, home] = final;
    if (noteOnly && sameBookStart(record.start, start) &&
        record.away === away && record.home === home)
      return verdict;
    return {
      ...verdict,
      detail: noteOnly ? "Result schedule differs" : verdict.detail,
      revision: { source: "Result matchup", start, away, home },
    };
  }
  if ((!noteOnly && verdict.label !== "Awaiting result") || !football || !d.notebookChecks)
    return verdict;
  const check = d.notebookChecks[game];
  if (!check) return noteOnly ? verdict : { label: "No weekly listing" };
  const { time, pair, reason, archive, updated, overdue } = check;
  const differences = [];
  if (time && !sameBookStart(record.start, time))
    differences.push("Weekly start · " + (bookUTC(time) ?? "Unverified time"));
  if (pair && (record.away !== pair[0] || record.home !== pair[1]))
    differences.push("Weekly teams or order differ");
  if (differences.length)
    return {
      label: noteOnly ? verdict.label : "Schedule changed",
      detail: differences.join(" · "),
      revision: {
        source: "Weekly matchup",
        start: time,
        away: pair?.[0],
        home: pair?.[1],
      },
    };
  if (noteOnly) return verdict;
  return {
    label: reason,
    evidence: weeklyResultEvidence(game, record, check),
    detail:
      "Weekly update · " +
      stamp(updated) +
      (overdue ? " · Score missing after 6+ hours" : "") +
      (archive === reason ? "" : " · Archive · " + archive),
  };
}

// A review built after kickoff can still precede the six-hour check.
// Require the reason to agree with the weekly generation time.
function bookMissingReason(updated, kickoff) {
  const file = preciseInstant(updated);
  if (file < kickoff) return "Weekly file predates kickoff";
  if (file === kickoff) return "Kickoff-time file missing score";
  return "Post-kickoff file missing score";
}

// A schedule warning belongs to the saved matchup, including a note without
// an estimate. Never infer identity from the card currently on the board.
function notebookRefreshPlans(prefix) {
  const plans = new Map();
  if (!football || !d.audit?.inventory || !d.notebookChecks) return plans;
  const weeks = reminderFiles();
  if (!weeks) return plans;
  const built = preciseInstant(data.built);
  const gaps = Array.isArray(d.audit.gaps)
    ? new Set(d.audit.gaps.map((gap) => gap.id))
    : null;
  for (const [id, week, away, home, start, result] of d.weeklyV1) {
    const saved = notes[prefix + id];
    if (!saved || !start || result !== null || d.outcomes[id]) continue;
    const check = d.notebookChecks[id];
    const updated = weeks.get(week).updatedText;
    if (
      !check ||
      check.updated !== updated ||
      check.time !== start ||
      unresolvedTeams(away, home) ||
      !sameBookStart(saved.start, start) ||
      !sameBookTeams(saved, check.pair)
    )
      continue;
    const kickoff = preciseInstant(start);
    const due = preciseInstant(start, 6);
    const overdue = due <= built;
    if (check.overdue !== overdue) continue;
    // A build-time gap needs the same unique evidence as the weekly dialog,
    // even when the saved entry has no estimate to grade.
    if (overdue) {
      if (!gaps?.has(id) || !weeklyResultEvidence(id, saved, check)) continue;
    } else if (gaps?.has(id)) continue;
    if (kickoff < built) {
      if (!gaps || check.reason !== bookMissingReason(updated, kickoff))
        continue;
    } else if (check.reason !== "Awaiting kickoff") continue;
    plans.set(id, {
      kickoff,
      overdue,
      limit: preciseInstant(updated, 24),
      updated,
      due,
    });
  }
  return plans;
}

const bookRefreshGroups = {
  any: "All pregame rechecks",
  planned: "Recheck before kickoff",
  old: "File over 24 hours old",
  early: "First six hours",
  due: "Score check due",
  overdue: "Overdue at build",
};

function bookReminderState({ kickoff, bookLimit, due, overdue }, now) {
  if (overdue === "true") return "overdue";
  if (now >= due) return "due";
  if (now >= kickoff) return "early";
  if (kickoff <= bookLimit) return "";
  return now > bookLimit ? "old" : "planned";
}

function updateBookRefresh(now) {
  const select = $("bookRefresh");
  const counts = Object.fromEntries(
    Object.keys(bookRefreshGroups).map((key) => [key, 0]),
  );
  let next = null;
  let changed = false;
  for (const label of document.querySelectorAll(
    "#bookRows [data-book-limit]",
  )) {
    const state = bookReminderState(label.dataset, now);
    const { due } = label.dataset;
    if (state !== "overdue" && due > now && (!next || due < next)) next = due;
    if (state) counts[state]++;
    if (state === label.dataset.refresh) continue;
    changed = true;
    label.dataset.refresh = state;
    label.hidden = !state;
    label.classList.toggle("warning", state !== "early");
    setTiming(label, bookRefreshGroups[state] || "");
  }
  counts.any = counts.old + counts.planned;
  setTiming(
    $("bookScoreChecks"),
    (counts.overdue ? `Overdue at build · ${counts.overdue} · ` : "") +
      `Score checks due · ${counts.due}` +
      (next ? ` · Next check · ${bookUTC(next)}` : ""),
  );
  for (const option of select.options)
    if (option.value)
      setTiming(
        option,
        bookRefreshGroups[option.value] + " (" + counts[option.value] + ")",
      );
  if (changed && select.value) filterNotebook();
}

// Board rows are keyed by event ID, not by the saved teams or kickoff.
// Keep this source comparison independent of weekly evidence and scoring.
function bookBoardWarnings(prefix) {
  const warnings = new Map();
  if (!football || !d.audit) return warnings;
  const add = (id, flag, text) => {
    if (typeof id !== "string" || !Object.hasOwn(notes, prefix + id)) return;
    if (!warnings.has(id)) warnings.set(id, { flags: new Set(), lines: [] });
    const entry = warnings.get(id);
    entry.flags.add(flag);
    entry.lines.push(text);
  };
  for (const { id, times } of d.audit.missingPreviousStarts || [])
    add(id, "missing", "Earlier kickoffs · " + times.map(bookUTC).join(" · "));
  for (const { id, times } of d.audit.untimedPreviousStarts || [])
    add(id, "untimed", "Earlier kickoffs · " + times.map(bookUTC).join(" · "));
  const changes = d.audit.sameMinuteChanges;
  if (changes) {
    for (const [label, rows] of [
      ["Previous", changes.previous],
      ["Current", changes.current],
    ]) {
      for (const { id, time, away, home } of rows) {
        const start = bookUTC(time) ?? "Kickoff unavailable";
        add(id, "conflict", label + " · " + schedulePair(away, home) + " · " + start);
      }
    }
  }
  return warnings;
}

const bookBoardLabels = {
  missing: "Missing from both schedules",
  untimed: "Kickoff no longer listed",
  conflict: "Timestamp conflict",
};

function boardComparisonControl(warnings) {
  if (!warnings.size) return "";
  const items = [["", "All entries"], ["any", "Any board warning (" + warnings.size + ")"]];
  for (const [flag, label] of Object.entries(bookBoardLabels)) {
    let count = 0;
    for (const entry of warnings.values()) if (entry.flags.has(flag)) count++;
    if (count) items.push([flag, label + " (" + count + ")"]);
  }
  return `<label>Board comparison<select id="bookBoardFilter">${options(items)}</select></label>`;
}

const unverifiedGroup = "All unverified finals";

function filterNotebook() {
  const filter = $("bookFilter").value;
  const refresh = $("bookRefresh")?.value;
  const comparison = $("bookBoardFilter")?.value;
  const q = $("bookQuery").value.trim().toLowerCase();
  const exactId = exactEventId(q);
  const rows = document.querySelectorAll("#bookRows tbody tr");
  let matches = 0,
    visible = 0;
  // Match only the displayed identity. A note may mention another game.
  for (const row of rows) {
    const { eventId, teams, verdict, unverified, boardFlags } =
      row.querySelector("details").dataset;
    const boardMatch =
      !comparison ||
      (comparison === "any" ? boardFlags : boardFlags?.split(" ").includes(comparison));
    const id = eventId.toLowerCase();
    const match = exactId
      ? id === exactId
      : !q || id.includes(q) || teams.toLowerCase().includes(q);
    if (match) matches++;
    const state =
      refresh && row.querySelector("[data-book-limit]")?.dataset.refresh;
    const hidden =
      !match ||
      !boardMatch ||
      (filter === unverifiedGroup
        ? !unverified
        : filter !== "" && verdict !== filter) ||
      (refresh === "any"
        ? state !== "planned" && state !== "old"
        : Boolean(refresh && state !== refresh));
    if (hidden && row.contains(document.activeElement))
      $("bookRefresh")?.focus();
    if (!hidden) visible++;
    if (row.hidden !== hidden) row.hidden = hidden;
  }
  let status = visible + " of " + rows.length + " entries";
  if (refresh && filter === unverifiedGroup && matches)
    status +=
      " · Choose All entries under Weekly schedule recheck to see unverified finals.";
  else if (exactId && !visible)
    status += matches
      ? refresh || comparison
        ? " · This event is hidden by the selected filters."
        : " · This event is hidden by the result filter."
      : " · This event is not saved for this league and season.";
  setTiming($("bookCount"), status);
  $("clearBookResult").hidden = !filter;
  $("clearBookSearch").hidden = !$("bookQuery").value;
}

function notebook() {
  const counts = new Map();
  const prefix = league + "/" + d.season + "/";
  const plans = notebookRefreshPlans(prefix);
  const warnings = bookBoardWarnings(prefix);
  let unverifiedCount = 0;
  const rows = [],
    scores = [];
  for (const [id, r] of Object.entries(notes)) {
    if (!id.startsWith(prefix)) continue;
    const game = id.slice(prefix.length);
    const plan = plans.get(game);
    const warning = warnings.get(game);
    const flags = warning ? [...warning.flags] : [];
    const verdict = notebookVerdict(game, r);
    // Keep each reason as its own result. Only linked weekly finals join the group.
    const unverified = verdict.evidence?.gap.final === true;
    if (unverified) unverifiedCount++;
    const status = Number.isFinite(verdict.score) ? "Graded" : verdict.label;
    counts.set(status, (counts.get(status) || 0) + 1);
    if (Number.isFinite(verdict.score)) scores.push(verdict.score);
    // Legacy entries without saved teams may share an ID with a revised card.
    const teams = r.away && r.home ? schedulePair(r.away, r.home) : "";
    const match = teams
      ? teams + "<br><small>Event " + esc(game) + "</small>"
      : "Event " + esc(game);
    rows.push([
      `<details${warning ? ` data-board-flags="${flags.join(" ")}"` : ""}${unverified ? ' data-unverified="true"' : ""} data-verdict="${esc(status)}" data-event-id="${esc(game)}" data-teams="${teams}"><summary>${match}</summary><p class="plain">${esc(r.note || "No note")}</p>
      <p>${r.forecastAt && r.chance !== "" ? "Estimate saved " + (bookUTC(r.forecastAt) ?? "Unverified time") : "No dated estimate"}</p>
      ${r.start ? `<p>Saved start · ${bookUTC(r.start) ?? "Unverified time"}</p>` : ""}
      ${plan ? `<p>Weekly file · ${bookUTC(plan.updated)}<br>Reaches 24 hours · ${bookUTC(plan.limit)}<br>Score check · ${bookUTC(plan.due)}</p>` : ""}
      ${warning ? `<p><strong>Board comparison by event ID</strong><br>${warning.lines.join("<br>")}</p>` : ""}
      <button data-remove="${esc(id)}">Remove entry</button></details>
      ${warning ? `<div class="warning">${flags.map((flag) => bookBoardLabels[flag]).join(" · ")}</div>` : ""}
      ${plan ? `<span class="warning" data-book-limit="${plan.limit}" data-kickoff="${plan.kickoff}" data-due="${plan.due}" data-overdue="${plan.overdue}"></span>` : ""}`,
      r.chance === "" ? "—" : esc(r.chance) + "%",
      esc(verdict.label) +
        (verdict.detail
          ? `<br><span class="bookDetail">${esc(verdict.detail)}</span>`
          : "") +
        (verdict.revision
          ? `<br><button type="button" aria-haspopup="dialog" data-book-schedule="${esc(game)}" aria-label="Compare schedules for event ${esc(game)}">Compare schedules</button>`
          : "") +
        (verdict.evidence
          ? `<br><button type="button" aria-haspopup="dialog" data-book-event="${esc(game)}" aria-label="Review weekly evidence for event ${esc(game)}">Review weekly evidence</button>`
          : ""),
      val(verdict.score, 4),
    ]);
  }
  const results = [["", "All results"]];
  if (unverifiedCount)
    results.push([
      unverifiedGroup,
      unverifiedGroup + " (" + unverifiedCount + ")",
    ]);
  for (const [label, n] of counts)
    results.push([label, label + " (" + n + ")"]);
  return `<article class="record"><small>PERSONAL RESEARCH · ${league.toUpperCase()}</small>
    <h2>${rows.length} saved · ${scores.length} graded</h2>
    <p>${scores.length ? "Mean Brier score " + val(scores.reduce((x, y) => x + y, 0) / scores.length, 4) + ". Lower is better. A constant 50% forecast scores 0.2500." : "Enter a probability before the scheduled start. A later snapshot with a matching final can score it."}</p>
    ${
      rows.length
        ? `<p>Results as of ${stamp(data.built)}. Filtering this table leaves the overall score unchanged.${football ? " A recorded archive score alone cannot verify a final." : ""}</p>
    <p id="bookHint">Search this league and season, including games no longer on the board. Type “Event” followed by a space and the full ID for an exact match.</p>
    <div class="startFilters">
    <label>Search saved teams or event ID<input id="bookQuery" data-scope="${esc(prefix)}" type="search" maxlength="120" aria-describedby="bookHint" autocomplete="off"></label>
    <button type="button" id="clearBookSearch" hidden>Clear notebook search</button>
    <label>Filter saved entries by result<select id="bookFilter">${options(results)}</select></label>
    <button type="button" id="clearBookResult" hidden>Clear result filter</button>
    ${boardComparisonControl(warnings)}
    ${plans.size ? `<label>Weekly schedule recheck<select id="bookRefresh"><option value="">All entries</option>${options(Object.entries(bookRefreshGroups))}</select></label>` : ""}
    </div>
    ${
      plans.size
        ? `<p>Pregame reminders flag weekly files that would be over 24 hours old at kickoff. <strong>Score check due</strong> uses your device clock to flag games that reached six hours after scheduled kickoff since this review was built. <strong>Overdue at build</strong> lists games already missing a weekly score at or beyond that point in the review. Expand a matchup for times and check a newer review for results. Reminders cannot confirm a final or change a grade.</p>
    <p id="bookScoreChecks" role="status"></p>`
        : ""
    }
    ${warnings.size ? `<p>Expand a flagged entry to compare board listings by event ID. A timestamp conflict means two boards show different listings at the same update time. A missing ID appeared earlier and is now absent from both the board and weekly schedule. These warnings leave grades unchanged.</p>` : ""}
    <p role="status" id="bookCount">${rows.length} of ${rows.length} entries</p>
    <div id="bookRows">${table(["Matchup and note", "Second team wins", "Result", "Brier"], rows, "Saved research entries")}</div>`
        : ""
    }
    <p>Results follow team order. Estimates are self-reported. Ties, changed schedules and unverified entries stay outside scoring. A missing result can also mean the final is outside this snapshot’s coverage.</p>
    <details><summary>Move notes to another snapshot</summary>
    <p>Export all leagues before switching files, then import the backup in the newer notebook. Existing entries are kept. You can review differences after import. Matching entries can have different edit times. The backup includes personal notes, team names and estimates. Keep it private. Saved lab filters stay on this device.</p>
    <button id="exportBook">Export notebook</button>
    <p id="exportStatus" role="status"></p><div id="bookParts"></div>
    <label>Import notebook (one backup or all its parts)<input id="importBook" type="file" multiple accept=".json,application/json"></label>
    </details><p role="status" id="bookStatus" tabindex="-1"></p><div id="importReview"></div></article>${board()}`;
}

const bookLimit = 5000;
const bookBytes = 10 * 1024 * 1024;

function backupFiles(entries) {
  const format = "pes-notes-1";
  const encoder = new TextEncoder();
  const size = (value) => encoder.encode(JSON.stringify(value)).length;
  const count = entries.length;
  const sizes = entries.map(size);
  const single =
    count <= bookLimit &&
    sizes.reduce((n, v) => n + v, 0) +
      Math.max(0, count - 1) +
      size({ format, entries: [] }) <=
      bookBytes;
  const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (n) =>
    n.toString(16).padStart(2, "0"),
  ).join("");
  // The entry count bounds the number of digits in both part numbers.
  const overhead = size({
    format,
    entries: [],
    bundle: { id, part: count, total: count, count },
  });
  const groups = [[]];
  let bytes = overhead;
  for (const [i, entry] of entries.entries()) {
    if (
      !single &&
      (groups.at(-1).length === bookLimit || bytes + 1 + sizes[i] > bookBytes)
    ) {
      groups.push([]);
      bytes = overhead;
    }
    groups.at(-1).push(entry);
    bytes += sizes[i] + 1;
  }
  return groups.map((group, i) => {
    const bundle = single
      ? undefined
      : { id, part: i + 1, total: groups.length, count };
    const doc = { format, entries: group, bundle };
    // Validate the complete export before offering any downloads.
    collectBookEntries(doc);
    const blob = new Blob([JSON.stringify(doc)], { type: "application/json" });
    if (blob.size > bookBytes) throw Error();
    const suffix = single
      ? ""
      : "-" + id.slice(0, 8) + "-" + (i + 1) + "-of-" + groups.length;
    return {
      blob,
      name: "Positive-Edge-Notebook" + suffix + ".json",
      count: group.length,
    };
  });
}

function downloadBook({ blob, name }) {
  const a = document.createElement("a");
  const url = URL.createObjectURL(blob);
  a.download = name;
  a.href = url;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

function exportBook() {
  const output = $("bookParts");
  output.replaceChildren();
  const entries = Object.entries(notes).filter(
    ([k]) => !k.startsWith("query-"),
  );
  let files;
  try {
    files = backupFiles(entries);
  } catch {
    $("exportStatus").textContent =
      "Could not prepare a restorable backup. Keep this notebook open and check the saved entries.";
    return;
  }
  if (files.length === 1) {
    $("exportStatus").textContent =
      "Prepared one file · Entries included " + entries.length + ".";
    downloadBook(files[0]);
    return;
  }
  $("exportStatus").textContent =
    `Prepared ${files.length} files for ${entries.length} entries. Download each part before leaving this view. Select all parts together to restore this copy. Export again after making edits.`;
  files.forEach((file, i) => {
    const button = document.createElement("button");
    button.textContent = `Download part ${i + 1} of ${files.length} · Entries ${file.count}`;
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      downloadBook(file);
    });
    output.append(button);
  });
}

async function readBackup(files) {
  const batch = new Map();
  const parts = new Set();
  let group;
  for (const file of files) {
    if (file.size > bookBytes) throw Error();
    const doc = JSON.parse(await file.text());
    const b = doc.bundle;
    if (files.length > 1 || b !== undefined) {
      if (
        !b ||
        typeof b.id !== "string" ||
        !/^[a-f0-9]{32}$/.test(b.id) ||
        b.total !== files.length ||
        b.total < 2 ||
        !Number.isInteger(b.part) ||
        b.part < 1 ||
        b.part > b.total ||
        parts.has(b.part) ||
        !Number.isSafeInteger(b.count) ||
        !doc.entries?.length ||
        (group && (group.id !== b.id || group.count !== b.count))
      )
        throw Error();
      parts.add(b.part);
      group = b;
    }
    collectBookEntries(doc, batch);
  }
  if (group && group.count !== batch.size) throw Error();
  return batch;
}

function collectBookEntries(doc, batch = new Map()) {
  if (
    doc?.format !== "pes-notes-1" ||
    !Array.isArray(doc.entries) ||
    doc.entries.length > bookLimit
  )
    throw Error();
  const textOk = (s, n) => typeof s === "string" && s.length <= n;
  const timestamp = (s) => preciseInstant(s) !== null;
  for (const row of doc.entries) {
    if (!Array.isArray(row) || row.length !== 2) throw Error();
    const [k, r] = row;
    if (
      !textOk(k, 80) ||
      !/^(nfl|cfb|nba|cbb)\/\d{4}(-\d{2})?\/[A-Z0-9_]{1,40}$/.test(k) ||
      batch.has(k) ||
      !textOk(r.note, 1500) ||
      !timestamp(r.edited) ||
      !textOk(r.chance, 10) ||
      (r.chance !== "" &&
        (!/^\d+(\.\d+)?$/.test(r.chance) || Number(r.chance) > 100))
    )
      throw Error();
    const clean = { note: r.note, chance: r.chance, edited: r.edited };
    if (r.start !== undefined) {
      if (!timestamp(r.start) || !textOk(r.home, 100) || !textOk(r.away, 100))
        throw Error();
      Object.assign(clean, { start: r.start, home: r.home, away: r.away });
    }
    if (r.forecastAt != null) {
      if (!timestamp(r.forecastAt)) throw Error();
      clean.forecastAt = r.forecastAt;
    }
    batch.set(k, clean);
  }
}

// Compare research content, ignoring the last edit clock and formatting.
function bookDifferences(saved, incoming) {
  const changes = [];
  function compare(label, a, b) {
    if (a !== b) changes.push([label, a, b]);
  }
  const chance = (r) =>
    r.chance === "" ? "No estimate" : Number(r.chance) + "%";
  const estimateTime = (r) => (r.chance === "" ? null : bookUTC(r.forecastAt));
  compare("First team", saved.away, incoming.away);
  compare("Second team", saved.home, incoming.home);
  compare("Scheduled start", bookUTC(saved.start), bookUTC(incoming.start));
  compare("Second team wins", chance(saved), chance(incoming));
  compare("Estimate time", estimateTime(saved), estimateTime(incoming));
  compare("Note", saved.note, incoming.note);
  return changes;
}

function showConflicts(conflicts) {
  // Keep rejected backup values in this review only, outside notebook storage.
  const choices = conflicts.map(([key], i) => {
    const { away, home } = notes[key];
    return [i, away && home ? key + " · " + away + " vs " + home : key];
  });
  $("importReview").innerHTML = `<details id="bookConflicts">
    <summary>Review conflicting entries (${conflicts.length})</summary>
    <p>Matchups use your saved team order. Only changed fields are shown. Times use UTC.
    Keep the original backup to revisit its contents after leaving this view.</p>
    <label>League, season and event<select id="conflictEntry">${options(choices)}</select></label>
    <p id="conflictSummary" role="status"></p><div id="conflictRows"></div></details>`;
  const select = $("conflictEntry");
  const value = (v) =>
    v == null
      ? "<em>Missing</em>"
      : v === ""
        ? "<em>Empty</em>"
        : `<div class="plain">${esc(v)}</div>`;
  function show() {
    const [key, fields] = conflicts[select.selectedIndex];
    $("conflictSummary").textContent =
      "Changed fields include " +
      fields
        .map(([label]) => label)
        .join(", ")
        .toLowerCase() +
      ".";
    $("conflictRows").innerHTML = table(
      ["Field", "Saved at import", "Backup"],
      fields.map(([label, a, b]) => [label, value(a), value(b)]),
      "Backup differences for " + key,
    );
  }
  select.addEventListener("change", show);
  show();
}

async function importBook(input) {
  const files = Array.from(input.files);
  if (!files.length) return;
  input.disabled = true;
  $("importReview").replaceChildren();
  $("bookStatus").textContent = "Checking backup…";
  let batch;
  try {
    batch = await readBackup(files);
  } catch {
    if (input.isConnected)
      $("bookStatus").textContent =
        "Could not read this backup. Select one valid notebook or all parts of the same export. Each file must contain at most 5,000 entries and 10 MiB. Use ISO timestamps with Z or a numeric time zone offset.";
    return;
  } finally {
    input.value = "";
    input.disabled = false;
  }
  if (!input.isConnected || page !== "Saved") return;
  if (!canMove()) {
    $("bookStatus").textContent =
      "Import stopped. Check your estimate, then choose the backup again.";
    return;
  }
  const additions = [],
    conflicts = [];
  for (const [key, entry] of batch) {
    if (!Object.hasOwn(notes, key)) additions.push([key, entry]);
    else {
      const changes = bookDifferences(notes[key], entry);
      if (changes.length) conflicts.push([key, changes]);
    }
  }
  for (const [key, entry] of additions) notes[key] = entry;
  if (additions.length) persist();
  render();
  const kept = batch.size - additions.length;
  $("bookStatus").textContent =
    `Across all leagues · Added ${additions.length} · Kept ${kept} existing · Matching ${kept - conflicts.length} · Conflicts ${conflicts.length}.` +
    (local ? "" : " Session only. Export before closing.");
  if (conflicts.length) showConflicts(conflicts);
  $("bookStatus").focus();
}
