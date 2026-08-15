const API = "/api";
const content = document.getElementById("content");
const viewTitle = document.getElementById("view-title");
let CHARTS = {};

const SEV_COLORS = { Critical: "#E5484D", High: "#F2A93B", Medium: "#E8C84D", Low: "#4DAE6B" };

async function api(path, opts) {
  const res = await fetch(API + path, opts);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

function destroyCharts() {
  Object.values(CHARTS).forEach((c) => c && c.destroy());
  CHARTS = {};
}

function el(html) {
  const d = document.createElement("div");
  d.innerHTML = html.trim();
  return d.firstElementChild;
}

// ---------------------------------------------------------------------------
// Navigation
// ---------------------------------------------------------------------------
const VIEW_TITLES = {
  dashboard: "Dashboard",
  entities: "Entity Explorer",
  risks: "Risk Register",
  threatmodel: "Threat Model",
  frameworks: "Framework Mapping (RBI / OWASP / NIST)",
  compare: "Cross-Entity Comparison",
  systemic: "Systemic Risk Analysis",
  sources: "Sources",
  about: "Methodology",
};

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    loadView(btn.dataset.view);
  });
});

document.getElementById("export-csv-btn").addEventListener("click", () => {
  window.open(API + "/risks/export/csv", "_blank");
});

function loadView(view) {
  viewTitle.textContent = VIEW_TITLES[view] || view;
  destroyCharts();
  content.innerHTML = `<div class="empty-state">Loading...</div>`;
  const renderers = {
    dashboard: renderDashboard,
    entities: renderEntities,
    risks: renderRisks,
    threatmodel: renderThreatModel,
    frameworks: renderFrameworks,
    compare: renderCompare,
    systemic: renderSystemic,
    sources: renderSources,
    about: renderAbout,
  };
  (renderers[view] || renderDashboard)();
}

// ---------------------------------------------------------------------------
// Dashboard
// ---------------------------------------------------------------------------
async function renderDashboard() {
  const s = await api("/dashboard/summary");
  const markerPos = Math.min(100, (s.systemic_risk_score / 10) * 100);

  content.innerHTML = `
    <div class="grid grid-4">
      ${statCard("Entities Assessed", s.total_entities)}
      ${statCard("Total Threats Modeled", s.total_threats)}
      ${statCard("Average DREAD Score", s.average_dread, "/ 10")}
      ${statCard("Systemic Risk Score", s.systemic_risk_score, "/ 10")}
    </div>

    <div class="section-title">Risk Distribution</div>
    <div class="grid grid-4">
      ${statCard("Critical", s.risk_distribution.Critical, "", "sev-Critical")}
      ${statCard("High", s.risk_distribution.High, "", "sev-High")}
      ${statCard("Medium", s.risk_distribution.Medium, "", "sev-Medium")}
      ${statCard("Low", s.risk_distribution.Low, "", "sev-Low")}
    </div>

    <div class="section-title">Ecosystem Risk Spectrum (Systemic Score)</div>
    <div class="card">
      <div class="spectrum-wrap">
        <div class="spectrum-bar">
          <div class="spectrum-marker" style="left:${markerPos}%" data-label="${s.systemic_risk_score}"></div>
        </div>
        <div class="spectrum-labels"><span>1.0 Low</span><span>3.0</span><span>5.0 Medium</span><span>7.0 High</span><span>10.0 Critical</span></div>
      </div>
    </div>

    <div class="section-title">Charts</div>
    <div class="grid grid-2">
      <div class="card chart-card"><canvas id="chart-severity"></canvas></div>
      <div class="card chart-card"><canvas id="chart-stride"></canvas></div>
    </div>
    <div class="grid grid-2" style="margin-top:14px">
      <div class="card chart-card"><canvas id="chart-layer"></canvas></div>
      <div class="card chart-card"><canvas id="chart-entitytype"></canvas></div>
    </div>

    <div class="section-title">Highlights</div>
    <div class="grid grid-3">
      <div class="card">
        <div class="stat-card"><div class="stat-label">Most Common STRIDE Category</div>
        <div class="stat-value" style="font-size:18px">${s.most_common_stride_category || "N/A"}</div></div>
      </div>
      <div class="card">
        <div class="stat-card"><div class="stat-label">Highest-Risk Entity</div>
        <div class="stat-value" style="font-size:18px">${s.highest_risk_entity ? s.highest_risk_entity.name : "N/A"}</div>
        <div class="stat-sub">${s.highest_risk_entity ? "Avg DREAD " + s.highest_risk_entity.avg_dread : ""}</div></div>
      </div>
      <div class="card">
        <div class="stat-card"><div class="stat-label">Highest-Risk Layer</div>
        <div class="stat-value" style="font-size:18px">${s.highest_risk_layer ? s.highest_risk_layer.layer : "N/A"}</div>
        <div class="stat-sub">${s.highest_risk_layer ? "Avg DREAD " + s.highest_risk_layer.avg_dread : ""}</div></div>
      </div>
    </div>
    <div class="disclaimer">Research assessment based on publicly available information and modeled threat scenarios. Figures reflect the current seeded risk register, not a confirmed audit of any company's actual security posture.</div>
  `;

  CHARTS.sev = new Chart(document.getElementById("chart-severity"), {
    type: "doughnut",
    data: {
      labels: Object.keys(s.risk_distribution),
      datasets: [{ data: Object.values(s.risk_distribution), backgroundColor: Object.keys(s.risk_distribution).map((k) => SEV_COLORS[k]), borderWidth: 0 }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom", labels: { color: "#8A96A3", font: { size: 10 }, boxWidth: 10 } },
        title: { display: true, text: "Risk Severity", color: "#8A96A3", font: { family: "monospace", size: 11 } },
      },
    },
  });

  CHARTS.stride = new Chart(document.getElementById("chart-stride"), {
    type: "bar",
    data: {
      labels: Object.keys(s.stride_distribution),
      datasets: [{ data: Object.values(s.stride_distribution), backgroundColor: "#3FD0C9" }],
    },
    options: baseChartOpts("STRIDE Categories", true),
  });

  CHARTS.layer = new Chart(document.getElementById("chart-layer"), {
    type: "bar",
    data: {
      labels: Object.keys(s.layer_distribution),
      datasets: [{ data: Object.values(s.layer_distribution), backgroundColor: "#F2A93B" }],
    },
    options: baseChartOpts("Threats by Payment Layer", true),
  });

  CHARTS.etype = new Chart(document.getElementById("chart-entitytype"), {
    type: "bar",
    data: {
      labels: Object.keys(s.entity_type_distribution),
      datasets: [{ data: Object.values(s.entity_type_distribution), backgroundColor: "#8A96A3" }],
    },
    options: baseChartOpts("Entities by Type", true),
  });
}

