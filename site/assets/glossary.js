/* Microphone Array Signal Processing — Glossary Popovers & Conventions Guard Drawer
 * - Annotates first occurrence of each glossary term per <h2> section after MathJax settles,
 *   skipping code/links/headings/MathJax/buttons/summaries.
 * - Hover/focus smart viewport-clamped popover linking to Appendix A.
 * - Alt+C / topbar trigger opens non-modal 380px 4-tab Conventions & Sign Guard Drawer.
 */
(function () {
  "use strict";

  var SKIP_ANCESTOR_SELECTOR = "pre,code,a,h1,h2,h3,h4,h5,h6,mjx-container,button,summary,script,style,.masp-term,.masp-ab-deck,.masp-lab-card,.masp-ex-toolbar,.tutorial-exercise-id";
  var ASCII_WORD_RE = /^[A-Za-z0-9_-]+$/;
  var ASCII_CHAR_RE = /[A-Za-z0-9_]/;

  // Ambiguous short tokens to skip in automatic prose annotation (kept in search/drawer)
  var AMBIGUOUS_AUTO_SKIP = {
    "on": 1, "or": 1, "in": 1, "is": 1, "at": 1, "to": 1, "as": 1, "it": 1, "of": 1,
    "tap": 1, "db": 1, "oe": 1, "ic": 1, "di": 1
  };

  var glossaryData = null;
  var termById = Object.create(null);
  var popoverEl = null;
  var hideTimer = null;
  var currentTrigger = null;

  var drawerEl = null;
  var drawerBackdropEl = null;
  var drawerBodyEl = null;
  var drawerFilterEl = null;
  var drawerTab = "polarity";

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
      assetBase: ab,
      siteRootPrefix: srp,
      t: function (k) { return k; },
      resolveSiteHref: function (u) {
        if (!u) return "#";
        if (/^(?:https?:|mailto:|data:|#|\/)/i.test(u)) return u;
        return srp + String(u).replace(/^\.\//, "");
      },
      onMathReady: function (cb) { setTimeout(cb, 300); },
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

  function fmtRich(s) {
    return window.MaspSafe ? window.MaspSafe.fmtRich(s) : escHtml(s);
  }

  function applySafeScripts(html) {
    // Convert inner _{...} before outer ^{...} so nested expressions like e^{-j2πfτ_{m1}} render cleanly
    var out = String(html || "");
    out = out.replace(/_\{([^{}]+)\}/g, "<sub>$1</sub>");
    out = out.replace(/\^\{([^{}]+)\}/g, "<sup>$1</sup>");
    out = out.replace(/\^([HT\*\+⊤]|\-1)(?![A-Za-z0-9])/g, "<sup>$1</sup>");
    out = out.replace(/([A-Za-zα-ωΑ-ΩτφλσμωΔε])_(dl|el|vv|nn|xx|eff|[A-Za-z0-9]{1,2})(?![A-Za-z0-9_])/g, "$1<sub>$2</sub>");
    return out;
  }

  function fmtFormula(s) {
    return applySafeScripts(escHtml(s));
  }

  function fmtDrawerProse(s) {
    var html = fmtRich(s);
    // Preserve <code>...</code> spans untouched so Python identifiers like np.linalg.eigh stay verbatim
    var parts = html.split(/(<code>[\s\S]*?<\/code>)/g);
    for (var i = 0; i < parts.length; i++) {
      if (i % 2 === 0) parts[i] = applySafeScripts(parts[i]);
    }
    return parts.join("");
  }

  function ensureGlossaryLoaded() {
    var S = site();
    if (window.__MASP_GLOSSARY__ && Array.isArray(window.__MASP_GLOSSARY__.terms)) {
      glossaryData = window.__MASP_GLOSSARY__;
      indexTerms(glossaryData);
      return Promise.resolve(glossaryData);
    }
    var fname = S.lang === "en" ? "glossary_en.js" : "glossary_zh.js";
    return S.loadScriptOnce(S.assetBase + fname)
      .then(function () {
        glossaryData = window.__MASP_GLOSSARY__ || null;
        if (glossaryData) indexTerms(glossaryData);
        return glossaryData;
      })
      .catch(function () { return null; });
  }

  function indexTerms(data) {
    termById = Object.create(null);
    var list = data.terms || [];
    for (var i = 0; i < list.length; i++) {
      termById[list[i].id] = list[i];
    }
  }

  /* ==================== 1. Popover ==================== */
  function ensurePopover() {
    if (popoverEl) return popoverEl;
    popoverEl = document.createElement("div");
    popoverEl.className = "masp-popover";
    popoverEl.setAttribute("role", "tooltip");
    popoverEl.addEventListener("mouseenter", function () {
      clearTimeout(hideTimer);
    });
    popoverEl.addEventListener("mouseleave", function () {
      scheduleHidePopover();
    });
    document.body.appendChild(popoverEl);
    return popoverEl;
  }

  function positionPopover(trigger) {
    if (!popoverEl || !trigger) return;
    var rect = trigger.getBoundingClientRect();
    var vw = document.documentElement.clientWidth;
    var vh = document.documentElement.clientHeight;
    var pw = popoverEl.offsetWidth || 320;
    var ph = popoverEl.offsetHeight || 160;
    var margin = 10;

    var left = rect.left + rect.width / 2 - pw / 2;
    left = Math.max(margin, Math.min(vw - pw - margin, left));

    var top = rect.bottom + 8;
    if (top + ph > vh - margin && rect.top - ph - 8 > margin) {
      top = rect.top - ph - 8;
    } else if (top + ph > vh - margin) {
      top = Math.max(margin, vh - ph - margin);
    }

    popoverEl.style.left = Math.round(left) + "px";
    popoverEl.style.top = Math.round(top) + "px";
  }

  function showPopover(trigger) {
    clearTimeout(hideTimer);
    var termId = trigger.getAttribute("data-term-id");
    var entry = termById[termId];
    if (!entry) return;
    var S = site();
    ensurePopover();
    currentTrigger = trigger;

    var aliases = (entry.aliases || []).slice(0, 5);
    var aliasHtml = aliases.length > 1
      ? '<div class="masp-popover-aliases">' + escHtml(S.t("glossary.aliases")) + ": " + escHtml(aliases.join(" · ")) + "</div>"
      : "";
    var href = S.resolveSiteHref(entry.anchor || "16_appendix-symbols-math.html#sec-16-2");

    popoverEl.innerHTML =
      '<div class="masp-popover-head">' +
        '<span class="masp-popover-title">' + escHtml(entry.term) + "</span>" +
        (entry.category ? '<span class="masp-popover-cat">' + escHtml(entry.category) + "</span>" : "") +
      "</div>" +
      aliasHtml +
      '<div class="masp-popover-body">' + fmtRich(entry.summary || entry.full || "") + "</div>" +
      '<div class="masp-popover-foot"><a href="' + escHtml(href) + '">' + escHtml(S.t("glossary.goto_appendix")) + "</a></div>";

    popoverEl.classList.add("is-open");
    positionPopover(trigger);
  }

  function hidePopover() {
    clearTimeout(hideTimer);
    if (popoverEl) popoverEl.classList.remove("is-open");
    currentTrigger = null;
  }

  function scheduleHidePopover() {
    clearTimeout(hideTimer);
    hideTimer = setTimeout(hidePopover, 200);
  }

  /* ==================== 2. Non-Intrusive First-Occurrence Term Annotator ==================== */
  function buildMatcherEntries(terms) {
    var map = Object.create(null);
    var list = [];
    for (var i = 0; i < terms.length; i++) {
      var item = terms[i];
      var candidates = [];
      if (item.aliases && item.aliases.length) {
        candidates = candidates.concat(item.aliases);
      }
      for (var j = 0; j < candidates.length; j++) {
        var tok = String(candidates[j] || "").trim();
        if (!tok || tok.length < 2 || tok.length > 36) continue;
        var lower = tok.toLowerCase();
        var isAscii = ASCII_WORD_RE.test(tok);
        if (isAscii) {
          // Only auto-annotate genuine technical acronyms (>= 3 chars, or explicit uppercase 2-char safe acronyms)
          if (AMBIGUOUS_AUTO_SKIP[lower]) continue;
          if (tok.length === 2 && !/^(?:DI|OE|IC)$/.test(tok)) {
            if (!/^[A-Z]{2}$/.test(tok)) continue;
          }
          if (tok.length >= 3 && !/[A-Z]/.test(tok)) {
            // Skip plain lowercase English words in zh/en prose unless multi-word
            continue;
          }
        } else {
          // Chinese phrase: require >= 3 chars to stay clean and avoid false positives
          if (tok.length < 3) continue;
        }
        if (!map[tok]) {
          map[tok] = { token: tok, termId: item.id, isAscii: isAscii };
          list.push(map[tok]);
        }
      }
    }
    // Longest-first so e.g. "GCC-PHAT" matches before "PHAT" and "SDW-MWF" before "MWF"
    list.sort(function (a, b) { return b.token.length - a.token.length; });
    return list;
  }

  function escapeRegex(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }

  function annotateProseTerms(data) {
    var main = document.querySelector(".main");
    if (!main || !data || !Array.isArray(data.terms)) return;
    // Skip annotating Appendix A glossary tables themselves
    var isAppendixA =
      (document.body && document.body.dataset && document.body.dataset.pageId === "16_appendix-symbols-math") ||
      /(?:12|14|16)_appendix-symbols-math\.html$/i.test(location.pathname);

    var entries = buildMatcherEntries(data.terms);
    if (!entries.length) return;

    var tokenToEntry = Object.create(null);
    var patterns = [];
    for (var i = 0; i < entries.length; i++) {
      tokenToEntry[entries[i].token] = entries[i];
      patterns.push(escapeRegex(entries[i].token));
    }
    var masterRe = new RegExp(patterns.join("|"), "g");

    // Partition blocks by nearest preceding <h2> so each term is annotated once per h2 section
    var children = Array.from(main.children);
    var seenInSection = Object.create(null);
    var totalAnnotated = 0;
    var MAX_ANNOTATIONS = 260;

    for (var c = 0; c < children.length && totalAnnotated < MAX_ANNOTATIONS; c++) {
      var block = children[c];
      if (block.tagName === "H2") {
        seenInSection = Object.create(null);
        continue;
      }
      if (isAppendixA && (block.classList.contains("table-scroll") || block.tagName === "TABLE")) {
        continue;
      }
      if (block.matches && block.matches("pre,script,style,.pn,footer,.masp-ex-toolbar,.masp-ab-deck")) {
        continue;
      }

      var walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
      var textNodes = [];
      var node;
      while ((node = walker.nextNode())) {
        if (!node.data || !node.data.trim()) continue;
        if (!node.parentElement || node.parentElement.closest(SKIP_ANCESTOR_SELECTOR)) continue;
        textNodes.push(node);
      }

      for (var tIdx = 0; tIdx < textNodes.length && totalAnnotated < MAX_ANNOTATIONS; tIdx++) {
        var tn = textNodes[tIdx];
        var str = tn.data;
        masterRe.lastIndex = 0;
        var m;
        var matches = [];
        while ((m = masterRe.exec(str)) !== null) {
          var matched = m[0];
          var entry = tokenToEntry[matched];
          if (!entry || seenInSection[entry.termId]) continue;
          if (entry.isAscii) {
            var beforeChar = m.index > 0 ? str[m.index - 1] : "";
            var afterChar = m.index + matched.length < str.length ? str[m.index + matched.length] : "";
            if ((beforeChar && ASCII_CHAR_RE.test(beforeChar)) || (afterChar && ASCII_CHAR_RE.test(afterChar))) {
              continue;
            }
          }
          seenInSection[entry.termId] = true;
          matches.push({ start: m.index, end: m.index + matched.length, text: matched, termId: entry.termId });
          totalAnnotated++;
          if (totalAnnotated >= MAX_ANNOTATIONS) break;
        }
        if (!matches.length) continue;

        var frag = document.createDocumentFragment();
        var cursor = 0;
        for (var k = 0; k < matches.length; k++) {
          var hit = matches[k];
          if (hit.start > cursor) {
            frag.appendChild(document.createTextNode(str.slice(cursor, hit.start)));
          }
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "masp-term";
          btn.setAttribute("data-term-id", hit.termId);
          btn.textContent = hit.text;
          frag.appendChild(btn);
          cursor = hit.end;
        }
        if (cursor < str.length) {
          frag.appendChild(document.createTextNode(str.slice(cursor)));
        }
        tn.parentNode.replaceChild(frag, tn);
      }
    }

    // Delegated hover/focus/click events on .main
    main.addEventListener("mouseenter", function (ev) {
      var trg = ev.target && ev.target.closest ? ev.target.closest(".masp-term") : null;
      if (trg) showPopover(trg);
    }, true);
    main.addEventListener("mouseleave", function (ev) {
      var trg = ev.target && ev.target.closest ? ev.target.closest(".masp-term") : null;
      if (trg) scheduleHidePopover();
    }, true);
    main.addEventListener("focusin", function (ev) {
      var trg = ev.target && ev.target.closest ? ev.target.closest(".masp-term") : null;
      if (trg) showPopover(trg);
    });
    main.addEventListener("focusout", function (ev) {
      var trg = ev.target && ev.target.closest ? ev.target.closest(".masp-term") : null;
      if (trg) scheduleHidePopover();
    });
    main.addEventListener("click", function (ev) {
      var trg = ev.target && ev.target.closest ? ev.target.closest(".masp-term") : null;
      if (trg) {
        if (currentTrigger === trg && popoverEl && popoverEl.classList.contains("is-open")) {
          hidePopover();
        } else {
          showPopover(trg);
        }
      }
    });
    window.addEventListener("scroll", function () {
      if (popoverEl && popoverEl.classList.contains("is-open") && currentTrigger) {
        positionPopover(currentTrigger);
      }
    }, { passive: true });
    document.addEventListener("click", function (ev) {
      if (!popoverEl || !popoverEl.classList.contains("is-open")) return;
      if (popoverEl.contains(ev.target) || (ev.target.closest && ev.target.closest(".masp-term"))) return;
      hidePopover();
    });
  }

  /* ==================== 3. Non-Modal 380px Conventions Guard Drawer ==================== */
  function ensureDrawer() {
    if (drawerEl) return drawerEl;
    var S = site();
    drawerBackdropEl = document.createElement("div");
    drawerBackdropEl.className = "masp-conv-backdrop";
    drawerBackdropEl.setAttribute("aria-hidden", "true");
    drawerBackdropEl.addEventListener("click", closeDrawer);
    document.body.appendChild(drawerBackdropEl);

    drawerEl = document.createElement("aside");
    drawerEl.className = "masp-conv-drawer";
    drawerEl.setAttribute("role", "complementary");
    drawerEl.setAttribute("aria-label", S.t("conv.title"));

    var head = document.createElement("div");
    head.className = "masp-conv-head";
    var titleSpan = document.createElement("span");
    titleSpan.textContent = S.t("conv.title");
    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "masp-conv-close";
    closeBtn.textContent = "×";
    closeBtn.setAttribute("aria-label", S.t("lightbox.close"));
    closeBtn.addEventListener("click", closeDrawer);
    head.appendChild(titleSpan);
    head.appendChild(closeBtn);

    var tabs = document.createElement("div");
    tabs.className = "masp-conv-tabs";
    tabs.setAttribute("role", "tablist");
    var tabDefs = [
      ["polarity", S.t("conv.tab.polarity")],
      ["rules", S.t("conv.tab.rules")],
      ["tensors", S.t("conv.tab.tensors")],
      ["pitfalls", S.t("conv.tab.pitfalls")]
    ];
    for (var i = 0; i < tabDefs.length; i++) {
      var tb = document.createElement("button");
      tb.type = "button";
      tb.className = "masp-conv-tab" + (tabDefs[i][0] === drawerTab ? " is-active" : "");
      tb.dataset.convTab = tabDefs[i][0];
      tb.setAttribute("role", "tab");
      tb.setAttribute("aria-selected", String(tabDefs[i][0] === drawerTab));
      tb.textContent = tabDefs[i][1];
      (function (tabKey) {
        tb.addEventListener("click", function () {
          drawerTab = tabKey;
          syncDrawerTabs();
          renderDrawerBody();
        });
      })(tabDefs[i][0]);
      tabs.appendChild(tb);
    }

    var filterWrap = document.createElement("div");
    filterWrap.className = "masp-conv-filter-wrap";
    drawerFilterEl = document.createElement("input");
    drawerFilterEl.type = "search";
    drawerFilterEl.className = "masp-conv-filter";
    drawerFilterEl.placeholder = S.t("conv.filter");
    drawerFilterEl.addEventListener("input", renderDrawerBody);
    filterWrap.appendChild(drawerFilterEl);

    drawerBodyEl = document.createElement("div");
    drawerBodyEl.className = "masp-conv-body";

    var foot = document.createElement("div");
    foot.className = "masp-conv-foot";
    var appLink = document.createElement("a");
    appLink.href = S.resolveSiteHref("16_appendix-symbols-math.html#sec-16-1");
    appLink.textContent = S.t("conv.goto_appendix");
    foot.appendChild(appLink);

    drawerEl.appendChild(head);
    drawerEl.appendChild(tabs);
    drawerEl.appendChild(filterWrap);
    drawerEl.appendChild(drawerBodyEl);
    drawerEl.appendChild(foot);
    document.body.appendChild(drawerEl);
    return drawerEl;
  }

  function syncDrawerTabs() {
    if (!drawerEl) return;
    var btns = drawerEl.querySelectorAll(".masp-conv-tab");
    for (var i = 0; i < btns.length; i++) {
      var act = btns[i].dataset.convTab === drawerTab;
      btns[i].classList.toggle("is-active", act);
      btns[i].setAttribute("aria-selected", String(act));
    }
  }

  function renderDrawerBody() {
    if (!drawerBodyEl) return;
    var S = site();
    var q = (drawerFilterEl ? drawerFilterEl.value : "").trim().toLowerCase();
    var conv = glossaryData && glossaryData.conventions ? glossaryData.conventions : null;
    if (!conv) {
      drawerBodyEl.innerHTML = '<div class="masp-search-empty">' + escHtml(S.t("search.loading")) + "</div>";
      return;
    }

    var html = [];
    if (drawerTab === "polarity") {
      var cards = conv.polarity || [];
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i];
        var blob = (c.title + " " + c.formula + " " + c.detail).toLowerCase();
        if (q && blob.indexOf(q) === -1) continue;
        html.push(
          '<div class="masp-conv-card is-warn">' +
            '<div class="masp-conv-card-title">' + escHtml(c.title) + "</div>" +
            '<div class="masp-conv-formula">' + fmtFormula(c.formula) + "</div>" +
            '<div>' + fmtDrawerProse(c.detail) + "</div>" +
          "</div>"
        );
      }
    } else if (drawerTab === "rules") {
      var rules = conv.rules || [];
      for (var r = 0; r < rules.length; r++) {
        var rl = rules[r];
        var rblob = (rl.id + " " + rl.title + " " + rl.rule + " " + rl.note).toLowerCase();
        if (q && rblob.indexOf(q) === -1) continue;
        html.push(
          '<div class="masp-conv-card">' +
            '<div class="masp-conv-card-title">' + escHtml(rl.title) + "</div>" +
            '<div>' + fmtDrawerProse(rl.rule) + "</div>" +
            (rl.note ? '<div style="margin-top:4px;color:var(--ink-muted)">' + fmtDrawerProse(rl.note) + "</div>" : "") +
          "</div>"
        );
      }
    } else if (drawerTab === "tensors") {
      var tensors = conv.tensors || [];
      for (var t = 0; t < tensors.length; t++) {
        var ts = tensors[t];
        var tblob = (ts.notation + " " + ts.math_order + " " + ts.code_shape + " " + ts.scope).toLowerCase();
        if (q && tblob.indexOf(q) === -1) continue;
        html.push(
          '<div class="masp-conv-card is-teal">' +
            '<div class="masp-conv-card-title">' + fmtRich(ts.code_shape) + "</div>" +
            '<div class="masp-conv-formula">' + fmtFormula(ts.math_order) + "</div>" +
            '<div>' + fmtDrawerProse(ts.notation) + "</div>" +
            '<div style="margin-top:4px;color:var(--ink-muted)">' + fmtDrawerProse(ts.scope) + "</div>" +
          "</div>"
        );
      }
    } else if (drawerTab === "pitfalls") {
      var pits = conv.pitfalls || [];
      for (var p = 0; p < pits.length; p++) {
        var pf = pits[p];
        var pblob = (pf.api + " " + pf.trap + " " + pf.fix).toLowerCase();
        if (q && pblob.indexOf(q) === -1) continue;
        html.push(
          '<div class="masp-conv-card is-warn">' +
            '<div class="masp-conv-card-title">' + fmtRich(pf.api.replace(/<br\s*\/?>/gi, " · ")) + "</div>" +
            '<div>' + fmtDrawerProse(pf.trap) + "</div>" +
            '<div style="margin-top:5px;color:var(--accent-teal)">' + fmtDrawerProse(pf.fix) + "</div>" +
          "</div>"
        );
      }
    }

    drawerBodyEl.innerHTML = html.length
      ? html.join("")
      : '<div class="masp-search-empty">' + escHtml(S.t("search.no_results", { query: q })) + "</div>";
  }

  function openDrawer(tab) {
    if (tab) drawerTab = tab;
    ensureDrawer();
    syncDrawerTabs();
    drawerEl.classList.add("is-open");
    if (drawerBackdropEl) drawerBackdropEl.classList.add("is-open");
    var btn = document.querySelector("[data-masp-conv-toggle]");
    if (btn) btn.classList.add("is-active");
    ensureGlossaryLoaded().then(renderDrawerBody);
  }

  function closeDrawer() {
    if (drawerEl) drawerEl.classList.remove("is-open");
    if (drawerBackdropEl) drawerBackdropEl.classList.remove("is-open");
    var btn = document.querySelector("[data-masp-conv-toggle]");
    if (btn) btn.classList.remove("is-active");
  }

  function toggleDrawer() {
    if (drawerEl && drawerEl.classList.contains("is-open")) closeDrawer();
    else openDrawer();
  }

  window.addEventListener("masp:toggle-conventions", toggleDrawer);
  window.addEventListener("keydown", function (ev) {
    if (ev.altKey && !ev.ctrlKey && !ev.metaKey && ev.key.toLowerCase() === "c") {
      ev.preventDefault();
      toggleDrawer();
    } else if (ev.key === "Escape") {
      hidePopover();
      if (drawerEl && drawerEl.classList.contains("is-open")) closeDrawer();
    }
  });

  window.MaspGlossary = {
    openDrawer: openDrawer,
    closeDrawer: closeDrawer,
    toggleDrawer: toggleDrawer
  };

  function boot() {
    site().onMathReady(function () {
      ensureGlossaryLoaded().then(function (data) {
        if (data) annotateProseTerms(data);
      });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
