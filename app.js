/* ==========================================================================
   دليل أرقام الطوارئ والخدمات الرسمية في مصر
   Progressive enhancement only: the page works without JS, this adds
   instant search, category filtering, copy buttons, dark mode and language.
   No network calls, no storage beyond two preference keys, no tracking.
   ========================================================================== */
(function () {
  "use strict";

  var html = document.documentElement;
  var LS_THEME = "eg-theme";
  var LS_LANG = "eg-lang";

  var q = document.getElementById("q");
  var clearBtn = document.getElementById("clearBtn");
  var resultCount = document.getElementById("resultCount");
  var resultCountEn = document.getElementById("resultCountEn");
  var emptyBox = document.getElementById("empty");
  var emptyReset = document.getElementById("emptyReset");
  var toast = document.getElementById("toast");
  var themeBtn = document.getElementById("themeBtn");
  var langBtn = document.getElementById("langBtn");
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip[data-cat]"));
  var groups = Array.prototype.slice.call(document.querySelectorAll(".group"));
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card"));

  var state = { cat: "all", query: "" };

  /* ---------- helpers ---------- */

  function safeGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }
  function safeSet(key, value) {
    try { window.localStorage.setItem(key, value); } catch (e) { /* ignore */ }
  }

  // Normalise Arabic so "اسعاف" finds "الإسعاف" and "مستشفي" finds "مستشفى".
  function norm(value) {
    return (value || "")
      .toString()
      .toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, "") // tashkeel, dagger alef, tatweel
      .replace(/[\u0622\u0623\u0625\u0671]/g, "\u0627") // alef variants -> alef
      .replace(/\u0649/g, "\u064A") // alef maqsura -> yaa
      .replace(/\u0629/g, "\u0647") // taa marbuta -> haa
      .replace(/\u0624/g, "\u0648")
      .replace(/\s+/g, " ")
      .trim();
  }

  // Strip formatting from phone numbers so "01221110000" matches "012 2111 0000".
  function digits(value) {
    return (value || "").replace(/[^\d]/g, "");
  }

  var showToastTimer = null;
  function showToast(message) {
    if (!toast) return;
    toast.textContent = message;
    toast.setAttribute("data-show", "true");
    window.clearTimeout(showToastTimer);
    showToastTimer = window.setTimeout(function () {
      toast.removeAttribute("data-show");
    }, 1800);
  }

  /* ---------- theme ---------- */

  function applyTheme(theme) {
    html.setAttribute("data-theme", theme);
    if (themeBtn) {
      themeBtn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      var label = theme === "dark"
        ? (html.getAttribute("data-lang") === "en" ? "Switch to light mode" : "التبديل إلى الوضع النهاري")
        : (html.getAttribute("data-lang") === "en" ? "Switch to dark mode" : "التبديل إلى الوضع الليلي");
      themeBtn.setAttribute("aria-label", label);
      themeBtn.setAttribute("title", label);
    }
  }

  function initTheme() {
    var saved = safeGet(LS_THEME);
    var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    applyTheme(saved === "dark" || saved === "light" ? saved : (prefersDark ? "dark" : "light"));
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      safeSet(LS_THEME, next);
    });
  }

  /* ---------- language ---------- */

  function applyLang(lang) {
    html.setAttribute("data-lang", lang);
    html.setAttribute("lang", lang);
    html.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");

    document.title = lang === "ar"
      ? "أرقام الطوارئ والخدمات الرسمية في مصر — دليل كامل"
      : "Egypt Emergency & Official Numbers — Full Directory";

    var desc = document.querySelector('meta[name="description"]');
    if (desc) {
      desc.setAttribute("content", lang === "ar"
        ? "دليل أرقام الطوارئ والخدمات الرسمية في مصر: النجدة 122، الإسعاف 123، المطافئ 180، المرور 128، المرافق والخدمات الحكومية، بمصدر رسمي لكل رقم."
        : "Directory of Egypt's emergency and official numbers: police 122, ambulance 123, fire 180, traffic 128, utilities and government services, each with its official source.");
    }

    if (langBtn) {
      var next = lang === "ar" ? "English" : "العربية";
      langBtn.setAttribute("aria-label", lang === "ar" ? "Switch to English" : "التبديل إلى العربية");
      langBtn.setAttribute("title", lang === "ar" ? "Switch to English" : "التبديل إلى العربية");
      var code = langBtn.querySelector(".lang-code");
      if (code) code.textContent = next;
    }

    if (q) {
      q.setAttribute("placeholder", lang === "ar" ? "ابحث باسم الجهة أو الرقم…" : "Search a service or number…");
    }

    applyTheme(html.getAttribute("data-theme") || "light");
    update();
  }

  if (langBtn) {
    langBtn.addEventListener("click", function () {
      var next = html.getAttribute("data-lang") === "ar" ? "en" : "ar";
      applyLang(next);
      safeSet(LS_LANG, next);
    });
  }

  /* ---------- filtering ---------- */

  function cardMatches(card, tokens) {
    if (!tokens.length) return true;
    var hay = card.getAttribute("data-search") || "";
    for (var i = 0; i < tokens.length; i++) {
      if (hay.indexOf(tokens[i]) === -1) return false;
    }
    return true;
  }

  function update() {
    var tokens = norm(state.query).split(" ").filter(Boolean);
    var rawDigits = digits(state.query);
    if (rawDigits.length >= 2 && tokens.length === 1) {
      tokens = [rawDigits];
    }

    var visible = 0;

    groups.forEach(function (group) {
      var groupVisible = 0;
      var groupCards = Array.prototype.slice.call(group.querySelectorAll(".card"));

      groupCards.forEach(function (card) {
        var cats = (card.getAttribute("data-cats") || "").split(" ");
        var inCat = state.cat === "all" || cats.indexOf(state.cat) !== -1;
        var shown = inCat && cardMatches(card, tokens);
        card.hidden = !shown;
        if (shown) groupVisible++;
      });

      group.hidden = groupVisible === 0;
      var countEl = group.querySelector("[data-group-count]");
      if (countEl) countEl.textContent = String(groupVisible);
      visible += groupVisible;
    });

    if (resultCount) {
      resultCount.textContent = String(visible);
    }
    if (resultCountEn) {
      resultCountEn.textContent = String(visible);
    }

    if (emptyBox) emptyBox.hidden = visible !== 0;

    if (clearBtn) {
      clearBtn.setAttribute("data-visible", state.query ? "true" : "false");
    }
  }

  function setQuery(value) {
    state.query = value;
    update();
  }

  if (q) {
    var debounce = null;
    q.addEventListener("input", function () {
      window.clearTimeout(debounce);
      var value = q.value;
      debounce = window.setTimeout(function () { setQuery(value); }, 70);
    });
    q.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        q.value = "";
        setQuery("");
        q.blur();
      }
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      if (q) { q.value = ""; q.focus(); }
      setQuery("");
    });
  }

  if (emptyReset) {
    emptyReset.addEventListener("click", function () {
      if (q) q.value = "";
      state.cat = "all";
      chips.forEach(function (chip) {
        chip.setAttribute("aria-pressed", chip.getAttribute("data-cat") === "all" ? "true" : "false");
      });
      setQuery("");
      if (q) q.focus();
    });
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      state.cat = chip.getAttribute("data-cat");
      chips.forEach(function (other) {
        other.setAttribute("aria-pressed", other === chip ? "true" : "false");
      });
      update();
    });
  });

  /* ---------- copy ---------- */

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      try {
        document.execCommand("copy") ? resolve() : reject();
      } catch (e) {
        reject(e);
      } finally {
        document.body.removeChild(area);
      }
    });
  }

  document.addEventListener("click", function (event) {
    var btn = event.target.closest ? event.target.closest(".btn-copy") : null;
    if (!btn) return;
    var value = btn.getAttribute("data-copy") || "";
    var isEn = html.getAttribute("data-lang") === "en";

    copyText(value).then(function () {
      btn.setAttribute("data-copied", "true");
      var labels = Array.prototype.slice.call(btn.querySelectorAll(".copy-label"));
      labels.forEach(function (label) {
        var original = label.getAttribute("data-original") || label.textContent;
        label.setAttribute("data-original", original);
        label.textContent = label.classList.contains("only-en") ? "Copied" : "تم النسخ";
        window.setTimeout(function () {
          label.textContent = label.getAttribute("data-original");
        }, 1600);
      });
      window.setTimeout(function () { btn.removeAttribute("data-copied"); }, 1600);
      showToast(isEn ? "Number copied" : "تم نسخ الرقم");
    }).catch(function () {
      showToast(isEn ? "Copy failed — select the number manually" : "تعذر النسخ — انسخ الرقم يدويًا");
    });
  });

  /* ---------- keyboard ---------- */

  document.addEventListener("keydown", function (event) {
    var tag = (event.target.tagName || "").toLowerCase();
    var typing = tag === "input" || tag === "textarea" || event.target.isContentEditable;
    if (event.key === "/" && !typing && q) {
      event.preventDefault();
      q.focus();
      q.select();
    }
  });

  /* ---------- boot ---------- */

  initTheme();
  var savedLang = safeGet(LS_LANG);
  applyLang(savedLang === "en" ? "en" : "ar");
})();
