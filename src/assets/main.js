/* Ayana Nauryzbayeva — personal website behaviour.
   Progressive enhancement: every page works without JavaScript. */
(function () {
  "use strict";

  var STORAGE_KEY = "preferredLang";
  var LANGS = ["kk", "ru", "en"];
  var root = document.documentElement;
  root.classList.add("js");

  // Storage can throw (private mode, blocked storage), so always guard it.
  function saveLang(code) {
    try { window.localStorage.setItem(STORAGE_KEY, code); } catch (err) { /* ignore */ }
  }
  function readLang() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (err) { return null; }
  }

  // Root page: send returning visitors to the language they chose last time.
  // "/?choose" always shows the chooser (so it is never unreachable).
  if (document.body && document.body.getAttribute("data-chooser") === "true" &&
      !/[?&]choose\b/.test(window.location.search)) {
    var saved = readLang();
    if (saved && LANGS.indexOf(saved) !== -1) {
      window.location.replace(saved + "/");
      return;
    }
  }

  // Language links: remember the choice and keep the visitor in the same section.
  document.querySelectorAll("[data-lang]").forEach(function (link) {
    link.addEventListener("click", function () {
      var code = link.getAttribute("data-lang");
      saveLang(code);
      var hash = window.location.hash;
      if (hash && /^#[a-z-]+$/.test(hash) && link.classList.contains("lang-link")) {
        link.setAttribute("href", link.getAttribute("href").split("#")[0] + hash);
      }
    });
  });
  // Visiting a language page directly also counts as a choice.
  var pageLang = root.getAttribute("lang");
  if (!document.body.hasAttribute("data-chooser") && document.querySelector(".lang-switch")) {
    saveLang(pageLang);
  }

  // Mobile menu.
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    var label = toggle.querySelector(".menu-text");
    var setOpen = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("is-open", open);
      label.textContent = toggle.getAttribute(open ? "data-close-label" : "data-open-label");
    };
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.closest("a")) { setOpen(false); }
    });
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  // Scroll reveal + active section highlight.
  var sections = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var revealer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          revealer.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    sections.forEach(function (s) { revealer.observe(s); });

    var navLinks = document.querySelectorAll(".site-nav a[href^='#']");
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        navLinks.forEach(function (a) {
          a.classList.toggle("is-active", a.getAttribute("href") === "#" + entry.target.id);
        });
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    document.querySelectorAll("section[id]").forEach(function (s) { spy.observe(s); });
  } else {
    sections.forEach(function (s) { s.classList.add("is-visible"); });
  }

  // When a page is opened at #section, show that section immediately.
  if (window.location.hash) {
    var target = document.getElementById(window.location.hash.slice(1));
    if (target && target.classList.contains("reveal")) { target.classList.add("is-visible"); }
  }
})();
