const $ = id => document.getElementById(id);
const {games, teams} = archive;
const rounds = {
  NFL: ['Wild card','Divisional','Conference championships','Super Bowl LIX'],
  CFB: ['First round','Quarterfinals','Semifinals','National championship']
};
const labels = {Odds:'Probability lab',Board:'Matchup center', Teams:'Team statistics', Saved:'Saved matchups', Health:'Data health'};
const dateLabel = date => new Date(date+'T12:00Z').toLocaleDateString('en-US',
  {timeZone:'UTC',month:'short',day:'numeric',year:'numeric'});
const stage = g => rounds[g.league][g.round-1];
const team = t => teams[t].name;
const signed = n => (n>0?'+':'')+n.toFixed(1);
const key = 'pes.playoffs.v1';
let saved = {}, persistent = true, page = 'Board', league = 'NFL', selected = 'NFL13';
let sortBy = 'margin', ascending = false;
try {
  const raw = JSON.parse(localStorage.getItem(key) || '{}');
  for (const g of games) if (typeof raw[g.id] === 'string') saved[g.id] = raw[g.id].slice(0,1200);
} catch { persistent = false; }

function stats(t, before='9999') {
  const log = games.filter(g => g.date < before && [g.a,g.b].includes(t)).map(g => {
    const left = g.a === t;
    return {date:g.date, opponent:left?g.b:g.a, scored:left?g.pa:g.pb, allowed:left?g.pb:g.pa};
  });
  const n = log.length;
  const avg = f => n ? log.reduce((sum,g)=>sum+f(g),0)/n : null;
  return {log,n,scored:avg(g=>g.scored),allowed:avg(g=>g.allowed),margin:avg(g=>g.scored-g.allowed)};
}

function comparison(a,b) {
  if (!a.n || !b.n) return '<p class="notice">Insufficient history. Both teams need an earlier game in this playoff bracket for a comparison.</p>';
  const metrics = [['scored','Points scored','Higher'],['allowed','Points allowed','Lower']];
  const bars = metrics.map(([k,label])=>`
    <div class="metric"><b>${a[k].toFixed(1)}</b><span>${label}</span><b>${b[k].toFixed(1)}</b></div>
    <div class="tracks" aria-hidden="true"><i style="width:${100*a[k]/60}%"></i><i style="width:${100*b[k]/60}%"></i></div>`).join('');
  return bars+`<div class="metric"><b>${signed(a.margin)}</b>Scoring margin<b>${signed(b.margin)}</b></div>
    <p>Bars run from 0 to 60 points per game. Margin equals points scored minus points allowed.</p>`;
}

function detail(g) {
  const a = stats(g.a,g.date), b = stats(g.b,g.date);
  const insight = (k,lower,verb) => {
    const diff = a[k]-b[k];
    if (Math.abs(diff)<0.00001) return 'Both teams '+verb.replace(' more','').replace(' fewer','')+' at the same rate.';
    return team((lower?diff<0:diff>0)?g.a:g.b)+' '+verb.split(' ')[0]+' '+Math.abs(diff).toFixed(1)+' '+verb.split(' ')[1]+' points per game.';
  };
  function log(t,s) {
    return `<div><strong>${team(t)}</strong>${s.log.map(r=>`<p>${dateLabel(r.date)} · vs ${team(r.opponent)} <b>${r.scored}–${r.allowed}</b></p>`).join('')||'<p>No earlier games in this bracket.</p>'}</div>`;
  }
  return `<article id="match" tabindex="-1">
    <div class="row"><small>${stage(g)} · ${dateLabel(g.date)}</small>
    <button id="save" aria-pressed="${g.id in saved}">${g.id in saved?'★ Saved':'☆ Save'}</button></div>
    <div id="feedback" role="status"></div>
    <div class="versus">${[g.a,g.b].map((t,i)=>`<div><strong>${team(t)}</strong><p>${[a,b][i].n} prior playoff game${[a,b][i].n===1?"":"s"}</p></div>`).join('<em>vs</em>')}</div>
    <section><h2>Before kickoff</h2>${comparison(a,b)}</section>
    <section><h2>What stands out</h2>
    ${a.n && b.n?`<div class="finding">${insight('scored',false,'scored more')} ${insight('allowed',true,'allowed fewer')}</div>`:''}
    <p>Small sample. Only earlier games in the 2024 postseason count. Opponent strength, byes and overtime can distort averages. No adjustments or win probabilities.</p></section>
    <details><summary>Earlier game logs</summary>${log(g.a,a)}${log(g.b,b)}</details>
    <details><summary>Reveal final score</summary><h3>${team(g.a)} ${g.pa} &nbsp; · &nbsp; ${team(g.b)} ${g.pb}${g.id==='CFB06'?' (2OT)':''}</h3></details>
    <details ${g.id in saved?'open':''}><summary>Research notes</summary>
    <textarea id="note" maxlength="1200" aria-label="Research notes" placeholder="What would you investigate next?"></textarea>
    <button id="write">Save note</button>
    <p>Stored only in this browser. Removing a saved matchup deletes its note.</p></details>
    <p>${source()} · Verified Dec 13, 2026 · <button data-page="Health">Data limits ↗</button></p>
  </article>`;
}

function source() {
  return league==='NFL' ? '<a href="https://static.www.nfl.com/league/apps/league-site/media-guides/2025/GB.pdf#page=308">NFL playoff records</a>' :
    '<a href="https://collegefootballplayoff.com/sports/2019/5/22/history">CFP results</a>';
}

