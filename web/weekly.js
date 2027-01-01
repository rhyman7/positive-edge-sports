// Local comparison only. No imported content becomes a source for grading.
function weeklyPanel() {
  return `<details id="weeklyChanges"><summary>Compare weekly schedules and results</summary>
    <p>Select an earlier private review with this feature for the same season. Game changes cover ${league.toUpperCase()} weekly listings only. A college game gaining or losing a weekly listing counts once, even if it already appeared on the board. Compare weekly file ages for games inside both seven-day windows, even if board coverage stayed the same. Games entering the window appear separately. Compare gaps and excluded filenames even when no events changed. The comparison flags added or missing weeks and checks for older updates when both files contain weekly timestamps. Score changes are checked only when both files mark the result verified. Review archive changes and ungraded forecast checks separately for unresolved games.</p>
    <label>Earlier review (HTML)<input type="file" id="priorReview" accept=".html,text/html"></label>
    <p id="changeStatus" role="status">Files stay on this device. Changes are for review only and do not affect grades.</p>
    <div id="scheduleComparison"></div></details>`;
}

function reviewTime(value) {
  if (
    typeof value !== "string" ||
    !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{6})?\+00:00$/.test(value) ||
    !Number.isFinite(Date.parse(value)) ||
    new Date(value).toISOString().slice(0, 19) !== value.slice(0, 19)
  )
    throw Error();
  // Preserve the final three digits of Python's UTC timestamp at the delay boundary.
  const micros =
    Date.parse(value) * 1000 +
    (value.includes(".") ? Number(value.slice(-9, -6)) : 0);
  if (!Number.isSafeInteger(micros)) throw Error();
  return micros;
}

// Both clocks use the same inclusive boundary, but only the review clock
// decides whether a missing score counts as overdue.
function scoreWindow(kickoff, clock) {
  if (clock < kickoff) return "Before kickoff";
  return clock - kickoff < 6 * 3600 * 1_000_000 ? "First six hours" : "Overdue";
}

function weeklyMap(snapshot, sport, built) {
  const rows = snapshot.weeklyV1;
  if (!Array.isArray(rows) || !rows.length || rows.length > 5000) throw Error();
  const games = new Map();
  let finals = 0,
    verified = 0,
    delays = 0,
    undated = 0;
  const pattern =
    sport === "cfb" ? /^\d{1,40}$/ : /^\d{4}_\d{2}_[A-Z]+_[A-Z]+$/;
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 6) throw Error();
    const [id, week, away, home, start, result] = row;
    if (
      typeof id !== "string" ||
      id.length > 40 ||
      !pattern.test(id) ||
      games.has(id) ||
      !Number.isInteger(week) ||
      week < 0 ||
      week > 99 ||
      ![away, home].every(
        (c) => c === null || (typeof c === "string" && c.length <= 40),
      )
    )
      throw Error();
    if (
      sport === "nfl" &&
      id !==
        [snapshot.season, String(week).padStart(2, "0"), away, home].join("_")
    )
      throw Error();
    const kickoff = start === null ? null : reviewTime(start);
    if (kickoff === null) undated++;
    if (result !== null) {
      if (
        kickoff === null ||
        kickoff >= built ||
        (sport === "cfb" && (away === "TBD" || home === "TBD"))
      )
        throw Error();
      finals++;
      if (result !== "unverified") {
        if (
          !Array.isArray(result) ||
          result.length !== 2 ||
          !result.every((n) => Number.isInteger(n) && n >= 0 && n <= 150)
        )
          throw Error();
        verified++;
      }
    }
    const missingWindow =
      result === null && kickoff !== null ? scoreWindow(kickoff, built) : null;
    const overdue = missingWindow === "Overdue";
    if (overdue) delays++;
    games.set(id, { week, away, home, start, result, overdue, missingWindow });
  }
  if (
    snapshot.audit.weeklyCount !== games.size ||
    (snapshot.audit.undated !== undefined &&
      snapshot.audit.undated !== undated) ||
    snapshot.evaluation.finals !== finals ||
    (snapshot.audit.overdue !== undefined &&
      snapshot.audit.overdue !== delays) ||
    snapshot.audit.verified !== verified
  )
    throw Error();
  return games;
}

function unresolvedCode(code) {
  return !code?.trim() || /^(TBD|TBA)$/i.test(code.trim());
}

function unresolvedTeams(away, home) {
  return (
    unresolvedCode(away) ||
    unresolvedCode(home) ||
    away.trim().toUpperCase() === home.trim().toUpperCase()
  );
}

function boardCardCell(card) {
  return `Board only · ${schedulePair(...card.codes)}<br>${exactKickoff(card.time)}`;
}

// Board-only cards have no weekly membership. Compare their ordered codes,
// never the display names or the kickoff alone, across the full timed slate.
function boardTransition(card, game, added) {
  const [away, home] = card.codes;
  const details = scheduleDifferences({ away, home, time: card.time }, game);
  const unresolved =
    !game.start ||
    unresolvedTeams(away, home) ||
    unresolvedTeams(game.away, game.home);
  let label;
  if (unresolved) label = "Unresolved identity";
  else if (details.length) label = "Board conflict";
  else label = added ? "Weekly confirmation" : "Now board only";
  return {
    label,
    exact: !unresolved && !details.length,
    details: details.join(" · "),
    cell: boardCardCell(card),
  };
}

const verifiedAfterMissing = "Verified after no score";

// These are differences between two weekly indexes, independent of frozen grades.
// A reused ID alone cannot show that a previously unverified final was resolved.
function verificationChange(a, b) {
  const wasVerified = Array.isArray(a?.result);
  const isVerified = Array.isArray(b?.result);
  if (wasVerified && !isVerified) {
    if (!b) return "Verified listing missing";
    return b.result === null ? "Verified score withdrawn" : "Verification lost";
  }
  if (!isVerified) return;
  if (!a) return "Verified on new listing";
  if (wasVerified) {
    if (
      a.away === b.away &&
      a.home === b.home &&
      (a.result[0] !== b.result[0] || a.result[1] !== b.result[1])
    )
      return sameListing(a, b) && !unresolvedTeams(a.away, a.home)
        ? "Verified score changed"
        : "Scores differ on unmatched listings";
    return;
  }
  if (!sameListing(a, b)) return "Verified on revised listing";
  if (unresolvedTeams(a.away, a.home))
    return "Verified with unresolved identity";
  return a.result === "unverified"
    ? "Verified after unverified final"
    : verifiedAfterMissing;
}

// Only use explicit availability from both files. A missing gap row says
// nothing about the team keys in a verified or upcoming game.
const keyLabels = new Map([
  ["present", "Both keys present"],
  ["away", "Away key missing"],
  ["home", "Home key missing"],
  ["both", "Both keys missing"],
  ["pending", "Opponent pending"],
]);

function weeklyKeys(snapshot, games) {
  const rows = snapshot.audit.weeklyKeysV1;
  if (league !== "cfb" || rows === undefined) return null;
  if (!Array.isArray(rows) || rows.length !== games.size) throw Error();
  const keys = new Map();
  let unresolved = 0;
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 2) throw Error();
    const [id, status] = row;
    const game = games.get(id);
    if (
      !game ||
      keys.has(id) ||
      !keyLabels.has(status) ||
      (status === "pending") !== [game.away, game.home].includes("TBD")
    )
      throw Error();
    const check = snapshot.notebookChecks?.[id];
    if (status !== "present") {
      unresolved++;
      if (snapshot.outcomes?.[id] || check?.pair) throw Error();
    } else if (check?.reason === "Missing weekly team key") throw Error();
    keys.set(id, status);
  }
  if (snapshot.unresolved !== undefined && snapshot.unresolved !== unresolved)
    throw Error();
  for (const gap of snapshot.audit.gaps || []) {
    const status = keys.get(gap.id);
    if (status === "pending") continue;
    if (
      !status ||
      (gap.missingKeySide ?? "present") !== status ||
      (status !== "present" && gap.pair)
    )
      throw Error();
  }
  return keys;
}

function keyTransition(a, b, before, after) {
  if (
    !before ||
    !after ||
    (before === "present" && after === "present") ||
    !a.start ||
    !sameListing(a, b) ||
    unresolvedTeams(a.away, a.home)
  )
    return;
  // Compare each side independently. A partial restoration can leave the
  // other side missing, while a switch has no missing side in common.
  const sides = (status) =>
    ["away", "home"].filter((side) => status === side || status === "both");
  const earlier = sides(before);
  const current = sides(after);
  const shared = earlier.filter((side) => current.includes(side));
  const persistent = shared.length === 2 ? "both" : shared[0];
  const missing = current.length > shared.length;
  const restored = earlier.length > shared.length;
  return { before, after, missing, restored, persistent };
}

function keyChangeFilter(changes) {
  if (!changes.size) return "";
  const choices = [
    ["", "All changed events"],
    ["any", "All key changes · " + changes.size],
  ];
  for (const [field, label] of [
    ["missing", "Newly missing"],
    ["restored", "Restored"],
  ]) {
    const count = [...changes.values()].filter(
      (change) => change[field],
    ).length;
    if (count) choices.push([field, label + " · " + count]);
  }
  return `<p>Team key changes require the same event ID, week, ordered team codes and known kickoff. Newly missing and Restored describe the availability of team identifiers in the weekly files. A missing key switching sides counts in both filters and once overall. Key availability cannot verify a team or score.</p>
    <label>Filter by weekly team key change<select id="changeKeys">${options(choices)}</select></label>`;
}

// Only an explicit college TBD can turn into a named side. If a known
// opponent also changes or switches sides, keep the general revision.
function opponentTransition(a, b) {
  if (league !== "cfb" || !a.start || a.start !== b.start || a.week !== b.week)
    return;
  let added = 0,
    removed = 0;
  for (const side of ["away", "home"]) {
    if (a[side] === b[side]) continue;
    if (a[side] === "TBD") added++;
    else if (b[side] === "TBD") removed++;
    else return;
  }
  if ((!added && !removed) || (added && removed)) return;
  const named = added ? b : a;
  const partial = named.away === "TBD" || named.home === "TBD";
  if (partial) {
    const code = named.away === "TBD" ? named.home : named.away;
    if (unresolvedCode(code)) return;
  } else if (unresolvedTeams(named.away, named.home)) return;
  if (removed) return "Team back to TBD";
  return partial ? "One team now named" : "Both teams now named";
}

function weeklyDiff(prior, current) {
  const opponents = new Map();
  const keyChanges = new Map();
  const persistentKeys = new Map();
  const results = new Map();
  const timing = new Map();
  const before = prior.games,
    after = current.games;
  const changes = [];
  for (const id of new Set([...before.keys(), ...after.keys()])) {
    const a = before.get(id),
      b = after.get(id);
    const result = verificationChange(a, b);
    if (result) results.set(id, result);
    if (result === verifiedAfterMissing)
      timing.set(id, "No score · " + a.missingWindow.toLowerCase());
    const reasons = [];
    if (!a || !b) {
      const card =
        prior.board &&
        current.board &&
        (a ? current.board : prior.board).boardOnly.get(id);
      const transition = card && boardTransition(card, a || b, !a);
      const label =
        transition?.label || (a ? "Listing missing" : "New listing");
      changes.push([id, label, a, b, transition]);
    } else {
      const keys = keyTransition(
        a,
        b,
        prior.keys?.get(id),
        current.keys?.get(id),
      );
      if (keys?.persistent) persistentKeys.set(id, keys);
      if (keys?.missing || keys?.restored) {
        keyChanges.set(id, keys);
        if (keys.missing) reasons.push("Team key newly missing");
        if (keys.restored) reasons.push("Team key restored");
      }
      const sameTeams = a.away === b.away && a.home === b.home;
      if (!sameTeams) {
        const opponent = opponentTransition(a, b);
        if (opponent) opponents.set(id, opponent);
        reasons.push(opponent || "Team order or identity changed");
      }
      if (a.week !== b.week) reasons.push("Week changed");
      if (a.start !== b.start) {
        if (a.start === null) reasons.push("Kickoff time added");
        else if (b.start === null) reasons.push("Kickoff time removed");
        else reasons.push("Kickoff changed");
      }
      if (result) reasons.push(result);
      else if (a.result === "unverified" && b.result === null)
        reasons.push("Score withdrawn");
      else if (a.result === null && b.result === "unverified")
        reasons.push("Unverified score added");
    }
    if (reasons.length) changes.push([id, reasons.join(" · "), a, b]);
  }
  return { changes, results, timing, keyChanges, persistentKeys, opponents };
}

// Derive membership from checked event IDs, including reviews made before
// weekly file timestamps were available. Never infer weeks from a range.
function weekCounts(snapshot, games, built) {
  const weeks = new Map();
  for (const { week, start, result, overdue } of games.values()) {
    if (!weeks.has(week))
      weeks.set(week, {
        games: 0,
        verified: 0,
        missing: 0,
        overdue: 0,
        undated: 0,
        unverified: 0,
        lastFinal: -Infinity,
      });
    const row = weeks.get(week);
    row.games++;
    if (overdue) row.overdue++;
    if (start === null) row.undated++;
    if (result === null) row.missing++;
    else {
      if (Array.isArray(result)) row.verified++;
      else row.unverified++;
      row.lastFinal = Math.max(row.lastFinal, reviewTime(start));
    }
  }
  const index = snapshot.audit.inventory;
  if (index === undefined) return weeks;
  if (!Array.isArray(index.weeks) || index.weeks.length !== weeks.size)
    throw Error();
  for (const file of index.weeks) {
    const row = weeks.get(file.week);
    if (
      !row ||
      row.updated !== undefined ||
      (file.undated !== undefined && file.undated !== row.undated) ||
      (file.overdue !== undefined && file.overdue !== row.overdue) ||
      ["games", "verified", "missing", "unverified"].some(
        (k) => file[k] !== row[k],
      )
    )
      throw Error();
    const updated = reviewTime(file.updated);
    if (updated > built || updated <= row.lastFinal) throw Error();
    row.updated = updated;
    row.updatedText = file.updated;
  }
  return weeks;
}

// A change in archive verification alone says nothing about the weekly file.
// Only two verified scores can establish a correction to an existing final.
function weeklyContentChanged(a, b) {
  if (!a || !b || !sameListing(a, b)) return true;
  if (a.result === null || b.result === null) return a.result !== b.result;
  return (
    Array.isArray(a.result) &&
    Array.isArray(b.result) &&
    (a.result[0] !== b.result[0] || a.result[1] !== b.result[1])
  );
}

// Empty rounds belong to file coverage only. Keep them out of game counts,
// reminders and result matching, including for older reviews without clocks.
function coverageFiles({ weeks, built }, inventory) {
  const rounds = inventory?.pendingRounds;
  const updates = inventory?.pendingUpdates;
  if (rounds === undefined && updates === undefined) return weeks;
  if (league !== "nfl" || !Array.isArray(rounds) || rounds.length > 4)
    throw Error();
  if (
    updates !== undefined &&
    (!updates ||
      typeof updates !== "object" ||
      Array.isArray(updates) ||
      Object.keys(updates).length !== rounds.length)
  )
    throw Error();
  const files = new Map(weeks);
  for (const week of rounds) {
    if (!Number.isInteger(week) || week < 19 || week > 22 || files.has(week))
      throw Error();
    const row = { pending: true };
    if (updates !== undefined) {
      row.updatedText = updates[week];
      row.updated = reviewTime(row.updatedText);
      if (row.updated > built) throw Error();
    }
    files.set(week, row);
  }
  return files;
}

// Validate filename evidence separately from listings. A padded alias can
// coexist with an indexed file, but never supplies games or results.
function weeklyFileWarnings(files, inventory) {
  const { gaps, unlisted } = inventory || {};
  if (gaps === undefined && unlisted === undefined) return null;
  // Weeks 0–99 have at most 98 interior gaps and 10 extra padded names.
  if (!Array.isArray(gaps) || gaps.length > 98 ||
      !Array.isArray(unlisted) || unlisted.length > 110) throw Error();
  const excluded = new Map();
  for (const stem of unlisted) {
    if (typeof stem !== "string" || !/^\d{1,2}$/.test(stem)) throw Error();
    const week = Number(stem);
    if (files.has(week) && stem === String(week)) throw Error();
    if (!excluded.has(week)) excluded.set(week, new Set());
    const names = excluded.get(week);
    if (names.has(stem)) throw Error();
    names.add(stem);
  }
  // Match preflight.week_file_coverage, including empty NFL playoff rounds.
  const first = Math.min(...files.keys()), last = Math.max(...files.keys());
  let index = 0;
  for (let week = first + 1; week < last; week++) {
    if (files.has(week) || excluded.has(week)) continue;
    if (gaps[index] !== week) throw Error();
    index++;
  }
  if (index !== gaps.length) throw Error();
  const warnings = new Set([...gaps, ...excluded.keys()]);
  function describe(week) {
    const file = files.get(week);
    const labels = [];
    if (file)
      labels.push(file.pending ? "Awaiting playoff listings" : "Indexed · " + week + ".json");
    if (excluded.has(week))
      labels.push("Excluded · " + [...excluded.get(week)].sort().map(s => esc(s) + ".json").join(", "));
    if (labels.length) return labels.join("<br>");
    return warnings.has(week) ? "Index gap" : "Outside indexed range";
  }
  return { warnings, describe };
}

function compareFileWarnings(before, after) {
  if (!before || !after)
    return { summary: " Weekly file warning comparison unavailable.", html: "" };
  const weeks = new Set([...before.warnings, ...after.warnings]);
  if (!weeks.size) return { summary: "", html: "" };
  let changed = 0;
  const rows = [...weeks].sort((a, b) => a - b).map(week => {
    const a = before.describe(week), b = after.describe(week);
    if (a !== b) changed++;
    return [week, a, b, a === b ? "Unchanged" : "Changed"];
  });
  const title = `Weekly file warnings · ${changed} changed · ${rows.length - changed} unchanged`;
  return {
    summary: " " + title + ".",
    html: `<details${changed ? " open" : ""}><summary>${title}</summary>
      <p>Each week appears once if either review recorded a warning. An index gap means the review found neither an index entry nor a file for a week between two indexed weeks. Excluded files supply no games or scores. A gap alone cannot establish that games are missing.</p>
      ${table(["Week", "Earlier", "Current", "Comparison"], rows, "Weekly file warnings")}</details>`,
  };
}

