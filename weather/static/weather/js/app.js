/**
 * WeatherNow — app.js
 * ─────────────────────────────────────────────────────────────────────────
 * Handles:
 *  1. Loading spinner on form submit
 *  2. °C / °F unit toggle (client-side, no re-fetch needed)
 *  3. Quick-city buttons that populate and auto-submit the search form
 *  4. Smooth scroll to results after page reload
 * ─────────────────────────────────────────────────────────────────────────
 */

(function () {
  "use strict";

  /* ── 1. Loading Spinner ─────────────────────────────────────────────── */
  const form       = document.getElementById("search-form");
  const btnLabel   = document.getElementById("btn-label");
  const btnSpinner = document.getElementById("btn-spinner");

  if (form) {
    form.addEventListener("submit", function (e) {
      const cityInput = document.getElementById("city-input");

      // Client-side empty check (Django also validates server-side)
      if (!cityInput || !cityInput.value.trim()) {
        e.preventDefault();
        cityInput && cityInput.focus();
        return;
      }

      // Show spinner, hide label text
      if (btnLabel)   btnLabel.classList.add("d-none");
      if (btnSpinner) btnSpinner.classList.remove("d-none");

      // Disable button to prevent double-submission
      const submitBtn = document.getElementById("search-btn");
      if (submitBtn) submitBtn.disabled = true;
    });
  }

  /* ── 2. °C / °F Unit Toggle ─────────────────────────────────────────── */
  const toggleBtn = document.getElementById("toggle-unit");
  const tempVal   = document.getElementById("temp-val");
  const tempUnit  = document.getElementById("temp-unit");

  if (toggleBtn && tempVal && tempUnit) {
    toggleBtn.addEventListener("click", function () {
      const mode    = this.dataset.mode;   // "c" or "f"
      const tempC   = this.dataset.c;
      const tempF   = this.dataset.f;

      if (mode === "c") {
        // Switch to Fahrenheit
        tempVal.textContent  = tempF;
        tempUnit.textContent = "°F";
        this.textContent     = "Switch to °C";
        this.dataset.mode    = "f";
      } else {
        // Switch back to Celsius
        tempVal.textContent  = tempC;
        tempUnit.textContent = "°C";
        this.textContent     = "Switch to °F";
        this.dataset.mode    = "c";
      }
    });
  }

  /* ── 3. Quick-City Buttons ──────────────────────────────────────────── */
  const quickBtns = document.querySelectorAll(".quick-city-btn");
  const cityInput = document.getElementById("city-input");

  quickBtns.forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (cityInput && form) {
        cityInput.value = this.dataset.city;
        form.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
        form.submit();
      }
    });
  });

  /* ── 4. Scroll to Results ───────────────────────────────────────────── */
  const results = document.getElementById("weather-results");
  if (results) {
    // Small delay to let the page paint first, then smooth-scroll
    setTimeout(function () {
      results.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 150);
  }

})();
