"use strict";
let me, catalog, policy, comparison, liveReadiness;
let comparisonRequest = 0;
const $ = (id) => document.getElementById(id);
const esc = (value) =>
  String(value ?? "Unknown").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const number = (v, digits = 2) =>
  v === null || v === undefined || !Number.isFinite(Number(v))
    ? "Unknown"
    : Number(v).toLocaleString("en-US", { maximumFractionDigits: digits });
const tasks = {
  general: "General questions",
  writing: "Writing & translation",
  coding: "Programming",
  reasoning: "Reasoning",
  math: "Mathematics",
  long_context: "Long documents",
  agentic: "Working with tools",
};
const benchmarks = {
  q_index: "Intelligence Index",
  q_livecodebench: "LiveCodeBench",
  q_scicode: "SciCode",
  q_gpqa: "GPQA Diamond",
  q_hle: "Humanity’s Last Exam",
  q_ifbench: "IFBench (instruction following)",
  q_lcr: "Long-context reasoning",
  q_aime25: "AIME 2025",
  q_tau2: "Tool-use benchmark",
  q_terminal: "Terminal-Bench",
};
const resources = {
  energy: ["Energy", "Wh"],
  carbon: ["Carbon", "gCO₂e"],
  water: ["Water", "mL"],
};
const labels = {
  PASS: "Recommended",
  FAIL: "Not Recommended",
  "INSUFFICIENT DATA": "Not Enough Data",
  BLOCKED: "Not run",
  "NOT EXECUTED": "Not run",
  ERROR: "API ERROR",
};
const badge = (value) =>
  `<span class="badge ${["FAIL", "BLOCKED", "NOT EXECUTED", "ERROR"].includes(value) ? "bad" : ["INSUFFICIENT DATA", "SIMULATION"].includes(value) ? "warn" : ""}">${esc(labels[value] || value)}</span>`;
const options = (values, selected, names = {}) =>
  values
    .map(
      (v) =>
        `<option value="${esc(v)}" ${v === selected ? "selected" : ""}>${esc(names[v] || v)}</option>`,
    )
    .join("");
const notice = (text, kind = "") =>
  `<p class="notice ${kind}">${esc(text)}</p>`;
