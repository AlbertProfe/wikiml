(function () {
  const THEME_KEY = "wikiml-audit-theme";

  function getPreferredTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
    if (window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
      return "light";
    }
    return "dark";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
    const btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.textContent = theme === "dark" ? "☀ Light" : "☾ Dark";
      btn.setAttribute("aria-label", "Switch to " + (theme === "dark" ? "light" : "dark") + " mode");
    }
  }

  // Apply theme immediately to avoid flash
  applyTheme(getPreferredTheme());

  function esc(str) {
    if (str === null || str === undefined) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtNum(n) {
    if (n === null || n === undefined) return "—";
    return Number(n).toLocaleString("en-US");
  }

  function fmtKB(kb) {
    if (kb === null || kb === undefined) return "—";
    if (kb >= 1024) return (kb / 1024).toFixed(2) + " MB";
    return Number(kb).toFixed(1) + " KB";
  }

  function renderNav(activePage) {
    const items = [
      { id: "index", href: "index.html", label: "Overview" },
      { id: "articles", href: "articles.html", label: "Articles" },
      { id: "images", href: "images.html", label: "Images" },
      { id: "diagrams", href: "diagrams.html", label: "Diagrams" },
      { id: "repos", href: "repos.html", label: "Repos" },
      { id: "links", href: "links.html", label: "Links" },
      { id: "structure", href: "structure.html", label: "Structure" },
      { id: "ships", href: "ships.html", label: "Ships" }
    ];
    const header = document.getElementById("audit-topbar");
    if (!header) return;
    header.className = "topbar";
    header.innerHTML =
      '<div class="topbar-inner">' +
        '<a class="brand" href="index.html">Wiki-ML Audit <span class="brand-badge">unlisted</span></a>' +
        '<nav class="nav-links" aria-label="Audit views">' +
          items.map(it =>
            '<a href="' + it.href + '"' + (it.id === activePage ? ' class="active"' : '') + '>' + it.label + '</a>'
          ).join("") +
        '</nav>' +
        '<div class="topbar-actions">' +
          '<button type="button" id="theme-toggle" class="theme-btn"></button>' +
          '<a class="btn" href="https://ml.albertprofe.dev/" target="_blank" rel="noopener">ml.albertprofe.dev ↗</a>' +
        '</div>' +
      '</div>';

    applyTheme(getPreferredTheme());
    const btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        const cur = document.documentElement.getAttribute("data-theme") || "dark";
        applyTheme(cur === "dark" ? "light" : "dark");
      });
    }
  }

  async function fetchJson(relPath) {
    try {
      const resp = await fetch(relPath, { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status + " loading " + relPath);
      return await resp.json();
    } catch (err) {
      const hint = window.location.protocol === "file:"
        ? " You opened this page via file:// — serve the repo over HTTP (e.g. python3 -m http.server) so fetch() can read ./data/*.json."
        : "";
      throw new Error((err && err.message ? err.message : String(err)) + hint);
    }
  }

  function showError(containerId, err) {
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = '<div class="error-box"><strong>Could not load audit data.</strong><br>' + esc(err.message || err) + '</div>';
  }

  function bindSortableTable(tableEl, onSort) {
    const ths = tableEl.querySelectorAll("th[data-sort]");
    let state = { key: null, dir: "asc" };
    ths.forEach(th => {
      th.classList.add("sortable");
      th.addEventListener("click", () => {
        const key = th.getAttribute("data-sort");
        const defaultDir = th.getAttribute("data-dir") || "asc";
        if (state.key === key) {
          state.dir = state.dir === "asc" ? "desc" : "asc";
        } else {
          state.key = key;
          state.dir = defaultDir;
        }
        ths.forEach(x => x.classList.remove("sort-asc", "sort-desc"));
        th.classList.add(state.dir === "asc" ? "sort-asc" : "sort-desc");
        onSort(state.key, state.dir);
      });
    });
    return state;
  }

  window.Audit = {
    esc,
    fmtNum,
    fmtKB,
    renderNav,
    loadInventory: () => fetchJson("./data/site-inventory.json"),
    loadShipLog: () => fetchJson("./data/ship-log.json"),
    showError,
    bindSortableTable
  };
})();
