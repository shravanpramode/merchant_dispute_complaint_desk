/* The scrolling notice at the top of every Fendr page.
   To change it: edit FENDR_NOTICE below (one line, every page picks it up).
   To remove it: set FENDR_NOTICE to "" (an empty string). The header shrinks back on its own.
   It loads in the <head> as a plain script, so the space is reserved before the first paint (no jump). */
var FENDR_NOTICE = "Prototype on synthetic data. No production users, and no real money moves.";
/* the phone's line (it stands still there): keep it under about 50 characters */
var FENDR_NOTICE_SHORT = "Prototype on synthetic data. No real money moves.";

(function () {
  if (!FENDR_NOTICE) return;
  var root = document.documentElement;
  root.setAttribute("data-announce", "on");
  function mount() {
    var slot = document.querySelector("[data-announce-slot]");
    if (!slot) return;
    var track = slot.querySelector(".announce__track");
    // one line that enters on the right and leaves on the left, then starts again (a ticker)
    track.innerHTML = '<span class="announce__item">' + FENDR_NOTICE + "</span>";
    var short = document.createElement("p");
    short.className = "announce__short";
    short.style.margin = "0";
    short.textContent = FENDR_NOTICE_SHORT || FENDR_NOTICE;
    slot.querySelector(".announce__in").insertBefore(short, slot.querySelector(".announce__mask"));
    var btn = slot.querySelector(".announce__pause");
    btn.addEventListener("click", function () {
      var paused = slot.classList.toggle("is-paused");
      btn.setAttribute("aria-pressed", paused ? "true" : "false");
      btn.setAttribute("aria-label", paused ? "Play the notice" : "Pause the notice");
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount);
  else mount();
})();