function standings(list) {
  const cols = {name:'Team',n:'Games',scored:'Scored',allowed:'Allowed',margin:'Margin'};
  const rows = Object.keys(teams).filter(t=>teams[t].league===league).map(t=>({name:team(t),...stats(t)}));
  rows.sort((a,b)=>(ascending?1:-1)*(sortBy==='name'?a.name.localeCompare(b.name):a[sortBy]-b[sortBy]));
  return `<article><h2>Full postseason · includes finals</h2>
    <p>${list.length} games · ${source()} · Points per game, including overtime. Select a column to sort. Teams played different schedules. Small samples limit comparisons.</p>
    <div class="scroll"><table><thead><tr>${Object.entries(cols).map(([k,v])=>`<th aria-sort="${sortBy===k?(ascending?'ascending':'descending'):'none'}"><button data-sort="${k}">${v} ${sortBy===k?(ascending?'↑':'↓'):''}</button></th>`).join('')}</tr></thead>
    <tbody>${rows.map(r=>`<tr><th>${r.name}</th><td>${r.n}</td><td>${r.scored.toFixed(1)}</td><td>${r.allowed.toFixed(1)}</td><td>${signed(r.margin)}</td></tr>`).join('')}</tbody></table></div></article>`;
}

function render(reset=false) {
  $('heading').textContent = labels[page];
  for(const b of document.querySelectorAll('nav button, .switch button'))
    b.setAttribute('aria-pressed', String(b.dataset.page===page || b.dataset.league===league));
  const list = games.filter(g=>g.league===league).reverse();
  $('filters').hidden = ['Teams','Health','Odds'].includes(page);
  if(reset) {
    $('query').value='';
    $('day').innerHTML='<option value="">All dates</option>'+[...new Set(list.map(g=>g.date))]
      .map(d=>`<option value="${d}">${dateLabel(d)}</option>`).join('');
  }
  $('leagues').hidden=page==='Odds';
  if(page==='Odds'){ $('view').innerHTML=probabilityLab(); priceUpdate(); return; }
  if(page==='Teams') return $('view').innerHTML=standings(list);
  if(page==='Health') return $('view').innerHTML=`<article><small>HISTORICAL · V1</small>
    <h2>${league} · ${list.length} of ${list.length===13?13:11} playoff results</h2>
    <p>${source()} · Manually checked ${dateLabel(archive.verified)}. Dates use Eastern time. Fixed archive with no automatic refresh.</p>
    <h3>Checks at build time</h3><p>Team identity, duplicate games, score ranges, round counts, chronology and winner progression. These checks cannot detect every transcription error.</p>
    <h3>Unavailable</h3><p>Live schedules, injuries, weather, efficiency, prices and projections are outside this archive. No model performance has been certified.</p></article>`;
  const q = $('query').value.trim().toLowerCase();
  const shown = list.filter(g=>(page!=='Saved'||g.id in saved) && (!$('day').value||g.date===$('day').value)
    && [g.a,g.b].some(t=>(team(t)+' '+t).toLowerCase().includes(q)));
  if(!shown.length) return $('view').innerHTML=`<article><h2>No ${page==='Saved'?'saved ':''}${league} matchups here</h2>
    <p>Try another league or date. Use Save on any matchup to keep it here.</p><button data-page="Board">Show all ${league} games</button></article>`;
  const g = shown.find(r=>r.id===selected)||shown[0];
  selected = g.id;
  $('view').innerHTML=`<div class="grid"><aside><div class="row"><h2>${league} playoffs</h2><small>${shown.length} GAME${shown.length===1?"":"S"}</small></div>
    <div class="list">${shown.map(r=>`<button data-game="${r.id}" aria-pressed="${r.id===selected}">
    <span>${dateLabel(r.date)} · ${stage(r)}</span><strong>${team(r.a)} <i>vs</i> ${team(r.b)}</strong></button>`).join('')}</div></aside>
    ${detail(g)}</div>`;
  $('note').value=saved[selected]||'';
  if(!persistent) $('feedback').textContent='Session only. Browser storage unavailable.';
}

function persist() {
  try { localStorage.setItem(key,JSON.stringify(saved)); }
  catch { persistent=false; }
}
document.addEventListener('click',e=>{
  const button=e.target.closest('button');
  if(!button) return;
  const d=button.dataset;
  if(d.page || d.league) {
    page=d.page||page;
    league=d.league||league;
    render(true);
    window.scrollTo(0,0);
  } else if(d.game) {
    const offset=document.querySelector(".list").scrollTop;
    selected=d.game;
    render();
    document.querySelector(".list").scrollTop=offset;
    $('match').focus({preventScroll:true});
    if(innerWidth<=800) $('match').scrollIntoView();
  } else if(d.sort) {
    ascending=d.sort===sortBy?!ascending:['allowed','name'].includes(d.sort);
    sortBy=d.sort;
    render();
    document.querySelector('[data-sort="'+sortBy+'"]').focus();
  } else if(button.id==='save'||button.id==='write') {
    if(button.id==='save' && selected in saved) {
      if((saved[selected]||$('note').value) && !confirm('Remove this matchup and its note?')) return;
      delete saved[selected];
      persist();
      render();
    } else {
      saved[selected]=$('note').value;
      persist();
      $('save').textContent='★ Saved';
      $('save').setAttribute('aria-pressed','true');
      $('feedback').textContent=persistent?'Saved in this browser.':'Session only. Browser storage unavailable.';
    }
  }
});
$('query').oninput=()=>render();
$('day').onchange=()=>render();
render(true);