function coverageDiff(earlier, current, changes, clocks, keyChanges) {
  const warnings = new Map();
  const flaggedWeeks = new Map();
  const affected = new Map();
  const add = (week, label) => {
    if (!affected.has(week)) affected.set(week, new Map());
    const counts = affected.get(week);
    counts.set(label, (counts.get(label) || 0) + 1);
  };
  const lost = new Set(),
    gained = new Set();
  for (const [id, label, a, b] of changes) {
    if (Array.isArray(a?.result) && !Array.isArray(b?.result)) lost.add(id);
    if (!Array.isArray(a?.result) && Array.isArray(b?.result)) gained.add(id);
    if (!a || !b) add((a || b).week, label);
    else if (a.week !== b.week) {
      add(a.week, "Moved out");
      add(b.week, "Moved in");
    } else add(a.week, "Other change");

    if (!clocks || (!keyChanges.has(id) && !weeklyContentChanged(a, b)))
      continue;
    // A move changes membership in two files. Check each against its own
    // earlier version, but keep only one changed event in the season total.
    for (const week of new Set([a?.week, b?.week])) {
      if (!earlier.has(week) || !current.has(week)) continue;
      const direction = fileDirection(
        earlier.get(week).updated,
        current.get(week).updated,
      );
      if (direction !== "Same" && direction !== "Older") continue;
      if (!warnings.has(id)) warnings.set(id, new Map());
      warnings.get(id).set(week, direction);
      flaggedWeeks.set(week, (flaggedWeeks.get(week) || 0) + 1);
    }
  }
  const added = [],
    missing = [],
    older = [],
    rows = [];
  const filterWeeks = [...affected.keys()].sort((x, y) => x - y);
  const counts = (r) => {
    if (r?.pending)
      return r.updated === undefined
        ? "Awaiting playoff listings · Update time unavailable"
        : "Awaiting playoff listings";
    return r ? r.games + " listed · " + r.verified + " verified" : "No listings";
  };
  const weeks = new Set([...earlier.keys(), ...current.keys()]);
  for (const week of [...weeks].sort((x, y) => x - y)) {
    const a = earlier.get(week),
      b = current.get(week);
    if (!a) added.push(week);
    if (!b) missing.push(week);
    const rollback = clocks && a && b && b.updated < a.updated;
    if (rollback) older.push(week);
    const roundChanged = Boolean(a?.pending) !== Boolean(b?.pending);
    if (!rollback && !roundChanged && !affected.has(week)) continue;
    const details = Array.from(
      affected.get(week) || [],
      ([label, n]) => label + " · " + n,
    );
    if (roundChanged) {
      if (!a) details.push("Pending round added");
      else if (!b)
        details.push('<span class="warning">Pending round missing</span>');
      else if (a.pending) details.push("First listings");
      else details.push('<span class="warning">Listings withdrawn</span>');
    }
    if (rollback)
      details.push('<span class="warning">Older weekly update</span>');
    const flagged = flaggedWeeks.get(week);
    if (flagged)
      details.push(
        `<span class="warning">Changed with ${rollback ? "older" : "same"} timestamp · ${flagged}</span>`,
      );
    const cell = (r) =>
      counts(r) +
      (rollback || flagged
        ? "<br>" + esc(r.updatedText.replace("+00:00", "Z"))
        : "");
    rows.push([week, cell(a), cell(b), details.join("<br>")]);
  }
  const list = (values) => values.join(", ") || "none";
  const summary = `Weeks added · ${list(added)}. Weeks missing · ${list(missing)}. ${clocks ? "Older weekly updates · " + list(older) : "Update times unavailable for comparison"}. Newly verified IDs · ${gained.size}. Previously verified results now missing or unverified · ${lost.size}.`;
  return { summary, rows, filterWeeks, gained, lost, warnings };
}

function sameListing(a, b) {
  return (
    a.week === b.week &&
    a.start === b.start &&
    a.away === b.away &&
    a.home === b.home
  );
}

// A clock crossing can occur without any source changes. Keep this review
// separate from the listing and score changes counted by weeklyDiff.
function delayReason(a, b) {
  if (!a) return "New listing";
  if (!b) return "Listing missing";
  if (!sameListing(a, b)) return "Schedule changed";
  if (unresolvedTeams(a.away, a.home)) return "Unresolved identity";
  if (a.result !== null) return "Score withdrawn";
  if (Array.isArray(b.result)) return "Verified result";
  if (b.result === "unverified") return "Unverified score";
  return a.overdue ? "Still overdue" : "Crossed six hours";
}

function fileDirection(earlier, current) {
  if (earlier === undefined || current === undefined) return null;
  if (current === earlier) return "Same";
  return current > earlier ? "Newer" : "Older";
}

function reportChange(a, b, oldWeeks, newWeeks) {
  if (!a || !b || a.week !== b.week) return "No shared week";
  const direction = fileDirection(
    oldWeeks.get(a.week).updated,
    newWeeks.get(b.week).updated,
  );
  return direction
    ? direction + " weekly timestamp"
    : "Update times unavailable";
}

// The private review already stores per-event archive labels for notebook
// reconciliation. Use only those labels, never saved notes or score values.
const archiveLabels = new Set([
  "No entry",
  "Results unavailable",
  "No score",
  "Incomplete score",
  "Invalid score",
  "Score recorded",
  "Different kickoff or teams",
  "Unresolved team codes",
  "Ambiguous event identity",
  "Reconstructed archive",
]);

function archiveLabel(checks, id, game, weeks, built) {
  if (!checks || Array.isArray(checks) || !Object.hasOwn(checks, id))
    throw Error();
  const row = checks[id];
  const updated = reviewTime(row.updated);
  const weekly = weeks.get(game.week).updated;
  if (
    row.time !== game.start ||
    row.overdue !== game.overdue ||
    !archiveLabels.has(row.archive) ||
    updated > built ||
    (weekly !== undefined && updated !== weekly) ||
    (game.result === "unverified" && updated <= reviewTime(game.start))
  )
    throw Error();
  return row.archive;
}

const weeklyWindow = 7 * 86400 * 1_000_000;

// The seven-day list is a moving window. Check every weekly start against
// its own build clock and visible cards before intersecting the two lists.
function boardWindow(snapshot, games, weeks, built) {
  const audit = snapshot.audit;
  const starts = audit.starts;
  if (starts === undefined) return null;
  if (!Array.isArray(starts) || starts.length > 5000) throw Error();
  // Older files have no event IDs. Do not guess from names or kickoffs.
  if (
    (starts.length || audit.end === undefined) &&
    !starts.some((r) => Object.hasOwn(r, "id"))
  )
    return null;
  const end = reviewTime(audit.end);
  if (end - built !== weeklyWindow) throw Error();
  const inWindow = (time) => {
    const start = reviewTime(time);
    return start > built && start <= end;
  };
  // Empty windows in older reviews may still have later cards without codes.
  if (
    !starts.length &&
    snapshot.games?.some((card) => !Object.hasOwn(card, "codes"))
  )
    return null;
  const cards = new Map(),
    boardOnly = new Map(),
    seen = new Set();
  function indexCards(list, scheduleOnly) {
    if (!Array.isArray(list) || list.length > 5000) throw Error();
    for (const card of list) {
      const { id, codes } = card;
      const kickoff = reviewTime(card.time);
      if (
        typeof id !== "string" ||
        !id ||
        seen.has(id) ||
        kickoff <= built ||
        (card.scheduleOnly ?? false) !== scheduleOnly ||
        (scheduleOnly && kickoff > end)
      )
        throw Error();
      seen.add(id);
      let status = "Absent";
      if (!scheduleOnly) {
        if (typeof card.matched !== "boolean") throw Error();
        status = card.matched ? "Shown" : "Board only";
      }
      if (status === "Board only") {
        if (
          league !== "cfb" ||
          !/^[A-Z0-9_]{1,40}$/.test(id) ||
          games.has(id) ||
          card.weeklyAt !== null ||
          !Array.isArray(codes) ||
          codes.length !== 2 ||
          codes.some((code) => typeof code !== "string" || code.length > 40)
        )
          throw Error();
        boardOnly.set(id, card);
      }
      if (kickoff <= end) cards.set(id, { card, status });
    }
  }
  indexCards(snapshot.games, false);
  indexCards(snapshot.weeklyListings, true);
  const rows = new Map();
  const totals = {
    matched: 0,
    absent: 0,
    withheld: 0,
    hidden: 0,
    onlyBoard: 0,
  };
  for (const row of starts) {
    const { id, status, hidden, time, weeklyAt, reason } = row;
    if (
      typeof id !== "string" ||
      !id ||
      !inWindow(time) ||
      typeof reason !== "string" ||
      !reason ||
      reason.length > 120 ||
      hidden !== !cards.has(id)
    )
      throw Error();
    const visible = cards.get(id);
    if (visible) {
      const { card } = visible;
      if (
        visible.status !== status ||
        card.time !== time ||
        card.weeklyAt !== weeklyAt ||
        !Array.isArray(card.codes) ||
        card.codes.length !== 2
      )
        throw Error();
      cards.delete(id);
    }
    const game = games.get(id);
    if (status === "Board only") {
      if (
        !visible ||
        reason !== "No weekly listing" ||
        row.away !== visible.card.away ||
        row.home !== visible.card.home ||
        !Array.isArray(row.codes) ||
        row.codes.length !== 2 ||
        row.codes.some((code, i) => code !== visible.card.codes[i])
      )
        throw Error();
      totals.onlyBoard++;
      continue;
    }
    if (
      !game ||
      rows.has(id) ||
      time !== game.start ||
      row.away !== game.away ||
      row.home !== game.home ||
      reviewTime(weeklyAt) !== weeks.get(game.week).updated ||
      (visible &&
        (visible.card.codes[0] !== game.away ||
          visible.card.codes[1] !== game.home))
    )
      throw Error();
    if (hidden && ["Teams and kickoff agree", "Schedule only"].includes(reason))
      throw Error();
    if (status === "Shown" && !hidden && reason === "Teams and kickoff agree")
      totals.matched++;
    else if (status === "Absent" && (hidden || reason === "Schedule only"))
      totals.absent++;
    else if (status === "Withheld" && hidden) totals.withheld++;
    else throw Error();
    if (hidden) totals.hidden++;
    rows.set(id, row);
  }
  for (const [id, game] of games)
    if (game.start && inWindow(game.start) && !rows.has(id)) throw Error();
  if (
    cards.size ||
    rows.size !== audit.expected ||
    Object.keys(totals).some((key) => totals[key] !== audit[key])
  )
    throw Error();
  return { rows, end, boardOnly };
}

// A later weekly kickoff can conflict with an earlier board time. Index
// every upcoming entry before joining by event ID, regardless of window.
function timedBoardIndex(snapshot, weekly, built, coverage) {
  if (!coverage) return null;
  const excluded = snapshot.audit.excludedBoard;
  if (
    !Array.isArray(excluded) ||
    excluded.length !== snapshot.conflicts ||
    excluded.length > 5000
  )
    return null;
  const cards = new Map();
  for (const card of snapshot.games) {
    if (card.matched && weekly.get(card.id)?.start !== card.time) return null;
    cards.set(card.id, card);
  }
  const withheld = new Map();
  for (const row of excluded) {
    if (
      typeof row.id !== "string" ||
      !/^[A-Z0-9_]{1,40}$/.test(row.id) ||
      cards.has(row.id) ||
      withheld.has(row.id) ||
      ![row.away, row.home].every(
        (code) => code === null || (typeof code === "string" && code.length <= 40),
      ) ||
      reviewTime(row.time) <= built ||
      typeof row.reason !== "string" ||
      row.reason.length > 120 ||
      !row.reason.trim()
    )
      return null;
    withheld.set(row.id, row);
  }
  return { cards, withheld };
}

function laterBoardIndex(timed, weekly, weeks, coverage) {
  if (!timed) return null;
  const { cards, withheld } = timed;
  const index = new Map();
  for (const [id, { week, start, away, home }] of weekly) {
    if (!start || reviewTime(start) <= coverage.end) continue;
    const card = cards.get(id);
    const exclusion = withheld.get(id);
    if (card) {
      if (
        !card.matched ||
        !card.weeklyAt ||
        card.weeklyAt !== weeks.get(week).updatedText ||
        !Array.isArray(card.codes) ||
        card.codes.length !== 2 ||
        card.codes[0] !== away ||
        card.codes[1] !== home ||
        unresolvedTeams(away, home)
      )
        return null;
      index.set(id, { status: "Matched" });
    } else if (exclusion) {
      index.set(id, { status: "Withheld", exclusion });
    } else {
      index.set(id, { status: "No upcoming entry" });
    }
  }
  return index;
}

function laterBoardChange(before, after) {
  if (before === after) return "Still " + before.toLowerCase();
  if (before === "Matched") return "Board match lost";
  if (after === "Matched") return "Board match gained";
  return "Other status change";
}

// Weekly transitions and elapsed board cards have separate comparisons.
function upcomingCards(prior, current) {
  const rows = [];
  const revisions = new Map();
  if (!prior.board || !current.board) return { rows, revisions };
  const before = prior.board.boardOnly,
    after = current.board.boardOnly;
  for (const id of new Set([...before.keys(), ...after.keys()])) {
    if (prior.games.has(id) || current.games.has(id)) continue;
    const a = before.get(id),
      b = after.get(id);
    if (a && reviewTime(a.time) <= current.built) continue;
    let reason,
      details = [];
    if (!a) reason = "Card added";
    else if (!b) reason = "Card missing";
    else {
      const [away, home] = a.codes;
      const teamsChanged = away !== b.codes[0] || home !== b.codes[1];
      const moved = reviewTime(a.time) !== reviewTime(b.time);
      if (!teamsChanged && !moved) continue;
      if (teamsChanged && moved) reason = "Teams and kickoff changed";
      else reason = teamsChanged ? "Teams changed" : "Kickoff changed";
      revisions.set(id, "All revisions");
      details = scheduleDifferences(
        { away, home, time: a.time },
        { away: b.codes[0], home: b.codes[1], start: moved ? b.time : a.time },
      );
    }
    if ([a, b].some((card) => card && unresolvedTeams(...card.codes)))
      details.push("Unresolved identity");
    rows.push([
      esc(id),
      reason,
      a ? boardCardCell(a) : "No earlier card",
      b ? boardCardCell(b) : "No current card",
      details.join("<br>") || "—",
    ]);
  }
  return { rows, revisions };
}

function directionFilter(prefix, group, directions) {
  if (!directions.size) return null;
  return {
    id: prefix + "Direction",
    label: `Weekly timestamp for ${group}`,
    all: "Any timestamp change",
    name: "weekly timestamp",
    values: directions,
    order: ["Newer", "Same", "Older"],
  };
}

function boardCoverageLabel(row) {
  if (row.status === "Shown") return "Board match";
  if (row.status === "Withheld") return "Withheld";
  return row.hidden ? "Absent and hidden" : "Schedule only";
}

// Both weekly reviews agree on these listings. Compare them independently
// against the current review's original forecasts, even with zero changes.
function freshnessMatchups(roster, prefix, group) {
  const values = new Map();
  let exact = 0,
    stale = 0;
  function describe(id, game, old) {
    if (!roster) return "";
    const key = frozenGroup(roster, id, game);
    const label = scoreGroups[key];
    values.set(id, label);
    if (key === "exact") {
      exact++;
      if (old) stale++;
    }
    if (key !== "revised") return "<br>" + label;
    const { row } = roster.get(id);
    return `<br><span class="warning">${label} · ${scheduleDifferences(row, game).join(" · ")}</span>
      <br>Original · ${schedulePair(row.away, row.home)}<br>${exactKickoff(row.time)}`;
  }
  return {
    describe,
    summary: () =>
      roster
        ? ` · Exact frozen matchups · ${exact} (${stale} over 24 hours)`
        : "",
    filter: roster && {
      id: prefix + "Frozen",
      label: "Frozen matchup for " + group,
      all: "All matchups",
      name: "frozen matchup",
      values,
      order: [scoreGroups.exact, scoreGroups.revised, scoreGroups.outside],
    },
  };
}

// Compare file ages at the saved build times. Starts between the two
// seven-day cutoffs belong to the separate window entry comparison.
function showWeeklyAges(lookup, prior, current, scope, roster) {
  const shared = scope === "shared";
  const prefix = shared ? "sharedAge" : "laterAge";
  const range = shared ? "in both seven-day windows" : "beyond seven days";
  const group = shared ? "upcoming games" : "later games";
  const coverage = new Map();
  const frozen = freshnessMatchups(roster, prefix, group);
  const includeCoverage = shared && Boolean(current.board);
  const compareLater = !shared && prior.later && current.later;
  const boardChanges = new Map();
  let lost = 0,
    gained = 0;
  const from = shared ? current.built : current.built + weeklyWindow;
  const through = shared ? prior.built + weeklyWindow : Infinity;
  const rows = [];
  const directions = new Map();
  const stale = new Map();
  const staleWeeks = new Set();
  const starts = new Map();
  let total = 0,
    unresolved = 0,
    unmatched = 0,
    unavailable = 0;
  for (const [id, game] of current.games) {
    if (!game.start) continue;
    const start = reviewTime(game.start);
    if (start <= from || start > through) continue;
    total++;
    if (unresolvedTeams(game.away, game.home)) {
      unresolved++;
      continue;
    }
    const earlier = prior.games.get(id);
    if (!earlier || !sameListing(earlier, game)) {
      unmatched++;
      continue;
    }
    const a = sourceTime(
      prior.weeks.get(game.week),
      "updatedText",
      prior.built,
    );
    const b = sourceTime(
      current.weeks.get(game.week),
      "updatedText",
      current.built,
    );
    const direction = fileDirection(a.time, b.time);
    if (!direction) {
      unavailable++;
      continue;
    }
    starts.set(id, start);
    directions.set(id, direction);
    if (b.old) {
      stale.set(id, "Currently over 24 hours");
      staleWeeks.add(game.week);
    }
    if (includeCoverage)
      coverage.set(id, boardCoverageLabel(current.board.rows.get(id)));
    if (compareLater) {
      const before = prior.later.get(id);
      const after = current.later.get(id);
      const change = laterBoardChange(before.status, after.status);
      if (change === "Board match lost") lost++;
      if (change === "Board match gained") gained++;
      boardChanges.set(id, change);
      a.cell += "<br>Board · " + laterBoardCell(before);
      b.cell += "<br>Board · " + laterBoardCell(after);
    }
    rows.push([
      esc(id),
      fileAgeChange(a.old, b.old),
      a.cell,
      b.cell,
      direction,
      ...(includeCoverage ? [coverage.get(id)] : []),
      ...(compareLater ? [boardChanges.get(id)] : []),
      `Week ${game.week} · ${schedulePair(game.away, game.home)}<br>${exactKickoff(game.start)}` +
        frozen.describe(id, game, b.old),
    ]);
  }
  if (!total) return;
  const exclusions = [
    unresolved && `Unresolved teams · ${unresolved}.`,
    unmatched && `No matching earlier listing · ${unmatched}.`,
    unavailable && `File times unavailable · ${unavailable}.`,
  ]
    .filter(Boolean)
    .join(" ");
  if (!rows.length) {
    lookup.output.insertAdjacentHTML(
      "beforeend",
      `<p>Weekly file age ${range} unavailable. ${exclusions}</p>`,
    );
    return;
  }
  rows.sort(([a], [b]) => starts.get(a) - starts.get(b) || a.localeCompare(b));
  const boardSummary = compareLater
    ? ` · Board matches lost · ${lost} · Gained · ${gained}`
    : "";
  const boardHelp = shared
    ? ""
    : compareLater
      ? " Board changes compare future timed entries at each build. Other status change means a switch between withheld and no upcoming entry. Still withheld can include a different reason."
      : " Board comparison unavailable for these later games.";
  const weeks = staleWeeks.size;
  const warning = weeks
    ? `${stale.size} over 24 hours across ${weeks} ${weeks === 1 ? "week" : "weeks"}`
    : "All matched files within 24 hours";
  showReviewRows(
    lookup,
    prefix,
    `Weekly file age ${range} · ${rows.length} of ${total} matched · ${warning}${boardSummary}${frozen.summary()}`,
    `${exclusions} Age is measured when each review was built. A newer weekly file can still be over 24 hours old. Both reviews must include an update time (UTC) and list the same ID, week, teams in order and kickoff ${range}. Games outside the frozen sample are included. File age alone does not change weekly totals or grades.${boardHelp}`.trim(),
    `Filter ${group} by file age`,
    "File age",
    rows,
    {
      columns: [
        "Update time",
        ...(includeCoverage ? ["Current coverage"] : []),
        ...(compareLater ? ["Board change"] : []),
        "Weekly matchup",
      ],
      subgroups: stale,
      extraFilters: [
        directionFilter(prefix, group, directions),
        compareLater && {
          id: "laterAgeBoard",
          label: "Board change for later games",
          all: "Any board change",
          name: "board change",
          values: boardChanges,
          order: [
            "Board match lost",
            "Board match gained",
            "Other status change",
            "Still matched",
            "Still withheld",
            "Still no upcoming entry",
          ],
        },
        includeCoverage &&
          coverageFilter("sharedAgeCoverage", "upcoming games", coverage),
        frozen.filter,
      ],
    },
  );
}

