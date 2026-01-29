# Feature Issue Drafts (2026-01-05)

These are ready to be opened as GitHub issues. Each includes scope, acceptance criteria, and technical notes aligned to the current structure.

---

## 1) Location Search with Autocomplete + Saved Favorites

- Title: Location search with autocomplete + saved favorites
- Summary: Add a typeahead search box to find cities, show suggestions, and let users save favorite locations for quick access on subsequent visits.

### User Story

As a user, I want to quickly find my city via autocomplete and save it as a favorite, so I can load its weather with one click later.

### Acceptance Criteria

- Autocomplete input shows at least 5 relevant city suggestions while typing.
- Selecting a suggestion loads the current weather for that location.
- Each loaded location can be toggled as a favorite (star). Favorites are listed and clickable.
- Favorites persist across browser sessions (at minimum via `localStorage`).
- Keyboard interactions: Up/Down to navigate suggestions; Enter to select.
- Graceful empty/error states with helpful messaging.

### Implementation Notes

- Backend: Add `GET /geocode?q=...` route in [weather_app/routes/main.py](../weather_app/routes/main.py) that calls a new `geocode(query)` function in [weather_app/services/weather_client.py](../weather_app/services/weather_client.py).
- Service: Implement `geocode(query)` that returns an array of `{ name, lat, lon, country }` results using a geocoding provider (e.g., Open-Meteo or Nominatim). Keep provider details behind the service boundary.
- Frontend: Update [weather_app/templates/index.html](../weather_app/templates/index.html) to include an autocomplete input and favorites list UI. Enhance [weather_app/static/js/app.js](../weather_app/static/js/app.js) to fetch `/geocode`, render suggestions, and manage favorites via `localStorage`.
- Icons/UI: Use existing CSS in [weather_app/static/css/app.css](../weather_app/static/css/app.css) and add minimal styles for suggestion dropdown and favorites.

### Tests

- Unit: Add tests for `geocode()` in [tests/unit/test_weather_client.py](../tests/unit/test_weather_client.py) using a mocked HTTP client.
- Integration: Add tests for `GET /geocode` and selecting a location in [tests/integration/test_routes.py](../tests/integration/test_routes.py).

### Tasks

- [ ] Add `geocode(query)` to `weather_client` with provider integration and input validation.
- [ ] Add `GET /geocode` route (query param `q`, returns JSON array of results).
- [ ] Add autocomplete UI and keyboard navigation.
- [ ] Add favorites UI with star toggle + persistent storage (localStorage).
- [ ] Handle empty/error states and rate-limit typing with debounce (e.g., 250ms).
- [ ] Write unit + integration tests and update docs.

---

## 2) 7‑Day Forecast View + Hourly Charts

- Title: 7‑day forecast view + hourly temperature/precipitation charts
- Summary: Provide a richer forecast experience: show daily min/max for the next 7 days and an hourly detail view with charts for a selected day.

### User Story

As a user, I want to see a week‑long forecast and hourly trends, so I can plan around temperature and precipitation changes.

### Acceptance Criteria

- A new Forecast section/tab shows 7 daily cards with date, icon, min/max.
- Selecting a day displays hourly temperature and precipitation for that day.
- Hourly chart renders with labels and units (consider Chart.js).
- New `GET /forecast?lat=...&lon=...` endpoint returns structured JSON for daily + hourly.
- Unit toggle respected (F/C and mph/kmh) if present in app; defaults documented.
- Loading, error, and empty states handled.

### Implementation Notes

- Backend: Add `get_forecast(lat, lon)` to [weather_app/services/weather_client.py](../weather_app/services/weather_client.py) and expose via `GET /forecast` in [weather_app/routes/main.py](../weather_app/routes/main.py).
- Frontend: Extend [weather_app/static/js/app.js](../weather_app/static/js/app.js) to fetch `/forecast` and render daily cards; when a day is clicked, render an hourly chart (temperature + precip). Consider adding Chart.js to `requirements.txt` alternative (static script include) or render simple SVG if avoiding dependencies.
- Template: Add Forecast tab/section in [weather_app/templates/index.html](../weather_app/templates/index.html).

### Tests

- Unit: Add tests for `get_forecast()` normalization (daily + hourly shapes) in [tests/unit/test_weather_client.py](../tests/unit/test_weather_client.py).
- Integration: Add `GET /forecast` contract tests in [tests/integration/test_routes.py](../tests/integration/test_routes.py).

### Tasks

- [ ] Implement `get_forecast(lat, lon)` with provider support and input validation.
- [ ] Add `GET /forecast` route returning normalized daily + hourly JSON.
- [ ] Add UI for daily cards + hourly drill‑down with chart.
- [ ] Respect unit preferences (if present) and document defaults.
- [ ] Write tests and update docs.

---

## 3) PWA: Offline Support + Installable App + Cache Last Location

- Title: PWA offline support + installable app + cache last location
- Summary: Make the app work offline and installable. Cache the app shell and the most recent successful weather/forecast responses for the last viewed location.

### User Story

As a user, I want the app to work offline with my last location, and be installable on my device for quick access.

### Acceptance Criteria

- A `manifest.json` is served and passes basic PWA checks (name, icons, start_url, display standalone).
- A `service-worker.js` caches app shell assets and last successful `/weather` and `/forecast` responses per location.
- On offline launch, the UI loads and shows cached results with an "Offline" banner.
- App is installable (browser shows install prompt when eligible).
- Clear, visible offline/online status indicator.

### Implementation Notes

- Static: Add `manifest.json` and icons under [weather_app/static/icons/](../weather_app/static/icons/). Add `service-worker.js` under [weather_app/static/js/](../weather_app/static/js/).
- Template: Register SW and link manifest in [weather_app/templates/index.html](../weather_app/templates/index.html).
- JS: In [weather_app/static/js/app.js](../weather_app/static/js/app.js), add cache helpers for last responses and an offline banner.
- Caching strategy: `CacheFirst` for app shell; `StaleWhileRevalidate` for API responses.

### Tests

- Integration: Add a test to ensure `manifest.json` is served and SW file accessible (smoke) in [tests/integration/test_routes.py](../tests/integration/test_routes.py).
- Manual: Document quick Lighthouse PWA checks.

### Tasks

- [ ] Add `manifest.json` with app metadata and icons.
- [ ] Add `service-worker.js` with cache strategies and registration.
- [ ] Update template to register SW and link manifest.
- [ ] Add offline banner and last‑result cache logic.
- [ ] Add integration smoke tests and docs.
