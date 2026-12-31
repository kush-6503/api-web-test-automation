# API and Web Test Automation (Pytest, Playwright, FastAPI)

**Stack:** Python · Pytest · Playwright · FastAPI · SQLite

A small vendor-registration app and the automated suite that tests it at two layers: HTTP API and real browser.

```mermaid
flowchart LR
  P[Pytest] --> A[FastAPI TestClient]
  P --> B[Playwright Chromium]
  B --> S[Live uvicorn server]
  A --> D[(SQLite test database)]
  S --> D
```

## Coverage
Authentication, input boundaries, duplicate registration, error handling, multi-step workflows and browser form validation.

Latest local run (December 2026, Chromium with a live server): **56 tests passed** (43 API, 1 mocked-UI, 12 live-browser).

## Run
```bash
pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -q tests                      # API and mocked-UI tests
uvicorn demo_app:app --port 8001 &             # then the live browser tests
RUN_BROWSER=1 python -m pytest -q tests/test_browser.py
```
The demo credentials in the app are intentional test fixtures.