function coverageFilter(id, group, values) {
  return {
    id,
    label: "Current coverage for " + group,
    all: "Any current coverage",
    name: "current coverage",
    values,
    order: ["Board match", "Schedule only", "Withheld", "Absent and hidden"],
  };
}

// Keep the two windows independent, including counts and missing timestamps.
function boardFileFilters(roster, prefix, group) {
  const frozen = freshnessMatchups(roster, prefix, group);
  const ages = new Map();
  const directions = new Map();
  return {
    describe(id, game, before, after) {
      const direction = fileDirection(before.time, after.time);
      if (direction) directions.set(id, direction);
      ages.set(
        id,
        direction ? fileAgeChange(before.old, after.old) : "File times unavailable",
      );
      return frozen.describe(id, game, after.old);
    },
    summary: frozen.summary,
    filters: () => [
      {
        id: prefix + "Age",
        label: "Weekly file age for " + group,
        all: "Any file age",
        name: "file age",
        values: ages,
        order: [
          "Now over 24 hours",
          "Still over 24 hours",
          "Now within 24 hours",
          "Still within 24 hours",
          "File times unavailable",
        ],
      },
      directionFilter(prefix, group, directions),
      frozen.filter,
    ],
  };
}

// A withheld board kickoff can move again without changing the reason.
// Use the independently indexed exclusion only when the window agrees.
function withheldMatchup(board, row) {
  if (row?.status !== "Withheld") return null;
  const entry = board.withheld?.get(row.id);
  if (!entry || entry.reason !== row.reason || unresolvedTeams(entry.away, entry.home))
    return null;
  const extra = row.boardMatchup;
  if (
    extra !== undefined &&
    (!extra || ["away", "home", "time"].some((key) => extra[key] !== entry[key]))
  )
    return null;
  const moved = reviewTime(entry.time) !== reviewTime(row.time);
  if (moved !== (row.reason === "Kickoffs differ")) return null;
  const differentTeams = row.away !== entry.away || row.home !== entry.home;
  if (!moved && differentTeams !== (row.reason === "Teams or order differ"))
    return null;
  return entry;
}

function boardDiff(prior, current, roster) {
  const entryFiles = boardFileFilters(
    roster,
    "entry",
    "games entering the window",
  );
  const changeFiles = boardFileFilters(roster, "board", "board changes");
  const rows = [];
  const entered = [];
  const coverage = new Map();
  const unavailable = new Map();
  if (!prior.board || !current.board)
    return {
      rows,
      entered,
      summary: "Board comparison unavailable for this pair of reviews.",
    };
  let shared = 0,
    lost = 0,
    lostVisible = 0,
    gained = 0;
  const cell = (row, exclusion) =>
    exclusion
      ? laterBoardCell({ status: row.status, exclusion })
      : esc(row.status) + "<br>" + esc(row.reason);
  const file = (review, week) =>
    sourceTime(review.weeks.get(week), "updatedText", review.built);
  for (const [id, b] of current.board.rows) {
    const earlier = prior.games.get(id);
    const game = current.games.get(id);
    if (
      !earlier ||
      !sameListing(earlier, game) ||
      unresolvedTeams(game.away, game.home)
    )
      continue;
    const a = prior.board.rows.get(id);
    // Both audits validated every weekly start in their respective windows.
    // A later kickoff can already have a board card outside the earlier audit.
    const entry = reviewTime(game.start) > prior.board.end;
    const oldBoard = withheldMatchup(prior.board, a);
    const newBoard = withheldMatchup(current.board, b);
    const revised =
      oldBoard &&
      newBoard &&
      (oldBoard.away !== newBoard.away ||
        oldBoard.home !== newBoard.home ||
        reviewTime(oldBoard.time) !== reviewTime(newBoard.time));
    if (!entry) {
      shared++;
      if (
        a.status === b.status &&
        a.hidden === b.hidden &&
        a.reason === b.reason &&
        !revised
      )
        continue;
    }
    const before = file(prior, game.week);
    const after = file(current, game.week);
    const files = entry ? entryFiles : changeFiles;
    const frozenLabel = files.describe(id, game, before, after);
    const label = boardCoverageLabel(b);
    if (!entry) coverage.set(id, label);
    let change;
    let earlierCell =
      (entry ? "Outside earlier window" : cell(a, oldBoard)) + "<br>" + before.cell;
    if (entry) {
      if (prior.later)
        earlierCell += "<br>Earlier board · " + laterBoardCell(prior.later.get(id));
      if (b.hidden) unavailable.set(id, "Unavailable in Matchups");
      change = label;
    } else if (a.status === "Shown") {
      change = "Board match lost";
      lost++;
      if (!b.hidden) lostVisible++;
    } else if (b.status === "Shown") {
      change = "Board match gained";
      gained++;
    } else if (a.hidden !== b.hidden)
      change = b.hidden ? "Schedule only removed" : "Schedule only added";
    else change = revised ? "Withheld matchup changed" : "Exclusion changed";
    (entry ? entered : rows).push([
      esc(id),
      change,
      earlierCell,
      cell(b, newBoard) + "<br>" + after.cell,
      ...(entry ? [] : [label]),
      reportChange(earlier, game, prior.weeks, current.weeks),
      `Week ${game.week} · ${schedulePair(game.away, game.home)}<br>${exactKickoff(game.start)}` +
        frozenLabel,
    ]);
  }
  const overlap =
    prior.board.end <= current.built
      ? "The seven-day board windows do not overlap."
      : shared
        ? `Seven-day overlap · ${shared} unchanged weekly ${shared === 1 ? "matchup" : "matchups"}. Board matches lost · ${lost}. Gained · ${gained}.`
        : "No unchanged weekly matchups to compare in the seven-day overlap.";
  const visibility = lost
    ? ` Lost matches in Matchups · ${lostVisible} schedule only, ${lost - lostVisible} unavailable.`
    : "";
  return {
    rows,
    entered,
    entryFiles,
    changeFiles,
    coverage,
    unavailable,
    summary: overlap + visibility + ` Entered the seven-day window · ${entered.length}.`,
  };
}

function showBoardChanges(lookup, board, boardClock) {
  if (!board.rows.length) return;
  showReviewRows(
    lookup,
    "board",
    `Review board coverage changes · ${board.rows.length} · ${boardClock}${board.changeFiles.summary()}`,
    "Only weekly games in both seven-day windows with the same event ID, week, ordered team codes and kickoff qualify. Pending opponents and board-only games are excluded. Schedule-only games remain in Matchups. Withheld and hidden games are unavailable. A withheld matchup change compares the two board schedules for the same weekly game. Earlier and Current show weekly file times in UTC and ages at each build. Board changes do not confirm cancellations or change weekly event counts or grades.",
    "Filter board coverage changes",
    "Board change",
    board.rows,
    {
      columns: ["Current coverage", "Weekly report time", "Weekly matchup"],
      extraFilters: [
        coverageFilter("boardCoverage", "board changes", board.coverage),
        ...board.changeFiles.filters(),
      ],
    },
  );
}

function scheduleSnapshot(snapshot, built) {
  const games = weeklyMap(snapshot, league, built);
  const weeks = weekCounts(snapshot, games, built);
  const labels = gapLabels(snapshot, games, weeks, built);
  const board = boardWindow(snapshot, games, weeks, built);
  let pending;
  try {
    pending = checkedPendingForecasts({ games, weeks }, labels, built, snapshot);
  } catch {
    // A contradictory forecast list invalidates only this optional comparison.
    pending = null;
  }
  // Optional historical evidence must never block weekly file comparisons.
  let later = null;
  try {
    const timed = timedBoardIndex(snapshot, games, built, board);
    if (timed) board.withheld = timed.withheld;
    later = laterBoardIndex(timed, games, weeks, board);
  } catch {
    later = null;
  }
  return {
    built,
    games,
    weeks,
    labels,
    pending,
    keys: weeklyKeys(snapshot, games),
    finals: finalReasons(games, labels, snapshot.audit.gaps),
    archiveFiles: archiveFileIndex(snapshot.audit.gaps, labels),
    conflicts: conflictIndex(snapshot.audit.gaps, labels),
    board,
    later,
  };
}

function gapLabels(snapshot, games, weeks, built) {
  const checks = snapshot.notebookChecks;
  const gaps = snapshot.audit.gaps;
  if (checks === undefined && gaps === undefined) return;
  if (!Array.isArray(gaps) || gaps.length > games.size) throw Error();
  // Legacy files lack IDs on every gap. Compare their full multiset, but
  // never fall back to that weaker check for a partially identified file.
  const identified = gaps.some((row) => Object.hasOwn(row, "id"));
  if (checks === undefined && !identified) return;
  const remaining = new Map();
  const key = (id, week, away, home, time, final, archive, updated) =>
    JSON.stringify([
      identified ? id : null,
      week,
      away,
      home,
      time,
      final,
      archive,
      updated,
    ]);
  const labels = new Map();
  for (const [id, game] of games) {
    if (!game.overdue && game.result !== "unverified") continue;
    const label = archiveLabel(checks, id, game, weeks, built);
    labels.set(id, label);
    const k = key(
      id,
      game.week,
      game.away,
      game.home,
      game.start,
      !game.overdue,
      label,
      checks[id].updated,
    );
    remaining.set(k, (remaining.get(k) || 0) + 1);
  }
  if (gaps.length !== labels.size) throw Error();
  for (const r of gaps) {
    const k = key(
      r.id,
      r.week,
      r.away,
      r.home,
      r.time,
      r.final,
      r.archive,
      r.updated,
    );
    if (!remaining.get(k)) throw Error();
    remaining.set(k, remaining.get(k) - 1);
  }
  return labels;
}

// Only use schedule fields attached to an ID already checked by gapLabels.
// Legacy files can establish the exclusion without identifying its cause.
function conflictIndex(gaps, labels) {
  const index = new Map();
  if (!labels) return index;
  for (const gap of gaps) {
    if (labels.get(gap.id) !== "Different kickoff or teams") continue;
    const schedule = conflictSchedule(gap);
    if (schedule) index.set(gap.id, schedule);
  }
  return index;
}

function conflictSchedule(gap) {
  const detail = gap.archiveMatchup;
  if (detail === undefined) return;
  if (
    !detail ||
    typeof detail !== "object" ||
    Array.isArray(detail) ||
    Object.keys(detail).length !== 3
  )
    throw Error();
  const { away, home, time } = detail;
  for (const code of [away, home])
    if (
      code !== null &&
      (typeof code !== "string" || !code.trim() || code.length > 40)
    )
      throw Error();
  const kickoff = time === null ? null : reviewTime(time);
  if (
    kickoff === reviewTime(gap.time) &&
    away === gap.away &&
    home === gap.home
  )
    throw Error();
  if (kickoff !== null && !unresolvedTeams(away, home))
    return { away, home, time, kickoff };
}

function persistentConflicts(ids, earlier, current) {
  const rows = [];
  const revisions = new Map();
  let unavailable = 0;
  const cell = (game) =>
    game
      ? schedulePair(game.away, game.home) + "<br>" + exactKickoff(game.time)
      : "Details unavailable";
  for (const id of ids) {
    const a = earlier.conflicts.get(id);
    const b = current.conflicts.get(id);
    const game = current.games.get(id);
    let reason = "Details unavailable";
    const changes = [];
    if (!a || !b) unavailable++;
    else {
      changes.push(...teamDifferences(a, b));
      const moved = a.kickoff !== b.kickoff;
      if (changes.length && moved) reason = "Teams and kickoff changed";
      else if (moved) reason = "Kickoff changed";
      else if (changes.length) reason = "Team codes changed";
      else reason = "Unchanged conflict";
      if (moved)
        changes.push(
          a.kickoff < b.kickoff ? "Later kickoff" : "Earlier kickoff",
        );
      if (changes.length) revisions.set(id, "All revisions");
    }
    rows.push([
      esc(id),
      reason,
      cell(a),
      cell(b),
      "Week " +
        game.week +
        "<br>" +
        schedulePair(game.away, game.home) +
        "<br>" +
        exactKickoff(game.start),
      changes.join("<br>") || "—",
    ]);
  }
  const summary = rows.length
    ? `Persistent archive conflicts · ${rows.length}. Revised · ${revisions.size} · Unchanged · ${rows.length - revisions.size - unavailable} · Unavailable · ${unavailable}.`
    : "";
  return { rows, revisions, summary };
}

// Only compare explicit evidence on identified gaps validated by gapLabels.
// A week cannot have two file states in one review.
function archiveFileIndex(gaps, labels) {
  const states = new Map();
  const entries = new Map();
  for (const gap of gaps || []) {
    if (labels?.get(gap.id) !== "No entry" || !archiveWeekLabel(gap)) continue;
    const week = gap.week;
    if (!states.has(week)) states.set(week, gap.archiveWeek);
    else if (states.get(week) !== gap.archiveWeek) states.set(week, null);
    if (gap.final && gap.reason === "Archive entry missing")
      entries.set(gap.id, gap);
  }
  for (const [id, gap] of entries)
    if (!states.get(gap.week)) entries.delete(id);
  return entries;
}

function archiveFileDiff(ids, prior, current) {
  const rows = [];
  const weeks = new Map();
  let unavailable = 0;
  for (const id of ids) {
    const a = prior.archiveFiles.get(id);
    const b = current.archiveFiles.get(id);
    if (!a || !b) {
      unavailable++;
      continue;
    }
    if (a.archiveWeek === b.archiveWeek) continue;
    let change;
    if ([a.archiveWeek, b.archiveWeek].includes("uncertain"))
      change = "Mapping changed";
    else if (a.archiveWeek === "absent") change = "File now supplied";
    else if (b.archiveWeek === "absent") change = "File now absent";
    else
      change =
        b.archiveWeek === "reconstructed"
          ? "Now reconstructed only"
          : "Original entries now present";
    weeks.set(id, "Week " + b.week);
    rows.push([
      esc(id),
      change,
      archiveWeekLabel(a),
      archiveWeekLabel(b),
      weeklyCell(current.games.get(id), true),
      reportChange(a, b, prior.weeks, current.weeks),
      esc(gapFollowUp(b)),
    ]);
  }
  const n = new Set(weeks.values()).size;
  const summary = ids.length
    ? `Archive week coverage · ${rows.length} affected ${rows.length === 1 ? "game" : "games"} across ${n} ${n === 1 ? "week" : "weeks"}. Unchanged · ${ids.length - rows.length - unavailable} · Unavailable · ${unavailable}.`
    : "";
  return { rows, weeks, summary };
}

// Compare recorded checks, never infer a forecast from a missing result.
// Older reviews may omit the checks altogether.
function ungradedForecastDiff(earlier, current) {
  const rows = [];
  const latest = new Map();
  if (!earlier.pending || !current.pending)
    return { rows, summary: " Ungraded forecast comparison unavailable." };

  let changed = 0, unchanged = 0;
  for (const [id, b] of current.games) {
    const left = earlier.pending.get(id);
    const right = current.pending.get(id);
    if (!left && !right) continue;
    const a = earlier.games.get(id);
    if (
      !a ||
      !sameListing(a, b) ||
      Array.isArray(a.result) ||
      Array.isArray(b.result) ||
      a.missingWindow === "Before kickoff" ||
      b.missingWindow === "Before kickoff"
    )
      continue;
    let kind;
    if (!left) kind = "Current check only";
    else if (!right) kind = "Earlier check only";
    else if (left === right) {
      unchanged++;
      kind = "Unchanged check";
    } else {
      changed++;
      kind = "Changed check";
    }
    if (right) latest.set(id, right);
    rows.push([
      id, kind, esc(left || "Not recorded"), esc(right || "Not recorded"),
      weeklyCell(b, true) + (a.result === b.result ? "" :
        a.result === null ? "<br>Earlier · No weekly score" : "<br>Earlier · Unverified final"),
    ]);
  }
  const single = rows.length - changed - unchanged;
  const summary = rows.length
    ? ` Ungraded forecast checks · ${changed} changed · ${unchanged} unchanged · ${single} recorded in one review.`
    : "";
  return { rows, latest, summary };
}

