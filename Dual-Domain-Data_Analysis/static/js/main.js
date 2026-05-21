/* ══════════════════════════════════════════════════════════
   AnalytiX Dashboard — Chart.js Interactive Charts
   ══════════════════════════════════════════════════════════ */

const C = {
  bg:      '#0d1117',
  surface: '#161b22',
  a1:      '#00d4ff',
  a2:      '#ff6b6b',
  a3:      '#ffd166',
  a4:      '#06d6a0',
  muted:   '#8b949e',
  text:    '#e6edf3',
  border:  '#30363d',
};

Chart.defaults.color          = C.muted;
Chart.defaults.font.family    = "'Space Mono', monospace";
Chart.defaults.font.size      = 11;
Chart.defaults.borderColor    = C.border;

const gridOpts = {
  color: 'rgba(48,54,61,0.8)',
  drawTicks: false,
};

/* ── Helpers ── */
function rgba(hex, a) {
  const r = parseInt(hex.slice(1,3), 16);
  const g = parseInt(hex.slice(3,5), 16);
  const b = parseInt(hex.slice(5,7), 16);
  return `rgba(${r},${g},${b},${a})`;
}

function gradientFill(ctx, color, y0, y1) {
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, rgba(color, 0.35));
  g.addColorStop(1, rgba(color, 0.01));
  return g;
}

/* ══════════════════════════════════════════════════════════
   1. TREND CHART (dual axis)
   ══════════════════════════════════════════════════════════ */
async function buildTrendChart() {
  const res  = await fetch('/api/timeseries');
  const d    = await res.json();
  const ctx  = document.getElementById('trendChart').getContext('2d');

  const h = ctx.canvas.clientHeight || 300;
  const revGrad = gradientFill(ctx, C.a1, 0, h);
  const covGrad = gradientFill(ctx, C.a2, 0, h);

  new Chart(ctx, {
    data: {
      labels: d.dates,
      datasets: [
        {
          type: 'line',
          label: 'Revenue ($M)',
          data: d.revenue,
          borderColor: C.a1,
          backgroundColor: revGrad,
          borderWidth: 2.5,
          pointRadius: 0,
          tension: 0.4,
          fill: true,
          yAxisID: 'yRev',
        },
        {
          type: 'line',
          label: 'COVID Cases (K)',
          data: d.covid,
          borderColor: C.a2,
          backgroundColor: covGrad,
          borderWidth: 2,
          borderDash: [6, 3],
          pointRadius: 0,
          tension: 0.4,
          fill: true,
          yAxisID: 'yCov',
        },
      ],
    },
    options: {
      responsive: true,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { labels: { color: C.text, boxWidth: 14, padding: 20 } },
        tooltip: {
          backgroundColor: C.surface,
          borderColor: C.border,
          borderWidth: 1,
          titleColor: C.text,
          bodyColor: C.muted,
          padding: 12,
        },
      },
      scales: {
        x: { grid: gridOpts, ticks: { maxTicksLimit: 12 } },
        yRev: {
          position: 'left',
          grid: gridOpts,
          title: { display: true, text: 'Revenue ($M)', color: C.a1 },
          ticks: { color: C.a1 },
        },
        yCov: {
          position: 'right',
          grid: { drawOnChartArea: false },
          title: { display: true, text: 'COVID Cases (K)', color: C.a2 },
          ticks: { color: C.a2 },
        },
      },
    },
  });
}

/* ══════════════════════════════════════════════════════════
   2. CATEGORY CHART (grouped bar)
   ══════════════════════════════════════════════════════════ */
async function buildCatChart() {
  const res = await fetch('/api/categories');
  const d   = await res.json();
  const ctx = document.getElementById('catChart').getContext('2d');

  const colors = [C.a1, C.a2, C.a4];

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: d.categories,
      datasets: d.series.map((s, i) => ({
        label: s.period,
        data: s.values,
        backgroundColor: rgba(colors[i], 0.8),
        borderColor: colors[i],
        borderWidth: 1,
        borderRadius: 4,
      })),
    },
    options: {
      responsive: true,
      plugins: {
        legend: { labels: { color: C.text, boxWidth: 14, padding: 20 } },
        tooltip: {
          backgroundColor: C.surface,
          borderColor: C.border,
          borderWidth: 1,
          titleColor: C.text,
          bodyColor: C.muted,
          padding: 12,
        },
      },
      scales: {
        x: { grid: gridOpts },
        y: {
          grid: gridOpts,
          title: { display: true, text: 'Sales ($ Millions)', color: C.muted },
        },
      },
    },
  });
}

