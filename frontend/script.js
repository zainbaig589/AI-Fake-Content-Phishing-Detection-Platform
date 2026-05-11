/**
 * script.js — Shared JS utilities for AI Detection Platform
 * Handles API calls, UI helpers, and common interactions.
 */

const API_BASE = "http://127.0.0.1:8000";

// ─── API Helpers ──────────────────────────────────────────────

/**
 * POST to backend and return parsed JSON.
 * Throws an error object with { message } on failure.
 */
async function apiPost(endpoint, body) {
  const res = await fetch(`${API_BASE}${endpoint}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await res.json();
  if (!res.ok) {
    throw new Error(data.detail || `Server error: ${res.status}`);
  }
  return data;
}

async function apiGet(endpoint) {
  const res = await fetch(`${API_BASE}${endpoint}`);
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || `Error ${res.status}`);
  return data;
}

// ─── UI Helpers ───────────────────────────────────────────────

/** Show/hide loading spinner with message. */
function setLoading(show, spinnerEl, message = "Analyzing...") {
  if (!spinnerEl) return;
  spinnerEl.classList.toggle("show", show);
  const msgEl = spinnerEl.querySelector(".spinner-msg");
  if (msgEl) msgEl.textContent = message;
}

/** Show error message panel. */
function showError(el, message) {
  if (!el) return;
  el.textContent = `⚠ ${message}`;
  el.classList.add("show");
}

function hideError(el) {
  if (!el) return;
  el.classList.remove("show");
}

/** Show/hide result panel and set its result class. */
function showResult(el, resultClass) {
  if (!el) return;
  el.className = `result-panel show ${resultClass.toLowerCase()}`;
}

/** Animate a meter fill bar (0–100). */
function animateMeter(fillEl, value, resultClass) {
  if (!fillEl) return;
  fillEl.className = `meter-fill fill-${resultClass.toLowerCase()}`;
  setTimeout(() => { fillEl.style.width = `${value}%`; }, 50);
}

// ─── Stats Loader (Home + History pages) ─────────────────────

async function loadStats(mapping) {
  try {
    const stats = await apiGet("/stats");
    for (const [key, elId] of Object.entries(mapping)) {
      const el = document.getElementById(elId);
      if (el && stats[key] !== undefined) {
        animateCount(el, stats[key]);
      }
    }
  } catch {
    // Stats are non-critical; fail silently
  }
}

function animateCount(el, target) {
  const duration = 800;
  const start = performance.now();
  const from = 0;
  function step(now) {
    const t = Math.min((now - start) / duration, 1);
    const ease = 1 - Math.pow(1 - t, 3);
    el.textContent = Math.round(from + (target - from) * ease);
    if (t < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

// ─── Nav active link highlighter ─────────────────────────────

function highlightNav() {
  const page = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav-links a").forEach(link => {
    const href = link.getAttribute("href");
    if (href === page || (page === "" && href === "index.html")) {
      link.classList.add("active");
    }
  });
}

document.addEventListener("DOMContentLoaded", highlightNav);

// ─── Format timestamp ─────────────────────────────────────────

function formatTime(ts) {
  if (!ts) return "—";
  const d = new Date(ts.replace(" ", "T") + "Z");
  return d.toLocaleString(undefined, {
    month: "short", day: "numeric",
    hour: "2-digit", minute: "2-digit"
  });
}

// ─── Truncate long strings ────────────────────────────────────

function truncate(str, max = 60) {
  if (!str) return "";
  return str.length > max ? str.slice(0, max) + "…" : str;
}