function archiveDiff(earlier, current) {
  const transitions = new Map();
  const coverage = new Map();
  const missing = [];
  const rows = [];
  const persistent = [];
  if (!earlier.labels || !current.labels)
    return {
      rows,
      persistent,
      missing,
      summary: "Archive comparison unavailable for this pair of reviews.",
    };
  let matched = 0;
  for (const [id, newLabel] of current.labels) {
    const oldLabel = earlier.labels.get(id);
    if (!oldLabel) continue;
    const a = earlier.games.get(id),
      b = current.games.get(id);
    if (
      !sameListing(a, b) ||
      !b.away?.trim() ||
      !b.home?.trim() ||
      b.away === b.home
    )
      continue;
    matched++;
    const pairedFinal =
      a.result === "unverified" &&
      b.result === "unverified" &&
      !unresolvedTeams(b.away, b.home);
    if (oldLabel === newLabel) {
      if (newLabel === "No entry" && pairedFinal) missing.push(id);
      if (
        newLabel === "Different kickoff or teams" &&
        !unresolvedTeams(b.away, b.home)
      )
        persistent.push(id);
      continue;
    }
    const reason =
      newLabel === "Score recorded"
        ? "Now recorded"
        : oldLabel === "Score recorded"
          ? "No longer recorded"
          : "Other status change";
    let priorDetails = "",
      details = "";
    if (pairedFinal && (oldLabel === "No entry" || newLabel === "No entry")) {
      const lost = newLabel === "No entry";
      const side = lost ? "Current" : "Earlier";
      const file = (lost ? current : earlier).archiveFiles.get(id);
      const label = file
        ? side + " · " + archiveWeekLabel(file)
        : side + " coverage unavailable";
      transitions.set(
        id,
        lost ? "Entry now missing" : "New entry still unverified",
      );
      coverage.set(id, label);
      // Imported reviews may supply a checked reason, never a disclosure
      // or a link into the active review's archive.
      priorDetails = lost
        ? "<br>Earlier reason · " + esc(earlier.finals.get(id).reason)
        : "<br>" + esc(label);
      const gap = current.finals.get(id);
      if (lost) details = "<br>" + esc(label);
      // Suppress week-specific guidance when the file evidence conflicts.
      details += verificationDetails(
        lost && !file ? { ...gap, archiveWeek: undefined } : gap,
      );
    }
    rows.push([
      esc(id),
      reason,
      weeklyCell(a) + "<br>Archive · " + esc(oldLabel) + priorDetails,
      weeklyCell(b) + "<br>Archive · " + esc(newLabel) + details,
      reportChange(a, b, earlier.weeks, current.weeks),
    ]);
  }
  return {
    rows,
    persistent,
    missing,
    transitions,
    coverage,
    summary: matched
      ? `Archive status changes · ${rows.length} of ${matched} matched unresolved games.`
      : "No matching unresolved games for archive comparison.",
  };
}

// One lookup per uploaded review. Each table keeps its own filters and totals.
function scheduleLookup(output) {
  output.insertAdjacentHTML(
    "afterbegin",
    `<div id="eventSearch" hidden>
    <p id="eventHelp">Enter the full ID or paste “Event” followed by the ID. Search covers weekly changes and follow-up tables only. Week totals stay fixed. The same ID can appear in several tables with different matchups.</p>
    <div class="startFilters">
      <label>Exact event ID<input type="search" id="eventLookup" aria-describedby="eventHelp" autocomplete="off" spellcheck="false"></label>
      <button type="button" id="clearEvent">Clear event ID</button>
    </div>
    <p role="status" id="eventStatus"></p>
    <div id="eventLinks" class="startFilters"></div></div>`,
  );
  const input = $("eventLookup");
  const labels = {
    change: "Weekly changes",
    board: "Board coverage",
    entry: "Entering the window",
    sharedAge: "Upcoming file age",
    laterAge: "Later file age",
    upcoming: "Upcoming board-only changes",
    elapsed: "Earlier starts",
    card: "Earlier board-only starts",
    evidence: "Archive changes",
    ungraded: "Ungraded forecasts",
    archiveFile: "Archive week coverage",
    archiveConflict: "Archive conflicts",
    delay: "Overdue games",
    persistentKey: "Persistent team keys",
  };
  const tables = [];
  function search(changed) {
    const id = input.value
      .trim()
      .replace(/^event\s+/i, "")
      .replace(/[a-z]/g, (letter) => letter.toUpperCase());
    const links = $("eventLinks");
    links.replaceChildren();
    let hidden = 0;
    for (const item of tables) {
      const { prefix, rows, filters, render } = item;
      const matches = id ? rows.filter(([key]) => key === id) : rows;
      // Keep open evidence in other tables when a local filter changes.
      if (!changed || changed === prefix) item.count = render(matches);
      const count = item.count;
      if (!id || !matches.length) continue;
      if (!count) hidden++;
      const jump = document.createElement("button");
      jump.type = "button";
      jump.textContent = labels[prefix] + (count ? "" : " (filtered)");
      jump.addEventListener("click", () => {
        const target = count
          ? $(prefix + "Rows").querySelector(".scroll")
          : (item.blockingFilter?.() ??
            filters.find((filter) => filter?.value));
        const panel = target.closest("details");
        if (panel) panel.open = true;
        target.focus();
      });
      links.append(jump);
    }
    $("eventStatus").textContent = !id
      ? ""
      : links.childElementCount
        ? `Matching tables · ${links.childElementCount}. Hidden by filters · ${hidden}.`
        : "No matching event in the comparison tables.";
  }
  input.addEventListener("input", () => search());
  $("clearEvent").addEventListener("click", () => {
    input.value = "";
    search();
    input.focus();
  });
  function register(prefix, rows, filters, render, blockingFilter) {
    $("eventSearch").hidden = false;
    tables.push({ prefix, rows, filters, render, blockingFilter });
    for (const filter of filters)
      filter?.addEventListener("change", () =>
        input.value.trim() ? search(prefix) : render(rows),
      );
    render(rows);
  }
  return { output, register };
}

// Count only identified current finals in this table. An overdue listing
// with no archive entry still needs a weekly score first.
function archiveWeekGroup(gaps) {
  const byId = new Map();
  const counts = new Map();
  for (const gap of gaps) {
    if (!gap.final || gap.reason !== "Archive entry missing") continue;
    const label = archiveWeekLabel(gap);
    if (!label) continue;
    byId.set(gap.id, label);
    counts.set(label, (counts.get(label) || 0) + 1);
  }
  const choices = Array.from(counts, ([label, n]) => [
    label,
    label + " · " + n,
  ]);
  const html = choices.length
    ? `<optgroup label="Unverified finals without an archive entry">${options(choices)}</optgroup>`
    : "";
  return { byId, html };
}

function reviewFilter({ id, label, all, values, order, archiveWeeks }) {
  const counts = new Map();
  for (const value of values.values())
    counts.set(value, (counts.get(value) || 0) + 1);
  const groups = order
    .filter((value) => counts.has(value))
    .map((value) => [value, value + " · " + counts.get(value)]);
  return `<label>${esc(label)}<select id="${id}">${options([["", all], ...groups])}${archiveWeeks?.html || ""}</select></label>`;
}

function showReviewRows(
  { output, register },
  prefix,
  summary,
  explanation,
  filterLabel,
  column,
  rows,
  {
    columns = ["Weekly report time"],
    subgroups = new Map(),
    extraFilters = [],
  } = {},
) {
  const counts = new Map();
  for (const [id, reason] of rows) {
    counts.set(reason, (counts.get(reason) || 0) + 1);
    const group = subgroups.get(id);
    if (group) counts.set(group, (counts.get(group) || 0) + 1);
  }
  const extras = extraFilters.filter(Boolean);
  const filters = Array.from(counts, ([reason, n]) => [
    reason,
    reason + " · " + n,
  ]);
  output.insertAdjacentHTML(
    "beforeend",
    `<details id="${prefix}Changes"><summary>${esc(summary)}</summary>
    <p>${esc(explanation)}</p>
    <label>${esc(filterLabel)}<select id="${prefix}Filter">${options([["", "All reasons"], ...filters])}</select></label>
    ${extras.map(reviewFilter).join("")}
    <p role="status" id="${prefix}Count"></p><div id="${prefix}Rows"></div></details>`,
  );
  const filter = $(prefix + "Filter");
  const controls = extras.map(({ id }) => $(id));
  let hiddenBy;
  function show(candidates) {
    let visible = candidates.filter(
      ([id, reason]) =>
        !filter.value ||
        filter.value === reason ||
        filter.value === subgroups.get(id),
    );
    hiddenBy = undefined;
    for (const [index, control] of controls.entries()) {
      if (!control.value || !visible.length) continue;
      const spec = extras[index];
      visible = visible.filter(
        ([id]) =>
          control.value === spec.values.get(id) ||
          control.value === spec.archiveWeeks?.byId.get(id),
      );
      if (!visible.length) hiddenBy = spec;
    }
    $(prefix + "Count").textContent =
      visible.length +
      " of " +
      rows.length +
      (rows.length === 1 ? " game" : " games");
    if (hiddenBy)
      $(prefix + "Count").textContent +=
        ` · Choose ${hiddenBy.all} to show matches hidden by ${hiddenBy.name}.`;
    $(prefix + "Rows").innerHTML = table(
      ["Event ID", column, "Earlier", "Current", ...columns],
      visible,
    );
    return visible.length;
  }
  register(
    prefix,
    rows,
    [filter, ...controls],
    show,
    () => hiddenBy && $(hiddenBy.id),
  );
}

function kickoffFile(kickoff, week) {
  return week.updated === undefined
    ? "Time unavailable"
    : weeklyFileTiming(kickoff, week.updated) +
        "<br>" +
        reviewUTC(week.updatedText);
}

// Compare file clocks only after matching the same game in both reviews.
function kickoffReport(start, earlier, current, change, action = "", archives) {
  const kickoff = reviewTime(start);
  return `<details class="gapTiming"><summary>${change}</summary>
    <p>Scheduled kickoff<br>${reviewUTC(start)}</p>
    <p>Earlier file · ${kickoffFile(kickoff, earlier)}${archives ? "<br>Earlier archive · " + esc(archives.earlier) : ""}</p>
    <p>Current file · ${kickoffFile(kickoff, current)}${archives ? "<br>Current archive · " + esc(archives.current) : ""}${action}</p></details>`;
}

// The earlier schedule can differ from the forecast even when the current
// listing matches it again. Require all three before linking any outcome.
function elapsedForecasts(prefix, roster, grades) {
  const values = new Map();
  const order = [
    "Exact matchup",
    "Revised matchup",
    "Week changed",
    "Unresolved identity",
    "No current listing",
    "Outside sample",
  ];
  function describe(id, earlier, game) {
    if (!roster) return "";
    const original = roster.get(id)?.row;
    if (!original) {
      values.set(id, "Outside sample");
      return "<br>Outside sample";
    }
    const before = scheduleDifferences(original, earlier);
    const after = game && scheduleDifferences(original, game);
    let label = "Exact matchup";
    if (!game) label = "No current listing";
    else if (
      !game.start ||
      unresolvedTeams(earlier.away, earlier.home) ||
      unresolvedTeams(game.away, game.home)
    )
      label = "Unresolved identity";
    else if (before.length || after.length) label = "Revised matchup";
    else if (earlier.week !== undefined && earlier.week !== game.week)
      label = "Week changed";
    values.set(id, label);
    if (label !== "Exact matchup") {
      const differences = (changes) =>
        changes
          ? changes.join(" · ") || "Same teams and kickoff"
          : "No listing";
      return `<details><summary>Frozen game · ${label}</summary>
        <p>Original · ${schedulePair(original.away, original.home)}<br>${exactKickoff(original.time)}</p>
        <p>Earlier · ${differences(before)}<br>Current · ${differences(after)}</p></details>`;
    }
    if (original.status === "Graded" && !grades.has(id))
      return "<br>Grade evidence unavailable";
    return (
      "<br>Frozen status · " +
      esc(original.status) +
      (original.status === "Graded"
        ? gradeButton(original, grades)
        : gapButton(id))
    );
  }
  return {
    describe,
    filter: roster && {
      id: prefix + "Frozen",
      label:
        prefix === "card"
          ? "Frozen matchup for earlier board-only starts"
          : "Frozen matchup for earlier starts",
      all: "All matchups",
      name: "frozen matchup",
      values,
      order,
    },
  };
}

// Call only after validating the original matchup against the current weekly row.
function startEvidence(id, game, current, reasons) {
  if (Array.isArray(game.result))
    return [
      "Verified result",
      game.result[0] === game.result[1]
        ? "Verified tie"
        : "Weekly and archive scores agree",
    ];
  if (game.result === "unverified")
    return ["Unverified final", verificationDetails(reasons.get(id))];
  const label = current.labels?.get(id);
  return [
    game.overdue ? "Score overdue" : "First six hours",
    "No weekly score" + (label ? "<br>Archive · " + esc(label) : ""),
  ];
}

// A college board card has no earlier weekly row, week number or report time.
// Include the full timed slate, even when there are no weekly changes.
function showElapsedCards(lookup, prior, current, reasons, roster, grades) {
  if (!prior.board?.boardOnly.size) return;
  const frozen = elapsedForecasts("card", roster, grades);
  const rows = [];
  const groups = new Map();
  let matched = 0;
  for (const [id, card] of prior.board.boardOnly) {
    if (reviewTime(card.time) > current.built) continue;
    const game = current.games.get(id);
    const link = game && boardTransition(card, game, true);
    const exact = link?.exact;
    const earlier = link?.cell ?? boardCardCell(card);
    let reason = "No weekly listing";
    let detail = "No weekly listing";
    let report = "No listing time";
    if (exact) {
      matched++;
      [reason, detail] = startEvidence(id, game, current, reasons);
      detail = "Week " + game.week + "<br>" + detail;
      report = kickoffFile(reviewTime(card.time), current.weeks.get(game.week));
    } else if (link) {
      reason = link.label;
      detail = [
        link.details,
        `Week ${game.week} · ${schedulePair(game.away, game.home)}`,
        exactKickoff(game.start),
      ]
        .filter(Boolean)
        .join("<br>");
      report = "No exact match";
    } else {
      const later = current.board?.boardOnly.get(id);
      if (later)
        detail +=
          "<br>Later board card with this ID<br>" + boardCardCell(later);
    }
    groups.set(id, exact ? "Exact weekly match" : "No exact match");
    const [away, home] = card.codes;
    detail += frozen.describe(id, { away, home, start: card.time }, game);
    rows.push([esc(id), reason, earlier, detail, report]);
  }
  if (!rows.length) return;
  showReviewRows(
    lookup,
    "card",
    `Review ${rows.length} earlier board-only ${rows.length === 1 ? "start" : "starts"} · Exact weekly matches ${matched} · No exact match ${rows.length - matched}`,
    "These college games appeared only on the earlier board and reached their scheduled kickoff by the newer build. The list includes starts beyond the earlier seven-day window. Only an exact event ID, team order and kickoff can link a weekly result. A missing listing cannot confirm cancellation. Frozen evidence also requires the same original matchup. This list does not change weekly totals or frozen grades.",
    "Filter earlier board-only starts",
    "Follow-up",
    rows,
    { subgroups: groups, extraFilters: [frozen.filter] },
  );
}

// Start from the earlier audit so an unchanged or missing listing cannot
// disappear from follow-up. The device clock never moves this cutoff.
function showElapsed(lookup, prior, current, reasons, roster, grades) {
  if (!prior.board) return;
  const frozen = elapsedForecasts("elapsed", roster, grades);
  const rows = [];
  const groups = new Map();
  let missing = 0;
  let verified = 0;
  let unverified = 0;
  for (const [id, row] of prior.board.rows) {
    if (reviewTime(row.time) > current.built) continue;
    const a = prior.games.get(id);
    const b = current.games.get(id);
    let reason, detail;
    let report = reportChange(a, b, prior.weeks, current.weeks);
    if (!b) {
      groups.set(id, "Check listing");
      reason = "Listing missing";
      detail = "No weekly listing";
    } else if (!sameListing(a, b)) {
      groups.set(id, "Check listing");
      reason = "Schedule changed";
      const differences = scheduleDifferences(row, b);
      if (a.week !== b.week) differences.unshift("Week changed");
      detail =
        differences.join(" · ") +
        "<br>" +
        `Week ${b.week} · ${schedulePair(b.away, b.home)}<br>${exactKickoff(b.start)}`;
    } else if (unresolvedTeams(a.away, a.home)) {
      groups.set(id, "Check listing");
      reason = "Unresolved identity";
      detail = "Check team codes";
    } else {
      report = kickoffReport(
        a.start,
        prior.weeks.get(a.week),
        current.weeks.get(b.week),
        report,
      );
      [reason, detail] = startEvidence(id, b, current, reasons);
      if (Array.isArray(b.result)) verified++;
      else if (b.result === "unverified") unverified++;
      else {
        groups.set(id, "No score");
        missing++;
      }
    }
    rows.push([
      esc(id),
      reason,
      weeklyCell(a, true) + "<br>" + esc(row.status) + " · " + esc(row.reason),
      detail + frozen.describe(id, a, b),
      report,
    ]);
  }
  if (!rows.length) return;
  const check = rows.length - verified - unverified - missing;
  showReviewRows(
    lookup,
    "elapsed",
    `Review ${rows.length} earlier ${rows.length === 1 ? "start" : "starts"} · Verified ${verified} · Unverified finals ${unverified} · No score ${missing} · Check listing ${check}`,
    "These games from the earlier seven-day window reached scheduled kickoff by the current build. Check listing covers revised or missing schedules and unresolved teams. Only unchanged matchups with distinct team codes count toward results or missing scores. Scores become overdue six hours after kickoff. A missing listing cannot confirm cancellation. Frozen evidence also requires the original teams in order and exact kickoff. A weekly result alone cannot grade a forecast.",
    "Filter earlier starts by current status",
    "Follow-up",
    rows,
    { subgroups: groups, extraFilters: [frozen.filter] },
  );
}

// gapLabels has matched the current ID, listing, file time and archive
// status. The missing team key explains identity, not the result gap.
function persistentResult(game, gap) {
  if (Array.isArray(game.result)) return ["Verified", ""];
  if (!game.overdue && game.result === null) return [game.missingWindow, ""];
  const status = game.overdue ? "Overdue score" : "Unverified final";
  const reason =
    gap &&
    (game.overdue
      ? bookMissingReason(gap.updated, preciseInstant(game.start))
      : unverifiedReasons.get(gap.archive));
  if (!reason || gap.reason !== reason)
    return [status, "<br>Reason unavailable"];
  return [status, gapEvidenceDetails(gap)];
}