/* ══════════════════════════════════════════════════════════
   3. REGION CHARTS (doughnut + bar)
   ══════════════════════════════════════════════════════════ */
async function buildRegionCharts() {
  const res = await fetch('/api/regions');
  const data = await res.json();
  const labels = data.map(d => d.region);
  const revs   = data.map(d => d.revenue_m);
  const recs   = data.map(d => (d.recovery_rate * 100).toFixed(1));
  const palette = [C.a1, C.a4, C.a3, C.a2, C.muted];

  // Doughnut — Revenue
  new Chart(document.getElementById('regionRevChart'), {
    type: 'doughnut',
    data: {
      labels,
      datasets: [{
        data: revs,
        backgroundColor: palette.map(c => rgba(c, 0.8)),
        borderColor: palette,
        borderWidth: 2,
        hoverOffset: 8,
      }],
    },
    options: {
      responsive: true,
      cutout: '65%',
      plugins: {
        legend: { position: 'right', labels: { color: C.text, padding: 16, boxWidth: 12 } },
        title: { display: true, text: 'Revenue Share by Region ($M)', color: C.text, font: { size: 14, family: "'Syne', sans-serif" } },
        tooltip: {
          backgroundColor: C.surface,
          borderColor: C.border,
          borderWidth: 1,
          callbacks: { label: ctx => ` $${ctx.parsed}M` },
        },
      },
    },
  });

  // Bar — Recovery Rate
  new Chart(document.getElementById('regionRecChart'), {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Recovery Rate (%)',
        data: recs,
        backgroundColor: palette.map(c => rgba(c, 0.75)),
        borderColor: palette,
        borderWidth: 1.5,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        title: { display: true, text: 'Post-COVID Recovery Rate (%)', color: C.text, font: { size: 14, family: "'Syne', sans-serif" } },
        tooltip: {
          backgroundColor: C.surface,
          borderColor: C.border,
          borderWidth: 1,
          callbacks: { label: ctx => ` ${ctx.parsed.y}%` },
        },
      },
      scales: {
        x: { grid: gridOpts },
        y: {
          grid: gridOpts,
          min: 60, max: 100,
          ticks: { callback: v => `${v}%` },
        },
      },
    },
  });
}

/* ══════════════════════════════════════════════════════════
   4. SUMMARY TABLE
   ══════════════════════════════════════════════════════════ */
async function buildSummaryTable() {
  const res  = await fetch('/api/summary');
  const data = await res.json();
  const body = document.getElementById('summaryBody');
  body.innerHTML = '';

  data.forEach((row, i) => {
    const prev    = i > 0 ? data[i-1].revenue : null;
    const yoy     = prev ? ((row.revenue - prev) / prev * 100).toFixed(1) : '—';
    const yoyHtml = prev
      ? `<span class="${parseFloat(yoy) >= 0 ? 'up' : 'down'}">${parseFloat(yoy) >= 0 ? '▲' : '▼'} ${Math.abs(yoy)}%</span>`
      : '<span class="muted">—</span>';

    body.innerHTML += `
      <tr>
        <td><strong>${row.year}</strong></td>
        <td>$${(row.revenue / 1e6).toFixed(2)}M</td>
        <td>${row.orders.toLocaleString()}</td>
        <td>${row.covid.toLocaleString()}</td>
        <td>${yoyHtml}</td>
      </tr>`;
  });
}

/* ══════════════════════════════════════════════════════════
   5. NAV ACTIVE STATE ON SCROLL
   ══════════════════════════════════════════════════════════ */
function initNav() {
  const sections = document.querySelectorAll('section[id]');
  const links    = document.querySelectorAll('.nav-link');

  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        links.forEach(l => l.classList.remove('active'));
        const active = document.querySelector(`.nav-link[href="#${e.target.id}"]`);
        if (active) active.classList.add('active');
      }
    });
  }, { threshold: 0.4 });

  sections.forEach(s => observer.observe(s));
}

/* ── INIT ── */
document.addEventListener('DOMContentLoaded', () => {
  buildTrendChart();
  buildCatChart();
  buildRegionCharts();
  buildSummaryTable();
  initNav();
});
