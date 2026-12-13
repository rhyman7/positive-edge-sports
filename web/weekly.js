// Local comparison only. No imported content becomes a source for grading.
function weeklyPanel() {
  return `<details id="weeklyChanges"><summary>Compare weekly schedules and results</summary>
    <p>Select an earlier private review with this feature for the same season. Only ${league.toUpperCase()} weekly listings are compared. Board-only games are outside this check. Score changes are checked only when both files mark the result verified.</p>
    <label>Earlier review (HTML)<input type="file" id="priorReview" accept=".html,text/html"></label>
    <p id="changeStatus" role="status">Files stay on this device. Changes are for review only and do not affect grades.</p>
    <div id="changeRows"></div></details>`;
}

function reviewTime(value) {
  if (
    typeof value !== "string" ||
    !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{6})?\+00:00$/.test(value) ||
    !Number.isFinite(Date.parse(value)) ||
    new Date(value).toISOString().slice(0, 19) !== value.slice(0, 19)
  )
    throw Error();
  return Date.parse(value);
}

function weeklyMap(snapshot, sport, built) {
  const rows = snapshot.weeklyV1;
  if (!Array.isArray(rows) || !rows.length || rows.length > 5000) throw Error();
  const games = new Map();
  let finals = 0,
    verified = 0;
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
    if (result !== null) {
      if (kickoff === null || kickoff >= built) throw Error();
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
    games.set(id, { week, away, home, start, result });
  }
  if (
    snapshot.audit.weeklyCount !== games.size ||
    snapshot.evaluation.finals !== finals ||
    snapshot.audit.verified !== verified
  )
    throw Error();
  return games;
}

function weeklyDiff(before, after) {
  const changes = [];
  for (const id of new Set([...before.keys(), ...after.keys()])) {
    const a = before.get(id),
      b = after.get(id);
    const reasons = [];
    if (!a) reasons.push("New listing");
    else if (!b) reasons.push("Listing missing");
    else {
      const sameTeams = a.away === b.away && a.home === b.home;
      if (!sameTeams) reasons.push("Team order or identity changed");
      if (a.week !== b.week) reasons.push("Week changed");
      if (a.start !== b.start) reasons.push("Kickoff changed");
      if (a.result !== null && b.result === null)
        reasons.push("Score withdrawn");
      else if (Array.isArray(a.result) && b.result === "unverified")
        reasons.push("Verification lost");
      else if (!Array.isArray(a.result) && Array.isArray(b.result))
        reasons.push("Newly verified");
      else if (a.result === null && b.result === "unverified")
        reasons.push("Unverified score added");
      else if (
        sameTeams &&
        Array.isArray(a.result) &&
        Array.isArray(b.result) &&
        (a.result[0] !== b.result[0] || a.result[1] !== b.result[1])
      )
        reasons.push("Verified score changed");
    }
    if (reasons.length) changes.push([id, reasons.join(" · "), a, b]);
  }
  return changes;
}

function weeklyCell(game) {
  if (!game) return "No listing";
  const result =
    game.result === null
      ? "No score"
      : game.result === "unverified"
        ? "Unverified"
        : "Verified";
  return `Week ${game.week} · ${esc(game.away || "?")} vs ${esc(game.home || "?")}<br>${game.start ? stamp(game.start) : "Time pending"}<br>${result}`;
}

async function compareWeekly(input) {
  const file = input.files[0];
  const status = $("changeStatus"),
    output = $("changeRows");
  output.replaceChildren();
  if (!file) {
    status.textContent = "Choose an earlier review.";
    return;
  }
  input.disabled = true;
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
    const before = weeklyMap(earlier, league, built);
    const after = weeklyMap(d, league, Date.parse(data.built));
    const changes = weeklyDiff(before, after);
    status.textContent = `Compared with ${stamp(prior.built)} · ${before.size} earlier listings, ${after.size} now. ${changes.length} changed events. Missing listings do not confirm cancellations. The earlier file is user supplied.`;
    if (changes.length)
      output.innerHTML = table(
        ["Event ID", "Change", "Earlier", "Current"],
        changes.map(([id, why, a, b]) => [
          esc(id),
          why,
          weeklyCell(a),
          weeklyCell(b),
        ]),
      );
  } catch {
    status.textContent =
      "Cannot compare. Choose an earlier, compatible private HTML review for the same season (up to 8 MiB).";
  } finally {
    input.disabled = false;
    input.value = "";
  }
}