function showPersistentKeys(lookup, keys, prior, current) {
  if (!keys.size) return;
  const rows = [];
  const times = new Map();
  const results = new Map();
  const gaps = new Map();
  for (const gap of d.audit.gaps || [])
    if (keys.has(gap.id) && current.labels?.has(gap.id)) gaps.set(gap.id, gap);
  for (const [id, { before, after, persistent }] of keys) {
    const a = prior.games.get(id),
      b = current.games.get(id);
    const direction = reportChange(a, b, prior.weeks, current.weeks);
    times.set(id, direction);
    const [status, evidence] = persistentResult(b, gaps.get(id));
    results.set(id, status);
    rows.push([
      esc(id),
      keyLabels.get(persistent),
      keyLabels.get(before),
      keyLabels.get(after),
      "Week " +
        b.week +
        "<br>" +
        schedulePair(b.away, b.home) +
        "<br>" +
        exactKickoff(b.start),
      kickoffReport(
        b.start,
        prior.weeks.get(a.week),
        current.weeks.get(b.week),
        direction,
      ),
      status + evidence,
    ]);
  }
  showReviewRows(
    lookup,
    "persistentKey",
    "Team keys missing in both reviews · " + rows.length,
    "These matchups lack a key on the same side in both reviews. Only changes on the other side count as key changes. Expand a timestamp to compare weekly files or a gap reason to check current archive evidence. Results reflect the current build. A verified score cannot supply a missing identifier for notebook grading.",
    "Filter persistent team keys by side or weekly timestamp",
    "Missing in both",
    rows,
    {
      columns: ["Weekly matchup", "Weekly report time", "Current result"],
      subgroups: times,
      extraFilters: [
        {
          id: "persistentKeyResult",
          label: "Current result for persistent team keys",
          all: "Any result",
          name: "result",
          values: results,
          archiveWeeks: archiveWeekGroup(gaps.values()),
          order: [
            "Unverified final",
            "Overdue score",
            "First six hours",
            "Before kickoff",
            "Verified",
          ],
        },
      ],
    },
  );
}

// The same weekly game was overdue and now has a verified final. Its
// original forecast can still refer to a different matchup.
function verifiedDelay(id, game, roster, grades) {
  if (!roster.size) return ["Roster unavailable", ""];
  const row = roster.get(id)?.row;
  if (!row) return ["Outside sample", ""];
  const changes = scheduleDifferences(row, game);
  if (changes.length)
    return [
      "Revised matchup",
      `<br>${changes.join(" · ")}<br>Original · ${schedulePair(row.away, row.home)}<br>${exactKickoff(row.time)}`,
    ];
  if (row.status === "Tie") return ["Excluded tie", ""];
  if (!grades.has(id)) return ["Grade evidence unavailable", ""];
  return ["Frozen grade", gradeButton(row, grades)];
}

// A late weekly final can end a delay without resolving the result.
// Never carry evidence across a changed or unidentified weekly matchup.
function delayEvidence(reason, archive, final) {
  if (reason === "Verified result") return "Result verified";
  if (reason === "Unverified score") {
    if (!final?.final || final.archive !== archive)
      return "Evidence unavailable";
    return evidenceLabels[gapEvidence(final)];
  }
  if (["Still overdue", "Crossed six hours", "Score withdrawn"].includes(reason))
    return archive
      ? evidenceLabels[gapEvidence({ final: false, archive })]
      : "Evidence unavailable";
  return "Review listing";
}

function showDelays(lookup, earlierReview, currentReview, roster, grades) {
  const { games: before, weeks: oldWeeks } = earlierReview;
  const { games: after, weeks: newWeeks } = currentReview;
  const archives = new Map();
  const archiveCell = (label) =>
    "<br>Archive · " + esc(label ?? "Status unavailable");
  const rows = [];
  const subgroups = new Map();
  const delayTimes = new Map();
  const directions = new Map();
  const earlierArchives = new Map();
  const followUp = new Map();
  const frozen = new Map();
  let earlier = 0,
    current = 0,
    crossed = 0,
    persistent = 0,
    verified = 0,
    archiveChanges = 0,
    archiveLosses = 0,
    flaggedFinals = 0,
    graded = 0;
  for (const id of new Set([...before.keys(), ...after.keys()])) {
    const a = before.get(id),
      b = after.get(id);
    if (!a?.overdue && !b?.overdue) continue;
    if (a?.overdue) earlier++;
    if (b?.overdue) current++;
    const reason = delayReason(a, b);
    const currentArchive = currentReview.labels?.get(id);
    const final = currentReview.finals.get(id);
    const next = delayEvidence(reason, currentArchive, final);
    followUp.set(id, next);
    const comparable = a && b && sameListing(a, b) && !unresolvedTeams(a.away, a.home);
    if (roster.size && comparable)
      frozen.set(id, scoreGroups[frozenGroup(roster, id, b)]);
    let earlierCell = weeklyCell(a, !comparable),
      currentCell = weeklyCell(b, !comparable);
    let report = reportChange(a, b, oldWeeks, newWeeks);
    // Compare clocks and archive checks only for the same earlier delay.
    // Neither a changed clock nor an archive score establishes a final.
    if (comparable && a.overdue) {
      const label = earlierReview.labels?.get(id);
      earlierCell += archiveCell(label);
      if (label) earlierArchives.set(id, label);
      const direction = fileDirection(
        oldWeeks.get(a.week).updated,
        newWeeks.get(b.week).updated,
      );
      directions.set(id, direction ?? "Time unknown");
      if (reason === "Still overdue") {
        if (
          label &&
          label !== "Score recorded" &&
          currentArchive === "Score recorded"
        ) {
          archiveChanges++;
          currentCell +=
            '<br><span class="warning">Archive now has a score. Check for a matching weekly final.</span>';
        } else if (
          label === "Score recorded" &&
          currentArchive &&
          currentArchive !== "Score recorded"
        ) {
          archiveLosses++;
          currentCell +=
            '<br><span class="warning">The archive no longer shows a score for this matchup.</span>';
        }
      } else if (direction === "Same" || direction === "Older") {
        flaggedFinals++;
        currentCell +=
          '<br><span class="warning">Final without a newer weekly timestamp</span>';
      }
    }
    if (reason === "Verified result") {
      const [group, evidence] = verifiedDelay(id, b, roster, grades);
      verified++;
      if (grades.has(id)) graded++;
      subgroups.set(id, reason + " · " + group);
      if (group !== frozen.get(id)) currentCell += "<br>" + group;
      currentCell += evidence;
      report = kickoffReport(
        a.start,
        oldWeeks.get(a.week),
        newWeeks.get(b.week),
        report,
      );
    } else if (reason === "Unverified score") {
      subgroups.set(id, reason + " · " + final.reason);
      currentCell += verificationDetails(final);
      if (!final.final) currentCell += archiveCell(currentArchive);
      report = kickoffReport(
        a.start,
        oldWeeks.get(a.week),
        newWeeks.get(b.week),
        report,
        final.final ? gapButton(id) : "",
      );
    } else if (
      reason === "Crossed six hours" ||
      reason === "Still overdue" ||
      reason === "Score withdrawn"
    ) {
      const prior = oldWeeks.get(a.week),
        latest = newWeeks.get(b.week);
      // The direction of a file update and its position relative to
      // kickoff are independent. Only the former needs the earlier clock.
      const phase =
        latest.updated === undefined
          ? "Time unknown"
          : weeklyFileTiming(reviewTime(b.start), latest.updated);
      delayTimes.set(id, phase);
      // A withdrawn unverified final had a gap but was not overdue.
      if (a.result === "unverified")
        earlierCell += archiveCell(earlierReview.labels?.get(id));
      currentCell += archiveCell(currentArchive);
      if (currentArchive) archives.set(id, currentArchive);
      report += " · Current file · " + phase;
      let group;
      if (reason === "Crossed six hours") {
        crossed++;
        group = phase;
      } else if (reason === "Score withdrawn") {
        // Import only the validated reason. Evidence links always belong
        // to the current review, even when the new file is older.
        if (a.result === "unverified") {
          group = earlierReview.finals.get(id).reason;
          earlierCell += "<br>Earlier reason · " + esc(group);
        } else group = "Previously verified";
      } else {
        persistent++;
        const direction = directions.get(id);
        group =
          direction === "Time unknown" ? direction : direction + " timestamp";
      }
      subgroups.set(id, reason + " · " + group);
      const action = roster?.get(id)?.row.overdue ? gapButton(id) : "";
      report = kickoffReport(a.start, prior, latest, report, action);
    }
    const membership = frozen.get(id);
    rows.push([
      esc(id),
      reason,
      earlierCell,
      currentCell,
      report,
      next + (membership ? "<br>" + membership : ""),
    ]);
  }
  if (!rows.length) return;
  const recovery = verified
    ? ` · Verified after delay · ${verified}` +
      (roster.size ? ` · With grade evidence · ${graded}` : "")
    : "";
  showReviewRows(
    lookup,
    "delay",
    `Overdue at build time · ${earlier} earlier · ${current} now · Crossed six hours · ${crossed} · Still overdue · ${persistent}${recovery}` +
      (archiveChanges
        ? ` · New archive scores awaiting weekly finals · ${archiveChanges}`
        : "") +
      (archiveLosses
        ? ` · Archive scores no longer shown while overdue · ${archiveLosses}`
        : "") +
      (flaggedFinals
        ? ` · Late finals without a newer weekly timestamp · ${flaggedFinals}`
        : ""),
    "Follow-up uses the current review. A weekly final can end a delay before the archive confirms it. Choose “Scores disagree” for conflicting usable scores. Choose “Review listing” for new, missing, revised or unresolved games. Only unchanged weekly matchups can be compared to the current frozen roster here. An exact matchup alone does not establish a grade. Choose Same or Older to investigate a late final without a newer weekly timestamp. Current timing and archive filters cover games still missing a score, including withdrawals.",
    "Filter overdue games by reason",
    "Delay review",
    rows,
    {
      columns: ["Weekly report time", "Follow-up"],
      subgroups,
      extraFilters: [
        {
          id: "delayEvidence",
          label: "Follow-up for overdue games and late finals",
          all: "All follow-up",
          name: "follow-up",
          values: followUp,
          order: [
            ...Object.values(evidenceLabels),
            "Review listing",
            "Evidence unavailable",
            "Result verified",
          ],
        },
        frozen.size && {
          id: "delayFrozen",
          label: "Frozen matchup for overdue games and late finals",
          all: "All matchups",
          name: "frozen matchup",
          values: frozen,
          order: [scoreGroups.exact, scoreGroups.revised, scoreGroups.outside],
        },
        earlierArchives.size && {
          id: "delayEarlierArchive",
          label: "Earlier archive status for overdue games",
          all: "Any earlier archive status",
          name: "earlier archive status",
          values: earlierArchives,
          order: [...archiveLabels],
        },
        directions.size && {
          id: "delayDirection",
          label: "Weekly timestamp for earlier delays",
          all: "Any weekly timestamp",
          name: "weekly timestamp",
          values: directions,
          order: ["Same", "Older", "Newer", "Time unknown"],
        },
        delayTimes.size && {
          id: "delayTiming",
          label: "Current file timing for overdue games",
          all: "Any file timing",
          name: "timing",
          values: delayTimes,
          order: [
            "Before kickoff",
            "At kickoff",
            "First six hours",
            lateWeeklyUpdate,
            "Time unknown",
          ],
        },
        archives.size && {
          id: "delayArchive",
          label: "Current archive status for overdue games",
          all: "Any archive status",
          name: "archive status",
          values: archives,
          order: [...archiveLabels],
        },
      ],
    },
  );
}

// Compare source clocks at the two build instants. Reopening an old review
// later must not change this historical comparison.
function sourceTime(snapshot, key, built) {
  const value = snapshot[key];
  if (value === undefined) return { cell: "Time unavailable" };
  if (key === "reportTime" && value === null)
    return { cell: "No report", absent: true };
  const time = reviewTime(value);
  if (time > built) throw Error();
  let cell = esc(value.replace("+00:00", "Z")).replace("T", "<br>");
  // Ratings have no daily freshness requirement.
  if (key === "ratedAt") return { time, cell };
  const old = built - time > 24 * 3600 * 1_000_000;
  cell += old
    ? '<br><span class="warning">Over 24 hours</span>'
    : "<br>Within 24 hours";
  return { time, cell, old };
}

function compareSourceTimes(earlier, priorBuild, currentBuild) {
  const sources = [
    ["generated", "Board"],
    ["ratedAt", "Ratings"],
  ];
  if (league === "nfl") sources.push(["reportTime", "Injury report"]);
  const warnings = [];
  let boardDirection;
  const rows = sources.map(([key, label]) => {
    const a = sourceTime(earlier, key, priorBuild);
    const b = sourceTime(d, key, currentBuild);
    if (key === "generated") boardDirection = fileDirection(a.time, b.time);
    let change = "Cannot compare";
    if (a.time !== undefined && b.time !== undefined) {
      if (b.time < a.time) {
        change = '<span class="warning">Older update</span>';
        warnings.push(label + " update moved backward.");
      } else change = b.time === a.time ? "Same update" : "Newer update";
    } else if (a.time !== undefined && b.absent) {
      change = '<span class="warning">Report missing</span>';
      warnings.push("The current injury report is missing.");
    } else if (a.absent && b.time !== undefined) change = "Report added";
    else if (a.absent && b.absent) change = "No report in either file";
    if (key === "generated" && (a.time === undefined || b.time === undefined))
      warnings.push("Board time unavailable for comparison.");
    if (b.old)
      warnings.push(
        label + " was over 24 hours old when this review was built.",
      );
    return [label, change, a.cell, b.cell];
  });
  return {
    boardDirection,
    summary: warnings.join(" "),
    html: `<details id="sourceChanges" ${warnings.length ? "open" : ""}>
      <summary>Source update times</summary>
      <p>Times are UTC. Each age is measured when its review was built. An update can move forward and still be old. Source times alone cannot confirm a game or a result.</p>
      ${table(["Source", "Update", "Earlier review", "Current review"], rows, "Football source update times")}
    </details>`,
  };
}

// Shared by current notebook evidence and weekly comparisons.
const unverifiedReasons = new Map([
  ["No entry", "Archive entry missing"],
  ["Results unavailable", "Archive score missing"],
  ["No score", "Archive score missing"],
  ["Incomplete score", "Archive score missing"],
  ["Invalid score", "Score conflict"],
  ["Score recorded", "Score conflict"],
  ["Different kickoff or teams", "Kickoff or identity conflict"],
  ["Unresolved team codes", "Unresolved team codes"],
  ["Ambiguous event identity", "Ambiguous event identity"],
  ["Reconstructed archive", "Reconstructed archive"],
]);

// Only identified gaps validated by gapLabels can explain a final.
// Require the exact known reason for that archive state in each review.
function finalReasons(games, labels, gaps) {
  const reasons = new Map();
  for (const [id, game] of games)
    if (game.result === "unverified")
      reasons.set(id, { reason: "Reason unavailable" });
  if (!reasons.size) return reasons;
  for (const gap of gaps || []) {
    if (!gap.final || !reasons.has(gap.id)) continue;
    const label = unverifiedReasons.get(labels?.get(gap.id));
    if (label && gap.reason === label) reasons.set(gap.id, gap);
  }
  return reasons;
}

function verificationDetails(gap) {
  if (!gap) return "";
  if (!gap.final) return "<br>Reason unavailable";
  return gapEvidenceDetails(gap);
}

function gapEvidenceDetails(gap) {
  return `<details><summary>${esc(gap.reason)}</summary>
    <p>Archive · ${esc(gap.archive)}</p>${archiveDetails(gap)}<p>${esc(gapFollowUp(gap))}</p></details>`;
}

function reviewUTC(value) {
  return esc(value.replace("T", " ").replace("+00:00", " UTC"));
}

const lateWeeklyUpdate = "6+ hours after kickoff";

function weeklyFileTiming(kickoff, updated) {
  if (updated === kickoff) return "At kickoff";
  const phase = scoreWindow(kickoff, updated);
  return phase === "Overdue" ? lateWeeklyUpdate : phase;
}

function earlierTiming(game, built, week) {
  let file = "Weekly file time unavailable";
  if (week.updated !== undefined) {
    const phase = weeklyFileTiming(reviewTime(game.start), week.updated);
    file = `Weekly file · ${phase}<br>${reviewUTC(week.updatedText)}`;
  }
  return `<details><summary>Earlier review · ${game.missingWindow}</summary>
    <p>Scheduled kickoff<br>${reviewUTC(game.start)}</p>
    <p>Earlier review<br>${reviewUTC(built)}</p>
    <p>${file}</p></details>`;
}

function verificationFilter(results, timing, { gained, lost }) {
  if (!results.size) return "";
  const counts = new Map();
  for (const label of results.values())
    counts.set(label, (counts.get(label) || 0) + 1);
  for (const label of timing.values())
    counts.set(label, (counts.get(label) || 0) + 1);
  const groups = [];
  if (gained.size)
    groups.push(["gained", "All newly verified IDs · " + gained.size]);
  if (lost.size)
    groups.push([
      "lost",
      "All previously verified IDs now missing or unverified · " + lost.size,
    ]);
  return `<p>For unchanged matchups, check whether the earlier file had an unverified final or no score. A different week, team order or kickoff counts as a revised listing. Check Performance for changes to frozen grades.</p>
    ${timing.size ? "<p>The <strong>No score</strong> filters show when the earlier review was built. A missing score becomes overdue six hours after scheduled kickoff. Open <strong>Earlier review</strong> to check the weekly file time. Neither timestamp tells you when the score arrived.</p>" : ""}
    <label>Filter by verification change<select id="changeResult">${options([
      ["", "All changed events"],
      ...groups,
      ...Array.from(counts, ([label, n]) => [label, label + " · " + n]),
    ])}</select></label>`;
}

function reasonFilter(reasons, archiveWeeks) {
  if (!reasons.size) return "";
  const counts = new Map();
  for (const { reason: label } of reasons.values())
    counts.set(label, (counts.get(label) || 0) + 1);
  return `<label>Filter by current verification reason<select id="changeReason">${options(
    [
      ["", "All changed events"],
      ["unverified", "All unverified finals · " + reasons.size],
      ...Array.from(counts, ([label, n]) => [label, label + " · " + n]),
    ],
  )}${archiveWeeks.html}</select></label>`;
}

function timestampFilter(warnings) {
  if (!warnings.size) return "";
  const choices = [
    ["", "All changed events"],
    ["flagged", "Same or older · " + warnings.size],
  ];
  for (const direction of ["Same", "Older"]) {
    let count = 0;
    for (const weeks of warnings.values())
      if ([...weeks.values()].includes(direction)) count++;
    if (count) choices.push([direction, direction + " timestamp · " + count]);
  }
  return `<p>Check the weekly files for changes to listings or scores without a newer timestamp. A move can flag both weeks but counts once overall. A change in archive verification alone is excluded.</p>
    <label>Filter by weekly timestamp warning<select id="changeClock">${options(choices)}</select></label>`;
}

function timestampWarning(weeks) {
  if (!weeks) return "";
  return [...weeks]
    .map(
      ([week, direction]) =>
        `<span class="warning">Week ${week} · ${direction} weekly timestamp</span>`,
    )
    .join("<br>");
}

