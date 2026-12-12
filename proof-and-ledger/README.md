# Proof & Ledger frontend

Static, dependency-free frontend (plain HTML, CSS, ES modules). No build step.

## Run
    python3 -m http.server 8080
Open http://localhost:8080/index.html (landing) and http://localhost:8080/app.html (app).
ES modules do not load from file://, so use a local server. Pixel fonts on the landing page load from Google Fonts.

## Configure
- Mock mode and API base URL: use the controls at the bottom of the app's side menu (saved in localStorage), or edit js/config.js.
- Endpoint paths: js/config.js `ENDPOINTS`. All are null until the backend contract is confirmed. With mock mode off and a null endpoint, the app shows a clear "not confirmed yet" message instead of fake data.

## Files
- index.html : landing page
- app.html : app shell
- js/config.js, js/api.js : configuration and the only place that talks to the backend
- js/mock.js : placeholder data (never mixed with real data; mock mode shows a banner on every screen)
- js/ui.js : shared helpers (USD format, status chips, tables, safe "not provided" display)
- js/views.js : one function per module
- js/main.js : router, nav, settings
- css/styles.css : styles
- ARCHITECTURE.md, API_CONTRACTS.md