function baseChartOpts(title, horizontal) {
  return {
    indexAxis: horizontal ? "y" : "x",
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      title: { display: true, text: title, color: "#8A96A3", font: { family: "monospace", size: 11 } },
    },
    scales: {
      x: { ticks: { color: "#566270", font: { size: 10 } }, grid: { color: "#171F27" } },
      y: { ticks: { color: "#566270", font: { size: 10 } }, grid: { color: "#171F27" } },
    },
  };
}

function statCard(label, value, suffix = "", extraClass = "") {
  return `<div class="card stat-card">
    <div class="stat-label">${label}</div>
    <div class="stat-value ${extraClass}">${value}<span style="font-size:14px;color:var(--text-faint)"> ${suffix}</span></div>
  </div>`;
}

// ---------------------------------------------------------------------------
// Entity Explorer
// ---------------------------------------------------------------------------
async function renderEntities() {
  const entities = await api("/entities");
  const categories = [...new Set(entities.map((e) => e.category))];

  content.innerHTML = `
    <div class="filters">
      <input type="text" id="entity-search" placeholder="Search entities..." />
      <select id="entity-category-filter"><option value="">All Categories</option>${categories.map((c) => `<option value="${c}">${c}</option>`).join("")}</select>
      <button class="btn" id="add-entity-btn">+ Add Entity</button>
    </div>
    <div class="grid grid-3" id="entity-grid"></div>
  `;

  function draw(list) {
    const grid = document.getElementById("entity-grid");
    grid.innerHTML = list.map((e) => `
      <div class="card entity-card" data-id="${e.id}">
        <div class="entity-name">${e.name}</div>
        <div class="entity-meta">${e.category} · ${e.layer}</div>
        <div class="entity-desc">${truncate(e.description, 140)}</div>
        <div class="tag-row">${(e.regulations || []).slice(0, 2).map((r) => `<span class="tag">${r}</span>`).join("")}</div>
      </div>
    `).join("") || `<div class="empty-state">No entities match.</div>`;
    grid.querySelectorAll(".entity-card").forEach((c) => c.addEventListener("click", () => showEntityDetail(c.dataset.id)));
  }
  draw(entities);

  document.getElementById("entity-search").addEventListener("input", (e) => {
    const q = e.target.value.toLowerCase();
    const cat = document.getElementById("entity-category-filter").value;
    draw(entities.filter((x) => (!cat || x.category === cat) && (x.name.toLowerCase().includes(q) || (x.description || "").toLowerCase().includes(q))));
  });
  document.getElementById("entity-category-filter").addEventListener("change", (e) => {
    const q = document.getElementById("entity-search").value.toLowerCase();
    const cat = e.target.value;
    draw(entities.filter((x) => (!cat || x.category === cat) && (x.name.toLowerCase().includes(q) || (x.description || "").toLowerCase().includes(q))));
  });
  document.getElementById("add-entity-btn").addEventListener("click", () => showEntityForm());
}