// The selected file contributes weekly listings only. Anchor both sides to
// the validated roster in this review, including any original exclusions.
function currentFrozenRoster(built, options) {
  try {
    const roster = frozenMap(d, league, built, d.forward, options);
    if (!roster.size) return null;
    for (const { row } of roster.values())
      if (unresolvedTeams(row.away, row.home)) return null;
    return roster;
  } catch {
    // An invalid local roster cannot supply evidence. Keep weekly review usable.
    return null;
  }
}

function frozenListings(changes, roster) {
  const links = new Map();
  if (!roster) return links;
  for (const [id, , earlier, current] of changes) {
    const original = roster.get(id);
    if (!original) continue;
    const { row } = original;
    const differences = current ? scheduleDifferences(row, current) : null;
    const label = !current
      ? "No current listing"
      : differences.length
        ? "Revised matchup"
        : "Exact matchup";
    links.set(id, { row, label, earlier, current });
  }
  return links;
}

function frozenListingFilter(links) {
  if (!links?.size) return "";
  const counts = new Map();
  for (const { label } of links.values())
    counts.set(label, (counts.get(label) || 0) + 1);
  return `<p>Open <strong>Frozen game</strong> to check both listings against the original team order and kickoff. A week change alone preserves the matchup. Use Performance to compare grades.</p>
    <label>Filter by current frozen matchup<select id="changeFrozen">${options([
      ["", "All changed events"],
      ["all", "All frozen IDs · " + links.size],
      ...Array.from(counts, ([label, n]) => [label, label + " · " + n]),
    ])}</select></label>`;
}

function frozenListingDetails(link) {
  if (!link) return "";
  const { row, label, earlier, current } = link;
  const describe = (game) =>
    game
      ? scheduleDifferences(row, game).join(" · ") || "Exact matchup"
      : "No weekly listing";
  return `<details class="frozenListing"><summary>Frozen game · ${label}</summary>
    <p>Original · ${schedulePair(row.away, row.home)}<br>${exactKickoff(row.time)}</p>
    <p>Earlier · ${describe(earlier)}<br>Current · ${describe(current)}</p>
    <p>Current frozen status · ${esc(row.status)}<br>${esc(row.reason)}</p>
    ${scheduleButton(row)}${gapButton(row.id)}</details>`;
}

function compareSchedule(earlier, earlierTime, status, output) {
  const priorBuild = reviewTime(earlierTime);
  const currentBuild = reviewTime(data.built);
  const sources = compareSourceTimes(earlier, priorBuild, currentBuild);
  const prior = scheduleSnapshot(earlier, priorBuild);
  const current = scheduleSnapshot(d, currentBuild);
  const { games: before, weeks: oldWeeks } = prior;
  const { games: after, weeks: newWeeks } = current;
  const { changes, results, timing, keyChanges, persistentKeys, opponents } =
    weeklyDiff(prior, current);
  const keySummary =
    league !== "cfb"
      ? ""
      : prior.keys && current.keys
        ? `Weekly team key changes · ${keyChanges.size}. `
        : "Team key comparison unavailable. ";
  const roster = d.forward ? currentFrozenRoster(currentBuild) : undefined;
  const links = frozenListings(changes, roster);
  const frozenSummary =
    roster === null
      ? "Frozen roster could not be validated. "
      : d.forward && changes.length
        ? `Changed IDs in the frozen cohort · ${links.size}. `
        : "";
  const finals = current.finals;
  const reasons = new Map();
  for (const [id] of changes)
    if (finals.has(id)) reasons.set(id, finals.get(id));
  const unverified = reasons.size
    ? `Changed events currently unverified · ${reasons.size}. `
    : "";
  const kinds = new Map();
  const boardLinks = changes.some(([, , , , link]) => link);
  const listingChange = ([id, label, before, after]) =>
    before && after ? opponents.get(id) || "Other weekly changes" : label;
  if (boardLinks || opponents.size) {
    for (const change of changes) {
      const kind = listingChange(change);
      kinds.set(kind, (kinds.get(kind) || 0) + 1);
    }
  }
  const confirmation = boardLinks
    ? `Prior board-only games confirmed · ${kinds.get("Weekly confirmation") || 0}. `
    : "";
  const evidence = archiveDiff(prior, current);
  const forecasts = ungradedForecastDiff(prior, current);
  const files = archiveFileDiff(evidence.missing, prior, current);
  const conflicts = persistentConflicts(evidence.persistent, prior, current);
  const board = boardDiff(prior, current, roster);
  const upcoming = upcomingCards(prior, current);
  const boardClock = sources.boardDirection
    ? sources.boardDirection + " board timestamp"
    : "Board times unavailable";
  const cardSummary = upcoming.rows.length
    ? ` Upcoming board-only changes · ${upcoming.rows.length}. ${boardClock}.`
    : "";
  const oldFiles = coverageFiles(prior, earlier.audit.inventory);
  const newFiles = coverageFiles(current, d.audit.inventory);
  const fileWarnings = compareFileWarnings(
    weeklyFileWarnings(oldFiles, earlier.audit.inventory),
    weeklyFileWarnings(newFiles, d.audit.inventory),
  );
  const coverage = coverageDiff(
    oldFiles,
    newFiles,
    changes,
    Boolean(earlier.audit.inventory && d.audit.inventory),
    keyChanges,
  );
  const warningSummary = coverage.warnings.size
    ? `Changes without a newer weekly timestamp · ${coverage.warnings.size}. `
    : "";
  const changeCount =
    changes.length +
    (changes.length === 1 ? " changed event" : " changed events");
  status.textContent = `Compared with ${stamp(earlierTime)} · Weekly listings · ${before.size} earlier, ${after.size} now. ${changeCount}. ${keySummary}${frozenSummary}${warningSummary}Verified weekly results · ${earlier.audit.verified} earlier, ${d.audit.verified} now. ${unverified}${confirmation}${sources.summary} ${board.summary}${cardSummary} ${coverage.summary}${fileWarnings.summary}${forecasts.summary} ${evidence.summary}${files.summary ? " " + files.summary : ""}${conflicts.summary ? " " + conflicts.summary : ""} Missing listings do not confirm cancellations. The earlier file is user supplied.`;
  output.innerHTML = sources.html + fileWarnings.html;
  if (coverage.rows.length)
    output.insertAdjacentHTML(
      "beforeend",
      `<div id="weekChanges"><p>Each moved event appears in both weeks and counts once overall. Other changes include kickoff, teams, key availability or results. Flagged file times are shown in UTC.</p>${table(["Week", "Earlier", "Current", "Changes"], coverage.rows, "Weekly coverage changes")}</div>`,
    );
  if (roster)
    output.insertAdjacentHTML(
      "beforeend",
      "<p>In the file age, board change and window entry tables, an exact frozen matchup has the original event ID, teams in order and kickoff. A revised matchup has the same ID but different teams, team order or kickoff. Age counts use the weekly file at the current build. These checks cannot change a grade.</p>",
    );
  const lookup = scheduleLookup(output);
  showBoardChanges(lookup, board, boardClock);
  if (board.entered.length)
    showReviewRows(
      lookup,
      "entry",
      `Review games entering the seven-day window · ${board.entered.length}${board.entryFiles.summary()}`,
      `These weekly games start after the earlier window ended at ${bookUTC(earlier.audit.end)}. Both reviews list the same event ID, week, ordered team codes and kickoff. A game could already have appeared on the earlier board. Entering the window does not count as a new listing or a board gain. Schedule-only games appear in Matchups. Hidden and withheld games do not. Earlier and Current show weekly file times in UTC and ages at each build.`,
      "Filter by current coverage",
      "Current coverage",
      board.entered,
      {
        columns: ["Weekly report time", "Weekly matchup"],
        subgroups: board.unavailable,
        extraFilters: board.entryFiles.filters(),
      },
    );
  showWeeklyAges(lookup, prior, current, "shared", roster);
  showWeeklyAges(lookup, prior, current, "later", roster);
  if (upcoming.rows.length) {
    showReviewRows(
      lookup,
      "upcoming",
      `Upcoming board-only changes · ${upcoming.rows.length} · ${boardClock}`,
      "Neither weekly index lists these college games. Compare team codes and scheduled kickoffs across the full board using the event ID. An added or missing card can reflect a change in coverage. It cannot confirm a new game or cancellation. Check Source update times before using this schedule. These rows do not add to weekly changes or grades.",
      "Filter upcoming board-only changes",
      "Board change",
      upcoming.rows,
      { columns: ["Details"], subgroups: upcoming.revisions },
    );
  }
  const eligible = roster ? performanceRoster(roster) : new Map();
  const grades = confirmedGrades(eligible);
  comparisonGrades.set(output, grades);
  showElapsed(lookup, prior, current, reasons, roster, grades);
  showElapsedCards(lookup, prior, current, reasons, roster, grades);
  if (forecasts.rows.length)
    showReviewRows(
      lookup,
      "ungraded",
      forecasts.summary.trim(),
      "Both reviews list the same event ID, week, teams in order and kickoff. Both were built at or after kickoff. Each game still needs a weekly score or archive confirmation in both reviews. Compare the live log and freeze checks. Older reviews may omit checks. A check recorded on only one side does not establish a change. These checks cannot prove publication or change a grade.",
      "Filter by change or current forecast check",
      "Check comparison",
      forecasts.rows,
      { columns: ["Current weekly matchup"], subgroups: forecasts.latest },
    );
  if (evidence.rows.length)
    showReviewRows(
      lookup,
      "evidence",
      `Review archive changes · ${evidence.rows.length}`,
      "Both files must show an overdue game or an unverified final with the same event ID, week, teams and kickoff. A recorded archive score alone cannot confirm a result. These labels do not show score corrections or change grades." +
        (evidence.transitions.size
          ? " For unverified finals, filter by week coverage on the side missing the entry. If an entry disappears, check the earlier reason. Expand the current reason for the next check."
          : ""),
      "Filter archive changes by reason",
      "Archive change",
      evidence.rows,
      {
        subgroups: evidence.transitions,
        extraFilters: [
          evidence.transitions.size && {
            id: "evidenceWeek",
            label: "Week coverage for new or missing entries",
            all: "Any week coverage",
            name: "week coverage",
            values: evidence.coverage,
            order: [...new Set(evidence.coverage.values())],
          },
        ],
      },
    );
  if (files.rows.length)
    showReviewRows(
      lookup,
      "archiveFile",
      files.summary,
      "Both reviews show an unverified final for the same event ID, week, ordered teams and kickoff. Neither archive contains the event. Counts refer to games, so one file may affect several rows. Mapping changed means at least one review could not align week numbers. Weekly timestamps describe the schedule source. A file change cannot verify a result or change a grade.",
      "Filter archive week coverage by change or week",
      "Coverage change",
      files.rows,
      {
        columns: ["Weekly matchup", "Weekly report time", "Next check"],
        subgroups: files.weeks,
      },
    );
  if (conflicts.rows.length)
    showReviewRows(
      lookup,
      "archiveConflict",
      conflicts.summary,
      "Both archives disagree with the same weekly matchup. Earlier and Current show the archive schedules in the two reviews, away team first. The earlier file is user supplied. Missing or incomplete details cannot establish a revision. These games stay excluded. This comparison does not change weekly or archive status counts.",
      "Filter persistent archive conflicts",
      "Archive comparison",
      conflicts.rows,
      {
        columns: ["Weekly matchup", "Details"],
        subgroups: conflicts.revisions,
      },
    );
  showPersistentKeys(lookup, persistentKeys, prior, current);
  showDelays(lookup, prior, current, eligible, grades);
  if (!changes.length) return;
  const archiveWeeks = archiveWeekGroup(reasons.values());
  output.insertAdjacentHTML(
    "beforeend",
    `<label>Filter changed events by earlier or current week<select id="changeWeek">${options([["", "All changed events"], ...coverage.filterWeeks.map((w) => [w, "Week " + w])])}</select></label>
    ${
      opponents.size
        ? "<p>Check which TBD slots gained or lost a team code. The week, kickoff and any other named team must stay the same. A team code alone cannot confirm a team key or result.</p>"
        : ""
    }
    ${boardLinks ? `<p><strong>Weekly confirmation</strong> means the event ID, team order and kickoff match a prior board-only game. This confirms the schedule only. <strong>Now board only</strong> means the weekly listing disappeared but the same matchup remains on the board.</p>` : ""}
    ${
      kinds.size
        ? `<label>Filter by listing change<select id="changeType">${options([["", "All changes"], ...Array.from(kinds, ([label, n]) => [label, label + " · " + n])])}</select></label>`
        : ""
    }
    ${frozenListingFilter(links)}
    ${keyChangeFilter(keyChanges)}
    ${timestampFilter(coverage.warnings)}
    ${verificationFilter(results, timing, coverage)}
    ${reasonFilter(reasons, archiveWeeks)}
    <p id="changedCount" role="status"></p><div id="changeRows"></div>`,
  );
  const select = $("changeWeek");
  const frozen = $("changeFrozen");
  const keyFilter = $("changeKeys");
  const clock = $("changeClock");
  const type = $("changeType");
  const result = $("changeResult");
  const reason = $("changeReason");
  function show(candidates) {
    const rows = candidates.filter((change) => {
      const [id, , a, b] = change;
      if (keyFilter?.value) {
        const keys = keyChanges.get(id);
        if (!keys || (keyFilter.value !== "any" && !keys[keyFilter.value]))
          return false;
      }
      if (
        frozen?.value &&
        (frozen.value === "all"
          ? !links.has(id)
          : links.get(id)?.label !== frozen.value)
      )
        return false;
      if (clock?.value) {
        const weeks = coverage.warnings.get(id);
        if (
          !weeks ||
          ![...weeks].some(
            ([week, direction]) =>
              (!select.value || week === Number(select.value)) &&
              (clock.value === "flagged" || clock.value === direction),
          )
        )
          return false;
      }
      if (
        reason?.value &&
        (reason.value === "unverified"
          ? !reasons.has(id)
          : reasons.get(id)?.reason !== reason.value &&
            archiveWeeks.byId.get(id) !== reason.value)
      )
        return false;
      return (
        (!result?.value ||
          result.value === results.get(id) ||
          result.value === timing.get(id) ||
          (result.value === "gained" && coverage.gained.has(id)) ||
          (result.value === "lost" && coverage.lost.has(id))) &&
        (!type?.value || type.value === listingChange(change)) &&
        (!select.value ||
          a?.week === Number(select.value) ||
          b?.week === Number(select.value))
      );
    });
    $("changedCount").textContent = rows.length + " of " + changeCount;
    $("changeRows").innerHTML = table(
      ["Event ID", "Change", "Weekly report", "Earlier", "Current"],
      rows.map(([id, why, a, b, link]) => {
        const keys =
          keyChanges.get(id) ||
          (opponents.has(id) && {
            before: prior.keys?.get(id),
            after: current.keys?.get(id),
          });
        const exact = Boolean(
          keys || link || links?.has(id) || (a && b && a.start !== b.start),
        );
        return [
          esc(id),
          why +
            (link?.details ? "<br>" + link.details : "") +
            ((!a || !b) && results.has(id) ? "<br>" + results.get(id) : "") +
            frozenListingDetails(links?.get(id)),
          timestampWarning(coverage.warnings.get(id)) ||
            reportChange(a, b, oldWeeks, newWeeks),
          !a && link
            ? link.cell
            : weeklyCell(a, exact) +
              (keys?.before ? "<br>" + keyLabels.get(keys.before) : "") +
              (timing.has(id)
                ? earlierTiming(a, earlierTime, oldWeeks.get(a.week))
                : ""),
          !b && link
            ? link.cell
            : weeklyCell(b, exact) +
              (keys?.after ? "<br>" + keyLabels.get(keys.after) : "") +
              verificationDetails(reasons.get(id)),
        ];
      }),
    );
    return rows.length;
  }
  lookup.register(
    "change",
    changes,
    [select, frozen, keyFilter, clock, type, result, reason],
    show,
  );
}

function weeklyCell(game, exact = false) {
  if (!game) return "No listing";
  const result =
    game.result === null
      ? game.overdue
        ? "Score overdue"
        : "No score"
      : game.result === "unverified"
        ? "Unverified"
        : "Verified";
  return `Week ${game.week} · ${esc(game.away || "?")} vs ${esc(game.home || "?")}<br>${exact ? exactKickoff(game.start) : game.start ? stamp(game.start) : "Time pending"}<br>${result}`;
}

// Compare schedule identity without using a result.
function teamDifferences(row, event) {
  const changes = [];
  if (event.away !== row.away || event.home !== row.home) {
    if (event.away === row.home && event.home === row.away)
      changes.push("Team order reversed");
    else {
      if (event.away !== row.away) changes.push("Away team differs");
      if (event.home !== row.home) changes.push("Home team differs");
    }
  }
  return changes;
}

function scheduleDifferences(row, event) {
  const changes = teamDifferences(row, event);
  if (event.start !== row.time)
    changes.push(event.start ? "Kickoff changed" : "Kickoff pending");
  return changes;
}

// Eastern timestamps alone can look identical during the fall clock change
// or when kickoffs differ by less than a minute.
function exactKickoff(start) {
  if (!start) return "Time pending";
  const utc = start.replace("T", " ").replace("+00:00", " UTC");
  return stamp(start) + "<br><small>" + esc(utc) + "</small>";
}

function schedulePair(away, home) {
  return esc(away || "Unknown") + " vs " + esc(home || "Unknown");
}

