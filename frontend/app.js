const API_BASE = 'http://127.0.0.1:8090';

// DOM Elements
const qs = (sel) => document.querySelector(sel);
const qsa = (sel) => document.querySelectorAll(sel);

// State Management
let currentArticle = null;
let quizMode = 'review'; // 'review' or 'take'

// Tab Logic
qsa('.tab').forEach(btn => {
  btn.addEventListener('click', () => {
    qsa('.tab').forEach(b => b.classList.remove('active'));
    qsa('.tab-content').forEach(c => c.classList.remove('active'));
    btn.classList.add('active');
    qs(`#${btn.dataset.tab}`).classList.add('active');

    if (btn.dataset.tab === 'historyTab') {
      loadHistory();
    }
  });
});

// Modal Logic
const modal = qs('#modal');
qs('#modalClose').onclick = () => modal.classList.add('hidden');
window.onclick = (e) => { if (e.target === modal) modal.classList.add('hidden'); };

// Date Formatting
function formatDate(dateStr) {
  const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
  return new Date(dateStr).toLocaleDateString(undefined, options);
}

// Rendering Logic
function renderArticle(container, data) {
  container.innerHTML = '';

  // Header Info
  const header = document.createElement('div');
  header.className = 'card';
  header.innerHTML = `
        <div class="card-badges">
            <span class="pill">Article</span>
            ${data.created_at ? `<span class="pill">${formatDate(data.created_at)}</span>` : ''}
        </div>
        <h2>${data.title}</h2>
        <a href="${data.url}" target="_blank" class="meta-link">${data.url}</a>
        <p style="margin-top: 15px;">${data.summary || 'No summary available.'}</p>
    `;
  container.appendChild(header);

  // Entities
  if (data.key_entities && (data.key_entities.people?.length || data.key_entities.organizations?.length || data.key_entities.locations?.length)) {
    const entCard = document.createElement('div');
    entCard.className = 'card';
    entCard.innerHTML = `<h3>Key Entities</h3><div class="entity-grid"></div>`;
    const grid = entCard.querySelector('.entity-grid');

    const categories = { 'People': 'people', 'Organizations': 'organizations', 'Locations': 'locations' };
    for (const [label, key] of Object.entries(categories)) {
      if (data.key_entities[key]?.length) {
        const col = document.createElement('div');
        col.innerHTML = `<div class="small-title" style="font-weight:600; font-size: 0.8rem; color: var(--text-dim); margin-bottom: 8px;">${label}</div>`;
        data.key_entities[key].forEach(e => {
          col.innerHTML += `<span class="pill">${e}</span>`;
        });
        grid.appendChild(col);
      }
    }
    container.appendChild(entCard);
  }

  // Related Topics
  if (data.related_topics?.length) {
    const relCard = document.createElement('div');
    relCard.className = 'card';
    relCard.innerHTML = `<h3>Related Topics</h3>`;
    data.related_topics.forEach(t => {
      relCard.innerHTML += `<span class="pill">${t}</span>`;
    });
    container.appendChild(relCard);
  }

  // Sections
  if (data.sections?.length) {
    const secCard = document.createElement('div');
    secCard.className = 'card';
    secCard.innerHTML = `<h3>Article Sections</h3><div class="sections-list" style="max-height: 400px; overflow-y: auto; padding-right: 10px;"></div>`;
    const list = secCard.querySelector('.sections-list');
    data.sections.forEach(s => {
      list.innerHTML += `<div style="margin-bottom: 15px;"><strong style="color: var(--text-main);">${s.heading}</strong><div style="font-size: 0.9rem; color: var(--text-dim);">${s.content}</div></div>`;
    });
    container.appendChild(secCard);
  }

  // Quiz Section
  if (data.quiz?.length) {
    const quizCard = document.createElement('div');
    quizCard.className = 'card quiz-main-card';
    quizCard.innerHTML = `
            <div class="quiz-section-header">
                <h3>Interactive Quiz</h3>
                <div class="mode-switcher">
                    <button class="mode-btn ${quizMode === 'review' ? 'active' : ''}" id="modeReview">Review Mode</button>
                    <button class="mode-btn ${quizMode === 'take' ? 'active' : ''}" id="modeTake">Take Quiz</button>
                </div>
            </div>
            <div id="quizContainer" class="quiz-grid"></div>
            <div id="quizFooter" class="score-area hidden">
                <div class="score-badge" id="scoreValue"></div>
                <button id="submitQuiz" class="details-btn" style="margin-top: 15px; background: var(--primary);">Submit Answers</button>
            </div>
        `;
    container.appendChild(quizCard);

    const quizContainer = quizCard.querySelector('#quizContainer');
    const modeReview = quizCard.querySelector('#modeReview');
    const modeTake = quizCard.querySelector('#modeTake');

    modeReview.onclick = () => { quizMode = 'review'; renderQuiz(quizContainer, data.quiz); modeReview.classList.add('active'); modeTake.classList.remove('active'); };
    modeTake.onclick = () => { quizMode = 'take'; renderQuiz(quizContainer, data.quiz); modeTake.classList.add('active'); modeReview.classList.remove('active'); };

    renderQuiz(quizContainer, data.quiz);
  }
}

