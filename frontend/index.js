const BASE_URL = 'http://localhost:8080';

const state = {
  gameId: null,
  goalUrl: null,
  currentTopic: null,
  stepCount: 0,
  lastGame: null,
};

// ── Screens ───────────────────────────────────────────────────────────────────
function showScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function extractTopic(raw) {
  if (raw.includes('wikipedia.org/wiki/')) return raw.split('wikipedia.org/wiki/').pop();
  return raw.trim().replace(/^\/+|\/+$/g, '');
}

function topicLabel(url) {
  return url.split('/wiki/').pop().replace(/_/g, ' ');
}

function formatDate(iso) {
  return new Date(iso).toLocaleString('en-GB', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
}

// ── Loading ───────────────────────────────────────────────────────────────────
function showLoading() {
  document.getElementById('links-container').innerHTML = `
    <div class="spinner-wrap">
      <div class="spinner"></div>
      <span>Loading Wikipedia links…</span>
    </div>`;
}

// ── Link buttons ──────────────────────────────────────────────────────────────
function renderLinks(links) {
  const container = document.getElementById('links-container');
  if (!links.length) {
    container.innerHTML = '<p style="color:var(--muted);padding:1rem 0;">No links found on this page.</p>';
    return;
  }
  const grid = document.createElement('div');
  grid.className = 'links-grid';
  links.forEach(link => {
    const btn = document.createElement('button');
    btn.className = 'link-btn';
    btn.textContent = link.page_name;
    btn.title = link.link;
    btn.addEventListener('click', () => handleLinkClick(link));
    grid.appendChild(btn);
  });
  container.innerHTML = '';
  container.appendChild(grid);
}

// ── Graph ─────────────────────────────────────────────────────────────────────
function buildGraphData(game) {
  const nodes = [];
  const edges = [];

  nodes.push({
    id: 0,
    label: topicLabel(game.starting_url),
    color: { background: '#3b82f6', border: '#2563eb', highlight: { background: '#2563eb', border: '#1d4ed8' } },
    font: { color: '#fff', size: 13 },
  });

  game.steps.forEach((step, i) => {
    const isGoal = step.link === game.goal_url;
    nodes.push({
      id: i + 1,
      label: step.page_name,
      color: isGoal
        ? { background: '#22c55e', border: '#16a34a', highlight: { background: '#16a34a', border: '#15803d' } }
        : { background: '#1e293b', border: '#475569', highlight: { background: '#273548', border: '#64748b' } },
      font: { color: isGoal ? '#fff' : '#f1f5f9', size: 13 },
    });
    edges.push({ from: i, to: i + 1, arrows: 'to' });
  });

  if (!game.complete) {
    const goalId = game.steps.length + 1;
    nodes.push({
      id: goalId,
      label: topicLabel(game.goal_url) + '\n(not reached)',
      color: { background: '#1c1917', border: '#57534e', highlight: { background: '#292524', border: '#78716c' } },
      font: { color: '#78716c', size: 13 },
      shapeProperties: { borderDashes: [6, 3] },
    });
    edges.push({
      from: game.steps.length,
      to: goalId,
      arrows: 'to',
      dashes: true,
      color: { color: '#475569', opacity: 0.4 },
    });
  }

  return {
    nodes: new vis.DataSet(nodes),
    edges: new vis.DataSet(edges),
  };
}

function renderGraph(containerId, game) {
  const container = document.getElementById(containerId);
  const { nodes, edges } = buildGraphData(game);
  new vis.Network(container, { nodes, edges }, {
    layout: {
      hierarchical: { direction: 'LR', sortMethod: 'directed', nodeSpacing: 160, levelSeparation: 200 },
    },
    nodes: { shape: 'box', borderWidth: 1, borderWidthSelected: 2, margin: 10 },
    edges: {
      color: { color: '#475569', highlight: '#94a3b8' },
      arrows: { to: { enabled: true, scaleFactor: 0.7 } },
      smooth: { type: 'cubicBezier', forceDirection: 'horizontal' },
      width: 2,
    },
    physics: { enabled: false },
    interaction: { dragNodes: false, zoomView: true, tooltipDelay: 200 },
  });
}

// ── API ───────────────────────────────────────────────────────────────────────
async function scrape(topic) {
  const res = await axios.get(`${BASE_URL}/backend/scrape-page`, { params: { topic } });
  return res.data;
}

async function startGame(startingUrl, goalUrl) {
  const res = await axios.post(`${BASE_URL}/backend/start-game`, null, {
    params: { starting_url: startingUrl, goal_url: goalUrl },
  });
  return res.data;
}

async function advanceGame(gameId, nextLink) {
  const res = await axios.patch(`${BASE_URL}/backend/advance-game`, null, {
    params: { game_id: gameId, next_link: nextLink },
  });
  return res.data;
}

async function fetchGames() {
  const res = await axios.get(`${BASE_URL}/backend/games`);
  return res.data;
}

async function fetchGame(gameId) {
  const res = await axios.get(`${BASE_URL}/backend/games/${gameId}`);
  return res.data;
}

// ── Start Screen ──────────────────────────────────────────────────────────────
document.getElementById('start-btn').addEventListener('click', async () => {
  const rawStart = document.getElementById('starting-topic').value.trim();
  const rawGoal = document.getElementById('goal-topic').value.trim();
  const errEl = document.getElementById('start-error');

  if (!rawStart || !rawGoal) {
    errEl.textContent = 'Please fill in both fields.';
    errEl.style.display = 'block';
    return;
  }
  errEl.style.display = 'none';

  const startTopic = extractTopic(rawStart);
  const goalTopic = extractTopic(rawGoal);

  const btn = document.getElementById('start-btn');
  btn.disabled = true;
  btn.textContent = 'Starting…';

  try {
    const game = await startGame(`/wiki/${startTopic}`, `/wiki/${goalTopic}`);
    state.gameId = game.id;
    state.goalUrl = `/wiki/${goalTopic}`;
    state.currentTopic = startTopic;
    state.stepCount = 0;

    document.getElementById('step-count').textContent = '0';
    document.getElementById('current-display').textContent = startTopic.replace(/_/g, ' ');
    document.getElementById('goal-display').textContent = topicLabel(state.goalUrl);

    showScreen('game-screen');
    showLoading();

    const links = await scrape(startTopic);
    renderLinks(links);
  } catch {
    errEl.textContent = 'Failed to start the game. Is the backend running?';
    errEl.style.display = 'block';
  } finally {
    btn.disabled = false;
    btn.textContent = 'Start Game';
  }
});

document.getElementById('history-nav-btn').addEventListener('click', () => openHistory());

// ── Game Screen ───────────────────────────────────────────────────────────────
async function handleLinkClick(link) {
  document.querySelectorAll('.link-btn').forEach(b => b.disabled = true);

  try {
    const game = await advanceGame(state.gameId, link.link);
    state.stepCount = game.step_count;
    document.getElementById('step-count').textContent = game.step_count;

    if (game.complete) {
      state.lastGame = game;
      document.getElementById('final-steps').textContent = game.step_count;
      showScreen('win-screen');
      renderGraph('win-graph', game);
      return;
    }

    showLoading();
    const topic = link.link.split('/wiki/').pop();
    state.currentTopic = topic;
    document.getElementById('current-display').textContent = link.page_name;
    const links = await scrape(topic);
    renderLinks(links);
  } catch (err) {
    console.error(err);
    document.querySelectorAll('.link-btn').forEach(b => b.disabled = false);
  }
}

document.getElementById('give-up-btn').addEventListener('click', () => {
  resetState();
  showScreen('start-screen');
});

// ── Win Screen ────────────────────────────────────────────────────────────────
document.getElementById('play-again-btn').addEventListener('click', () => {
  resetState();
  showScreen('start-screen');
});

document.getElementById('win-history-btn').addEventListener('click', () => openHistory());

// ── History Screen ────────────────────────────────────────────────────────────
async function openHistory() {
  document.getElementById('history-graph-card').style.display = 'none';
  document.getElementById('history-list').innerHTML = `
    <div class="spinner-wrap"><div class="spinner"></div><span>Loading…</span></div>`;
  showScreen('history-screen');

  try {
    const games = await fetchGames();
    renderHistoryList(games);
  } catch {
    document.getElementById('history-list').innerHTML =
      '<div class="history-empty">Failed to load history.</div>';
  }
}

function renderHistoryList(games) {
  const container = document.getElementById('history-list');
  if (!games.length) {
    container.innerHTML = '<div class="history-empty">No games played yet.</div>';
    return;
  }

  container.innerHTML = '';
  games.forEach(game => {
    const row = document.createElement('div');
    row.className = 'history-row';
    row.innerHTML = `
      <div class="history-path">${topicLabel(game.starting_url)} → ${topicLabel(game.goal_url)}</div>
      <div class="history-meta">
        <span class="badge ${game.complete ? 'badge-success' : 'badge-muted'}">
          ${game.complete ? `✓ ${game.step_count} steps` : `✗ ${game.step_count} steps`}
        </span>
        <span class="history-date">${formatDate(game.created_at)}</span>
      </div>`;

    if (game.complete || game.step_count > 0) {
      row.addEventListener('click', () => openHistoryGraph(game.id, row));
    }

    container.appendChild(row);
  });
}

async function openHistoryGraph(gameId, rowEl) {
  document.querySelectorAll('.history-row').forEach(r => r.classList.remove('selected'));
  rowEl.classList.add('selected');

  const card = document.getElementById('history-graph-card');
  card.style.display = 'block';
  document.getElementById('history-graph').innerHTML = `
    <div class="spinner-wrap"><div class="spinner"></div><span>Loading graph…</span></div>`;

  try {
    const game = await fetchGame(gameId);
    document.getElementById('history-graph-title').textContent =
      `Knowledge Graph — ${topicLabel(game.starting_url)} → ${topicLabel(game.goal_url)}`;
    document.getElementById('history-graph').innerHTML = '';
    renderGraph('history-graph', game);
    card.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  } catch {
    document.getElementById('history-graph').innerHTML =
      '<div class="spinner-wrap">Failed to load graph.</div>';
  }
}

document.getElementById('history-back-btn').addEventListener('click', () => showScreen('start-screen'));

// ── Reset ─────────────────────────────────────────────────────────────────────
function resetState() {
  state.gameId = null;
  state.goalUrl = null;
  state.currentTopic = null;
  state.stepCount = 0;
  state.lastGame = null;
  document.getElementById('starting-topic').value = '';
  document.getElementById('goal-topic').value = '';
  document.getElementById('links-container').innerHTML = '';
}

['starting-topic', 'goal-topic'].forEach(id => {
  document.getElementById(id).addEventListener('keydown', e => {
    if (e.key === 'Enter') document.getElementById('start-btn').click();
  });
});
