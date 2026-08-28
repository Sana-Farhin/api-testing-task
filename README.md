# ReqRes REST API — QA Automation Exercise

## 1. Purpose

This repository contains my solution for the REST API testing exercise. It has two parts:

- **Part 1:** exploratory testing report, test cases, findings and recommendations.
- **Part 2:** automated API tests written in **Python + pytest + requests**.

The automation is intentionally lightweight: HTTP communication is isolated in an API client, while the pytest tests focus on API behaviour and assertions.

## 2. Key exploratory findings

The exploratory testing showed that the legacy `/api/users` endpoints should not automatically be treated as a persistent CRUD service.

### PUT behaviour

`PUT /api/users/2` returned `200` and echoed the submitted values, but the response metadata explicitly identified the endpoint as a **read-only demo endpoint**. Therefore, a `200` response was not treated as proof of persistence.

### DELETE behaviour

`DELETE /api/users/2` returned `204 No Content` as expected from the observed behaviour.

An invalid ID such as `1122677aa` also returned `204 No Content`. This was recorded as a potential API design/behaviour issue because the response does not distinguish an existing resource from a non-existent one.

### Invalid GET

An invalid user ID returned `404`, but the observed response did not provide a useful error message. A consistent structured error response would improve diagnosability.

These findings are preserved in the regression tests instead of being hidden.

## 3. Project structure

```text
reqres_final_submission/
├── README.md
├── EXPLORATORY_REPORT.md
├── TEST_CASES_AND_FINDINGS.md
├── SECURITY_NOTES.md
├── requirements.txt
├── pytest.ini
├── .gitignore
│
├── src/
│   ├── __init__.py
│   └── api_client.py
│
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_legacy_demo_api.py
    └── test_collection_crud.py
```

## 4. Technology choice

| Technology | Purpose |
|---|---|
| Python 3 | Implementation language |
| pytest | Test framework and fixtures |
| requests | HTTP client |
| Git | Version control |

## 5. Prerequisites

- Python 3.9+ recommended
- A ReqRes API key for authenticated API access

The API key is **not stored in the repository**.

## 6. Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the API key:

```bash
export REQRES_API_KEY="YOUR_API_KEY"
```

Optional configuration:

```bash
export REQRES_BASE_URL="https://reqres.in"
export REQRES_COLLECTION="products"
```

## 7. Run the tests

Run everything:

```bash
pytest -v
```

Run only legacy/demo API tests:

```bash
pytest -v -m legacy
```

Run the persistent CRUD lifecycle:

```bash
pytest -v -m "crud and integration"
```

## 8. Automated coverage

### Legacy/demo API

- Get an existing user.
- Get a list of users.
- Validate pagination metadata.
- Validate required user fields.
- Get invalid user IDs.
- Successful login and token validation.
- Unknown-user login.
- Registration validation.
- PUT response validation and read-only metadata.
- DELETE of an existing user.
- DELETE using an invalid ID, preserving the exploratory finding.

### Persistent CRUD

The CRUD test demonstrates the full lifecycle:

```text
CREATE
  ↓
READ
  ↓
UPDATE
  ↓
READ AFTER UPDATE
  ↓
DELETE
  ↓
VERIFY DELETED
```

The record is created with unique test data and is deleted in a `finally` block so cleanup is attempted even when an assertion fails.

## 9. Design decisions

### API client abstraction

`src/api_client.py` wraps `requests.Session` and centralises:

- Base URL handling
- API-key configuration
- Common headers
- Request timeout
- HTTP methods

This keeps test cases readable and makes future changes to HTTP configuration easier.

### Environment-based configuration

The base URL, API key and collection are configurable through environment variables. Secrets are therefore kept out of source control.

### Explicit findings

Tests do not silently turn unexpected behaviour into assumptions. Where the exploratory test found unusual behaviour, the automation documents it and the report explains the risk.

### Cleanup

Persistent CRUD data is cleaned up in a `finally` block to minimise test-data leakage.

## 10. Limitations

The legacy `/api/users` PUT response must not be interpreted as evidence of persistent updates because the observed response identifies the endpoint as read-only demo behaviour.

The invalid DELETE behaviour is currently asserted because it was observed during exploration. If the API contract changes, this test should be changed to the contractually expected behaviour rather than preserving an implementation detail indefinitely.

The persistent CRUD test requires a working authenticated ReqRes project/collection. It is intentionally separate from the legacy endpoint tests.

## 11. What I would add for a production service

- OpenAPI contract/schema validation
- More boundary-value and malformed-payload tests
- Authentication and authorisation coverage
- CI/CD execution
- Contract testing
- Retry handling for appropriate transient failures
- HTML/JUnit test reporting
- Performance/load testing
- Environment-specific test data
- Monitoring and API health checks

## 12. Suggested team testing approach

I would combine:

1. **Bug bash** — testers, developers and product representatives explore the API against a shared checklist.
2. **Mobbing session** — one person drives the API tooling while the team proposes scenarios and edge cases.
3. **Test-case review** — agree expected behaviour and status codes before implementation.
4. **Automated regression** — promote stable, high-value scenarios into the pytest suite and run them in CI/CD.

## 13. Security

Never commit API keys, passwords or tokens. Use environment variables or a CI/CD secret store. See `SECURITY_NOTES.md` for the repository-specific guidance.

## 14. Run in GitHub Codespaces

This repository includes `.devcontainer/devcontainer.json`, so it can be opened as a reproducible Python development environment in GitHub Codespaces.

1. Push the repository to GitHub.
2. Open the repository on GitHub.
3. Select **Code → Codespaces → Create codespace on main**.
4. Wait for the environment to finish installing dependencies.
5. In the Codespaces terminal, configure the key:

```bash
export REQRES_API_KEY="YOUR_API_KEY"
```

6. Run:

```bash
pytest -v
```

## 15. GitHub Actions

The repository includes `.github/workflows/api-tests.yml`.

Add `REQRES_API_KEY` as a GitHub Actions repository secret, then every push and pull request will run the pytest suite.

GitHub: **Repository → Settings → Secrets and variables → Actions → New repository secret**.

Do not put the API key directly in the workflow file.

## 16. Run in Replit

Replit can import a GitHub repository or a ZIP archive. After importing, add `REQRES_API_KEY` as a Secret/environment variable and run:

```bash
pip install -r requirements.txt
pytest -v
```

## 17. Run locally on macOS/Linux

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd reqres_final_submission
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export REQRES_API_KEY="YOUR_API_KEY"
pytest -v
```
