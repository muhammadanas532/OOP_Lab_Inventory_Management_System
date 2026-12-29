(function () {
  function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatRs(value) {
    const num = Number(value || 0);
    return "Rs. " + num.toLocaleString("en-US", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  }

  function showToast(message, type) {
    const container = document.getElementById("toast-container");
    if (!container) return;
    const item = document.createElement("div");
    item.className = "toast" + (type ? " toast-" + type : "");
    item.textContent = message;
    container.appendChild(item);
    setTimeout(function () {
      item.remove();
    }, 3600);
  }

  async function apiRequest(url, options) {
    const opts = Object.assign({ headers: {} }, options || {});
    if (opts.body && typeof opts.body !== "string") {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    const response = await fetch(url, opts);
    const contentType = response.headers.get("Content-Type") || "";
    let payload = null;
    if (contentType.includes("application/json")) {
      payload = await response.json();
    } else {
      payload = await response.text();
    }
    if (!response.ok) {
      const msg = (payload && payload.error) ? payload.error : ("Request failed (" + response.status + ")");
      const err = new Error(msg);
      err.status = response.status;
      err.payload = payload;
      throw err;
    }
    return payload;
  }

  function confirmModal(title, message) {
    return new Promise(function (resolve) {
      const backdrop = document.getElementById("confirm-modal");
      const titleEl = document.getElementById("confirm-title");
      const msgEl = document.getElementById("confirm-message");
      const okBtn = document.getElementById("confirm-ok");
      const cancelBtn = document.getElementById("confirm-cancel");

      titleEl.textContent = title;
      msgEl.textContent = message;
      backdrop.hidden = false;
      cancelBtn.focus();

      function cleanup(result) {
        backdrop.hidden = true;
        okBtn.removeEventListener("click", onOk);
        cancelBtn.removeEventListener("click", onCancel);
        document.removeEventListener("keydown", onKey);
        resolve(result);
      }

      function onOk() { cleanup(true); }
      function onCancel() { cleanup(false); }
      function onKey(evt) {
        if (evt.key === "Escape") cleanup(false);
      }

      okBtn.addEventListener("click", onOk);
      cancelBtn.addEventListener("click", onCancel);
      document.addEventListener("keydown", onKey);
    });
  }

  function setError(el, message) {
    if (!el) return;
    el.innerHTML = '<div class="state-box state-error">' + escapeHtml(message) + "</div>";
  }

  function setEmpty(el, message) {
    if (!el) return;
    el.innerHTML = '<div class="state-box">' + escapeHtml(message) + "</div>";
  }

  function setLoading(el, message) {
    if (!el) return;
    el.innerHTML =
      '<div class="state-box"><span class="spinner" aria-hidden="true"></span>' +
      escapeHtml(message || "Loading...") +
      "</div>";
  }

  function clearFormErrors(form) {
    form.querySelectorAll("[data-error-for]").forEach(function (el) {
      el.textContent = "";
    });
  }

  function setFieldError(form, name, msg) {
    const el = form.querySelector('[data-error-for="' + name + '"]');
    if (el) el.textContent = msg;
  }

  function setupSidebar() {
    const sidebar = document.getElementById("sidebar");
    const backdrop = document.getElementById("sidebar-backdrop");
    const toggle = document.getElementById("menu-toggle");
    if (!sidebar || !toggle || !backdrop) return;

    function close() {
      sidebar.classList.remove("open");
      backdrop.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    }

    toggle.addEventListener("click", function () {
      const open = sidebar.classList.toggle("open");
      backdrop.classList.toggle("open", open);
      toggle.setAttribute("aria-expanded", String(open));
    });

    backdrop.addEventListener("click", close);
  }

  function setupResetButton() {
    const btn = document.getElementById("reset-demo-btn");
    if (!btn) return;
    btn.addEventListener("click", async function () {
      const ok = await confirmModal(
        "Reset Demo Data",
        "This will erase all current records and reload the default sample data for every active module."
      );
      if (!ok) return;
      try {
        await apiRequest("/api/system/reset", { method: "POST" });
        showToast("Demo data has been reset.", "success");
        setTimeout(function () { window.location.reload(); }, 500);
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  }

  window.SI = {
    escapeHtml: escapeHtml,
    formatRs: formatRs,
    showToast: showToast,
    apiRequest: apiRequest,
    confirmModal: confirmModal,
    setError: setError,
    setEmpty: setEmpty,
    setLoading: setLoading,
    clearFormErrors: clearFormErrors,
    setFieldError: setFieldError,
  };

  function setupTopbarMeta() {
    const metaEl = document.getElementById("topbar-meta");
    if (!metaEl) return;
    const today = new Date().toLocaleDateString("en-US", {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    });
    metaEl.innerHTML =
      '<div class="status-pill"><span class="status-dot" aria-hidden="true"></span><span>Local Server Active</span></div>' +
      '<div class="status-pill"><span>' + escapeHtml(today) + "</span></div>";
  }

  function animateKpiValues() {
    document.querySelectorAll(".kpi-value").forEach(function (el) {
      if (el.dataset.animated === "1") return;
      const raw = (el.textContent || "").trim();
      const isRs = raw.startsWith("Rs.");
      const numericText = raw.replace(/Rs\.\s*/i, "").replace(/,/g, "");
      if (!/^\d+(\.\d+)?$/.test(numericText)) return;
      const target = Number(numericText);
      const hasDecimals = numericText.includes(".");
      el.dataset.animated = "1";
      const startTime = performance.now();
      const duration = 550;

      function tick(now) {
        const progress = Math.min(1, (now - startTime) / duration);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = target * eased;
        if (isRs) {
          el.textContent = formatRs(current);
        } else if (hasDecimals) {
          el.textContent = current.toFixed(2);
        } else {
          el.textContent = String(Math.round(current));
        }
        if (progress < 1) {
          requestAnimationFrame(tick);
        } else {
          el.textContent = raw;
        }
      }
      requestAnimationFrame(tick);
    });
  }

  function observeDynamicKpis() {
    const content = document.getElementById("page-content");
    if (!content) return;
    animateKpiValues();
    const observer = new MutationObserver(function () {
      animateKpiValues();
    });
    observer.observe(content, { childList: true, subtree: true });
  }

  function setupScrollTopButton() {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "scroll-top-btn no-print";
    btn.setAttribute("aria-label", "Scroll back to top");
    btn.textContent = "↑";
    document.body.appendChild(btn);

    window.addEventListener("scroll", function () {
      btn.classList.toggle("visible", window.scrollY > 260);
    });
    btn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  function setupSearchShortcut() {
    document.addEventListener("keydown", function (evt) {
      if (evt.key !== "/") return;
      const tag = (document.activeElement && document.activeElement.tagName) || "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      const searchInput = document.querySelector('input[type="search"]');
      if (searchInput) {
        evt.preventDefault();
        searchInput.focus();
      }
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    setupSidebar();
    setupResetButton();
    setupTopbarMeta();
    observeDynamicKpis();
    setupScrollTopButton();
    setupSearchShortcut();
  });
})();
