/* Aurelia Beauty Brand Portal
   Language (i18n.json), light/dark view, copy to clipboard, navigation. */
(function () {
  "use strict";

  var root = document.documentElement;
  var dict = null;
  var lang = "de";
  var STORE_LANG = "aurelia-lang";
  var STORE_THEME = "aurelia-theme";

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* private mode */ }
  }
  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function pick(obj, path) {
    return path.split(".").reduce(function (o, k) { return o && o[k]; }, obj);
  }
  function t(key) {
    return (dict && pick(dict[lang], key)) || "";
  }

  /* ------------------------------------------------------------ i18n */
  function loadDict() {
    if (location.protocol === "file:") {
      // Opened straight from disk: fetch is blocked, use the generated mirror.
      return new Promise(function (resolve) {
        var s = document.createElement("script");
        s.src = "js/offline-data.js";
        s.onload = function () {
          var off = window.AURELIA_OFFLINE || {};
          if (off.fonts) {
            // Browsers block font files on file://, so embed them from the mirror.
            var st = document.createElement("style");
            st.textContent =
              '@font-face{font-family:"Italiana";src:url(data:font/woff2;base64,' + off.fonts.italiana + ') format("woff2");font-display:swap}' +
              '@font-face{font-family:"DM Sans";src:url(data:font/woff2;base64,' + off.fonts.dmsans + ') format("woff2");font-weight:300 600;font-display:swap}';
            document.head.appendChild(st);
          }
          resolve(off.i18n);
        };
        s.onerror = function () { resolve(null); };
        document.head.appendChild(s);
      });
    }
    return fetch("i18n.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; });
  }

  function applyLang(next) {
    if (!dict || !dict[next]) return;
    lang = next;
    root.lang = next === "de" ? "de-CH" : "en";
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var v = t(el.getAttribute("data-i18n"));
      if (v) el.textContent = v;
    });
    document.querySelectorAll("[data-i18n-attr]").forEach(function (el) {
      el.getAttribute("data-i18n-attr").split(";").forEach(function (pair) {
        var p = pair.split(":");
        var v = t(p[1]);
        if (v) el.setAttribute(p[0], v);
      });
    });
    document.querySelectorAll("[data-copy-label]").forEach(function (el) {
      var v = t("meta.copy_hex");
      if (v) el.setAttribute("aria-label", v.replace("{v}", el.dataset.copy));
    });
    document.querySelectorAll(".lang button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.lang === lang));
    });
    updateThemeLabel();
    store(STORE_LANG, lang);
  }

  /* ------------------------------------------------------------ theme */
  var themeBtn = document.querySelector(".theme-btn");
  function updateThemeLabel() {
    if (!themeBtn) return;
    var dark = root.dataset.theme === "dark";
    themeBtn.setAttribute("aria-pressed", String(dark));
    var label = dark ? (t("meta.theme_light") || "Helle Ansicht") : (t("meta.theme_dark") || "Dunkle Ansicht");
    themeBtn.setAttribute("aria-label", label);
    themeBtn.title = label;
  }
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      store(STORE_THEME, root.dataset.theme);
      updateThemeLabel();
    });
    updateThemeLabel();
  }

  /* ------------------------------------------------------------ copy */
  var toast = document.querySelector(".toast");
  var toastTimer;
  function showToast(msg, ms) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove("is-on"); }, ms || 1600);
  }
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () { return legacyCopy(text); });
    }
    return legacyCopy(text);
  }
  function legacyCopy(text) {
    // Fallback for older iOS Safari and http: iOS only copies from a real selection
    // range, so select the node contents and the text range, 16px avoids zooming.
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.contentEditable = "true";
      ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px;";
      document.body.appendChild(ta);
      var range = document.createRange();
      range.selectNodeContents(ta);
      var sel = window.getSelection();
      sel.removeAllRanges();
      sel.addRange(range);
      ta.setSelectionRange(0, text.length);
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      sel.removeAllRanges();
      document.body.removeChild(ta);
      if (ok) { resolve(); } else { reject(new Error("copy")); }
    });
  }
  document.addEventListener("click", function (ev) {
    var btn = ev.target.closest("[data-copy], [data-copy-target]");
    if (!btn) return;
    var text = btn.dataset.copy;
    if (!text) {
      var target = document.getElementById(btn.dataset.copyTarget);
      text = target ? target.textContent.trim() : "";
    }
    copyText(text).then(function () {
      showToast((t("meta.copied") || "Kopiert") + ": " + (text.length > 24 ? text.slice(0, 24) + "…" : text));
    }, function () {
      showToast((t("meta.copy_fail") || "Kopieren ging nicht:") + " " + text.slice(0, 40), 5000);
    });
  });

  /* ------------------------------------------------------------ language buttons */
  document.querySelectorAll(".lang button").forEach(function (b) {
    b.addEventListener("click", function () { applyLang(b.dataset.lang); });
  });

  /* ------------------------------------------------------------ mobile menu */
  var menuBtn = document.querySelector(".menu-btn");
  var sidebar = document.getElementById("sidebar");
  var scrim = document.querySelector(".scrim");
  function setMenu(open) {
    if (!sidebar || !menuBtn) return;
    sidebar.classList.toggle("is-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    scrim.hidden = !open;
    if (open) {
      var first = sidebar.querySelector(".nav a");
      if (first) first.focus();
    }
  }
  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      setMenu(menuBtn.getAttribute("aria-expanded") !== "true");
    });
    scrim.addEventListener("click", function () { setMenu(false); });
    sidebar.addEventListener("click", function (ev) {
      if (ev.target.closest("a") && window.matchMedia("(max-width: 63.99em)").matches) setMenu(false);
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && sidebar.classList.contains("is-open")) {
        setMenu(false);
        menuBtn.focus();
      }
    });
  }

  /* ------------------------------------------------------------ active section */
  var links = {};
  document.querySelectorAll(".nav a").forEach(function (a) { links[a.hash.slice(1)] = a; });
  if ("IntersectionObserver" in window) {
    var current = null;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          if (current) current.removeAttribute("aria-current");
          current = links[en.target.id];
          if (current) current.setAttribute("aria-current", "true");
        }
      });
    }, { rootMargin: "-30% 0px -65% 0px" });
    document.querySelectorAll("main .section").forEach(function (s) { io.observe(s); });
  }

  /* ------------------------------------------------------------ guide box */
  var howto = document.getElementById("howto");
  if (howto) {
    if (read("aurelia-howto") === "closed") howto.open = false;
    howto.addEventListener("toggle", function () { store("aurelia-howto", howto.open ? "open" : "closed"); });
  }

  /* ------------------------------------------------------------ start */
  var params = new URLSearchParams(location.search);
  var wanted = params.get("lang") || read(STORE_LANG) || "de";
  loadDict().then(function (d) {
    if (!d) return;
    dict = d;
    applyLang(dict[wanted] ? wanted : "de");
  });
})();
