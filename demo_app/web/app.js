/* app.js — VibeSafe Dashboard Interactive Logic */

// ── Tab Switching ─────────────────────────────────────────────────
function showTab(tabId) {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(p => p.classList.remove('active'));
    document.getElementById(`tab-${tabId}`).classList.add('active');
    document.getElementById(`panel-${tabId}`).classList.add('active');
}

// ── Skill highlighting ───────────────────────────────────────────
function highlightSkill(el) {
    document.querySelectorAll('.skill-branch').forEach(b => b.classList.remove('active'));
    el.classList.add('active');
}

// ── Checklist Progress ──────────────────────────────────────────
function updateProgress() {
    const checks = document.querySelectorAll('.check-item input[type="checkbox"]');
    const total = checks.length;
    const done = [...checks].filter(c => c.checked).length;
    const pct = Math.round((done / total) * 100);

    document.getElementById('status-fill').style.width = pct + '%';

    let msg = `${done} / ${total} checks completed`;
    if (done === total) msg = `✅ All ${total} checks passed — Ready to Ship!`;
    else if (pct >= 75) msg = `⚠️ ${done} / ${total} — Almost there, don't cut corners`;
    else if (pct >= 50) msg = `🔬 ${done} / ${total} — Good progress, keep going`;

    document.getElementById('status-text').textContent = msg;
}

document.querySelectorAll('.check-item input[type="checkbox"]')
    .forEach(c => c.addEventListener('change', updateProgress));


// ── Harness Terminal Simulation ──────────────────────────────────
const HARNESS_LINES = [
    { cls: 'head', text: '═══════════════════════════════════════════════════════════════', delay: 0 },
    { cls: 'head', text: '  VIBESAFE HARNESS — engineered/app.py (URLShortener)', delay: 80 },
    { cls: 'head', text: '  Written from: context_spec.md (before code was written)', delay: 100 },
    { cls: 'head', text: '═══════════════════════════════════════════════════════════════', delay: 120 },
    { cls: '', text: '', delay: 200 },
    { cls: '', text: 'Layer 1: Smoke Tests', delay: 280 },
    { cls: 'pass', text: '  ✓ [SMOKE   ] module imports without error', delay: 500 },
    { cls: 'pass', text: '  ✓ [SMOKE   ] URLShortener() initializes', delay: 700 },
    { cls: 'pass', text: '  ✓ [SMOKE   ] list_all() on empty DB returns []', delay: 900 },
    { cls: '', text: '', delay: 980 },
    { cls: '', text: 'Layer 2: Edge Case Tests (derived from context_spec.md)', delay: 1040 },
    { cls: 'pass', text: '  ✓ [EDGE    ] empty URL → ValueError', delay: 1250 },
    { cls: 'pass', text: '  ✓ [EDGE    ] whitespace-only URL → ValueError', delay: 1450 },
    { cls: 'pass', text: '  ✓ [EDGE    ] no scheme → ValueError', delay: 1650 },
    { cls: 'pass', text: '  ✓ [EDGE    ] URL > 2048 chars → ValueError', delay: 1850 },
    { cls: 'pass', text: '  ✓ [EDGE    ] duplicate URL shorten is idempotent', delay: 2050 },
    { cls: 'pass', text: '  ✓ [EDGE    ] resolve() unknown code → None', delay: 2250 },
    { cls: 'pass', text: '  ✓ [EDGE    ] stats() unknown code → None', delay: 2450 },
    { cls: '', text: '', delay: 2530 },
    { cls: '', text: 'Layer 3: Contract Tests (data model & type safety)', delay: 2600 },
    { cls: 'pass', text: '  ✓ [CONTRACT] shorten() returns a ShortLink', delay: 2800 },
    { cls: 'pass', text: '  ✓ [CONTRACT] ShortLink is immutable (frozen dataclass)', delay: 3000 },
    { cls: 'pass', text: '  ✓ [CONTRACT] code is 6 characters', delay: 3200 },
    { cls: 'pass', text: '  ✓ [CONTRACT] initial clicks is 0', delay: 3400 },
    { cls: 'pass', text: '  ✓ [CONTRACT] url is stored as-is', delay: 3600 },
    { cls: 'pass', text: '  ✓ [CONTRACT] id is a non-empty string', delay: 3800 },
    { cls: '', text: '', delay: 3880 },
    { cls: '', text: 'Layer 4: Acceptance Tests (Definition of Done)', delay: 3960 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] links persist across URLShortener restarts', delay: 4200 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] resolve() increments click count', delay: 4400 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] resolve() returns the original URL', delay: 4600 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] stats() does NOT increment clicks', delay: 4800 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] 20 concurrent resolves → clicks = 20 (atomic)', delay: 5100 },
    { cls: 'pass', text: '  ✓ [ACCEPT  ] concurrent resolves produce no errors', delay: 5300 },
    { cls: '', text: '', delay: 5400 },
    { cls: 'head', text: '─────────────────────────────────────────────────────────────', delay: 5500 },
    { cls: '', text: '  Result: 26/26 tests passed', delay: 5700 },
    { cls: '', text: '', delay: 5800 },
    { cls: 'result-pass', text: '  ✅  ALL TESTS PASSED — CLEARED FOR LLM JUDGE REVIEW', delay: 6000 },
    { cls: '', text: '', delay: 6100 },
    { cls: 'pass', text: '  LLM Judge: Reviewing engineered/app.py against context_spec.md...', delay: 6300 },
    { cls: 'pass', text: '  LLM Judge: CRITICAL — None found', delay: 6800 },
    { cls: 'pass', text: '  LLM Judge: MAJOR   — None found', delay: 7200 },
    { cls: 'pass', text: '  LLM Judge: MINOR   — 1 found (see report)', delay: 7600 },
    { cls: 'result-pass', text: '  ✅  LLM JUDGE: SHIP WITH MINOR FIXES', delay: 8000 },
];

let harnessRunning = false;

function runHarness() {
    if (harnessRunning) return;
    harnessRunning = true;

    const output = document.getElementById('terminal-output');
    const btn = document.getElementById('run-harness-btn');
    output.innerHTML = '';
    btn.disabled = true;
    btn.textContent = '⏳ Running...';

    HARNESS_LINES.forEach(({ cls, text, delay }) => {
        setTimeout(() => {
            const line = document.createElement('span');
            line.className = `t-line ${cls}`;
            line.textContent = text;
            output.appendChild(line);
            output.appendChild(document.createElement('br'));
            output.scrollTop = output.scrollHeight;
        }, delay);
    });

    const totalTime = HARNESS_LINES[HARNESS_LINES.length - 1].delay + 600;
    setTimeout(() => {
        btn.disabled = false;
        btn.textContent = '↺ Run Again';
        harnessRunning = false;
    }, totalTime);
}

// ── Smooth scroll for anchor links ───────────────────────────────
document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
        e.preventDefault();
        const target = document.querySelector(a.getAttribute('href'));
        if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
});

// ── Pipeline step hover animation ────────────────────────────────
document.querySelectorAll('.pipeline-step').forEach(step => {
    step.addEventListener('mouseenter', () => {
        step.querySelector('.step-num').style.opacity = '1';
    });
    step.addEventListener('mouseleave', () => {
        step.querySelector('.step-num').style.opacity = '0.4';
    });
});

// ── Fade-in on scroll ─────────────────────────────────────────────
const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
        if (e.isIntersecting) {
            e.target.style.opacity = '1';
            e.target.style.transform = 'translateY(0)';
        }
    });
}, { threshold: 0.1 });

document.querySelectorAll('.card, .pipeline-step, .judge-card, .skill-branch').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
});
