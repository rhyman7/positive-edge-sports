// Local, user-authored research only. Imported timestamps are never trusted model evidence.
function identity(g) {
  return { away: g.away, home: g.home, start: g.time };
}
function grade(record, final) {
  if (record.chance === "") return { label: "Note only" };
  if (!record.forecastAt || !record.start) return { label: "Unverified time" };
  if (!(Date.parse(record.forecastAt) < Date.parse(record.start)))
    return { label: "After cutoff" };
  if (!final) return { label: "Awaiting result" };
  const [when, away, home, x, y] = final;
  if (
    record.away !== away ||
    record.home !== home ||
    Date.parse(record.start) !== Date.parse(when)
  )
    return { label: "Schedule changed" };
  if (x === y) return { label: "Tie excluded" };
  const p = Number(record.chance) / 100;
  if (!Number.isFinite(p) || p < 0 || p > 1)
    return { label: "Invalid estimate" };
  return { label: x + "–" + y, score: (p - Number(y > x)) ** 2 };
}

function notebookVerdict(game, record) {
  const verdict = grade(record, d.outcomes[game]);
  if (verdict.label !== "Awaiting result" || !football || !d.notebookChecks)
    return verdict;
  const check = d.notebookChecks[game];
  if (!check) return { label: "No weekly listing" };
  const { time, pair, reason, archive, updated, overdue } = check;
  const differences = [];
  if (time && Date.parse(record.start) !== Date.parse(time))
    differences.push("Weekly start · " + stamp(time));
  if (pair && (record.away !== pair[0] || record.home !== pair[1]))
    differences.push("Weekly teams or order differ");
  if (differences.length)
    return { label: "Schedule changed", detail: differences.join(" · ") };
  return {
    label: reason,
    detail:
      "Weekly update · " +
      stamp(updated) +
      (overdue ? " · Score missing after 6+ hours" : "") +
      (archive === reason ? "" : " · Archive · " + archive),
  };
}

function filterNotebook() {
  const filter = $("bookFilter").value;
  const rows = document.querySelectorAll("#bookRows tbody tr");
  let visible = 0;
  for (const row of rows) {
    row.hidden =
      !!filter && row.querySelector("details").dataset.verdict !== filter;
    if (!row.hidden) visible++;
  }
  $("bookCount").textContent = visible + " of " + rows.length + " entries";
}

function notebook() {
  const counts = new Map();
  const prefix = league + "/" + d.season + "/";
  const rows = [],
    scores = [];
  for (const [id, r] of Object.entries(notes)) {
    if (!id.startsWith(prefix)) continue;
    const game = id.slice(prefix.length);
    const verdict = notebookVerdict(game, r);
    const status = Number.isFinite(verdict.score) ? "Graded" : verdict.label;
    counts.set(status, (counts.get(status) || 0) + 1);
    if (Number.isFinite(verdict.score)) scores.push(verdict.score);
    const info = r.home ? r : d.games.find((g) => g.id === game);
    const match = info ? esc(info.away) + " vs " + esc(info.home) : esc(game);
    rows.push([
      `<details data-verdict="${esc(status)}"><summary>${match}</summary><p class="plain">${esc(r.note || "No note")}</p>
      <p>${r.forecastAt && r.chance !== "" ? "Estimate saved " + stamp(r.forecastAt) : "No dated estimate"}</p>
      ${r.start ? `<p>Saved start · ${stamp(r.start)}</p>` : ""}
      <button data-remove="${esc(id)}">Remove entry</button></details>`,
      r.chance === "" ? "—" : esc(r.chance) + "%",
      esc(verdict.label) +
        (verdict.detail
          ? `<br><span class="bookDetail">${esc(verdict.detail)}</span>`
          : ""),
      val(verdict.score, 4),
    ]);
  }
  return `<article class="record"><small>PERSONAL RESEARCH · ${league.toUpperCase()}</small>
    <h2>${rows.length} saved · ${scores.length} graded</h2>
    <p>${scores.length ? "Mean Brier score " + val(scores.reduce((x, y) => x + y, 0) / scores.length, 4) + ". Lower is better. A constant 50% forecast scores 0.2500." : "Enter a probability before the scheduled start. A later snapshot with a matching final can score it."}</p>
    ${
      rows.length
        ? `<p>Results as of ${stamp(data.built)}. Filtering this table leaves the overall score unchanged.${football ? " A recorded archive score alone cannot verify a final." : ""}</p>
    <label>Filter saved entries by result<select id="bookFilter">${options([["", "All results"], ...Array.from(counts, ([k, n]) => [k, k + " (" + n + ")"])])}</select></label>
    <p role="status" id="bookCount">${rows.length} of ${rows.length} entries</p>
    <div id="bookRows">${table(["Matchup and note", "Second team wins", "Result", "Brier"], rows, "Saved research entries")}</div>`
        : ""
    }
    <p>Results follow team order. Estimates are self-reported. Ties, changed schedules and unverified entries stay outside scoring. A missing result can also mean the final is outside this snapshot’s coverage.</p>
    <details><summary>Move notes to another snapshot</summary>
    <p>Export all leagues before switching files, then import the backup in the newer notebook. Existing entries are kept. You can review differences after import. Matching entries can have different edit times. The backup includes personal notes, team names and estimates. Keep it private. Saved lab filters stay on this device.</p>
    <button id="exportBook">Export notebook</button>
    <label>Import notebook<input id="importBook" type="file" accept=".json,application/json"></label>
    </details><p role="status" id="bookStatus" tabindex="-1"></p><div id="importReview"></div></article>${board()}`;
}

function exportBook() {
  const entries = Object.entries(notes).filter(
    ([k]) => !k.startsWith("query-"),
  );
  const a = document.createElement("a");
  const url = URL.createObjectURL(
    new Blob([JSON.stringify({ format: "pes-notes-1", entries })], {
      type: "application/json",
    }),
  );
  a.download = "Positive-Edge-Notebook.json";
  a.href = url;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}

function readBook(raw) {
  const doc = JSON.parse(raw);
  if (
    doc?.format !== "pes-notes-1" ||
    !Array.isArray(doc.entries) ||
    doc.entries.length > 5000
  )
    throw Error();
  const batch = new Map();
  const textOk = (s, n) => typeof s === "string" && s.length <= n;
  const timestamp = (s) => textOk(s, 40) && Number.isFinite(Date.parse(s));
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
  return batch;
}

// Compare research content, ignoring the last edit clock and formatting.
function bookDifferences(saved, incoming) {
  const changes = [];
  function compare(label, a, b) {
    if (a !== b) changes.push([label, a, b]);
  }
  const instant = (s) =>
    s && Number.isFinite(Date.parse(s)) ? new Date(s).toISOString() : null;
  const chance = (r) =>
    r.chance === "" ? "No estimate" : Number(r.chance) + "%";
  const estimateTime = (r) => (r.chance === "" ? null : instant(r.forecastAt));
  compare("First team", saved.away, incoming.away);
  compare("Second team", saved.home, incoming.home);
  compare("Scheduled start", instant(saved.start), instant(incoming.start));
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
  const file = input.files[0];
  if (!file) return;
  input.disabled = true;
  $("importReview").replaceChildren();
  $("bookStatus").textContent = "Checking backup…";
  let batch;
  try {
    if (file.size > 10 * 1024 * 1024) throw Error();
    batch = readBook(await file.text());
  } catch {
    if (input.isConnected)
      $("bookStatus").textContent =
        "Could not read this backup. Use a valid notebook JSON file of 10 MB or less.";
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
