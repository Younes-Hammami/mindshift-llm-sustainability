"use strict";
let me, catalog, policy, currentView;
const $ = (id) => document.getElementById(id);
const esc = (v) =>
  String(v ?? "Unknown").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const number = (v, n = 2) =>
  v === null || v === undefined
    ? "Unknown"
    : Number(v).toLocaleString("en-US", { maximumFractionDigits: n });
const options = (values, selected) =>
  values
    .map(
      (v) =>
        `<option value="${esc(v)}" ${Array.isArray(selected) ? (selected.includes(v) ? "selected" : "") : v === selected ? "selected" : ""}>${esc(v)}</option>`,
    )
    .join("");
const badge = (v) =>
  `<span class="badge ${["FAIL", "BLOCKED", "ERROR"].includes(v) ? "bad" : ["SIMULATION", "INSUFFICIENT DATA", "NOT EXECUTED"].includes(v) ? "warn" : ""}">${esc(v)}</span>`;
const notice = (text, kind = "") =>
  `<div class="notice ${kind}">${esc(text)}</div>`;
const kpi = (label, value, note) =>
  `<div class="card"><div class="kpi-label">${esc(label)}</div><div class="kpi-value">${esc(value)}</div><div class="kpi-note">${esc(note)}</div></div>`;
const table = (rows, keys) =>
  !rows.length
    ? '<div class="empty">No records yet. Activity will appear here after an employee submits a request.</div>'
    : `<div class="table-wrap"><table><thead><tr>${keys.map((k) => `<th>${esc(k.replaceAll("_", " "))}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${keys.map((k) => `<td>${["route", "execution", "status"].includes(k) ? badge(r[k]) : esc(typeof r[k] === "number" ? number(r[k], 3) : r[k])}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
async function api(url, method = "GET", data) {
  const r = await fetch(url, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(me ? { "x-csrf-token": me.csrf } : {}),
    },
    ...(data !== undefined ? { body: JSON.stringify(data) } : {}),
  });
  if (r.status === 401) {
    location.href = "/login";
    throw Error("Session expired");
  }
  const body = await r.json();
  if (!r.ok)
    throw Error(
      typeof body.detail === "string"
        ? body.detail
        : "Please check your inputs.",
    );
  return body;
}
function head(title, description) {
  $("breadcrumb").textContent = title;
  return `<div class="page-head"><div><span class="eyebrow">${me.role === "MANAGER" ? "AI GOVERNANCE" : "YOUR AI WORKSPACE"}</span><h1>${esc(title)}</h1><p>${esc(description)}</p></div><span class="pill">Policy v${policy.version}</span></div>`;
}
function policyNote() {
  $("policy-summary").textContent =
    `v${policy.version} · ${policy.objective} priority · ${policy.live_mode ? "Live only with verified mapping" : "Simulation mode"}`;
}
function runForm(id, handler) {
  $(id).addEventListener("submit", async (e) => {
    e.preventDefault();
    const b = e.target.querySelector("button[type=submit]");
    b.disabled = true;
    $("global-error").textContent = "";
    try {
      await handler(new FormData(e.target));
    } catch (err) {
      $("global-error").textContent = err.message;
    } finally {
      b.disabled = false;
    }
  });
}
function comparisonFields() {
  return `<div class="form-grid"><div><label for="current">Current configuration</label><select name="current" id="current">${options(catalog.configs, policy.baseline_config)}</select></div><div><label for="candidate">Candidate configuration</label><select name="candidate" id="candidate">${options(catalog.configs, "GPT-5 (low)")}</select></div><div><label for="length">Output length</label><select name="length" id="length">${options(catalog.lengths, "Long")}</select></div><div><label for="target_date">Requested snapshot date</label><input id="target_date" name="target_date" type="date" value="${catalog.date_max}" min="${catalog.date_min}" max="${catalog.date_max}"></div></div>`;
}
function impactBars(impacts) {
  return Object.entries(impacts)
    .map(
      ([metric, r]) =>
        `<div class="section-title"><h3>${esc(metric[0].toUpperCase() + metric.slice(1))} <span class="muted tiny">${{ energy: "Wh", carbon: "gCO₂e", water: "mL" }[metric]}</span></h3><span class="tiny muted">${r.covered_requests} paired requests</span></div><div class="bar-row"><span>Baseline</span><meter min="0" max="${Math.max(r.baseline, r.estimated_inference, 1)}" value="${r.baseline}"></meter><b>${number(r.baseline, 1)}</b></div><div class="bar-row"><span>EcoMind</span><meter min="0" max="${Math.max(r.baseline, r.estimated_inference, 1)}" value="${r.estimated_inference}"></meter><b>${number(r.estimated_inference, 1)}</b></div>`,
    )
    .join("");
}
async function overview() {
  const a = await api("/api/manager/analytics");
  $("content").innerHTML =
    head(
      "Environmental overview",
      "A clear view of your company’s AI decisions and estimated inference impact.",
    ) +
    `<div class="kpis">${kpi("Total requests", a.total, "Stored company activity")}${kpi("Local + cached answers", a.routes.LOCAL + a.routes.CACHE, "No new provider call")}${kpi("Actual API attempts", a.actual_llm_calls, `${a.simulations} simulated decisions`)}${kpi("Policy version", `v${policy.version}`, `${policy.allowed_configs.length} approved configurations`)}</div><div class="grid2"><div class="card"><div class="section-title"><h3>Estimated inference impact</h3><span class="pill">BASELINE COMPARISON</span></div>${impactBars(a.impacts)}<p class="chart-note">Includes paired, served requests only. Simulations estimate a scenario; local/cache processing is excluded. Blocked and unattributable calls earn no savings.</p></div><div class="card"><h3>How requests are handled</h3>${Object.entries(
      a.routes,
    )
      .map(
        ([route, n]) =>
          `<div class="bar-row"><span>${route}</span><meter min="0" max="${Math.max(a.total, 1)}" value="${n}"></meter><b>${n}</b></div>`,
      )
      .join(
        "",
      )}<div class="callout">Quality first, then impact.<br>Your approved models, benchmark floors and latency limits are checked for every employee request.</div><p class="tiny muted">Dataset: ${number(catalog.rows, 0)} profiles · ${catalog.configs.length} configurations<br>${catalog.date_min} → ${catalog.date_max}</p></div></div><div class="card"><div class="section-title"><h3>Recent company activity</h3><span class="muted tiny">Answers remain private to each employee</span></div>${table(a.records.slice(0, 8), ["created", "route", "execution", "task", "config", "policy_version"])}</div>`;
}
async function compareView(tradeoffs = false) {
  const title = tradeoffs ? "Environmental Trade-offs" : "AI Model Comparison";
  $("content").innerHTML =
    head(
      title,
      tradeoffs
        ? "See when an improvement in one resource increases another."
        : "Compare quality, latency and modelled resources at the same date and output length.",
    ) +
    `<div class="card"><form id="compare-form">${comparisonFields()}<label for="task">Task category</label><select id="task" name="task">${options(catalog.tasks, "agentic")}</select><p class="help">Configuration names include reasoning effort and deployment variants. Missing evidence stays unknown.</p><button type="submit">${tradeoffs ? "Detect trade-offs" : "Compare configurations"} →</button></form></div><div id="comparison-result"></div>`;
  runForm("compare-form", async (f) => {
    const r = await api("/api/manager/compare", "POST", Object.fromEntries(f));
    $("comparison-result").innerHTML =
      `<div class="card"><div class="section-title"><h2>Decision evidence</h2>${badge(r.status)}</div>${notice(r.explanation, r.status === "FAIL" ? "bad" : r.status === "PASS" ? "" : "warn")}${r.checks.map(([name, ok, text]) => `<p class="detail">${ok ? "✓" : "×"} <b>${esc(name)}</b> — ${esc(text)}</p>`).join("")}${r.missing?.map((x) => notice("Missing evidence: " + x, "warn")).join("") || ""}<h3>Environmental Trade-offs</h3>${r.tradeoffs.length ? r.tradeoffs.map((x) => notice(x, "warn")).join("") : '<p class="detail">No opposing changes detected among known values. Review the full table for missing evidence.</p>'}${r.metrics ? table(r.metrics, ["metric", "unit", "current", "current_std", "candidate", "candidate_std", "change_%"]) : ""}<p class="chart-note">Snapshot ${esc(r.date_used)} · fallback ${esc(r.gap_days)} days · output ${esc(r.length)}. Standard deviation describes modelled dispersion.</p>${
        r.quality_detail
          ? `<h3>Task quality benchmarks</h3>${table(
              Object.entries(r.quality_detail.current).map(
                ([benchmark, value]) => ({
                  benchmark,
                  current: value,
                  candidate: r.quality_detail.candidate[benchmark],
                }),
              ),
              ["benchmark", "current", "candidate"],
            )}<p class="detail">Time to first answer token: ${number(r.ttft[0])} → ${number(r.ttft[1])} seconds.</p>`
          : ""
      }</div>`;
  });
}
async function simulator() {
  $("content").innerHTML =
    head(
      "Usage Impact Simulator",
      "Find the request volume at which per-request savings disappear.",
    ) +
    `<div class="card"><form id="sim-form">${comparisonFields()}<div class="form-grid"><div><label for="metric">Environmental resource</label><select id="metric" name="metric">${options(["energy", "carbon", "water"], policy.objective)}</select></div><div><label for="volume">Baseline monthly requests</label><input id="volume" name="volume" type="number" value="1000" min="1" max="1000000000000" required></div><div><label for="growth">Expected volume multiplier</label><input id="growth" name="growth" type="number" value="4" min="0.01" max="1000" step="0.01" required></div></div><button type="submit">Simulate usage →</button></form></div><div id="sim-result"></div>`;
  runForm("sim-form", async (f) => {
    const body = Object.fromEntries(f);
    body.volume = Number(body.volume);
    body.growth = Number(body.growth);
    const r = await api("/api/manager/simulate", "POST", body);
    $("sim-result").innerHTML =
      `<div class="kpis">${kpi("Break-even growth", number(r.break_even_factor) + "×", "Beyond this, total impact rises")}${kpi("Break-even requests", number(r.break_even_volume, 0), "At the selected baseline volume")}</div>${notice(`Snapshot ${r.date_used} · ${r.length} output · ${r.metric} (${r.unit}). Constant per-query estimates; no infrastructure scale effects modelled.`)}<div class="card">${table(r.table, ["volume_factor", "baseline_total", "new_total", "change_%"])}</div>`;
  });
}
async function policies() {
  $("content").innerHTML =
    head(
      "Company AI Policies",
      "Set the boundaries your employees’ assistant must follow.",
    ) +
    `<form id="policy-form"><div class="grid2"><div class="card"><h3>Approved AI configurations</h3><label for="baseline_config">Fixed-model baseline</label><select id="baseline_config" name="baseline_config">${options(catalog.configs, policy.baseline_config)}</select><label for="baseline_length">Baseline output length</label><select id="baseline_length" name="baseline_length">${options(catalog.lengths, policy.baseline_length)}</select><label for="allowed_families">Approved model families</label><select id="allowed_families" name="allowed_families" multiple>${options(catalog.families, policy.allowed_families)}</select><p class="help">Use Ctrl / Cmd to select several. A configuration must satisfy both approval lists.</p><label for="allowed_configs">Approved configurations</label><select id="allowed_configs" name="allowed_configs" multiple>${options(catalog.configs, policy.allowed_configs)}</select></div><div class="card"><h3>Quality & performance</h3><label for="objective">Resource to optimize</label><select id="objective" name="objective">${options(["energy", "carbon", "water"], policy.objective)}</select><label for="max_ttft_s">Maximum time to first answer token (seconds)</label><input id="max_ttft_s" name="max_ttft_s" type="number" min="0" step="0.1" required value="${policy.max_ttft_s}"><label for="max_quality_drop">Maximum quality drop for comparisons (points)</label><input id="max_quality_drop" name="max_quality_drop" type="number" min="0" step="0.1" required value="${policy.max_quality_drop}"><h3>Routing quality gaps vs baseline</h3>${["low", "medium", "high"].map((k) => `<label for="gap_${k}">${k} difficulty: maximum gap (points)</label><input id="gap_${k}" name="gap_${k}" type="number" min="0" step="0.1" required value="${policy.quality_gap_by_difficulty[k]}">`).join("")}<label for="quality_task">Task benchmark floor</label><select id="quality_task">${options(catalog.tasks, "general")}</select><label for="quality_floor">Minimum benchmark score (optional)</label><input id="quality_floor" type="number" min="0" step="0.1" placeholder="No absolute floor"><div class="checkbox-row"><input id="block_on_tradeoff" type="checkbox" ${policy.block_on_tradeoff ? "checked" : ""}><label for="block_on_tradeoff">Reject configurations that increase any resource</label></div><div class="checkbox-row"><input id="live_mode" type="checkbox" ${policy.live_mode ? "checked" : ""}><label for="live_mode">Authorize live API execution</label></div><p class="detail">Live execution also requires operator opt-in, a key and an independently verified endpoint mapping. Otherwise the result is explicitly a simulation.</p><label for="reference_date">Snapshot date (latest or YYYY-MM-DD)</label><input id="reference_date" value="${esc(policy.reference_date)}" required><label for="max_gap_days">Maximum date fallback (days)</label><input id="max_gap_days" type="number" min="0" max="7" value="${policy.max_gap_days}" required></div></div><button type="submit">Save company policy →</button> <span id="policy-message" role="status"></span></form>`;
  $("quality_task").onchange = () => {
    $("quality_floor").value =
      policy.min_quality_by_task[$("quality_task").value] ?? "";
  };
  $("quality_task").onchange();
  runForm("policy-form", async (f) => {
    const p = {
      ...policy,
      baseline_config: f.get("baseline_config"),
      baseline_length: f.get("baseline_length"),
      allowed_configs: f.getAll("allowed_configs"),
      allowed_families: f.getAll("allowed_families"),
      objective: f.get("objective"),
      max_ttft_s: Number(f.get("max_ttft_s")),
      max_quality_drop: Number(f.get("max_quality_drop")),
      quality_gap_by_difficulty: Object.fromEntries(
        ["low", "medium", "high"].map((k) => [k, Number(f.get("gap_" + k))]),
      ),
      block_on_tradeoff: $("block_on_tradeoff").checked,
      live_mode: $("live_mode").checked,
      reference_date: $("reference_date").value,
      max_gap_days: Number($("max_gap_days").value),
      min_quality_by_task: { ...policy.min_quality_by_task },
    };
    if ($("quality_floor").value !== "")
      p.min_quality_by_task[$("quality_task").value] = Number(
        $("quality_floor").value,
      );
    else delete p.min_quality_by_task[$("quality_task").value];
    policy = await api("/api/manager/policy", "PUT", p);
    policyNote();
    $("policy-message").textContent =
      `Saved v${policy.version}. Applies to the next employee request.`;
  });
}
async function analytics() {
  const a = await api("/api/manager/analytics");
  $("content").innerHTML =
    head(
      "Company Usage Analytics",
      "Activity from persisted application records, scoped to your company.",
    ) +
    `<div class="kpis">${kpi("Requests", a.total, "All stored routes")}${kpi("LOCAL", a.routes.LOCAL, "Computed answers")}${kpi("CACHE", a.routes.CACHE, "Valid prior answers")}${kpi("Actual API attempts", a.actual_llm_calls, `${a.simulations} simulations`)}</div><div class="card">${impactBars(a.impacts)}</div><div class="card">${table(a.records, ["created", "route", "execution", "task", "config", "policy_version", "llm_calls"])}</div>`;
}
function renderReceipt(r) {
  return `<div class="card receipt"><div class="section-title"><h2>AI Usage Report</h2>${badge(r.execution)}</div><div class="kpis">${kpi("Route", r.route, "Local classification · 0 classifier API calls")}${kpi("Actual API attempts", r.llm_calls, "No automatic retries")}${kpi("Output bucket", r.length || "None", "No silent length substitution")}${kpi("Policy", `v${r.policy_version ?? "—"}`, r.task)}</div><p class="detail">${esc(r.config || "No LLM configuration used")} · ${esc(r.difficulty)} difficulty · snapshot ${esc(r.date_used || "Unavailable")}</p><div class="answer">${esc(r.answer)}</div><p class="detail">${esc(r.footprint_basis)}</p>${
    r.baseline
      ? table(
          ["energy", "carbon", "water"].map((m) => ({
            resource: m,
            unit: r.baseline[m].unit,
            estimate: r.estimate
              ? r.estimate[m].mean
              : r.route === "LOCAL" || r.route === "CACHE"
                ? 0
                : null,
            baseline: r.baseline[m].mean,
            avoided: r.avoided?.[m]?.abs ?? null,
            dispersion: r.estimate?.[m]?.std ?? null,
          })),
          ["resource", "unit", "estimate", "baseline", "avoided", "dispersion"],
        )
      : notice(
          "No defensible paired footprint is available; no environmental saving is claimed.",
          "warn",
        )
  }<p class="chart-note">Baseline uses the company’s fixed output budget. Configuration-only comparisons use matching output lengths in AI Model Comparison. Zero in LOCAL/CACHE rows means no new LLM inference; total processing impact is unknown.</p>${r.notes.map((n) => notice(n, "warn")).join("")}${r.tip ? notice(r.tip) : ""}${r.candidates.length ? `<details><summary>Why this configuration?</summary>${table(r.candidates, ["config", "eligible", "quality", "ttft_s", "objective", "reason"])}</details>` : ""}</div>`;
}
async function assistant() {
  $("content").innerHTML =
    head(
      "Smart AI Assistant",
      "Ask your question. EcoMind checks local tools, valid cache and approved AI configurations.",
    ) +
    notice(
      `Company policy v${policy.version} · ${policy.objective} priority · ${policy.max_ttft_s}s maximum first-token latency. ${policy.live_mode ? "Live execution requires an operator-verified mapping." : "LLM requests run in SIMULATION; no generated answer is claimed."}`,
    ) +
    `<div class="card"><div class="section-title"><h3>What can we help you with?</h3><span class="pill">GOVERNED BY YOUR COMPANY</span></div><div class="actions examples"><button class="secondary" id="example-local">Calculate 125 × 8</button><button class="secondary" id="example-email">Draft a short email</button><button class="secondary" id="example-code">Write a Python function</button></div><form id="ask-form"><label for="prompt">Your request</label><textarea id="prompt" name="prompt" placeholder="Describe what you need…" maxlength="20000" required></textarea><div class="actions"><button type="submit">Send request →</button><span class="detail">Your raw prompt is not saved in usage history.</span></div></form></div><div id="receipt"></div>`;
  $("example-local").onclick = () => {
    $("prompt").value = "125 x 8";
  };
  $("example-email").onclick = () => {
    $("prompt").value = "Draft a short email confirming Tuesday's meeting";
  };
  $("example-code").onclick = () => {
    $("prompt").value =
      "Write a Python function that parses ISO dates and handles edge cases";
  };
  runForm("ask-form", async (f) => {
    const r = await api("/api/employee/ask", "POST", {
      prompt: f.get("prompt"),
    });
    $("receipt").innerHTML = renderReceipt(r);
  });
}
async function history() {
  const rows = await api("/api/employee/history");
  $("content").innerHTML =
    head(
      "Personal Usage History",
      "Your own answers and routing evidence, stored across sessions.",
    ) +
    `<div class="card">${table(rows, ["id", "created", "route", "execution", "task", "config", "policy_version"])}</div>${rows.map((r) => `<details class="card"><summary>Request #${r.id} · ${esc(r.created)} · ${esc(r.route)}</summary>${renderReceipt(r)}</details>`).join("")}`;
}
async function reports() {
  const rows = await api("/api/employee/history");
  $("content").innerHTML =
    head(
      "AI Usage Report",
      "Review the evidence and limits behind your most recent request.",
    ) +
    (rows.length
      ? renderReceipt(rows[0])
      : '<div class="card empty">No usage report yet. Send a request in Smart AI Assistant to create one.</div>');
}
async function navigate(view) {
  currentView = view;
  $("global-error").textContent = "";
  $("content").innerHTML = '<p class="muted">Loading…</p>';
  document
    .querySelectorAll("#nav button")
    .forEach((b) => b.classList.toggle("active", b.dataset.view === view));
  try {
    policy = await api("/api/policy");
    policyNote();
    await {
      overview,
      compare: () => compareView(),
      tradeoffs: () => compareView(true),
      simulator,
      policies,
      analytics,
      assistant,
      history,
      reports,
    }[view]();
  } catch (err) {
    $("global-error").textContent = err.message;
    $("content").innerHTML =
      '<p class="muted">This view could not load. Select it again to retry.</p>';
  }
}
async function init() {
  try {
    me = await api("/api/me");
    [catalog, policy] = await Promise.all([
      api("/api/catalog"),
      api("/api/policy"),
    ]);
    $("company").textContent = me.company;
    $("role").textContent =
      me.role === "MANAGER" ? "Manager access" : "Employee access";
    const nav =
      me.role === "MANAGER"
        ? [
            ["overview", "Environmental overview"],
            ["compare", "AI Model Comparison"],
            ["tradeoffs", "Environmental Trade-offs"],
            ["simulator", "Usage Impact Simulator"],
            ["policies", "Company AI Policies"],
            ["analytics", "Company Usage Analytics"],
          ]
        : [
            ["assistant", "Smart AI Assistant"],
            ["reports", "AI Usage Report"],
            ["history", "Personal Usage History"],
          ];
    $("nav").innerHTML = nav
      .map(([id, label]) => `<button data-view="${id}">${label}</button>`)
      .join("");
    document
      .querySelectorAll("#nav button")
      .forEach((b) => (b.onclick = () => navigate(b.dataset.view)));
    $("logout").onclick = async () => {
      await api("/api/logout", "POST", {});
      location.href = "/login";
    };
    await navigate(nav[0][0]);
  } catch (err) {
    $("global-error").textContent = err.message;
  }
}
init();
