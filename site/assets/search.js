/* Microphone Array Signal Processing — Cmd+K Global Full-Site Search
 * Loads search_index_{zh,en}.js on demand (CORS-free over file:// and http://).
 * Supports 7 category filter pills, multi-token weighted scoring, keyboard navigation,
 * cross-page research/ path normalization, and auto-expanding folded sections on hit.
 */
(function () {
  "use strict";

  var CATS = ["all", "sec", "eq", "term", "fig", "aud", "ex"];
  var backdrop = null;
  var inputEl = null;
  var pillsWrap = null;
  var listEl = null;
  var countEl = null;
  var activeCat = "all";
  var currentResults = [];
  var selectedIdx = 0;
  var indexData = null;
  var indexLoading = false;
  var indexError = false;
  var prevFocus = null;

  function fallbackAssetBase() {
    var rootEl = document.documentElement;
    var raw = (rootEl && typeof rootEl.getAttribute === "function" && rootEl.getAttribute("data-asset-prefix")) ||
      (document.body && typeof document.body.getAttribute === "function" && document.body.getAttribute("data-asset-prefix")) || "";
    raw = String(raw || "").trim();
    if (raw) return raw.charAt(raw.length - 1) === "/" ? raw : (raw + "/");
    return /\/research\//i.test(location.pathname) ? "../assets/" : "assets/";
  }

  function site() {
    if (window.MaspSite) return window.MaspSite;
    var ab = fallbackAssetBase();
    var srp = ab.replace(/assets\/$/, "");
    return {
      lang: /^en/i.test(document.documentElement.lang || "") ? "en" : "zh",
      isResearch: /\/research\//i.test(location.pathname),
      assetBase: ab,
      siteRootPrefix: srp,
      t: function (k) { return k; },
      resolveSiteHref: function (u) {
        if (!u) return "#";
        if (/^(?:https?:|mailto:|data:|#|\/)/i.test(u)) return u;
        return srp + String(u).replace(/^\.\//, "");
      },
      ensureVisibleForTarget: function () {},
      loadScriptOnce: function (src) {
        return new Promise(function (resolve, reject) {
          var s = document.createElement("script");
          s.src = src;
          s.onload = resolve;
          s.onerror = reject;
          document.head.appendChild(s);
        });
      }
    };
  }

  function escHtml(s) {
    return window.MaspSafe ? window.MaspSafe.escHtml(s) : String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function highlightMatches(text, tokens) {
    var safe = escHtml(text);
    if (!tokens.length) return safe;
    var escapedTokens = tokens
      .filter(function (tk) { return tk.length > 0; })
      .map(function (tk) { return tk.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); });
    if (!escapedTokens.length) return safe;
    var re = new RegExp("(" + escapedTokens.join("|") + ")", "gi");
    return safe.replace(re, "<mark>$1</mark>");
  }

  function ensureModal() {
    if (backdrop) return backdrop;
    var S = site();
    backdrop = document.createElement("div");
    backdrop.className = "masp-search-backdrop";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-hidden", "true");
    backdrop.setAttribute("aria-label", S.t("search.open"));

    var modal = document.createElement("div");
    modal.className = "masp-search-modal";

    var head = document.createElement("div");
    head.className = "masp-search-head";
    inputEl = document.createElement("input");
    inputEl.type = "search";
    inputEl.className = "masp-search-input";
    inputEl.placeholder = S.t("search.placeholder");
    inputEl.setAttribute("autocomplete", "off");
    inputEl.setAttribute("spellcheck", "false");
    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "masp-search-close";
    closeBtn.textContent = "Esc";
    closeBtn.addEventListener("click", closeModal);
    head.appendChild(inputEl);
    head.appendChild(closeBtn);

    pillsWrap = document.createElement("div");
    pillsWrap.className = "masp-search-pills";
    pillsWrap.setAttribute("role", "tablist");
    for (var i = 0; i < CATS.length; i++) {
      var cat = CATS[i];
      var pill = document.createElement("button");
      pill.type = "button";
      pill.className = "masp-pill" + (cat === activeCat ? " is-active" : "");
      pill.dataset.cat = cat;
      pill.setAttribute("role", "tab");
      pill.setAttribute("aria-selected", String(cat === activeCat));
      pill.innerHTML = escHtml(S.t("search.cat." + cat)) + '<span class="masp-pill-cnt"></span>';
      (function (c) {
        pill.addEventListener("click", function () {
          activeCat = c;
          selectedIdx = 0;
          updatePills();
          runSearch();
          inputEl.focus();
        });
      })(cat);
      pillsWrap.appendChild(pill);
    }

    listEl = document.createElement("div");
    listEl.className = "masp-search-list";
    listEl.setAttribute("role", "listbox");

    var foot = document.createElement("div");
    foot.className = "masp-search-foot";
    countEl = document.createElement("span");
    var hintEl = document.createElement("span");
    hintEl.textContent = S.t("search.hint");
    foot.appendChild(countEl);
    foot.appendChild(hintEl);

    modal.appendChild(head);
    modal.appendChild(pillsWrap);
    modal.appendChild(listEl);
    modal.appendChild(foot);
    backdrop.appendChild(modal);

    backdrop.addEventListener("click", function (ev) {
      if (ev.target === backdrop) closeModal();
    });

    inputEl.addEventListener("input", function () {
      selectedIdx = 0;
      runSearch();
    });

    inputEl.addEventListener("keydown", function (ev) {
      if (ev.key === "ArrowDown") {
        ev.preventDefault();
        if (currentResults.length) {
          selectedIdx = (selectedIdx + 1) % currentResults.length;
          syncSelection();
        }
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        if (currentResults.length) {
          selectedIdx = (selectedIdx - 1 + currentResults.length) % currentResults.length;
          syncSelection();
        }
      } else if (ev.key === "Enter") {
        ev.preventDefault();
        if (currentResults[selectedIdx]) {
          navigateToItem(currentResults[selectedIdx].item);
        }
      } else if (ev.key === "Escape") {
        ev.preventDefault();
        closeModal();
      }
    });

    document.body.appendChild(backdrop);
    return backdrop;
  }

  function updatePills(catCounts) {
    if (!pillsWrap) return;
    var btns = pillsWrap.querySelectorAll(".masp-pill");
    for (var i = 0; i < btns.length; i++) {
      var cat = btns[i].dataset.cat;
      var active = cat === activeCat;
      btns[i].classList.toggle("is-active", active);
      btns[i].setAttribute("aria-selected", String(active));
      var cntEl = btns[i].querySelector(".masp-pill-cnt");
      if (cntEl) {
        if (catCounts && typeof catCounts[cat] === "number") {
          cntEl.textContent = " " + catCounts[cat];
        } else {
          cntEl.textContent = "";
        }
      }
    }
  }

  function ensureIndexLoaded() {
    var S = site();
    if (window.__MASP_SEARCH_INDEX__ && Array.isArray(window.__MASP_SEARCH_INDEX__.items)) {
      indexData = window.__MASP_SEARCH_INDEX__;
      return Promise.resolve(indexData);
    }
    if (indexLoading) {
      return new Promise(function (resolve) {
        setTimeout(function () { resolve(indexData); }, 250);
      });
    }
    indexLoading = true;
    indexError = false;
    var fname = S.lang === "en" ? "search_index_en.js" : "search_index_zh.js";
    return S.loadScriptOnce(S.assetBase + fname)
      .then(function () {
        indexLoading = false;
        indexData = window.__MASP_SEARCH_INDEX__ || { items: [] };
        return indexData;
      })
      .catch(function () {
        indexLoading = false;
        indexError = true;
        return null;
      });
  }

  var LATEX_GREEK_MAP = {
    alpha: "α",
    beta: "β",
    gamma: "γ",
    delta: "δ",
    Delta: "Δ",
    theta: "θ",
    vartheta: "θ",
    lambda: "λ",
    Lambda: "Λ",
    mu: "μ",
    sigma: "σ",
    Sigma: "Σ",
    tau: "τ",
    phi: "φ",
    varphi: "φ",
    Phi: "Φ",
    omega: "ω",
    Omega: "Ω",
    varepsilon: "ε",
    epsilon: "ε",
    pi: "π",
    Pi: "Π",
    rho: "ρ",
    eta: "η",
    kappa: "κ",
    nu: "ν",
    xi: "ξ",
    psi: "ψ",
    Gamma: "Γ",
    Theta: "Θ"
  };

  var GREEK_TO_ASCII = {
    "α": "alpha",
    "β": "beta",
    "γ": "gamma",
    "δ": "delta",
    "Δ": "delta",
    "θ": "theta",
    "λ": "lambda",
    "μ": "mu",
    "σ": "sigma",
    "τ": "tau",
    "φ": "phi",
    "ω": "omega",
    "ε": "epsilon",
    "π": "pi",
    "ρ": "rho",
    "η": "eta",
    "κ": "kappa"
  };

  function normalizeSearchQuery(raw) {
    var s = String(raw || "");
    s = s.replace(/\\([A-Za-z]+)/g, function (_, cmd) {
      if (Object.prototype.hasOwnProperty.call(LATEX_GREEK_MAP, cmd)) {
        return " " + LATEX_GREEK_MAP[cmd] + " ";
      }
      return " " + cmd + " ";
    });
    s = s.replace(/[\$\\{}]/g, " ");
    return s.replace(/\s+/g, " ").trim();
  }

  function audioBasename(item) {
    var src = String((item && item.id) || "");
    var m = src.match(/([^/\\]+\.wav)$/i);
    if (m) return m[1].toLowerCase();
    var sub = String((item && item.sub) || "");
    var m2 = sub.match(/([a-z0-9_.-]+\.wav)/i);
    return m2 ? m2[1].toLowerCase() : src.toLowerCase();
  }

  function matchField(haystack, tk, altAscii) {
    if (haystack.indexOf(tk) !== -1) return true;
    if (altAscii) {
      var re = new RegExp("\\b" + altAscii + "\\b", "i");
      return re.test(haystack);
    }
    return false;
  }

  function scoreItem(item, tokens, rawLower) {
    var title = (item.title || "").toLowerCase();
    var sub = (item.sub || "").toLowerCase();
    var kw = (item.kw || "").toLowerCase();
    var id = (item.id || "").toLowerCase();
    var ch = (item.ch || "").toLowerCase();
    var itemType = item.t || "";

    var total = 0;
    for (var i = 0; i < tokens.length; i++) {
      var tk = tokens[i];
      var altAscii = GREEK_TO_ASCII[tk] || "";
      var s = 0;
      if (itemType !== "aud") {
        if (id === tk || id === "eq-" + tk || id === "e" + tk) s += 160;
        else if (id.indexOf(tk) !== -1) s += 75;
      } else if (id === tk) {
        s += 120;
      }
      if (title === tk) s += 140;
      else if (title.indexOf(tk) === 0 || (itemType === "term" && (title.indexOf("(" + tk + ")") !== -1 || title.indexOf("（" + tk + "）") !== -1))) s += 95;
      else if (matchField(title, tk, altAscii)) s += 65;
      if (matchField(kw, tk, altAscii)) s += 45;
      if (matchField(sub, tk, altAscii)) s += 26;
      if (matchField(ch, tk, altAscii)) s += 12;
      if (s === 0) return 0; // Require every token to match somewhere
      total += s;
    }
    if (rawLower.length >= 2 && title.indexOf(rawLower) !== -1) total += 40;
    // Concept-first weighting: Glossary terms & main sections above repetitive audio clips
    if (itemType === "term") total += 30;
    else if (itemType === "sec") {
      total += 22;
      var url = String(item.url || "");
      if (url.indexOf("research/") !== 0) {
        if (/^\d+\.\d+\s/.test(title)) total += 16;
        else if (/^\d+\.\d+\.\d+\s/.test(title)) total += 10;
      }
    } else if (itemType === "eq" || itemType === "ex") total += 5;
    else if (itemType === "aud") total -= 10;
    return total;
  }

  function runSearch() {
    var S = site();
    if (!listEl) return;
    if (indexLoading) {
      listEl.innerHTML = '<div class="masp-search-empty">' + escHtml(S.t("search.loading")) + "</div>";
      countEl.textContent = "";
      return;
    }
    if (indexError || !indexData || !Array.isArray(indexData.items)) {
      listEl.innerHTML = '<div class="masp-search-empty">' + escHtml(S.t("search.error")) + "</div>";
      countEl.textContent = "";
      return;
    }

    var raw = (inputEl.value || "").trim();
    if (!raw) {
      currentResults = [];
      updatePills(null);
      listEl.innerHTML = '<div class="masp-search-empty">' + escHtml(S.t("search.empty")) + "</div>";
      countEl.textContent = S.t("search.count", { n: indexData.items.length });
      return;
    }

    var normalizedQuery = normalizeSearchQuery(raw) || raw;
    var rawLower = normalizedQuery.toLowerCase();
    var tokens = rawLower.split(/\s+/).filter(Boolean);
    var catCounts = { all: 0, sec: 0, eq: 0, term: 0, fig: 0, aud: 0, ex: 0 };
    var scored = [];

    var allItems = indexData.items;
    for (var i = 0; i < allItems.length; i++) {
      var it = allItems[i];
      var sc = scoreItem(it, tokens, rawLower);
      if (sc > 0) {
        catCounts.all++;
        if (Object.prototype.hasOwnProperty.call(catCounts, it.t)) catCounts[it.t]++;
        if (activeCat === "all" || it.t === activeCat) {
          scored.push({ item: it, score: sc });
        }
      }
    }

    scored.sort(function (a, b) {
      return b.score - a.score || (a.item.title || "").localeCompare(b.item.title || "");
    });

    // Deduplicate / demote cross-chapter repeated .wav entries so identical audio tracks never flood top results
    var seenWav = Object.create(null);
    var filteredScored = [];
    for (var d = 0; d < scored.length; d++) {
      var rec = scored[d];
      if (rec.item.t === "aud") {
        var wavKey = audioBasename(rec.item);
        if (seenWav[wavKey]) {
          if (activeCat === "all") continue;
          rec = { item: rec.item, score: rec.score - 50 };
        } else {
          seenWav[wavKey] = true;
        }
      }
      filteredScored.push(rec);
    }
    if (activeCat !== "all") {
      filteredScored.sort(function (a, b) {
        return b.score - a.score || (a.item.title || "").localeCompare(b.item.title || "");
      });
    }
    scored = filteredScored;

    updatePills(catCounts);
    var totalMatched = scored.length;
    currentResults = scored.slice(0, 60);
    if (selectedIdx >= currentResults.length) selectedIdx = 0;

    if (!currentResults.length) {
      listEl.innerHTML = '<div class="masp-search-empty">' + escHtml(S.t("search.no_results", { query: raw })) + "</div>";
      countEl.textContent = S.t("search.count", { n: 0 });
      return;
    }

    countEl.textContent = S.t("search.count", { n: totalMatched });
    var highlightTokens = tokens.slice();
    for (var ht = 0; ht < tokens.length; ht++) {
      if (GREEK_TO_ASCII[tokens[ht]]) highlightTokens.push(GREEK_TO_ASCII[tokens[ht]]);
    }
    var frag = document.createDocumentFragment();
    for (var j = 0; j < currentResults.length; j++) {
      var entry = currentResults[j].item;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "masp-search-item" + (j === selectedIdx ? " is-selected" : "");
      btn.setAttribute("role", "option");
      btn.setAttribute("aria-selected", String(j === selectedIdx));
      var catLabel = S.t("search.cat." + entry.t);
      btn.innerHTML =
        '<div class="masp-search-row">' +
          '<span class="masp-search-title">' + highlightMatches(entry.title || "", highlightTokens) + "</span>" +
          '<span class="masp-search-badge is-' + escHtml(entry.t) + '">' + escHtml(catLabel) + "</span>" +
        "</div>" +
        (entry.sub ? '<div class="masp-search-sub">' + highlightMatches(entry.sub, highlightTokens) + "</div>" : "") +
        '<div class="masp-search-meta">' + escHtml(entry.ch || entry.url) + "</div>";
      (function (targetItem, idx) {
        btn.addEventListener("mouseenter", function () {
          selectedIdx = idx;
          syncSelection(false);
        });
        btn.addEventListener("click", function () {
          navigateToItem(targetItem);
        });
      })(entry, j);
      frag.appendChild(btn);
    }
    listEl.innerHTML = "";
    listEl.appendChild(frag);
  }

  function syncSelection(scrollIntoView) {
    if (!listEl) return;
    var items = listEl.querySelectorAll(".masp-search-item");
    for (var i = 0; i < items.length; i++) {
      var sel = i === selectedIdx;
      items[i].classList.toggle("is-selected", sel);
      items[i].setAttribute("aria-selected", String(sel));
      if (sel && scrollIntoView !== false) {
        items[i].scrollIntoView({ block: "nearest" });
      }
    }
  }

  function navigateToItem(item) {
    var S = site();
    var targetHref = S.resolveSiteHref(item.url);
    var resolved;
    try {
      resolved = new URL(targetHref, location.href);
    } catch (_) {
      closeModal();
      location.href = targetHref;
      return;
    }

    var samePage = resolved.pathname === location.pathname;
    closeModal();
    if (samePage && resolved.hash) {
      var rawFrag = resolved.hash.slice(1);
      var frag = rawFrag;
      try { frag = decodeURIComponent(rawFrag); } catch (_) {}
      var el = document.getElementById(frag) || document.getElementsByName(frag)[0];
      if (el) {
        S.ensureVisibleForTarget(el);
        try { history.pushState(null, "", "#" + rawFrag); } catch (_) { location.hash = rawFrag; }
        el.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }
    }
    location.href = targetHref;
  }

  function openModal() {
    prevFocus = document.activeElement;
    ensureModal();
    backdrop.setAttribute("aria-modal", "true");
    backdrop.removeAttribute("aria-hidden");
    backdrop.classList.add("is-open");
    inputEl.focus();
    inputEl.select();
    runSearch();
    ensureIndexLoaded().then(function () {
      runSearch();
    });
  }

  function closeModal() {
    if (!backdrop) return;
    backdrop.classList.remove("is-open");
    backdrop.removeAttribute("aria-modal");
    backdrop.setAttribute("aria-hidden", "true");
    if (prevFocus && typeof prevFocus.focus === "function") {
      try { prevFocus.focus(); } catch (_) {}
    }
  }

  // Global keyboard shortcuts & custom event hook
  window.addEventListener("keydown", function (ev) {
    if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
      ev.preventDefault();
      if (backdrop && backdrop.classList.contains("is-open")) {
        inputEl.focus();
        inputEl.select();
      } else {
        openModal();
      }
    } else if (ev.key === "Escape" && backdrop && backdrop.classList.contains("is-open")) {
      ev.preventDefault();
      closeModal();
    }
  });

  window.addEventListener("masp:open-search", openModal);

  window.MaspSearch = {
    open: openModal,
    close: closeModal
  };
})();