// Compare only the same frozen cohort. The selected file is untrusted and read-only.
function frozenMap(
  snapshot,
  sport,
  built,
  reference,
  { checkWindow = false } = {},
) {
  const f = snapshot.forward;
  if (
    !f ||
    !/^[0-9a-f]{64}$/.test(reference.snapshotDigest) ||
    f.snapshotDigest !== reference.snapshotDigest ||
    f.cutoff !== reference.cutoff ||
    f.generated !== reference.generated ||
    reviewTime(f.cutoff) > built ||
    !Array.isArray(f.audit) ||
    f.size !== reference.size ||
    f.audit.length !== f.size
  )
    throw Error();
  const weekly = weeklyMap(snapshot, sport, built);
  const weeks = weekCounts(snapshot, weekly, built);
  if (checkWindow && !boardWindow(snapshot, weekly, weeks, built))
    throw Error();
  if (snapshot.audit.gaps !== undefined)
    gapLabels(snapshot, weekly, weeks, built);
  const byId = new Map(),
    counts = new Map();
  for (const r of f.audit) {
    if (
      typeof r.id !== "string" ||
      !r.id ||
      byId.has(r.id) ||
      typeof r.reason !== "string" ||
      !r.reason ||
      r.reason.length > 120 ||
      (r.archive !== undefined && !archiveLabels.has(r.archive)) ||
      typeof r.overdue !== "boolean"
    )
      throw Error();
    const event = weekly.get(r.id);
    const kickoff = reviewTime(r.time);
    if (kickoff <= reviewTime(f.cutoff)) throw Error();
    if (event) {
      const updated = reviewTime(r.weeklyAt);
      const week = weeks.get(event.week);
      // Older reviews lack an inventory. Even then, one week has one clock.
      week.updated ??= updated;
      if (
        updated !== week.updated ||
        updated > built ||
        updated <= week.lastFinal
      )
        throw Error();
    } else if (r.weeklyAt !== null) throw Error();
    const changed = event && scheduleDifferences(r, event).length > 0;
    const score = event?.result;
    if (
      event &&
      !Array.isArray(score) &&
      snapshot.notebookChecks !== undefined
    ) {
      const label = archiveLabel(
        snapshot.notebookChecks,
        r.id,
        event,
        weeks,
        built,
      );
      // A moved game can have different archive evidence for the original kickoff.
      if (!changed && r.archive !== undefined && label !== r.archive)
        throw Error();
    }
    let status = "Unverified",
      outcome = null;
    if (changed) status = "Schedule changed";
    else if (kickoff >= built) status = "Pending";
    else if (Array.isArray(score)) {
      if (r.archive !== undefined && r.archive !== "Score recorded")
        throw Error();
      status = score[0] === score[1] ? "Tie" : "Graded";
      outcome =
        status === "Tie"
          ? "Tie"
          : score[1] > score[0]
            ? "Home win"
            : "Away win";
    }
    // Older snapshots carry only the verified weekly score.
    if (r.outcome !== undefined && r.outcome !== outcome) throw Error();
    const overdue = status === "Unverified" && event?.overdue === true;
    if (status !== r.status || overdue !== r.overdue) throw Error();
    counts.set(status, (counts.get(status) || 0) + 1);
    byId.set(r.id, { row: r, event, outcome });
  }
  if ((counts.get("Graded") || 0) !== f.graded) throw Error();
  counts.delete("Graded");
  if (Object.keys(f.counts).length !== counts.size) throw Error();
  for (const [key, n] of counts) if (f.counts[key] !== n) throw Error();
  return byId;
}

const finalAdded = "Unverified final added";
const finalRemoved = "Unverified final removed";

// frozenMap checks each listing against its original matchup. compareFrozen
// also checks the two original matchups against each other before this step.
function exactFrozenPair(a, b) {
  return (
    a.event &&
    b.event &&
    a.row.status !== "Schedule changed" &&
    b.row.status !== "Schedule changed" &&
    !unresolvedTeams(b.event.away, b.event.home)
  );
}

function frozenFileTimes(a, b) {
  if (!exactFrozenPair(a, b) || a.event.week !== b.event.week) return null;
  const clock = ({ weeklyAt }) => ({
    updated: reviewTime(weeklyAt),
    updatedText: weeklyAt,
  });
  const earlier = clock(a.row),
    current = clock(b.row);
  return {
    earlier,
    current,
    direction: fileDirection(earlier.updated, current.updated),
  };
}

// Compare source timestamps, not review clocks. A file generated exactly
// at the scheduled start is still on the pre-result side of the boundary.
const advancedPastKickoff = "Advanced past kickoff";
function scorelessFileTiming(a, b, times) {
  if (a.event.result !== null || b.event.result !== null) return "";
  const kickoff = reviewTime(b.event.start);
  const before = times.earlier.updated;
  const current = times.current.updated;
  if (current > kickoff)
    return before <= kickoff ? advancedPastKickoff : "Both after kickoff";
  if (before > kickoff) return "Back to kickoff or earlier";
  return current === kickoff
    ? "Current file at kickoff"
    : "Current file before kickoff";
}

function frozenWeeklyEvidence(a, b) {
  const hadFinal = a.event.result === "unverified";
  const hasFinal = b.event.result === "unverified";
  const changed = hadFinal !== hasFinal;
  const label = changed
    ? hasFinal
      ? finalAdded
      : finalRemoved
    : hasFinal
      ? "Final still unverified"
      : "Still no score";
  return { changed, label };
}

// A change of verification alone cannot establish that the weekly score changed.
function frozenResultWarning(a, b, times) {
  if (
    !["Same", "Older"].includes(times?.direction) ||
    !weeklyContentChanged(a, b)
  )
    return "";
  if (a.result === null) return "Weekly final added";
  if (b.result === null) return "Weekly final removed";
  return "Verified score changed";
}

function frozenChange(a, b, evidence) {
  const oldGrade = a.row.status === "Graded",
    newGrade = b.row.status === "Graded";
  if (oldGrade && !newGrade) return "Grade withdrawn";
  if (!oldGrade && newGrade) return "New grade";
  if (oldGrade && newGrade && a.outcome !== b.outcome) return "Winner reversed";
  if (evidence?.changed) return evidence.label;
  // A build clock can pass the scheduled start or six-hour mark without
  // a new score. Only compare missing scores on the same frozen matchup.
  if (
    b.row.status === "Unverified" &&
    a.event?.result === null &&
    b.event?.result === null &&
    sameListing(a.event, b.event) &&
    !unresolvedTeams(a.event.away, a.event.home)
  ) {
    if (a.row.status === "Pending")
      return b.row.overdue
        ? "Scheduled kickoff passed · score overdue"
        : "Scheduled kickoff passed · no score";
    if (a.row.status === "Unverified" && !a.row.overdue && b.row.overdue)
      return "Score became overdue";
  }
  if (a.row.status !== b.row.status) return "Status changed";
  if (!a.row.weeklyAt && b.row.weeklyAt) return "Weekly listing added";
  if (a.row.weeklyAt && !b.row.weeklyAt) return "Weekly listing removed";
  if (a.row.status === "Schedule changed" && !sameListing(a.event, b.event))
    return "Weekly schedule revised";
  if (a.row.reason !== b.row.reason) return "Reason changed";
  if (a.row.archive && b.row.archive && a.row.archive !== b.row.archive)
    return "Archive status changed";
  if (a.row.overdue !== b.row.overdue) return "Delay flag changed";
  return "";
}

function weeklyStatus(row, event) {
  if (row.status !== "Unverified" || !event) return "";
  return event.result === null
    ? "Weekly · No score"
    : "Weekly · Unverified final";
}

function disposition({ row, event, outcome }, detail, direction) {
  const weekly = weeklyStatus(row, event);
  return (
    (detail ? `<strong>${esc(detail)}</strong><br>` : "") +
    esc(row.status) +
    (row.status === "Graded" ? " · " + esc(outcome) : "") +
    "<br>" +
    esc(row.reason) +
    (weekly ? "<br>" + weekly : "") +
    (direction ? "<br>" + direction + " weekly timestamp" : "") +
    (row.status === "Schedule changed"
      ? `<br>Week ${event.week} · ${schedulePair(event.away, event.home)}<br>${exactKickoff(event.start)}`
      : "") +
    (row.weeklyAt
      ? "<br>Weekly update · " + stamp(row.weeklyAt)
      : "<br>No weekly listing") +
    (row.archive ? "<br>Archive · " + esc(row.archive) : "") +
    (row.overdue ? "<br>Score overdue" : "")
  );
}

// frozenMap derives each winner from a verified non-tie. Keep score
// differences independent of grade changes and file freshness warnings.
function sameWinnerChange(a, b) {
  if (
    a.row.status !== "Graded" ||
    b.row.status !== "Graded" ||
    a.outcome !== b.outcome
  )
    return "";
  const away = a.event.result[0] !== b.event.result[0];
  const home = a.event.result[1] !== b.event.result[1];
  if (!away && !home) return "";
  const side =
    away && home ? "Both scores" : away ? "Away score" : "Home score";
  return b.outcome + " · " + side + " changed";
}

function matchesFrozenFile({ id, event }, query, exact) {
  if (exact) return id.toLowerCase() === exact;
  return [id, event.away, event.home].some((value) =>
    value?.toLowerCase().includes(query),
  );
}

function showFrozenFiles(
  output,
  files,
  { section, title, description, filterLabel, filterId },
) {
  if (!files.length) return;
  const choices = [["", "All timestamps"]];
  for (const label of ["Newer", "Same", "Older"]) {
    const n = files.filter(({ direction }) => direction === label).length;
    if (n) choices.push([label, label + " (" + n + ")"]);
  }
  function groupedOptions(values, all) {
    const counts = new Map();
    for (const label of values)
      if (label) counts.set(label, (counts.get(label) || 0) + 1);
    if (!counts.size) return "";
    return options([
      ["", all],
      ...Array.from(counts, ([label, n]) => [label, label + " (" + n + ")"]),
    ]);
  }
  const timingOptions = groupedOptions(
    files.map((file) => file.timing),
    "All weekly evidence",
  );
  const archiveOptions = groupedOptions(
    files.map((file) => file.archives?.current),
    "All archive statuses",
  );
  const resultOptions = groupedOptions(
    files.map((file) => file.results?.current),
    "All weekly results",
  );
  const entries = files.map(
    ({
      id,
      event,
      earlier,
      current,
      direction,
      label,
      grade,
      timing,
      archives,
      results,
    }) => {
      const summary = `Week ${event.week} · ${schedulePair(event.away, event.home)} · Event ${esc(id)} · ${direction} weekly timestamp · ${esc(label)}${timing ? " · " + esc(timing) : ""}`;
      // The file generation time and the game status at build are independent.
      const stages = results
        ? `<br>Earlier review · ${esc(results.earlier)}<br>Current review · ${esc(results.current)}`
        : "";
      const action =
        stages +
        (grade
          ? gradeButton(grade)
          : results?.current === "First six hours"
            ? earlyButton(id)
            : gapButton(id));
      return `<li>${kickoffReport(event.start, earlier, current, summary, action, archives)}</li>`;
    },
  );
  output.insertAdjacentHTML(
    "beforeend",
    `<details id="${section}">
    <summary>${title} · ${files.length}</summary>
    <p>${description}</p>
    ${
      resultOptions
        ? `<label>Team code or event ID<input type="search" id="frozenSearch" maxlength="120" aria-describedby="frozenSearchHint"></label>
      <p id="frozenSearchHint">For an exact match, enter Event followed by a space and the full ID. Search includes unchanged games in this list.</p>
      <label>Current weekly result<select id="frozenResult">${resultOptions}</select></label>
      <p>First six hours and Overdue describe games missing a weekly score at the current build. An unverified final has a weekly score but still lacks confirmation.</p>`
        : ""
    }
    <label>${filterLabel}<select id="${filterId}">${options(choices)}</select></label>
    ${
      timingOptions
        ? `<label>File timing without a score<select id="frozenMissingTiming">${timingOptions}</select></label>
    <p>Timing groups require a missing weekly score in both reviews. Advanced past kickoff means the earlier file was generated at or before the scheduled start and the current file came later than that start.</p>`
        : ""
    }
    ${
      archiveOptions
        ? `<label>Current archive status<select id="frozenArchive">${archiveOptions}</select></label>
    <p>Expand a game to compare archive statuses. A recorded score alone cannot verify a result. Status unavailable means the review omitted the archive label.</p>
    <p id="frozenMissingCount" role="status"></p>`
        : ""
    }
    <ol>${entries.join("")}</ol></details>`,
  );
  const filter = $(filterId);
  const items = $(section).querySelectorAll("li");
  const timing = $(section).querySelector("#frozenMissingTiming");
  const archive = $(section).querySelector("#frozenArchive");
  const result = $(section).querySelector("#frozenResult");
  const search = $(section).querySelector("#frozenSearch");
  const controls = [
    [result, (file) => file.results.current],
    [filter, (file) => file.direction],
    [timing, (file) => file.timing],
    [archive, (file) => file.archives.current],
  ].filter(([control]) => control);
  function show() {
    const query = search?.value.trim().toLowerCase() || "";
    const exact = exactEventId(query);
    let visible = 0;
    let blocked;
    items.forEach((item, i) => {
      const file = files[i];
      if (query && !matchesFrozenFile(file, query, exact)) {
        item.hidden = true;
        return;
      }
      const conflicts = controls.filter(
        ([control, value]) => control.value && value(file) !== control.value,
      );
      item.hidden = conflicts.length > 0;
      if (!item.hidden) visible++;
      else if (exact)
        blocked = conflicts.map(([control]) => control.options[0].textContent);
    });
    if (archive) {
      let message = `${visible} of ${files.length} unverified games shown`;
      if (exact && !visible)
        message += blocked
          ? ` · This event is hidden by filters. Choose ${blocked.join(" and ")}.`
          : " · This ID is outside this comparison.";
      setTiming($("frozenMissingCount"), message);
    }
  }
  for (const [control] of controls) control.addEventListener("change", show);
  search?.addEventListener("input", show);
  show();
}

function fileAgeChange(wasOld, isOld) {
  if (isOld) return wasOld ? "Still over 24 hours" : "Now over 24 hours";
  return wasOld ? "Now within 24 hours" : "Still within 24 hours";
}

// Compare each file at the same frozen kickoff. The device clock must
// never change what an earlier review would have shown at that instant.
function pendingFileChange(start, times) {
  const kickoff = preciseInstant(start);
  const earlier = preciseInstant(times.earlier.updatedText, 24);
  const current = preciseInstant(times.current.updatedText, 24);
  const label = fileAgeChange(earlier < kickoff, current < kickoff);
  return { earlier, current, label };
}

// Keep the comparison mounted while the live audit applies its own clock.
// A replacement upload must also end the visit, even if validation fails.
function linkPendingForecasts(rows, files, filter) {
  const audit = $("forwardAudit");
  const query = $("auditQuery");
  let restore;
  $("priorPanel").addEventListener("change", () => restore?.(), { once: true });
  rows.forEach((item, index) => {
    const button = item.querySelector("button");
    const { id, event, times } = files[index];
    button.addEventListener("click", () => {
      if (!button.isConnected) return;
      const entry = performanceRoster().get(id);
      if (
        !entry?.event ||
        entry.row.status !== "Pending" ||
        !sameListing(event, entry.event) ||
        entry.row.weeklyAt !== times.current.updatedText ||
        scheduleDifferences(entry.row, entry.event).length
      ) {
        setTiming(
          $("pendingFileCount"),
          "This forecast could not be confirmed. Check a newer review.",
        );
        return;
      }
      restore?.();
      filter();
      const wasOpen = audit.open;
      const fields = [query, ...audit.querySelectorAll("select")];
      const saved = fields.map((field) => field.value);
      const expanded = new Set(
        [...audit.querySelectorAll("[data-audit-file][open]")].map(
          (el) => el.dataset.auditFile,
        ),
      );
      const scroll = $("auditRows").querySelector(".scroll");
      const position = scroll && [scroll.scrollLeft, scroll.scrollTop];
      audit.open = true;
      for (const field of fields) field.value = "";
      query.value = "Event " + id;
      auditFilter();
      const back = document.createElement("button");
      back.type = "button";
      back.textContent = "Back to pending comparison";
      restore = () => {
        back.remove();
        restore = null;
        fields.forEach((field, i) => (field.value = saved[i]));
        auditFilter();
        for (const el of audit.querySelectorAll("[data-audit-file]"))
          el.open = expanded.has(el.dataset.auditFile);
        if (position)
          $("auditRows")
            .querySelector(".scroll")
            ?.scrollTo(...position);
        audit.open = wasOpen;
      };
      back.addEventListener("click", () => {
        restore();
        $("panelChanges").open = true;
        $("pendingFiles").open = true;
        if (item.hidden) $("pendingSearch").focus();
        else {
          item.querySelector("details").open = true;
          button.focus();
        }
      });
      $("auditRows").after(back);
      $("auditRows").querySelector(".scroll").focus();
    });
  });
}

function showPendingFiles(output, files) {
  if (!files.length) return;
  function choices(all, field) {
    const counts = new Map();
    for (const file of files)
      counts.set(file[field], (counts.get(file[field]) || 0) + 1);
    return options([
      ["", all],
      ...Array.from(counts, ([key, n]) => [key, `${key} (${n})`]),
    ]);
  }
  const items = files.map(
    ({ id, event, direction, label, earlier, current, times }) =>
      `<li><details class="gapTiming">
      <summary>Week ${event.week} · ${schedulePair(event.away, event.home)} · Event ${esc(id)} · ${direction} weekly timestamp · ${label}</summary>
      <p>Scheduled kickoff<br>${reviewUTC(event.start)}</p>
      <p>Earlier file · ${reviewUTC(times.earlier.updatedText)}<br>Reaches 24 hours · ${bookUTC(earlier)}</p>
      <p>Current file · ${reviewUTC(times.current.updatedText)}<br>Reaches 24 hours · ${bookUTC(current)}</p>
      <button type="button" aria-label="Review current forecast for event ${esc(id)}" aria-controls="forwardAudit">Review current forecast</button>
    </details></li>`,
  );
  output.insertAdjacentHTML(
    "beforeend",
    `<details id="pendingFiles">
    <summary>File age at kickoff for pending forecasts · ${files.length}</summary>
    <p>Each game was pending in both reviews with the same week, teams and kickoff. Compare how old each file would be at kickoff without another update. Exactly 24 hours counts as within the limit. A newer file can still need a refresh.</p>
    <div class="startFilters">
      <label>File age at kickoff<select id="pendingAge">${choices("All ages", "label")}</select></label>
      <label>Pending file timestamp<select id="pendingDirection">${choices("All timestamps", "direction")}</select></label>
      <label>Team code or event ID<input id="pendingSearch" type="search" maxlength="120" aria-describedby="pendingHint"></label>
    </div>
    <p id="pendingHint">For an exact match, enter Event followed by a space and the full ID.</p>
    <p id="pendingFileCount" role="status"></p><ol>${items.join("")}</ol></details>`,
  );
  const age = $("pendingAge"),
    direction = $("pendingDirection"),
    query = $("pendingSearch");
  const rows = $("pendingFiles").querySelectorAll("li");
  function filter() {
    const q = query.value.trim().toLowerCase();
    const exact = exactEventId(q);
    let count = 0;
    files.forEach((file, i) => {
      const visible =
        matchesFrozenFile(file, q, exact) &&
        (!age.value || age.value === file.label) &&
        (!direction.value || direction.value === file.direction);
      rows[i].hidden = !visible;
      if (visible) count++;
    });
    setTiming(
      $("pendingFileCount"),
      `${count} of ${files.length} pending games shown`,
    );
  }
  age.addEventListener("change", filter);
  direction.addEventListener("change", filter);
  query.addEventListener("input", filter);
  linkPendingForecasts(rows, files, filter);
  filter();
}

// Follow the earlier queue, including games with no change at all. Both
// frozen maps have already checked membership, score status and delay flags.
function priorDelayResult({ row, event }) {
  if (!event) return "Weekly listing missing";
  if (row.status === "Schedule changed") return "Schedule changed";
  if (row.status === "Graded") return "New grade";
  if (row.status === "Tie") return "Excluded tie";
  if (event.result === "unverified") return "Unverified final";
  if (row.overdue) return "Still overdue";
  throw Error(); // An unchanged overdue start cannot become early again.
}