function renderQuiz(container, quiz) {
  container.innerHTML = '';
  const footer = qs('#quizFooter');

  if (quizMode === 'take') {
    footer.classList.remove('hidden');
    qs('#scoreValue').textContent = '';
    qs('#submitQuiz').classList.remove('hidden');

    quiz.forEach((q, idx) => {
      const qCard = document.createElement('div');
      qCard.className = 'quiz-card';
      qCard.innerHTML = `
                <div class="question-text">Q${idx + 1}. ${q.question} <span class="pill" style="font-size: 0.7rem;">${q.difficulty}</span></div>
                <div class="options-grid" data-idx="${idx}">
                    ${Object.entries(q.options).map(([k, v]) => `
                        <label class="option-label" data-key="${k}">
                            <input type="radio" name="q${idx}" value="${k}">
                            <span>${k}) ${v}</span>
                        </label>
                    `).join('')}
                </div>
                <div class="feedback hidden" id="feedback-${idx}"></div>
            `;

      // Add selection logic
      qCard.querySelectorAll('.option-label').forEach(label => {
        label.onclick = () => {
          qCard.querySelectorAll('.option-label').forEach(l => l.classList.remove('selected'));
          label.classList.add('selected');
        };
      });

      container.appendChild(qCard);
    });

    qs('#submitQuiz').onclick = () => {
      let score = 0;
      quiz.forEach((q, idx) => {
        const selected = container.querySelector(`.options-grid[data-idx="${idx}"] .option-label.selected`);
        const feedback = container.querySelector(`#feedback-${idx}`);
        feedback.classList.remove('hidden');

        const correctLabel = container.querySelector(`.options-grid[data-idx="${idx}"] .option-label[data-key="${q.answer}"]`);
        correctLabel.classList.add('correct');

        if (selected) {
          const key = selected.dataset.key;
          if (key === q.answer) {
            score++;
            feedback.innerHTML = `<span style="color: var(--success);">✓ Correct! ${q.explanation}</span>`;
          } else {
            selected.classList.add('incorrect');
            feedback.innerHTML = `<span style="color: var(--error);">✗ Incorrect. ${q.explanation}</span>`;
          }
        } else {
          feedback.innerHTML = `<span style="color: var(--error);">No answer selected. Correct: ${q.answer}. ${q.explanation}</span>`;
        }
      });

      qs('#scoreValue').textContent = `Your Score: ${score} / ${quiz.length}`;
      qs('#submitQuiz').classList.add('hidden');
      window.scrollTo({ top: qs('#quizFooter').offsetTop - 100, behavior: 'smooth' });
    };

  } else {
    footer.classList.add('hidden');
    quiz.forEach((q, idx) => {
      const qCard = document.createElement('div');
      qCard.className = 'quiz-card';
      qCard.innerHTML = `
                <div class="question-text">Q${idx + 1}. ${q.question} <span class="pill" style="font-size: 0.7rem;">${q.difficulty}</span></div>
                <ul class="options-list">
                    ${Object.entries(q.options).map(([k, v]) => `
                        <li style="${k === q.answer ? 'border-color: var(--success); background: rgba(34,197,94,0.1);' : ''}">
                            <strong>${k})</strong> ${v}
                        </li>
                    `).join('')}
                </ul>
                <div class="feedback" style="display: block; background: rgba(255,255,255,0.05);">
                    <strong>Explanation:</strong> ${q.explanation}
                </div>
            `;
      container.appendChild(qCard);
    });
  }
}