function truncate(s, n) { return !s ? "" : (s.length > n ? s.slice(0, n) + "…" : s); }

async function showEntityDetail(id) {
  const e = await api(`/entities/${id}`);
  const risks = await api(`/risks?entity_id=${id}`);
  openModal(`
    <h2>${e.name}</h2>
    <div class="entity-meta" style="margin-bottom:14px">${e.category} · ${e.layer}</div>
    ${kv("Description", e.description)}
    ${kv("Role in Ecosystem", e.role)}
    ${kv("Payment Type", e.payment_type)}
    ${kv("Website", e.website ? `<a href="${e.website}" target="_blank" style="color:var(--accent)">${e.website}</a>` : "")}
    ${kv("Technologies", (e.technologies || []).join(", "))}
    ${kv("APIs / Integration", (e.apis || []).join(", "))}
    ${kv("Auth Mechanisms", (e.auth_mechanisms || []).join(", "))}
    ${kv("Regulations", (e.regulations || []).join(", "))}
    ${kv("Security Considerations", e.security_considerations)}
    <div class="section-title">Threats Modeled (${risks.length})</div>
    ${risks.map((r) => `<div class="kv-row"><span class="kv-key sev-${r.risk_level}">${r.risk_level} · ${r.dread_score}</span><span class="kv-val">${r.threat} (${r.stride_category})</span></div>`).join("") || `<div class="empty-state">No threats modeled yet for this entity.</div>`}
    <div class="btn-row">
      <button class="btn" id="edit-entity-btn">Edit</button>
      <button class="btn" id="delete-entity-btn">Delete</button>
    </div>
  `);
  document.getElementById("edit-entity-btn").addEventListener("click", () => showEntityForm(e));
  document.getElementById("delete-entity-btn").addEventListener("click", async () => {
    if (confirm(`Delete ${e.name} and its associated threats?`)) {
      await api(`/entities/${id}`, { method: "DELETE" });
      closeModal();
      loadView("entities");
    }
  });
}

function kv(key, val) {
  if (!val) return "";
  return `<div class="kv-row"><div class="kv-key">${key}</div><div class="kv-val">${val}</div></div>`;
}

