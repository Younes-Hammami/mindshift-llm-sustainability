"use strict";
let me, catalog, policy, comparison;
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
};
const badge = (value) =>
  `<span class="badge ${value === "FAIL" ? "bad" : value === "INSUFFICIENT DATA" ? "warn" : ""}">${esc(labels[value] || value)}</span>`;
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
  return `<details class="card expandable" id="policy-section"><summary>Company AI policy <span>Choose what your advisor may recommend</span></summary><form id="policy-form"><fieldset><legend>Approved configurations <span id="approved-count" class="muted tiny"></span></legend><p class="detail">A configuration is a model with a particular reasoning effort or deployment. Only checked configurations can be recommended.</p><label class="sr-only" for="config-search">Find a configuration</label><input type="search" id="config-search" placeholder="Find a model…" autocomplete="off"><div class="approval-list">${catalog.configs.map((c, i) => `<label class="approval-option" data-config="${esc(c.toLowerCase())}" for="approved-${i}"><input type="checkbox" id="approved-${i}" name="approved_configs" value="${esc(c)}" ${policy.allowed_configs.includes(c) ? "checked" : ""}><span>${esc(c)}</span></label>`).join("")}</div><p id="approval-empty" class="detail" hidden>No matching configurations.</p></fieldset><div class="form-grid"><div><label for="quality-tolerance">Quality tolerance (benchmark points)</label><input id="quality-tolerance" name="quality_tolerance" type="number" min="0" step="0.1" value="${policy.max_quality_drop}" required><p class="help">Maximum drop from the reference model. Saving applies this tolerance to comparisons and every advisor task.</p></div><div><label for="latency-limit">Response-time limit (seconds)</label><input id="latency-limit" name="latency_limit" type="number" min="0" step="0.1" value="${policy.max_ttft_s}" required><p class="help">Maximum wait for the first answer token.</p></div></div>${mixed ? '<p class="detail" id="legacy-limits">Your existing advisor limits vary by task difficulty. They stay unchanged until you save this single tolerance.</p>' : ""}<p class="detail">Employee reference: ${esc(policy.baseline_config)}, ${esc(policy.baseline_length)} output. Scientific safeguards remain active.</p><label for="priority">Environmental priority</label><select id="priority">${options(["energy", "carbon", "water"], policy.objective, { energy: "Energy", carbon: "Carbon", water: "Water" })}</select><button type="submit">Save policy</button><p id="policy-message" class="detail" role="status"></p></form></details>`;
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
        priority: $("priority").value,
      });
      $("policy-message").textContent =
        "Saved. Your advisor will use these settings on its next analysis.";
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
  const local = r.status === "NO_LLM_NEEDED";
  const saving = r.potential_reduction?.energy?.pct;
  return `<section class="impact-report" aria-label="Estimated environmental impact"><div class="section-title"><h3>Estimated environmental impact</h3><span class="detail">Potential scenario only</span></div><div class="impact-grid">${Object.entries(
    resources,
  )
    .map(
      ([key, [label, unit]]) =>
        `<div class="impact-metric"><span>${label}</span><strong>${local ? "Not needed" : number(r.estimate?.[key]?.mean, 3)} <small>${local ? "LLM inference" : unit}</small></strong><span class="baseline-value">Company baseline: ${number(r.baseline?.[key]?.mean, 3)} ${unit}</span></div>`,
    )
    .join(
      "",
    )}</div><p class="detail">${saving !== null && saving !== undefined ? `Potential inference energy difference: ${number(Math.abs(saving), 1)}% ${saving >= 0 ? "lower" : "higher"} than ${esc(r.baseline_config)}, at the same output length and observation date.` : local ? "A deterministic tool can address this task without LLM inference. Its own processing impact is unknown." : "No defensible potential reduction can be calculated from the available evidence."}</p><p class="detail">EcoMind recommends configurations; it does not execute the LLM or the suggested tool. These are modelled estimates, not measured consumption or realized savings.</p>${r.date_used ? `<p class="snapshot-note">Dataset observation: ${esc(r.date_used)}</p>` : ""}</section>`;
}
function renderAdvice(r) {
  const statusNames = {
    RECOMMENDED: "Recommended configuration",
    NO_LLM_NEEDED: "No LLM Needed",
    NOT_ENOUGH_DATA: "NOT ENOUGH DATA",
    NO_ELIGIBLE_MODEL: "NO ELIGIBLE MODEL",
  };
  const e = r.evidence;
  return `<div class="card advisor-result"><div class="section-title"><h2>${esc(statusNames[r.status])}</h2><span class="pill">ADVICE ONLY</span></div><dl class="advice-facts"><div><dt>Task category</dt><dd>${esc(tasks[r.task] || (r.task === "arithmetic" ? "Arithmetic" : "Unit conversion"))}</dd></div><div><dt>Estimated complexity</dt><dd>${esc(r.complexity)}</dd></div><div><dt>Suggested answer length</dt><dd>${esc(r.suggested_length || "Not applicable")}</dd></div></dl>${r.configuration ? `<p class="recommended-model">${esc(r.configuration)}</p>` : r.local_resource ? `<p class="recommended-model">Use a ${esc(r.local_resource.toLowerCase())}</p>` : ""}<p>${esc(r.justification)}</p>${environmentalReport(r)}<details class="evidence"><summary>How was this selected?</summary><p class="detail">Local rules classify the prompt; no API call is made. Approved configurations are filtered by task benchmarks, response time and environmental evidence. The lowest ${esc(r.priority)} estimate among eligible configurations is recommended.</p>${contextLine(r.date_used, r.suggested_length || e.reference_length, e.fallback_days)}${e.eligible_count !== undefined ? `<p class="detail">${e.eligible_count} eligible configurations from ${e.approved_count} approved configurations. Required benchmark score: ${number(e.quality_floor)}. Response-time limit: ${number(e.latency_limit_s)} seconds.</p>` : ""}${
    e.candidate_benchmarks
      ? `<div class="table-wrap"><table><caption>Relevant task benchmarks</caption><thead><tr><th>Benchmark</th><th>Baseline</th><th>Recommended</th></tr></thead><tbody>${Object.entries(
          e.candidate_benchmarks,
        )
          .map(
            ([key, val]) =>
              `<tr><th>${esc(benchmarks[key] || key)}</th><td>${number(e.baseline_benchmarks[key])}</td><td>${number(val)}</td></tr>`,
          )
          .join(
            "",
          )}</tbody></table></div><p class="detail">Estimated time to first answer: ${number(e.latency_s)} seconds. Benchmarks guide selection; they do not guarantee task success.</p>`
      : ""
  }</details></div>`;
}
function employeePage() {
  $("content").innerHTML =
    `<div class="page-head"><span class="eyebrow">THE RIGHT AI, ONLY WHEN NEEDED</span><h1>AI Model Advisor</h1><p>Describe your task. We recommend an approved AI configuration or a suitable non-LLM tool. No answer is generated.</p></div><div class="card"><form id="advisor-form"><label for="prompt">Prompt to analyze</label><textarea id="prompt" name="prompt" placeholder="Describe the task you want to accomplish…" maxlength="20000" required></textarea><div class="assistant-actions"><div class="examples"><button class="secondary" type="button" id="example-local">Try a calculation task</button><button class="secondary" type="button" id="example-email">Try a writing task</button></div><button type="submit">Analyze Prompt</button></div><p class="detail privacy-note">Local classification. Company-approved models only. Zero LLM API calls.</p></form></div><div id="advice" aria-live="polite"></div>`;
  $("example-local").onclick = () => {
    $("prompt").value = "125 x 8";
    $("prompt").focus();
  };
  $("example-email").onclick = () => {
    $("prompt").value =
      "Rédige un court email pour confirmer la réunion de demain.";
    $("prompt").focus();
  };
  formAction(
    "advisor-form",
    async (f) => {
      $("advice").innerHTML = "";
      const result = await api("/api/employee/analyze", "POST", {
        prompt: f.get("prompt"),
      });
      $("advice").innerHTML = renderAdvice(result);
    },
    "Analyzing…",
  );
}
async function init() {
  try {
    me = await api("/api/me");
    if (me.role === "MANAGER") {
      [catalog, policy] = await Promise.all([
        api("/api/catalog"),
        api("/api/policy"),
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
