/* Fendr site: light and dark mode. Runs in <head> before the page paints, so a saved choice never
   flashes the other mode. Dark is the default; a visitor's choice is remembered on this device
   (localStorage, nothing is sent anywhere). The button is .theme-btn in the header. Pages and
   canvas drawings that cache colors listen for the "fendr:theme" event and redraw. */
(function () {
  "use strict";
  var KEY = "fendr-theme", html = document.documentElement;
  function saved() { try { var t = localStorage.getItem(KEY); return t === "light" || t === "dark" ? t : null; } catch (e) { return null; } }
  function apply(t) {
    html.dataset.theme = t;
    html.dataset.tone = t; // system.css keys the dark footer on this; system.js sets the same at load
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "light" ? "#f6f5f0" : "#1c1c1c");
    document.querySelectorAll(".theme-btn").forEach(function (b) {
      b.setAttribute("aria-pressed", t === "light" ? "true" : "false");
      b.setAttribute("aria-label", t === "light" ? "Switch to dark mode" : "Switch to light mode");
      b.title = b.getAttribute("aria-label");
    });
  }
  apply(saved() || "dark");

  function toggle() {
    var next = html.dataset.theme === "light" ? "dark" : "light";
    try { localStorage.setItem(KEY, next); } catch (e) {}
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
      html.classList.add("theme-anim");
      clearTimeout(toggle.t); toggle.t = setTimeout(function () { html.classList.remove("theme-anim"); }, 400);
    }
    apply(next);
    window.dispatchEvent(new CustomEvent("fendr:theme", { detail: next }));
  }
  document.addEventListener("click", function (e) { var b = e.target.closest && e.target.closest(".theme-btn"); if (b) toggle(); });
  document.addEventListener("DOMContentLoaded", function () { apply(html.dataset.theme); });
  // another tab changed the mode
  window.addEventListener("storage", function (e) { if (e.key === KEY && (e.newValue === "light" || e.newValue === "dark")) { apply(e.newValue); window.dispatchEvent(new CustomEvent("fendr:theme", { detail: e.newValue })); } });
})();