function showPriorDelays(output, delays) {
  if (!delays.length) return;
  const results = new Map();
  const archives = new Map();
  let graded = 0;
  function file({ row, event }) {
    if (!event) return "No weekly listing";
    return `Week ${event.week} · ${reviewUTC(row.weeklyAt)}`;
  }
  const entries = delays.map(({ id, a, b }) => {
    const result = priorDelayResult(b);
    const archive = a.row.archive ?? "Status unavailable";
    results.set(id, result);
    archives.set(id, archive);
    if (result === "New grade") graded++;
    const action = gradeButton(b.row) || gapButton(id) || scheduleButton(b.row);
    const winner = b.row.status === "Graded" ? " · " + esc(b.outcome) : "";
    const direction = frozenFileTimes(a, b)?.direction;
    const current = b.row.status === "Schedule changed"
      ? `<br>Revised listing · ${schedulePair(b.event.away, b.event.home)}<br>${exactKickoff(b.event.start)}`
      : "";
    return `<li><details class="gapTiming">
      <summary>${schedulePair(a.row.away, a.row.home)} · Event ${esc(id)} · ${result}${winner}</summary>
      <p>Frozen kickoff<br>${reviewUTC(a.row.time)}</p>
      <p>Earlier file · ${file(a)}<br>Earlier archive · ${esc(archive)}</p>
      <p>Current file · ${file(b)}${current}${direction ? "<br>" + direction + " weekly timestamp" : ""}<br>Current archive for the frozen game · ${esc(b.row.archive ?? "Status unavailable")}${action}</p>
    </details></li>`;
  });
  const filter = (id, label, all, values) =>
    reviewFilter({ id, label, all, values, order: [...new Set(values.values())] });
  output.insertAdjacentHTML(
    "beforeend",
    `<details id="priorDelays">
      <summary>Previously overdue · ${delays.length} game${delays.length === 1 ? "" : "s"} · ${graded} new grade${graded === 1 ? "" : "s"}</summary>
      <p>These frozen games lacked a weekly final at least six hours after kickoff in the earlier review. Each appears once here, including unchanged games. New grades also appear in the changes above. An archive score alone cannot confirm a result. Compare timestamps only for the same week, teams and kickoff.</p>
      <div class="startFilters">
        <label>Frozen team code or event ID<input type="search" id="priorDelayQuery" maxlength="120" aria-describedby="priorDelayHelp"></label>
        ${filter("priorDelayResult", "Current status of earlier delays", "All current statuses", results)}
        ${filter("priorDelayArchive", "Earlier archive evidence", "All earlier archive statuses", archives)}
        <button type="button" id="clearPriorDelay">Clear earlier delay filters</button>
      </div>
      <p id="priorDelayHelp">For an exact match, enter Event followed by a space and the full ID.</p>
      <p role="status" id="priorDelayCount"></p><ol>${entries.join("")}</ol>
    </details>`,
  );
  const query = $("priorDelayQuery");
  const result = $("priorDelayResult");
  const archive = $("priorDelayArchive");
  const items = $("priorDelays").querySelectorAll("li");
  function show() {
    const q = query.value.trim().toLowerCase();
    const exact = exactEventId(q);
    let visible = 0;
    items.forEach((item, i) => {
      const { id, a } = delays[i];
      item.hidden = Boolean(
        (result.value && results.get(id) !== result.value) ||
        (archive.value && archives.get(id) !== archive.value) ||
        (q && !matchesFrozenFile({ id, event: a.event }, q, exact)),
      );
      if (!item.hidden) visible++;
    });
    let message = `${visible} of ${delays.length} previously overdue game${delays.length === 1 ? "" : "s"} shown`;
    if (!visible && exact)
      message += delays.some(({ id }) => id.toLowerCase() === exact)
        ? " · This event is hidden by filters."
        : " · This ID was outside the earlier overdue group.";
    setTiming($("priorDelayCount"), message);
  }
  query.addEventListener("input", show);
  result.addEventListener("change", show);
  archive.addEventListener("change", show);
  $("clearPriorDelay").addEventListener("click", () => {
    query.value = result.value = archive.value = "";
    show();
    query.focus();
  });
  show();
}

// The frozen event ID, teams and kickoff must agree in both reviews. A
// week move is evidence about file placement, never a same-file update.
function movedResult(a, b) {
  if (a.row.status !== b.row.status || a.outcome !== b.outcome)
    return frozenChange(a, b);
  if (a.row.status === "Graded")
    return sameWinnerChange(a, b) || "Verified score unchanged";
  if (a.row.status === "Tie")
    return a.event.result[0] === b.event.result[0]
      ? "Tie score unchanged"
      : "Tie score changed";
  if (a.row.status === "Pending") return "Still pending";
  return frozenWeeklyEvidence(a, b).label;
}

function showFrozenMoves(output, moves, inventory) {
  if (!moves.length) return;
  // weekCounts has validated the earlier inventory, including weeks
  // without any frozen games. Legacy imports may have no inventory.
  const previous = new Map(inventory?.weeks.map((w) => [w.week, w.updated]));
  function compare(direction, label) {
    return direction === "Same"
      ? `Same timestamp as the earlier ${label}`
      : `${direction} than the earlier ${label}`;
  }
  function state({ row, event, outcome }) {
    const weekly = weeklyStatus(row, event);
    return [
      row.status,
      row.status === "Graded" && outcome,
      weekly,
      row.overdue && "Score overdue",
    ].filter(Boolean).map(esc).join(" · ");
  }
  const entries = moves.map(({ id, a, b }) => {
    const week = b.event.week;
    const current = reviewTime(b.row.weeklyAt);
    const destination = previous.get(week);
    const listingClock = fileDirection(reviewTime(a.row.weeklyAt), current);
    const weekClock = destination && fileDirection(reviewTime(destination), current);
    const check = listingClock !== "Newer" || (weekClock && weekClock !== "Newer");
    const baseline = destination
      ? compare(weekClock, `Week ${week} file`) + " · " + reviewUTC(destination)
      : inventory
        ? `No earlier Week ${week} listing`
        : "Earlier weekly inventory unavailable";
    return `<li><details class="gapTiming">
      <summary>${schedulePair(b.row.away, b.row.home)} · Event ${esc(id)} · Week ${a.event.week} → Week ${week} · ${movedResult(a, b)}</summary>
      <p>Frozen kickoff · ${reviewUTC(b.row.time)}</p>
      <p>Earlier · ${state(a)} · Week ${a.event.week} · ${reviewUTC(a.row.weeklyAt)}<br>Current · ${state(b)} · Week ${week} · ${reviewUTC(b.row.weeklyAt)}</p>
      <p>Current timestamp · ${compare(listingClock, "listing")}<br>${baseline}
        ${check ? "<br><strong>Check both weekly files before relying on this update.</strong>" : ""}
        ${gradeButton(b.row) || gapButton(id)}</p>
    </details></li>`;
  });
  output.insertAdjacentHTML(
    "beforeend",
    `<details id="frozenMoves"><summary>Frozen games moved between weekly files · ${moves.length}</summary>
      <p>Each event kept its teams and kickoff. Compare the current file with the earlier listing and the earlier copy of the destination week. A move alone does not change a grade. Grade changes also appear in the audit totals.</p>
      <ol>${entries.join("")}</ol></details>`,
  );
}

function compareFrozen(earlier, earlierTime, status, output) {
  const before = frozenMap(earlier, league, reviewTime(earlierTime), d.forward);
  const built = reviewTime(data.built);
  const after = frozenMap(d, league, built, d.forward);
  const pending = [];
  const delays = [];
  const moves = [];
  const indexed =
    earlier.audit.inventory &&
    d.audit.inventory &&
    reviewTime(d.forward.generated) <= reviewTime(d.forward.cutoff);
  const changes = [],
    files = [],
    corrections = [],
    warnings = [];
  let added = 0,
    removed = 0;
  for (const [id, b] of after) {
    const a = before.get(id);
    if (!a || ["time", "away", "home"].some((k) => a.row[k] !== b.row[k]))
      throw Error();
    if (a.row.overdue) delays.push({ id, a, b });
    if (exactFrozenPair(a, b) && a.event.week !== b.event.week)
      moves.push({ id, a, b });
    if (!a.row.weeklyAt && b.row.weeklyAt) added++;
    if (a.row.weeklyAt && !b.row.weeklyAt) removed++;
    // File clocks can move in either direction without a disposition change.
    const times = frozenFileTimes(a, b);
    if (
      indexed &&
      times &&
      a.row.status === "Pending" &&
      b.row.status === "Pending" &&
      reviewTime(b.row.time) > built
    ) {
      pending.push({
        id,
        event: b.event,
        times,
        direction: times.direction,
        ...pendingFileChange(b.row.time, times),
      });
    }
    const evidence =
      times && a.row.status === "Unverified" && b.row.status === "Unverified"
        ? frozenWeeklyEvidence(a, b)
        : null;
    if (evidence)
      files.push({
        id,
        event: b.event,
        ...times,
        label: evidence.label,
        timing: scorelessFileTiming(a, b, times),
        results: {
          earlier: a.event.missingWindow ?? "Unverified final",
          current: b.event.missingWindow ?? "Unverified final",
        },
        archives: {
          earlier: a.row.archive ?? "Status unavailable",
          current: b.row.archive ?? "Status unavailable",
        },
      });
    const change = frozenChange(a, b, evidence);
    const correction = times && sameWinnerChange(a, b);
    if (correction)
      corrections.push({
        id,
        event: b.event,
        ...times,
        label: correction,
        grade: b.row,
      });
    const warning = frozenResultWarning(a.event, b.event, times);
    if (warning)
      warnings.push({
        id,
        event: b.event,
        ...times,
        label: warning + " · " + (change || "Frozen status unchanged"),
      });
    if (!change) continue;
    let detail = "";
    if (change === "New grade") detail = earlierGradeEvidence(a);
    if (change === "Grade withdrawn") detail = withdrawalReason(b);
    changes.push({ id, change, a, b, detail, direction: times?.direction });
  }
  const counts = new Map();
  for (const { change } of changes)
    counts.set(change, (counts.get(change) || 0) + 1);
  const count = (kind) => counts.get(kind) || 0;
  status.textContent = `Compared with ${stamp(earlierTime)} · ${changes.length} of ${after.size} games changed in the frozen audit. Weekly listings added ${added} · Removed ${removed}. Graded games went from ${earlier.forward.graded} to ${d.forward.graded}. New grades ${count("New grade")} · Withdrawn ${count("Grade withdrawn")} · Reversed winners ${count("Winner reversed")}.`;
  if (files.length)
    status.textContent += ` Unverified finals added ${count(finalAdded)} · Removed ${count(finalRemoved)} on games still unverified in both reviews.`;
  const advanced = files.filter(
    (file) => file.timing === advancedPastKickoff,
  ).length;
  if (advanced)
    status.textContent += ` Advanced past kickoff without a score · ${advanced}.`;
  if (corrections.length)
    status.textContent += ` Score changes with the same winner · ${corrections.length}.`;
  if (warnings.length)
    status.textContent += ` Weekly result warnings ${warnings.length} · Check file timestamps.`;
  if (changes.length) showFrozenChanges(output, changes, counts);
  if (moves.length) status.textContent += ` Games moved between weekly files · ${moves.length}.`;
  showFrozenMoves(output, moves, earlier.audit.inventory);
  showPriorDelays(output, delays);
  showFrozenFiles(output, corrections, {
    section: "frozenCorrections",
    title: "Score changes with the same winner",
    description:
      "Both reviews marked the same matchup as graded. The scores differ, but the winner and binary grade stayed the same. Changes without a newer weekly file also appear in the timestamp warnings. Check the source files before deciding which score is correct.",
    filterLabel: "Filter score changes by weekly timestamp",
    filterId: "correctionDirection",
  });
  showFrozenFiles(output, warnings, {
    section: "frozenWarnings",
    title: "Weekly results changed without a newer timestamp",
    description:
      "The weekly file added or dropped a final, or two verified scores differed for the same matchup. Check both timestamps. A warning can appear even if the winner stayed the same. Warnings do not change grades.",
    filterLabel: "Filter result warnings",
    filterId: "warningDirection",
  });
  showFrozenFiles(output, files, {
    section: "frozenFiles",
    title: "Weekly files for games still unverified",
    description:
      "These games were unverified in both reviews with the same week, teams and kickoff. Counts are by game. Added and removed describe what each review contains. Check the file times because the current review can use an older file. An unverified final never earns a grade.",
    filterLabel: "Compare weekly timestamps",
    filterId: "frozenDirection",
  });
  showPendingFiles(output, pending);
}

// The imported review describes an earlier state, not when a score arrived.
// Missing listings can precede kickoff. Keep the pending status alongside them.
function earlierGradeEvidence({ row, event }) {
  if (!event) return "No earlier listing";
  if (row.status === "Schedule changed") return "Earlier schedule differed";
  if (row.status === "Pending") return "Previously pending";
  if (row.status === "Tie") return "Earlier tie";
  return event.result === null
    ? "Earlier final missing"
    : "Earlier final unverified";
}

// Use the current validated listing, never a reason from the imported file.
// A missing final takes priority over a simultaneous archive gap.
function withdrawalReason({ row, event }) {
  if (!event) return "Weekly listing missing";
  if (row.status === "Schedule changed") return "Schedule revised";
  if (row.status === "Tie") return "Verified tie";
  if (event.result === null) return "Weekly final missing";
  if (row.archive === "Score recorded" && row.reason === "Score conflict")
    return "Scores disagree";
  if (row.archive && row.archive !== "Score recorded")
    return "Archive unconfirmed";
  return "Final unverified";
}

function gradeDetailOptions(changes, type, label) {
  const counts = new Map();
  for (const { change, detail } of changes)
    if (change === type) counts.set(detail, (counts.get(detail) || 0) + 1);
  if (!counts.size) return "";
  const items = Array.from(counts, ([detail, n]) => [
    detail,
    detail + " · " + n,
  ]);
  return `<optgroup label="${esc(label)}">${options(items)}</optgroup>`;
}

function showFrozenChanges(output, changes, counts) {
  const grades = new Set(["New grade", "Grade withdrawn", "Winner reversed"]);
  const gradeCount = changes.filter(({ change }) => grades.has(change)).length;
  const choices = [["", "All changes"]];
  if (gradeCount) choices.push(["grades", "All grade changes · " + gradeCount]);
  for (const [kind, n] of counts) choices.push([kind, kind + " · " + n]);
  const additions = gradeDetailOptions(
    changes,
    "New grade",
    "Earlier evidence for new grades",
  );
  const withdrawals = gradeDetailOptions(
    changes,
    "Grade withdrawn",
    "Reasons for withdrawal",
  );

  output.innerHTML = `<p>Totals above cover the full comparison. Search either review by team code, event ID, weekly status, outcome or reason. Type “Event” followed by a space and the ID for an exact match.</p>
    <div class="startFilters">
      <label>Search frozen changes<input type="search" id="panelQuery" maxlength="120"></label>
      <label>Change type<select id="panelFilter">${options(choices)}${additions}${withdrawals}</select></label>
      <button type="button" id="clearPanel">Clear comparison filters</button>
    </div>
    <p id="panelCount" role="status"></p><div id="panelTable"></div>`;
  const query = $("panelQuery"),
    filter = $("panelFilter");
  function show() {
    const q = query.value.trim().toLowerCase();
    const exactId = exactEventId(q);
    const rows = changes.filter(({ id, change, a, b, detail }) => {
      if (
        filter.value === "grades"
          ? !grades.has(change)
          : filter.value && filter.value !== change && filter.value !== detail
      )
        return false;
      if (!q) return true;
      if (exactId) return id.toLowerCase() === exactId;
      // Search literal fields only. Neither HTML nor raw scores are search keys.
      return (
        id.toLowerCase().includes(q) ||
        change.toLowerCase().includes(q) ||
        detail.toLowerCase().includes(q) ||
        [a, b].some(({ row, event, outcome }) =>
          [
            row.away,
            row.home,
            row.reason,
            row.status,
            row.archive,
            weeklyStatus(row, event),
            outcome,
            event?.away,
            event?.home,
          ].some((value) => value?.toLowerCase().includes(q)),
        )
      );
    });
    $("panelCount").textContent =
      rows.length + " of " + changes.length + " changed games shown";
    $("panelTable").innerHTML = rows.length
      ? table(
          ["Frozen matchup", "Change", "Earlier status", "Current status"],
          rows.map(({ id, change, a, b, detail, direction }) => [
            schedulePair(b.row.away, b.row.home) +
              "<br>" +
              exactKickoff(b.row.time) +
              "<br>Event " +
              esc(id) +
              gapButton(id) +
              earlyButton(id) +
              scheduleButton(b.row),
            change,
            disposition(a, change === "New grade" && detail),
            disposition(b, change === "Grade withdrawn" && detail, direction) +
              gradeButton(b.row),
          ]),
          "Changes to frozen football games",
        )
      : "<p>No changed games match these filters.</p>";
  }
  query.addEventListener("input", show);
  filter.addEventListener("change", show);
  $("clearPanel").addEventListener("click", () => {
    query.value = filter.value = "";
    show();
    query.focus();
  });
  show();
}

async function compareReview(input) {
  const frozen = input.id === "priorPanel";
  const file = input.files[0];
  const status = $(frozen ? "panelStatus" : "changeStatus"),
    output = $(frozen ? "panelRows" : "scheduleComparison");
  output.replaceChildren();
  if (!file) {
    status.textContent = "Choose an earlier review.";
    return;
  }
  input.disabled = true;
  status.textContent = "Checking earlier review…";
  try {
    if (file.size > 8 * 1024 * 1024) throw Error();
    // Read the single JSON line as plain text. Never parse the HTML into a document.
    const match = (await file.text()).match(/^<script>const data=(.+);$/m);
    if (!input.isConnected) return;
    if (!match) throw Error();
    const prior = JSON.parse(match[1]);
    const built = reviewTime(prior.built);
    const earlier = prior.leagues[league];
    if (built >= reviewTime(data.built) || earlier.season !== d.season)
      throw Error();
    if (frozen) return compareFrozen(earlier, prior.built, status, output);
    compareSchedule(earlier, prior.built, status, output);
  } catch {
    output.replaceChildren();
    status.textContent = frozen
      ? "Cannot compare. Choose an earlier review with this feature and the same frozen games (up to 8 MiB)."
      : "Cannot compare. Choose an earlier, compatible private HTML review for the same season (up to 8 MiB).";
  } finally {
    input.disabled = false;
    input.value = "";
  }
}
