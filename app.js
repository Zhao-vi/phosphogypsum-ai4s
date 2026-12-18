(function () {
  const data = window.ANALYSIS_DATA;
  const records = window.LITERATURE_RECORDS || [];
  const root = document.documentElement;

  if (!data) {
    document.body.insertAdjacentHTML(
      "afterbegin",
      '<div class="noscript-warning">未加载分析数据，请确认 data/analysis-data.js 存在。</div>',
    );
    return;
  }

  const palette = ["#1f7a68", "#d9813f", "#416c8a", "#b15f55", "#7a6a9e", "#6f8f3c", "#b78a3a"];

  const $ = (selector) => document.querySelector(selector);
  const escapeHtml = (value) =>
    String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");

  // Theme and navigation
  const themeToggle = $("#theme-toggle");
  const menuToggle = $("#menu-toggle");
  const mainNav = $(".main-nav");

  function syncThemeButton() {
    const dark = root.dataset.theme === "dark";
    themeToggle.setAttribute("aria-pressed", String(dark));
    themeToggle.setAttribute("aria-label", dark ? "切换浅色主题" : "切换深色主题");
  }
  syncThemeButton();
  themeToggle.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    localStorage.setItem("ai4s-theme", root.dataset.theme);
    syncThemeButton();
  });
  menuToggle.addEventListener("click", () => {
    const open = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!open));
    mainNav.classList.toggle("open", !open);
  });
  mainNav.querySelectorAll("a").forEach((link) =>
    link.addEventListener("click", () => {
      menuToggle.setAttribute("aria-expanded", "false");
      mainNav.classList.remove("open");
    }),
  );

  // Reading progress
  const progressBar = $("#reading-progress-bar");
  function updateProgress() {
    const total = document.documentElement.scrollHeight - window.innerHeight;
    progressBar.style.width = `${total > 0 ? Math.min(100, (window.scrollY / total) * 100) : 0}%`;
  }
  window.addEventListener("scroll", updateProgress, { passive: true });
  window.addEventListener("resize", updateProgress);
  updateProgress();

  function niceMax(value) {
    if (value <= 5) return 5;
    if (value <= 10) return 10;
    return Math.ceil(value / 5) * 5;
  }

  function renderConclusions() {
    $("#conclusion-grid").innerHTML = data.conclusions
      .map(
        (item) => `
        <article class="conclusion-card">
          <div class="conclusion-top"><span>${escapeHtml(item.id)}</span><span>数据库证据</span></div>
          <h3>${escapeHtml(item.title)}</h3>
          <p>${escapeHtml(item.statement)}</p>
          <span class="conclusion-limit"><strong>证据：</strong>${escapeHtml(item.evidence)}<br><strong>限制：</strong>${escapeHtml(item.limit)}</span>
        </article>`,
      )
      .join("");
  }

  function renderYearChart() {
    const rows = data.yearly;
    const width = 1050;
    const height = 330;
    const left = 52;
    const right = 24;
    const top = 28;
    const bottom = 48;
    const plotW = width - left - right;
    const plotH = height - top - bottom;
    const maxVal = niceMax(Math.max(...rows.map((d) => d.included), 1));
    const gap = 16;
    const barW = (plotW - gap * (rows.length - 1)) / rows.length;
    const parts = [
      `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="年度分布柱状图">`,
    ];
    for (let tick = 0; tick <= maxVal; tick += Math.max(1, Math.round(maxVal / 5))) {
      const y = top + plotH - (tick / maxVal) * plotH;
      parts.push(`<line x1="${left}" y1="${y}" x2="${width - right}" y2="${y}" stroke="var(--line)" />`);
      parts.push(`<text x="${left - 10}" y="${y + 4}" text-anchor="end" fill="var(--muted)" font-size="10">${tick}</text>`);
    }
    rows.forEach((row, index) => {
      const x = left + index * (barW + gap);
      const h = (row.included / maxVal) * plotH;
      const y = top + plotH - h;
      parts.push(
        `<g><title>${row.year}年：纳入 ${row.included} 篇，其中综述 ${row.reviews} 篇</title>` +
          `<rect x="${x}" y="${y}" width="${barW}" height="${h}" rx="6" fill="#1f7a68"/>` +
          `<rect x="${x}" y="${top + plotH - (row.reviews / maxVal) * plotH}" width="${barW}" height="${(row.reviews / maxVal) * plotH}" rx="6" fill="#d9813f"/>` +
          `<text x="${x + barW / 2}" y="${y - 8}" text-anchor="middle" fill="currentColor" font-size="11" font-weight="700">${row.included}</text>` +
          `<text x="${x + barW / 2}" y="${height - 18}" text-anchor="middle" fill="var(--muted)" font-size="10">${row.year}</text></g>`,
      );
    });
    parts.push("</svg>");
    parts.push(
      `<div class="inline-legend"><span><i style="background:#1f7a68"></i>纳入文献</span><span><i style="background:#d9813f"></i>其中综述</span></div>`,
    );
    $("#year-chart").innerHTML = parts.join("");
  }

  function renderRouteChart() {
    const rows = data.routes;
    const width = 1050;
    const rowH = 39;
    const left = 210;
    const right = 70;
    const top = 10;
    const plotW = width - left - right;
    const height = top + rows.length * rowH + 10;
    const maxVal = Math.max(...rows.map((d) => d.count), 1);
    const parts = [`<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="利用路线分布条形图">`];
    rows.forEach((row, i) => {
      const y = top + i * rowH;
      const w = (row.count / maxVal) * plotW;
      parts.push(
        `<g><title>${row.label}：${row.count} 篇（${row.share}%），综述 ${row.reviews} 篇</title>` +
          `<text x="0" y="${y + 22}" fill="currentColor" font-size="12" font-weight="600">${escapeHtml(row.label)}</text>` +
          `<rect x="${left}" y="${y + 7}" width="${plotW}" height="20" rx="10" fill="var(--line)" />` +
          `<rect x="${left}" y="${y + 7}" width="${Math.max(3, w)}" height="20" rx="10" fill="${palette[i % palette.length]}" />` +
          `<text x="${left + plotW + 12}" y="${y + 22}" fill="var(--muted)" font-size="11" font-weight="700">${row.count}</text></g>`,
      );
    });
    parts.push("</svg>");
    $("#route-chart").innerHTML = parts.join("");
  }

  function renderCoverageChart() {
    const rows = data.evidence_coverage;
    const width = 540;
    const rowH = 49;
    const left = 155;
    const right = 55;
    const top = 8;
    const plotW = width - left - right;
    const height = top + rows.length * rowH + 12;
    const parts = [`<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="证据覆盖条形图">`];
    rows.forEach((row, i) => {
      const y = top + i * rowH;
      const w = (row.percent / 100) * plotW;
      const color = row.key === "scale_reported" ? "#d9813f" : "#1f7a68";
      parts.push(
        `<g><title>${row.label}：${row.count}/${row.denominator}（${row.percent}%）</title>` +
          `<text x="0" y="${y + 25}" fill="currentColor" font-size="10.5" font-weight="600">${escapeHtml(row.label)}</text>` +
          `<rect x="${left}" y="${y + 10}" width="${plotW}" height="18" rx="9" fill="var(--line)" />` +
          `<rect x="${left}" y="${y + 10}" width="${Math.max(2, w)}" height="18" rx="9" fill="${color}" />` +
          `<text x="${left + plotW + 8}" y="${y + 23}" fill="var(--muted)" font-size="10" font-weight="700">${row.percent}%</text></g>`,
      );
    });
    parts.push("</svg>");
    $("#coverage-chart").innerHTML = parts.join("");
  }

  function renderStudyChart() {
    const rows = data.study_types;
    const total = rows.reduce((sum, item) => sum + item.count, 0);
    const radius = 70;
    const circumference = 2 * Math.PI * radius;
    let offset = 0;
    const circles = rows
      .map((row, index) => {
        const length = (row.count / total) * circumference;
        const circle = `<circle cx="100" cy="100" r="${radius}" fill="none" stroke="${palette[index % palette.length]}" stroke-width="24" stroke-dasharray="${length} ${circumference - length}" stroke-dashoffset="${-offset}" transform="rotate(-90 100 100)"><title>${escapeHtml(row.label)}：${row.count}（${row.share}%）</title></circle>`;
        offset += length;
        return circle;
      })
      .join("");
    const legend = rows
      .map(
        (row, index) =>
          `<div><i style="background:${palette[index % palette.length]}"></i><span>${escapeHtml(row.label)}</span><strong>${row.count} · ${row.share}%</strong></div>`,
      )
      .join("");
    $("#study-chart").innerHTML = `
      <svg viewBox="0 0 200 200" role="img" aria-label="研究类型环形图">
        <circle cx="100" cy="100" r="${radius}" fill="none" stroke="var(--line)" stroke-width="24"></circle>
        ${circles}
        <text x="100" y="96" text-anchor="middle" fill="currentColor" font-size="24" font-weight="800">${total}</text>
        <text x="100" y="115" text-anchor="middle" fill="var(--muted)" font-size="8">INCLUDED</text>
      </svg>
      <div class="donut-legend">${legend}</div>`;
  }

  function renderRouteMatrix() {
    const columns = [
      ["count", "文献数"],
      ["reviews", "综述"],
      ["performance", "性能"],
      ["environmental", "环境"],
      ["economic", "经济"],
      ["pretreatment", "预处理"],
      ["scale_reported", "中试/工业"],
    ];
    const maxByColumn = Object.fromEntries(
      columns.map(([key]) => [key, Math.max(...data.routes.map((row) => row[key]), 1)]),
    );
    const head = `<thead><tr><th>利用路线</th>${columns.map(([, label]) => `<th>${label}</th>`).join("")}</tr></thead>`;
    const body = data.routes
      .map(
        (row) =>
          `<tr><td><strong>${escapeHtml(row.label)}</strong></td>${columns
            .map(([key]) => {
              const alpha = 0.08 + 0.75 * (row[key] / maxByColumn[key]);
              return `<td class="matrix-cell" style="background:color-mix(in srgb, var(--teal) ${Math.round(alpha * 100)}%, transparent)">${row[key]}</td>`;
            })
            .join("")}</tr>`,
      )
      .join("");
    $("#route-matrix").innerHTML = `<table class="matrix-table">${head}<tbody>${body}</tbody></table>`;
  }

  // Database explorer
  const routeFilter = $("#route-filter");
  const typeFilter = $("#type-filter");
  const evidenceFilter = $("#evidence-filter");
  const searchInput = $("#record-search");
  const recordList = $("#record-list");
  const recordCount = $("#record-count");

  const unique = (values) => [...new Set(values)].sort((a, b) => a.localeCompare(b, "zh-CN"));
  unique(records.map((r) => r.route)).forEach((key) => {
    const item = records.find((r) => r.route === key);
    routeFilter.insertAdjacentHTML("beforeend", `<option value="${escapeHtml(key)}">${escapeHtml(item.route_label)}</option>`);
  });
  unique(records.map((r) => r.study_type)).forEach((key) => {
    const item = records.find((r) => r.study_type === key);
    typeFilter.insertAdjacentHTML("beforeend", `<option value="${escapeHtml(key)}">${escapeHtml(item.study_type_label)}</option>`);
  });

  function hasEvidence(record, key) {
    if (key === "numeric_metric") return record.metric_value !== "NR";
    if (key === "scale_reported") return record.scale === "pilot" || record.scale === "industrial";
    if (key === "performance") return record.dimensions.includes("performance") || record.metric_name !== "NR";
    if (key === "pretreatment") return record.dimensions.includes("pretreatment") || record.pretreatment !== "NR";
    return record.dimensions.includes(key);
  }

  function renderRecords() {
    const route = routeFilter.value;
    const type = typeFilter.value;
    const evidence = evidenceFilter.value;
    const query = searchInput.value.trim().toLowerCase();
    const filtered = records.filter((record) => {
      if (route && record.route !== route) return false;
      if (type && record.study_type !== type) return false;
      if (evidence && !hasEvidence(record, evidence)) return false;
      if (query) {
        const haystack = [
          record.title,
          record.authors,
          record.journal,
          record.pmid,
          record.doi,
          record.evidence_quote,
          record.route_label,
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(query)) return false;
      }
      return true;
    });
    recordCount.textContent = `显示 ${filtered.length} / ${records.length} 条`;
    if (!filtered.length) {
      recordList.innerHTML = '<div class="empty-state">没有符合条件的记录，请调整筛选条件。</div>';
      return;
    }
    recordList.innerHTML = filtered
      .map((record) => {
        const metric = record.metric_value === "NR" ? "未提取明确数值" : `${record.metric_name} = ${record.metric_value} ${record.metric_unit}`;
        return `
          <details class="record-item">
            <summary>
              <span class="record-id">${escapeHtml(record.record_id)}</span>
              <span class="record-year">${escapeHtml(record.year)} · ${escapeHtml(record.study_type_label)}</span>
              <span class="record-title">${escapeHtml(record.title)}</span>
              <span class="record-journal">${escapeHtml(record.journal)}</span>
              <span class="record-badge">${escapeHtml(record.route_label)}</span>
            </summary>
            <div class="record-detail">
              <div class="record-meta">
                <div><small>AUTHORS</small><strong>${escapeHtml(record.authors)}</strong></div>
                <div><small>PMID</small><strong>${escapeHtml(record.pmid)}</strong></div>
                <div><small>SCALE</small><strong>${escapeHtml(record.scale)}</strong></div>
                <div><small>METRIC</small><strong>${escapeHtml(metric)}</strong></div>
                <div><small>PRETREATMENT</small><strong>${escapeHtml(record.pretreatment)}</strong></div>
                <div><small>EVIDENCE QUALITY</small><strong>${escapeHtml(record.quality_flag)} / ${escapeHtml(record.extraction_status)}</strong></div>
                <div><small>DIMENSIONS</small><strong>${escapeHtml(record.dimensions.join(", ") || "NR")}</strong></div>
                <div><small>JOURNAL</small><strong>${escapeHtml(record.journal)}</strong></div>
              </div>
              <div class="quote-box"><small>PUBMED ABSTRACT EVIDENCE</small>${escapeHtml(record.evidence_quote)}</div>
              <div class="record-links">
                <a href="${escapeHtml(record.pubmed_url)}" target="_blank" rel="noreferrer">PubMed 原文记录 ↗</a>
                ${record.doi_url ? `<a href="${escapeHtml(record.doi_url)}" target="_blank" rel="noreferrer">DOI ${escapeHtml(record.doi)} ↗</a>` : ""}
              </div>
            </div>
          </details>`;
      })
      .join("");
  }

  [routeFilter, typeFilter, evidenceFilter].forEach((element) => element.addEventListener("change", renderRecords));
  searchInput.addEventListener("input", renderRecords);

  function renderLists() {
    $("#gap-list").innerHTML = data.gaps.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
    $("#limit-list").innerHTML = data.limitations.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  }

  renderConclusions();
  renderYearChart();
  renderRouteChart();
  renderCoverageChart();
  renderStudyChart();
  renderRouteMatrix();
  renderLists();
  renderRecords();
})();