// API Interactions
async function generateQuiz() {
  const urlInput = qs('#url');
  const url = urlInput.value.trim();
  const errorDiv = qs('#error');
  const resultDiv = qs('#result');
  const btn = qs('#generateBtn');
  const loader = btn.querySelector('.loader');
  const btnText = btn.querySelector('.btn-text');

  if (!url) {
    showError('Please enter a Wikipedia URL');
    return;
  }

  // UI Reset
  errorDiv.classList.add('hidden');
  resultDiv.innerHTML = '';
  btn.disabled = true;
  loader.classList.remove('hidden');
  btnText.textContent = 'Generating...';

  try {
    const resp = await fetch(`${API_BASE}/api/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url })
    });

    const data = await resp.json();
    if (!resp.ok) {
      throw new Error(data.detail || 'Failed to generate quiz');
    }

    currentArticle = data;
    renderArticle(resultDiv, data);

    // Scroll to results
    resultDiv.scrollIntoView({ behavior: 'smooth' });

  } catch (e) {
    showError(e.message);
  } finally {
    btn.disabled = false;
    loader.classList.add('hidden');
    btnText.textContent = 'Generate Quiz';
  }
}

function showError(msg) {
  const errorDiv = qs('#error');
  errorDiv.textContent = msg;
  errorDiv.classList.remove('hidden');
}

async function loadHistory() {
  const tbody = qs('#historyTable tbody');
  tbody.innerHTML = '<tr><td colspan="4">Loading history...</td></tr>';

  try {
    const resp = await fetch(`${API_BASE}/api/history`);
    const data = await resp.json();

    if (!resp.ok) throw new Error('Failed to load history');

    tbody.innerHTML = '';
    if (data.length === 0) {
      tbody.innerHTML = '<tr><td colspan="4">No quizzes generated yet.</td></tr>';
      return;
    }

    data.forEach(item => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
                <td><strong>${item.title}</strong></td>
                <td><a href="${item.url}" target="_blank" class="meta-link">${new URL(item.url).pathname}</a></td>
                <td>${formatDate(item.created_at)}</td>
                <td><button class="details-btn" data-id="${item.id}">View Details</button></td>
            `;
      tbody.appendChild(tr);
    });

    // Add details click logic
    tbody.querySelectorAll('.details-btn').forEach(btn => {
      btn.onclick = () => showArticleDetails(btn.dataset.id);
    });

  } catch (e) {
    tbody.innerHTML = `<tr><td colspan="4" style="color: var(--error);">${e.message}</td></tr>`;
  }
}

async function showArticleDetails(id) {
  try {
    const resp = await fetch(`${API_BASE}/api/history/${id}`);
    const data = await resp.json();

    if (!resp.ok) throw new Error('Failed to load details');

    const modalTitle = qs('#modalTitle');
    const modalBody = qs('#modalBody');
    modalTitle.textContent = data.title;

    // Reset mode for the modal view
    const originalMode = quizMode;
    quizMode = 'review';
    renderArticle(modalBody, data);
    quizMode = originalMode;

    modal.classList.remove('hidden');
  } catch (e) {
    alert(e.message);
  }
}

// Listeners
qs('#generateBtn').onclick = generateQuiz;
qs('#url').onkeypress = (e) => { if (e.key === 'Enter') generateQuiz(); };

// Initial load
loadHistory();