function showEntityForm(existing) {
  const isEdit = !!existing;
  openModal(`
    <h2>${isEdit ? "Edit Entity" : "Add Payment Entity"}</h2>
    <form id="entity-form">
      <div class="btn-row" style="flex-direction:column;align-items:stretch;gap:10px">
        <input type="text" name="name" placeholder="Name" value="${isEdit ? existing.name : ""}" required style="width:100%" />
        <input type="text" name="category" placeholder="Category (e.g. Payment Gateway)" value="${isEdit ? existing.category : ""}" required style="width:100%" />
        <input type="text" name="layer" placeholder="Layer (e.g. API / Gateway)" value="${isEdit ? existing.layer : ""}" required style="width:100%" />
        <input type="text" name="website" placeholder="Official website" value="${isEdit ? existing.website : ""}" style="width:100%" />
        <input type="text" name="payment_type" placeholder="Payment type" value="${isEdit ? existing.payment_type : ""}" style="width:100%" />
        <textarea name="description" placeholder="Description" style="width:100%;min-height:60px;background:var(--panel);border:1px solid var(--border);color:var(--text);border-radius:5px;padding:8px;font-family:var(--font-sans)">${isEdit ? existing.description : ""}</textarea>
        <textarea name="security_considerations" placeholder="Security considerations" style="width:100%;min-height:60px;background:var(--panel);border:1px solid var(--border);color:var(--text);border-radius:5px;padding:8px;font-family:var(--font-sans)">${isEdit ? existing.security_considerations : ""}</textarea>
        <button type="submit" class="btn">${isEdit ? "Save Changes" : "Create Entity"}</button>
      </div>
    </form>
  `);
  document.getElementById("entity-form").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const fd = new FormData(ev.target);
    const payload = {
      name: fd.get("name"), category: fd.get("category"), layer: fd.get("layer"),
      website: fd.get("website"), payment_type: fd.get("payment_type"),
      description: fd.get("description"), security_considerations: fd.get("security_considerations"),
      technologies: [], apis: [], auth_mechanisms: [], regulations: [], sources: [], role: "",
    };
    if (isEdit) {
      payload.technologies = existing.technologies; payload.apis = existing.apis;
      payload.auth_mechanisms = existing.auth_mechanisms; payload.regulations = existing.regulations;
      payload.sources = existing.sources; payload.role = existing.role;
      await api(`/entities/${existing.id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    } else {
      await api("/entities", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    }
    closeModal();
    loadView("entities");
  });
}

// ---------------------------------------------------------------------------
// Risk Register
// ---------------------------------------------------------------------------
let riskState = { sort_by: "dread_score", order: "desc", filters: {} };

async function renderRisks() {
  const [entities, risks] = await Promise.all([api("/entities"), fetchRisks()]);
  const strideOptions = ["Spoofing", "Tampering", "Repudiation", "Information Disclosure", "Denial of Service", "Elevation of Privilege", "Security Misconfiguration"];
  const layers = [...new Set(entities.map((e) => e.layer))];

  content.innerHTML = `
    <div class="filters">
      <select id="f-entity"><option value="">All Entities</option>${entities.map((e) => `<option value="${e.id}">${e.name}</option>`).join("")}</select>
      <select id="f-stride"><option value="">All STRIDE</option>${strideOptions.map((s) => `<option value="${s}">${s}</option>`).join("")}</select>
      <select id="f-severity"><option value="">All Severity</option>${["Critical", "High", "Medium", "Low"].map((s) => `<option value="${s}">${s}</option>`).join("")}</select>
      <select id="f-layer"><option value="">All Layers</option>${layers.map((l) => `<option value="${l}">${l}</option>`).join("")}</select>
      <button class="btn" id="add-risk-btn">+ New Threat</button>
    </div>
    <div class="card">
      <table id="risk-table">
        <thead><tr>
          <th data-sort="threat">Threat</th><th>Entity</th><th>Layer</th><th>STRIDE</th>
          <th data-sort="dread_score">DREAD</th><th data-sort="risk_level">Risk</th><th>Confidence</th><th></th>
        </tr></thead>
        <tbody id="risk-tbody"></tbody>
      </table>
    </div>
  `;

  const entityName = (id) => (entities.find((e) => e.id === id) || {}).name || id;

  function draw(list) {
    document.getElementById("risk-tbody").innerHTML = list.map((r) => `
      <tr data-id="${r.id}">
        <td>${r.threat}</td>
        <td class="mono">${entityName(r.entity_id)}</td>
        <td>${r.layer}</td>
        <td>${r.stride_category}</td>
        <td class="mono">${r.dread_score}</td>
        <td><span class="dot dot-${r.risk_level}"></span><span class="sev-${r.risk_level}">${r.risk_level}</span></td>
        <td class="confidence-${r.confidence}">${r.confidence}</td>
        <td><a href="#" class="risk-view mono" style="color:var(--accent)">view</a></td>
      </tr>
    `).join("") || `<tr><td colspan="8"><div class="empty-state">No threats match these filters.</div></td></tr>`;
    document.querySelectorAll(".risk-view").forEach((a) => a.addEventListener("click", (ev) => {
      ev.preventDefault();
      showRiskDetail(parseInt(a.closest("tr").dataset.id), entities);
    }));
  }
  draw(risks);

  async function refetch() {
    const list = await fetchRisks();
    draw(list);
  }

  document.getElementById("f-entity").addEventListener("change", (e) => { riskState.filters.entity_id = e.target.value; refetch(); });
  document.getElementById("f-stride").addEventListener("change", (e) => { riskState.filters.stride_category = e.target.value; refetch(); });
  document.getElementById("f-severity").addEventListener("change", (e) => { riskState.filters.risk_level = e.target.value; refetch(); });
  document.getElementById("f-layer").addEventListener("change", (e) => { riskState.filters.layer = e.target.value; refetch(); });
  document.querySelectorAll("th[data-sort]").forEach((th) => th.addEventListener("click", () => {
    const key = th.dataset.sort;
    riskState.order = riskState.sort_by === key && riskState.order === "desc" ? "asc" : "desc";
    riskState.sort_by = key;
    refetch();
  }));
  document.getElementById("add-risk-btn").addEventListener("click", () => showRiskForm(entities));
}

async function fetchRisks() {
  const p = new URLSearchParams({ sort_by: riskState.sort_by, order: riskState.order });
  Object.entries(riskState.filters).forEach(([k, v]) => { if (v) p.set(k, v); });
  return api(`/risks?${p.toString()}`);
}

async function showRiskDetail(id, entities) {
  const r = await api(`/risks/${id}`);
  const entityName = (entities.find((e) => e.id === r.entity_id) || {}).name || r.entity_id;
  openModal(`
    <h2>${r.threat}</h2>
    <div class="entity-meta sev-${r.risk_level}" style="margin-bottom:14px">${r.risk_level} · DREAD ${r.dread_score} · ${r.confidence} Confidence</div>
    ${kv("Entity", entityName)}
    ${kv("Layer / Component", `${r.layer} — ${r.component || ""}`)}
    ${kv("STRIDE Category", r.stride_category)}
    ${kv("Asset at Risk", r.asset)}
    ${kv("Description", r.description)}
    ${kv("Impact", r.impact)}
    ${kv("DREAD Breakdown", `Damage ${r.damage} · Reproducibility ${r.reproducibility} · Exploitability ${r.exploitability} · Affected Users ${r.affected_users} · Discoverability ${r.discoverability}`)}
    ${kv("Existing Controls", r.existing_controls)}
    ${kv("Recommended Controls", r.recommended_controls)}
    ${kv("Framework Mapping", (r.framework_mapping || []).map((f) => `<span class="tag">${f}</span>`).join(" "))}
    ${kv("Source", r.source)}
    <div class="btn-row">
      <button class="btn" id="edit-risk-btn">Edit</button>
      <button class="btn" id="delete-risk-btn">Delete</button>
    </div>
  `);
  document.getElementById("edit-risk-btn").addEventListener("click", () => showRiskForm(entities, r));
  document.getElementById("delete-risk-btn").addEventListener("click", async () => {
    if (confirm("Delete this threat from the risk register?")) {
      await api(`/risks/${id}`, { method: "DELETE" });
      closeModal();
      loadView("risks");
    }
  });
}

function numInput(name, label, value) {
  return `<label style="font-size:11px;color:var(--text-faint);display:block;margin-bottom:2px">${label} (1-10)</label>
    <input type="number" min="1" max="10" name="${name}" value="${value ?? 5}" required style="width:100%;margin-bottom:8px" />`;
}

function showRiskForm(entities, existing) {
  const isEdit = !!existing;
  const strideOptions = ["Spoofing", "Tampering", "Repudiation", "Information Disclosure", "Denial of Service", "Elevation of Privilege", "Security Misconfiguration"];
  openModal(`
    <h2>${isEdit ? "Edit Threat" : "New Threat / DREAD Assessment"}</h2>
    <form id="risk-form">
      <label style="font-size:11px;color:var(--text-faint)">Entity</label>
      <select name="entity_id" required style="width:100%;margin-bottom:8px">${entities.map((e) => `<option value="${e.id}" ${isEdit && existing.entity_id === e.id ? "selected" : ""}>${e.name}</option>`).join("")}</select>
      <input type="text" name="layer" placeholder="Layer" value="${isEdit ? existing.layer : ""}" required style="width:100%;margin-bottom:8px" />
      <input type="text" name="component" placeholder="Component" value="${isEdit ? existing.component : ""}" style="width:100%;margin-bottom:8px" />
      <label style="font-size:11px;color:var(--text-faint)">STRIDE Category</label>
      <select name="stride_category" required style="width:100%;margin-bottom:8px">${strideOptions.map((s) => `<option value="${s}" ${isEdit && existing.stride_category === s ? "selected" : ""}>${s}</option>`).join("")}</select>
      <input type="text" name="threat" placeholder="Threat title" value="${isEdit ? existing.threat : ""}" required style="width:100%;margin-bottom:8px" />
      <input type="text" name="asset" placeholder="Asset at risk" value="${isEdit ? existing.asset : ""}" style="width:100%;margin-bottom:8px" />
      <textarea name="description" placeholder="Description" style="width:100%;min-height:50px;background:var(--panel);border:1px solid var(--border);color:var(--text);border-radius:5px;padding:8px;margin-bottom:8px">${isEdit ? existing.description : ""}</textarea>
      <div class="grid grid-2" style="gap:8px">
        ${numInput("damage", "Damage", isEdit && existing.damage)}
        ${numInput("reproducibility", "Reproducibility", isEdit && existing.reproducibility)}
        ${numInput("exploitability", "Exploitability", isEdit && existing.exploitability)}
        ${numInput("affected_users", "Affected Users", isEdit && existing.affected_users)}
        ${numInput("discoverability", "Discoverability", isEdit && existing.discoverability)}
        <div>
          <label style="font-size:11px;color:var(--text-faint);display:block;margin-bottom:2px">Confidence</label>
          <select name="confidence" style="width:100%">
            ${["High", "Medium", "Low"].map((c) => `<option value="${c}" ${isEdit && existing.confidence === c ? "selected" : ""}>${c}</option>`).join("")}
          </select>
        </div>
      </div>
      <textarea name="recommended_controls" placeholder="Recommended controls" style="width:100%;min-height:50px;background:var(--panel);border:1px solid var(--border);color:var(--text);border-radius:5px;padding:8px;margin:8px 0">${isEdit ? existing.recommended_controls : ""}</textarea>
      <div id="live-dread" class="mono" style="color:var(--accent);margin-bottom:10px">Live DREAD preview will appear here</div>
      <button type="submit" class="btn">${isEdit ? "Save Changes" : "Create Threat"}</button>
    </form>
  `);

  const form = document.getElementById("risk-form");
  const preview = document.getElementById("live-dread");
  function updatePreview() {
    const nums = ["damage", "reproducibility", "exploitability", "affected_users", "discoverability"].map((n) => parseFloat(form[n].value) || 0);
    const score = Math.round((nums.reduce((a, b) => a + b, 0) / 5) * 100) / 100;
    let level = "Low";
    if (score > 7) level = "Critical"; else if (score > 5) level = "High"; else if (score > 3) level = "Medium";
    preview.innerHTML = `DREAD Score: ${score} — <span class="sev-${level}">${level}</span>`;
  }
  form.querySelectorAll("input[type=number]").forEach((i) => i.addEventListener("input", updatePreview));
  updatePreview();

  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const fd = new FormData(form);
    const payload = {
      entity_id: fd.get("entity_id"), layer: fd.get("layer"), component: fd.get("component"),
      stride_category: fd.get("stride_category"), threat: fd.get("threat"), asset: fd.get("asset"),
      description: fd.get("description"),
      damage: parseInt(fd.get("damage")), reproducibility: parseInt(fd.get("reproducibility")),
      exploitability: parseInt(fd.get("exploitability")), affected_users: parseInt(fd.get("affected_users")),
      discoverability: parseInt(fd.get("discoverability")), confidence: fd.get("confidence"),
      recommended_controls: fd.get("recommended_controls"),
      impact: isEdit ? existing.impact : "", existing_controls: isEdit ? existing.existing_controls : "",
      framework_mapping: isEdit ? existing.framework_mapping : [], source: isEdit ? existing.source : "",
    };
    if (isEdit) {
      await api(`/risks/${existing.id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    } else {
      await api("/risks", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    }
    closeModal();
    loadView("risks");
  });
}

// ---------------------------------------------------------------------------
// Threat Model view (grouped structured view by layer)
// ---------------------------------------------------------------------------
async function renderThreatModel() {
  const risks = await api("/risks?sort_by=dread_score&order=desc");
  const byLayer = {};
  risks.forEach((r) => { (byLayer[r.layer] = byLayer[r.layer] || []).push(r); });

  content.innerHTML = `
    <div class="disclaimer">Structured STRIDE threat models generated per payment-ecosystem layer. Each entry follows: Entity → Component → Threat → STRIDE → Asset → Impact → DREAD → Mitigation.</div>
    ${Object.entries(byLayer).map(([layer, list]) => `
      <div class="section-title">${layer} (${list.length} threats)</div>
      <div class="grid grid-2">
        ${list.map((r) => `
          <div class="card">
            <div class="entity-meta">${r.entity_id} · ${r.component || "—"}</div>
            <div class="entity-name" style="font-size:13px">${r.threat}</div>
            <div class="tag-row" style="margin-top:6px">
              <span class="tag">${r.stride_category}</span>
              <span class="tag sev-${r.risk_level}">${r.risk_level} · ${r.dread_score}</span>
              <span class="tag confidence-${r.confidence}">${r.confidence} confidence</span>
            </div>
            <div class="entity-desc" style="margin-top:8px"><strong>Asset:</strong> ${r.asset || "—"}</div>
            <div class="entity-desc"><strong>Impact:</strong> ${r.impact || "—"}</div>
            <div class="entity-desc"><strong>Mitigation:</strong> ${r.recommended_controls || "—"}</div>
          </div>
        `).join("")}
      </div>
    `).join("")}
  `;
}

// ---------------------------------------------------------------------------
// Framework Mapping
// ---------------------------------------------------------------------------
async function renderFrameworks() {
  const fw = await api("/frameworks/mapping");
  content.innerHTML = `
    <div class="section-title">RBI Cybersecurity Requirements</div>
    <div class="disclaimer">RBI directly regulates banks, PSPs, and licensed Payment Aggregators. TPAPs and technology providers are marked "Reference/Relevance" where RBI does not directly license the entity but the ecosystem is still shaped by RBI/NPCI rules applicable to their partner banks.</div>
    ${fw.rbi.map((c) => `
      <div class="card" style="margin-bottom:10px">
        <div class="entity-name" style="font-size:13px">${c.code} — ${c.title}</div>
        <div class="tag-row">
          <span class="pill" style="color:${c.applicability === "Direct" ? "var(--low)" : "var(--medium)"}">${c.applicability}</span>
          <span class="entity-meta" style="margin:0">${c.topic}</span>
        </div>
        <div class="entity-desc" style="margin-top:8px">Mapped risks: <strong>${c.risk_count}</strong> · Applies to: ${c.applies_to.join(", ")}</div>
      </div>
    `).join("")}

    <div class="section-title">OWASP API Security Top 10 (2023)</div>
    <div class="grid grid-2">
      ${fw.owasp_api_top10_2023.map((c) => `
        <div class="card">
          <div class="entity-name" style="font-size:13px">${c.code}</div>
          <div class="entity-meta" style="margin-bottom:8px">${c.title}</div>
          <div class="entity-desc">Mapped risks: <strong>${c.risk_count}</strong></div>
        </div>
      `).join("")}
    </div>

    <div class="section-title">NIST Cybersecurity Framework 2.0 Functions</div>
    <div class="tag-row">${fw.nist_csf.map((c) => `<span class="tag">${c.code} — ${c.title}</span>`).join("")}</div>
  `;
}

// ---------------------------------------------------------------------------
// Comparison
// ---------------------------------------------------------------------------
async function renderCompare() {
  const entities = await api("/entities");
  content.innerHTML = `
    <div class="filters">
      <select id="compare-select" multiple size="6" style="min-width:280px;height:140px">
        ${entities.map((e) => `<option value="${e.id}">${e.name}</option>`).join("")}
      </select>
      <button class="btn" id="compare-btn">Compare Selected</button>
    </div>
    <div id="compare-result"></div>
  `;
  document.getElementById("compare-btn").addEventListener("click", async () => {
    const selected = Array.from(document.getElementById("compare-select").selectedOptions).map((o) => o.value);
    if (selected.length < 2) { alert("Select at least two entities to compare."); return; }
    const result = await api(`/compare?entities=${selected.join(",")}`);
    document.getElementById("compare-result").innerHTML = `
      <div class="section-title">Comparison</div>
      <div class="card">
        <table>
          <thead><tr><th>Entity</th><th>Type</th><th>Threats</th><th>Critical</th><th>High</th><th>Medium</th><th>Low</th><th>Avg DREAD</th></tr></thead>
          <tbody>
            ${result.entities.map((e) => `<tr>
              <td>${e.name}</td><td>${e.type}</td><td class="mono">${e.total_threats}</td>
              <td class="sev-Critical mono">${e.critical}</td><td class="sev-High mono">${e.high}</td>
              <td class="sev-Medium mono">${e.medium}</td><td class="sev-Low mono">${e.low}</td>
              <td class="mono">${e.avg_dread}</td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
      <div class="disclaimer">${result.disclaimer}</div>
      <div class="card chart-card" style="margin-top:14px"><canvas id="chart-compare"></canvas></div>
    `;
    CHARTS.compare = new Chart(document.getElementById("chart-compare"), {
      type: "bar",
      data: {
        labels: result.entities.map((e) => e.name),
        datasets: [
          { label: "Critical", data: result.entities.map((e) => e.critical), backgroundColor: SEV_COLORS.Critical },
          { label: "High", data: result.entities.map((e) => e.high), backgroundColor: SEV_COLORS.High },
          { label: "Medium", data: result.entities.map((e) => e.medium), backgroundColor: SEV_COLORS.Medium },
          { label: "Low", data: result.entities.map((e) => e.low), backgroundColor: SEV_COLORS.Low },
        ],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: "#8A96A3", font: { size: 10 } } }, title: { display: true, text: "Threats by Severity per Entity", color: "#8A96A3", font: { family: "monospace", size: 11 } } },
        scales: {
          x: { stacked: true, ticks: { color: "#566270", font: { size: 10 } }, grid: { color: "#171F27" } },
          y: { stacked: true, ticks: { color: "#566270", font: { size: 10 } }, grid: { color: "#171F27" } },
        },
      },
    });
  });
}

// ---------------------------------------------------------------------------
// Systemic Risk
// ---------------------------------------------------------------------------
async function renderSystemic() {
  const s = await api("/systemic-risk");
  content.innerHTML = `
    <div class="grid grid-2">
      ${statCard("Systemic Risk Score", s.systemic_risk_score, "/ 10")}
      ${statCard("Shared Dependencies Identified", s.shared_dependencies.length)}
    </div>
    <div class="disclaimer">${s.methodology}</div>
    <div class="section-title">Shared Infrastructure Dependencies</div>
    <div class="card">
      <table>
        <thead><tr><th>Dependency</th><th>Dependent Count</th><th>Avg DREAD</th><th>Threats</th><th>Dependents</th></tr></thead>
        <tbody>
          ${s.shared_dependencies.map((d) => `
            <tr>
              <td>${d.name}</td>
              <td class="mono">${d.dependent_count}</td>
              <td class="mono">${d.avg_dread}</td>
              <td class="mono">${d.threat_count}</td>
              <td>${d.dependents.map((x) => `<span class="tag">${x}</span>`).join(" ")}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
    <div class="section-title">Ecosystem Dependency Flow</div>
    <div class="diagram-flow">
      <div class="diagram-node">Users / Devices</div><span class="diagram-arrow">→</span>
      <div class="diagram-node">Payment Applications</div><span class="diagram-arrow">→</span>
      <div class="diagram-node">API / Payment Gateway</div><span class="diagram-arrow">→</span>
      <div class="diagram-node">PSP / Bank</div><span class="diagram-arrow">→</span>
      <div class="diagram-node">Payment Rails</div><span class="diagram-arrow">→</span>
      <div class="diagram-node">Recipient / Merchant</div>
    </div>
  `;
}

// ---------------------------------------------------------------------------
// Sources
// ---------------------------------------------------------------------------
async function renderSources() {
  const sources = await api("/sources");
  content.innerHTML = `
    <div class="card">
      <table>
        <thead><tr><th>Title</th><th>Organization</th><th>Type</th><th>Link</th></tr></thead>
        <tbody>
          ${sources.map((s) => `
            <tr>
              <td>${s.title}</td>
              <td>${s.organization}</td>
              <td><span class="tag">${s.source_type}</span></td>
              <td>${s.url ? `<a href="${s.url}" target="_blank" style="color:var(--accent)">open ↗</a>` : "—"}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    </div>
  `;
}

// ---------------------------------------------------------------------------
// About / Methodology
// ---------------------------------------------------------------------------
async function renderAbout() {
  const scale = await api("/config/dread-scale");
  content.innerHTML = `
    <div class="card">
      <div class="entity-name">Methodology</div>
      <div class="entity-desc" style="margin-top:10px;line-height:1.7">
        This platform applies <strong>STRIDE</strong> threat categorization (Spoofing, Tampering, Repudiation,
        Information Disclosure, Denial of Service, Elevation of Privilege) alongside a <strong>DREAD</strong> risk
        scoring engine to model cybersecurity risk across India's digital payment ecosystem: infrastructure/rails,
        consumer applications, payment gateways, the banking/PSP layer, merchants, and the user/device layer.
        <br/><br/>
        <strong>DREAD formula:</strong> <span class="mono">${scale.formula}</span>, scale ${scale.scale}.
        <br/><br/>
        Findings are tagged with a <strong>confidence rating</strong> (High / Medium / Low) to distinguish
        authoritative public evidence from reasonable but unverified inference, and from conceptual research
        hypotheses. No real payment platform has been scanned, tested, or attacked to produce this data — all
        findings are derived from publicly available documentation, official regulator guidance, and generalized,
        industry-wide API/payment-security risk patterns.
      </div>
    </div>
    <div class="section-title">Risk Classification Thresholds</div>
    <div class="card">
      <table>
        <thead><tr><th>DREAD Score Range</th><th>Classification</th></tr></thead>
        <tbody>
          <tr><td class="mono">1.0 – 3.0</td><td class="sev-Low">Low</td></tr>
          <tr><td class="mono">3.1 – 5.0</td><td class="sev-Medium">Medium</td></tr>
          <tr><td class="mono">5.1 – 7.0</td><td class="sev-High">High</td></tr>
          <tr><td class="mono">7.1 – 10.0</td><td class="sev-Critical">Critical</td></tr>
        </tbody>
      </table>
    </div>
    <div class="section-title">Ethical Scope</div>
    <div class="disclaimer">This is a defensive research project. No real payment platforms, gateways, or APIs
    are scanned, tested, or attacked. A local mock payment API (<span class="mono">/mock-payment-api</span>) is
    provided separately to demonstrate secure-vs-insecure webhook validation, idempotency, and authorization
    patterns without any real integration.</div>
  `;
}

// ---------------------------------------------------------------------------
// Modal helper
// ---------------------------------------------------------------------------
function openModal(html) {
  closeModal();
  const overlay = el(`<div class="overlay"><div class="modal"><span class="modal-close" id="modal-close-btn">✕ close</span>${html}</div></div>`);
  document.body.appendChild(overlay);
  document.getElementById("modal-close-btn").addEventListener("click", closeModal);
  overlay.addEventListener("click", (e) => { if (e.target === overlay) closeModal(); });
}
function closeModal() {
  document.querySelectorAll(".overlay").forEach((o) => o.remove());
}

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------
loadView("dashboard");