async function api(url, method = "GET", data) {
  const response = await fetch(url, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(me ? { "x-csrf-token": me.csrf } : {}),
    },
    ...(data !== undefined ? { body: JSON.stringify(data) } : {}),
  });
  if (response.status === 401) {
    location.href = "/login";
    throw Error("Please sign in again.");
  }
  const body = await response.json();
  if (!response.ok)
    throw Error(
      typeof body.detail === "string"
        ? body.detail
        : "Check the values and try again.",
    );
  return body;
}
function formAction(id, action, loading) {
  $(id).addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = event.target.querySelector("button[type=submit]"),
      original = button.textContent;
    button.disabled = true;
    button.textContent = loading;
    $("global-error").textContent = "";
    try {
      await action(new FormData(event.target));
    } catch (error) {
      $("global-error").textContent = error.message;
      $("global-error").scrollIntoView({ block: "nearest" });
    } finally {
      button.disabled = false;
      button.textContent = original;
    }
  });
}
function contextLine(date, length, gap) {
  return `<p class="context-line">Snapshot: <b>${esc(date || "Unavailable")}</b><span>Answer length: <b>${esc(length || "Not applicable")}</b></span>${gap ? `<span>Nearest common snapshot, ${esc(gap)} day${gap === 1 ? "" : "s"} from your date</span>` : ""}</p>`;
}
function comparisonBody() {
  return {
    current: $("current").value,
    candidate: $("candidate").value,
    task: $("task").value,
    length: $("length").value,
    target_date: $("target_date").value || null,
  };
}
function average(values) {
  const numbers = Object.values(values);
  return numbers.length &&
    numbers.every((v) => v !== null && Number.isFinite(v))
    ? numbers.reduce((a, b) => a + b, 0) / numbers.length
    : null;
}
function qualityRows(result) {
  if (!result.quality_detail) return "";
  return Object.entries(result.quality_detail.current)
    .map(
      ([name, value]) =>
        `<tr><th scope="row">${esc(benchmarks[name] || name)}</th><td>${number(value)}</td><td>${number(result.quality_detail.candidate[name])}</td></tr>`,
    )
    .join("");
}
function recommendation(result) {
  if (result.status === "INSUFFICIENT DATA")
    return "We need comparable data for both models at this date and answer length. Try another date or model.";
  if (result.status === "PASS")
    return `The candidate meets your quality and response-time limits and uses less estimated ${policy.objective}.`;
  const reasons = result.checks
    .filter(([, ok]) => !ok)
    .map(
      ([name]) =>
        ({
          quality: "The quality drop is larger than your tolerance.",
          "quality floor":
            "The candidate falls below a required quality score.",
          latency: "The candidate is slower than your response-time limit.",
          objective: `The candidate does not reduce estimated ${policy.objective}.`,
          "trade-off": "A resource increase is blocked by your company policy.",
        })[name] || "A company requirement is not met.",
    );
  return (
    reasons.join(" ") || "The candidate does not meet all company requirements."
  );
}
function renderComparison(result) {
  const q = result.quality_detail;
  const rows = q
    ? `<tr><th scope="row">Task quality <small>Benchmark score, higher is better</small></th><td>${number(average(q.current))}</td><td>${number(average(q.candidate))}</td></tr><tr><th scope="row">Response time <small>Seconds to first answer</small></th><td>${number(result.ttft[0])} s</td><td>${number(result.ttft[1])} s</td></tr>`
    : "";
  const impacts = (result.metrics || [])
    .map(
      (m) =>
        `<tr><th scope="row">${esc(resources[m.metric][0])} <small>${esc(resources[m.metric][1])} per answer</small></th><td>${number(m.current)}</td><td>${number(m.candidate)}</td></tr>`,
    )
    .join("");
  return `<div class="card result-card"><div class="section-title"><h2>Your recommendation</h2>${badge(result.status)}</div><p class="result-explanation">${esc(recommendation(result))}</p>${contextLine(result.date_used, result.length, result.gap_days)}${result.tradeoffs.map((w) => notice("Environmental trade-off: " + w, "warn")).join("")}${result.metrics ? `<div class="table-wrap"><table class="comparison-table"><caption class="sr-only">Current and candidate quality, response time and estimated environmental resources</caption><thead><tr><th scope="col">What we compare</th><th scope="col">Current model</th><th scope="col">Candidate model</th></tr></thead><tbody>${rows}${impacts}</tbody></table></div>` : ""}<details class="evidence"><summary>See the scientific evidence</summary><p class="detail">${esc(result.explanation)}</p>${result.missing?.length ? notice("Missing evidence: " + result.missing.join(", "), "warn") : ""}${q ? `<div class="table-wrap"><table><caption>Relevant task benchmarks · ${esc(tasks[result.task])}</caption><thead><tr><th scope="col">Benchmark</th><th scope="col">Current</th><th scope="col">Candidate</th></tr></thead><tbody>${qualityRows(result)}</tbody></table></div>` : ""}${result.metrics ? `<p class="detail">Modelled standard deviation (current / candidate): ${result.metrics.map((m) => `${esc(resources[m.metric][0])} ${number(m.current_std)} / ${number(m.candidate_std)} ${esc(m.unit)}`).join("; ")}. This describes dispersion, not a confidence interval.</p>` : ""}</details></div>${result.metrics ? simulationSection() : ""}`;
}
function simulationSection() {
  return `<details class="card expandable" id="usage-section"><summary>Simulate Higher Usage <span>When could savings disappear?</span></summary><p class="detail">Uses the models, date and answer length in your comparison above. More requests can cancel a smaller per-answer footprint.</p><form id="sim-form"><div class="form-grid three"><div><label for="metric">Resource</label><select id="metric" name="metric">${options(Object.keys(resources), policy.objective, Object.fromEntries(Object.entries(resources).map(([k, v]) => [k, v[0]])))}</select></div><div><label for="volume">Current monthly requests</label><input id="volume" name="volume" type="number" value="1000" min="1" max="1000000000000" required></div><div><label for="growth">Future usage (× current)</label><input id="growth" name="growth" type="number" value="4" min="0.01" max="1000" step="0.01" required></div></div><button type="submit" class="secondary">Simulate usage</button></form><div id="sim-result" aria-live="polite"></div></details>`;
}
function attachSimulation() {
  if (!$("sim-form")) return;
  formAction(
    "sim-form",
    async (f) => {
      const saved = comparison;
      const r = await api("/api/manager/simulate", "POST", {
        current: saved.current,
        candidate: saved.candidate,
        length: saved.length,
        target_date: saved.date_used,
        metric: f.get("metric"),
        volume: Number(f.get("volume")),
        growth: Number(f.get("growth")),
      });
      if (comparison !== saved) return;
      const selected = r.table.find(
        (row) => row.volume_factor === Number(f.get("growth")),
      );
      $("sim-result").innerHTML =
        notice(
          `Savings disappear above ${number(r.break_even_factor)}× current usage (about ${number(r.break_even_volume, 0)} requests).`,
        ) +
        `<p>At ${number(f.get("growth"))}× usage, estimated ${esc(r.metric)} is <b>${number(Math.abs(selected["change_%"]), 1)}% ${selected["change_%"] > 0 ? "higher" : "lower"}</b> than today.</p><p class="detail">Same per-answer estimate at every volume. Infrastructure scale effects are excluded.</p>`;
    },
    "Simulating…",
  );
}
function dataSection() {
  return `<details class="card expandable" id="data-section"><summary>How our data works <span>From the official dataset to a decision</span></summary><ol class="data-flow" aria-label="Dataset process"><li><b>Official CSV</b><span>MindShift dataset</span></li><li><b>Cleaning</b><span>Keep unknowns, combine duplicates</span></li><li><b>Profiles</b><span>Quality, performance, environment</span></li><li><b>Comparison</b><span>Same date and answer length</span></li><li><b>Recommendation</b><span>Quality and speed before savings</span></li></ol><div id="data-context">${dataContext()}</div><p class="detail">Energy is in Wh, carbon in gCO₂e and water in mL per answer. The comparison uses benchmarks relevant to your chosen task. Missing scores remain unknown. We can use a common snapshot within seven days of the requested date; we always show the date used and never change the answer length for you.</p></details>`;
}
function dataContext() {
  const r = comparison;
  return (
    contextLine(
      r ? r.date_used : catalog.date_max,
      r?.length || "Long",
      r?.gap_days,
    ) +
    `<p class="detail">${
      r
        ? `Task: <b>${esc(tasks[r.task])}</b>. Relevant benchmarks: ${
            r.quality_detail
              ? Object.keys(r.quality_detail.current)
                  .map((b) => esc(benchmarks[b] || b))
                  .join(", ")
              : "not available for this comparison"
          }.`
        : "Choose a task and compare to see its relevant benchmarks."
    }</p>`
  );
}
function policySection() {
  const gaps = Object.values(policy.quality_gap_by_difficulty);
  const mixed = gaps.some((v) => v !== policy.max_quality_drop);
  return `<details class="card expandable" id="policy-section"><summary>Company AI policy <span>Choose what your assistant may use</span></summary><form id="policy-form"><fieldset><legend>Approved configurations <span id="approved-count" class="muted tiny"></span></legend><p class="detail">A configuration is a model with a particular reasoning effort or deployment. Only checked configurations can be used.</p><label class="sr-only" for="config-search">Find a configuration</label><input type="search" id="config-search" placeholder="Find a model…" autocomplete="off"><div class="approval-list">${catalog.configs.map((c, i) => `<label class="approval-option" data-config="${esc(c.toLowerCase())}" for="approved-${i}"><input type="checkbox" id="approved-${i}" name="approved_configs" value="${esc(c)}" ${policy.allowed_configs.includes(c) ? "checked" : ""}><span>${esc(c)}</span></label>`).join("")}</div><p id="approval-empty" class="detail" hidden>No matching configurations.</p></fieldset><div class="form-grid"><div><label for="quality-tolerance">Quality tolerance (benchmark points)</label><input id="quality-tolerance" name="quality_tolerance" type="number" min="0" step="0.1" value="${policy.max_quality_drop}" required><p class="help">Maximum drop from the reference model. Saving applies this tolerance to comparisons and every assistant task.</p></div><div><label for="latency-limit">Response-time limit (seconds)</label><input id="latency-limit" name="latency_limit" type="number" min="0" step="0.1" value="${policy.max_ttft_s}" required><p class="help">Maximum wait for the first answer token.</p></div></div>${mixed ? '<p class="detail" id="legacy-limits">Your existing assistant limits vary by task difficulty. They stay unchanged until you save this single tolerance.</p>' : ""}<p class="detail">Employee reference: ${esc(policy.baseline_config)}, ${esc(policy.baseline_length)} output. Priority: ${esc(policy.objective)}. Other scientific safeguards remain active.</p><label class="live-toggle" for="live-enabled"><input id="live-enabled" type="checkbox" ${policy.live_mode ? "checked" : ""}> Allow live AI answers</label><p class="detail" id="live-readiness">${esc(liveReadiness.message)} The server checks approved API models before answering.</p><button type="submit">Save policy</button><p id="policy-message" class="detail" role="status"></p></form></details>`;
}
function attachPolicy() {
  const updateCount = () => {
    $("approved-count").textContent =
      `${document.querySelectorAll(".approval-option input:checked").length} selected`;
  };
  document
    .querySelectorAll(".approval-option input")
    .forEach((input) => input.addEventListener("change", updateCount));
  updateCount();
  $("config-search").addEventListener("input", () => {
    const text = $("config-search").value.trim().toLowerCase();
    let visible = 0;
    document.querySelectorAll(".approval-option").forEach((option) => {
      option.hidden = !option.dataset.config.includes(text);
      if (!option.hidden) visible++;
    });
    $("approval-empty").hidden = visible > 0;
  });
  formAction(
    "policy-form",
    async (f) => {
      policy = await api("/api/manager/policy/simple", "PUT", {
        approved_configs: f.getAll("approved_configs"),
        quality_tolerance: Number(f.get("quality_tolerance")),
        latency_limit: Number(f.get("latency_limit")),
        live_enabled: $("live-enabled").checked,
      });
      $("policy-message").textContent =
        "Saved. Your assistant will use these settings on its next request.";
      $("legacy-limits")?.remove();
      // Recommendations depend on policy: remove stale results rather than leaving a previous approval on screen.
      invalidateComparison(
        "Company settings changed. Compare again to update the recommendation.",
      );
    },
    "Saving…",
  );
}
function invalidateComparison(
  message = "The selection changed. Click Compare to update the recommendation.",
) {
  comparisonRequest++;
  comparison = null;
  $("comparison-result").innerHTML =
    `<div class="empty result-placeholder">${esc(message)}</div>`;
  $("data-context").innerHTML = dataContext();
}
function managerPage() {
  $("content").innerHTML =
    `<div class="page-head"><span class="eyebrow">A BETTER CHOICE, BACKED BY DATA</span><h1>AI Model Comparison</h1><p>Compare two models. Keep the quality you need and understand their environmental trade-offs.</p></div><div class="card"><form id="compare-form"><div class="form-grid three"><div><label for="current">Current model</label><select id="current" name="current">${options(catalog.configs, policy.baseline_config)}</select></div><div><label for="candidate">Candidate model</label><select id="candidate" name="candidate">${options(catalog.configs, "GPT-5 (low)")}</select></div><div><label for="task">Task type</label><select id="task" name="task">${options(catalog.tasks, "agentic", tasks)}</select></div></div><details class="comparison-options"><summary>Advanced comparison options <span>Optional historical observation</span></summary><div class="form-grid"><div><label for="target_date">Snapshot date</label><input id="target_date" name="target_date" type="date" min="${catalog.date_min}" max="${catalog.date_max}"></div><div><label for="length">Answer length</label><select id="length" name="length">${options(catalog.lengths, "Long")}</select></div></div><p class="detail">Leave the date blank for an automatic common snapshot. These are dataset observation dates, not live measurements. Both models always use the same date and answer length.</p></details><button type="submit">Compare</button></form></div><div id="comparison-result" aria-live="polite"><div class="empty result-placeholder">Choose your models and task, then compare.</div></div>${policySection()}${dataSection()}`;
  formAction(
    "compare-form",
    async () => {
      const request = ++comparisonRequest;
      policy = await api("/api/policy");
      const result = await api(
        "/api/manager/compare",
        "POST",
        comparisonBody(),
      );
      if (request !== comparisonRequest) return;
      comparison = result;
      $("comparison-result").innerHTML = renderComparison(result);
      $("data-context").innerHTML = dataContext();
      attachSimulation();
    },
    "Comparing…",
  );
  $("compare-form").addEventListener("change", () => invalidateComparison());
  attachPolicy();
}
function environmentalReport(r) {
  const local = ["LOCAL", "CACHE"].includes(r.route);
  const simulated = r.execution === "SIMULATION";
  const usable = r.baseline && (r.estimate || local);
  const saving = r.avoided?.energy?.pct;
  return `<section class="impact-report" aria-label="Environmental Impact"><div class="section-title"><h3>Environmental Impact</h3><span class="detail">${simulated ? "Estimated scenario" : "LLM inference only"}</span></div><div class="impact-grid">${Object.entries(
    resources,
  )
    .map(([key, [label, unit]]) => {
      const value = r.estimate?.[key]?.mean ?? (local ? 0 : null);
      return `<div class="impact-metric"><span>${label}</span><strong>${number(value, 3)} <small>${unit}</small></strong><span class="baseline-value">Reference: ${number(r.baseline?.[key]?.mean, 3)} ${unit}</span></div>`;
    })
    .join(
      "",
    )}</div><p class="detail">${usable ? `Compared with ${esc(r.baseline_config)} for the same answer size. ${saving !== null && saving !== undefined ? `Estimated inference energy is ${number(Math.abs(saving), 1)}% ${saving >= 0 ? "lower" : "higher"} than this reference.` : ""}` : "No defensible environmental saving is available for this request."}</p><p class="detail">${simulated ? "These values describe the proposed configuration, not resources consumed or actually saved." : local ? "No new LLM call. Local/cache processing still uses resources; its impact is unknown and excluded." : "The live provider footprint is unknown; no dataset footprint is attached to this live answer."}</p>${r.date_used ? `<p class="snapshot-note">Dataset observation: ${esc(r.date_used)}</p>` : ""}</section>`;
}
function renderAnswer(r) {
  const actual = ["LOCAL", "CACHE", "LIVE"].includes(r.execution);
  return `<div class="card answer-card"><div class="section-title"><h2>${actual ? "Your answer" : r.execution === "SIMULATION" ? "Routing decision" : "Request not completed"}</h2><div class="route-labels">${r.route === "LLM" ? '<span class="route-name">LLM</span>' : ""}${badge(r.execution)}</div></div>${actual ? `<div class="answer">${esc(r.answer)}</div>` : r.execution === "SIMULATION" ? notice(`No API call was made. EcoMind would use ${r.config || "the selected configuration"} for this request.`, "warn") : notice(r.execution === "ERROR" ? r.answer || "The provider could not finish this request. No automatic retry was made." : "No approved configuration meets the company’s quality, response-time or data requirements. Ask your Manager to review the policy.", "warn")}<p class="answer-context">${esc(tasks[r.task] || "Local calculation")}${r.config ? ` · ${esc(r.config)}` : ""}</p>${environmentalReport(r)}</div>`;
}
function employeePage() {
  $("content").innerHTML =
    `<div class="page-head"><span class="eyebrow">THE RIGHT AI, ONLY WHEN NEEDED</span><h1>Smart AI Assistant</h1><p>Tell us what you need. EcoMind chooses local tools, a saved answer or an approved AI model.</p></div><div class="card"><form id="ask-form"><label for="prompt">Your prompt</label><textarea id="prompt" name="prompt" placeholder="What would you like help with?" maxlength="20000" required></textarea><div class="assistant-actions"><div class="examples"><button class="secondary" type="button" id="example-local">Try a calculation</button><button class="secondary" type="button" id="example-email">Try an email</button></div><button type="submit">Send</button></div><p class="detail privacy-note">Company rules apply automatically. Classification happens locally, with no extra AI call.</p></form></div><div id="receipt" aria-live="polite"></div>`;
  $("example-local").onclick = () => {
    $("prompt").value = "125 x 8";
    $("prompt").focus();
  };
  $("example-email").onclick = () => {
    $("prompt").value = "Draft a short email confirming Tuesday's meeting";
    $("prompt").focus();
  };
  formAction(
    "ask-form",
    async (f) => {
      $("receipt").innerHTML = "";
      const result = await api("/api/employee/ask", "POST", {
        prompt: f.get("prompt"),
      });
      $("receipt").innerHTML = renderAnswer(result);
    },
    "Working…",
  );
}
async function init() {
  try {
    me = await api("/api/me");
    if (me.role === "MANAGER") {
      [catalog, policy, liveReadiness] = await Promise.all([
        api("/api/catalog"),
        api("/api/policy"),
        api("/api/manager/live-status"),
      ]);
    }
    $("company").textContent = me.company;
    $("role").textContent = me.role === "MANAGER" ? "Manager" : "Employee";
    $("logout").onclick = async () => {
      try {
        await api("/api/logout", "POST", {});
        location.href = "/login";
      } catch (e) {
        $("global-error").textContent = e.message;
      }
    };
    if (me.role === "MANAGER") managerPage();
    else employeePage();
  } catch (e) {
    $("global-error").textContent = e.message;
    $("content").innerHTML =
      '<p class="muted">Your workspace could not load. Refresh the page to try again.</p>';
  } finally {
    $("content").setAttribute("aria-busy", "false");
  }
}
init();
