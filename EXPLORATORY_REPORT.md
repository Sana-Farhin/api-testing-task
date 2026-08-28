# Part 1 — Exploratory API Testing Report

## Executive summary

I explored the ReqRes REST API from a tester's perspective and used the results to drive the automated test suite in this repository.

The API is useful for practicing REST testing because it exposes common HTTP methods and structured JSON responses. The main testing lesson from the exploration was that **a successful HTTP status alone does not prove the behaviour a consumer expects**. In particular, the legacy user endpoints include demo behaviour that should not be confused with persistent CRUD.

The two most notable observations were:

1. `PUT /api/users/2` returned `200`, but the response explicitly identified the endpoint as a read-only demo endpoint.
2. `DELETE` returned `204 No Content` for both a valid user ID and the invalid ID `1122677aa`.

## 1. API quality evaluation

### Strengths

- Familiar REST-style HTTP methods.
- JSON request and response bodies.
- Simple endpoints that are easy to explore.
- Useful status codes for several success and failure scenarios.
- Authentication examples allow positive and negative login testing.
- The API is suitable for learning exploratory and automated API testing.

### Risks / areas for improvement

- Legacy/demo behaviour can look like persistent CRUD if only status codes are asserted.
- Invalid GET behaviour did not provide a useful error message in the observed response.
- Invalid DELETE returned the same `204` response as valid deletion, making the result ambiguous.
- Error responses would benefit from a consistent schema across endpoints.
- Persistent CRUD should be verified using a create/read/update/read/delete lifecycle rather than assuming that an update response was persisted.

## 2. What was tested

### GET — existing user

**Request:** `GET /api/users/2`

**Observed:** `200` with user data.

The response included user fields such as `id`, `email`, `first_name`, `last_name` and `avatar`.

### GET — invalid user

**Request:** `GET /api/users/2ohk`

**Observed:** `404`.

The response did not contain a useful error message. This was recorded as an improvement opportunity rather than assuming that an empty error response is ideal.

### GET — user list

**Request:** `GET /api/users`

Pagination information and user records were checked, including `page`, `per_page`, `total`, `total_pages` and the expected user fields.

### POST — login

A known fixture user was used for a successful login.

**Observed:** `200` and a token.

An unknown/invalid user was also tested.

**Observed:** `400` with `user not found`.

### POST — registration

An undefined user was tested.

**Observed:** `400` with an error explaining that only defined users succeed registration.

### PUT — update

**Request:** `PUT /api/users/2` with `name` and `job` values.

**Observed:** `200`; submitted values and `updatedAt` were returned.

The response metadata also identified the endpoint as a read-only demo endpoint. Therefore, the test validates the observed response but does **not** claim that the change persisted.

### DELETE — existing user

**Request:** `DELETE /api/users/2`

**Observed:** `204 No Content` with an empty response body.

### DELETE — invalid user

**Request:** `DELETE /api/users/1122677aa`

**Observed:** `204 No Content` with an empty response body.

This was recorded as a potential API behaviour/design issue.

## 3. How the testing was performed

The API was explored using the API documentation/playground and HTTP requests. For each scenario I looked at:

- HTTP method
- Endpoint
- Request headers
- Request payload
- HTTP status code
- Response body
- Response metadata
- Response timing
- Behaviour with invalid input

The exploratory workflow was:

1. Start with a valid request.
2. Confirm the basic response structure.
3. Check important fields and status codes.
4. Change one input at a time.
5. Exercise invalid IDs and invalid credentials.
6. Compare positive and negative responses.
7. Record unexpected or ambiguous behaviour.
8. Convert stable scenarios into automated tests.

## 4. Findings

### BUG-001 — DELETE invalid resource returns 204

**Severity:** Medium

**Observed:** A valid user deletion and an invalid user ID both returned `204 No Content`.

**Impact:** A consumer cannot tell from the response whether the resource existed and was deleted.

**Recommendation:** If the intended contract requires resource existence, return `404` for a missing resource. If idempotent DELETE semantics are intentional, document that behaviour explicitly.

### IMP-001 — Invalid GET lacks useful error information

**Severity:** Low/Medium

**Observed:** Invalid GET returned `404` without a useful error message.

**Impact:** Troubleshooting is harder for API consumers.

**Recommendation:** Use a consistent machine-readable error structure, for example an error code plus human-readable message.

### IMP-002 — PUT success response can be mistaken for persistent update

**Severity:** Medium

**Observed:** PUT returned `200` and updated-looking values while the response metadata identified the endpoint as read-only demo behaviour.

**Impact:** A status-code-only test could incorrectly report that persistence works.

**Recommendation:** Use a persistent collection for CRUD testing and verify an update with a subsequent GET.

## 5. How development and testing could be improved

### API contract

Define an OpenAPI contract covering endpoints, request schemas, response schemas, required fields, status codes and error responses.

### Automated regression

Run the API test suite in CI/CD for every relevant change.

### Negative testing

Expand coverage for invalid IDs, missing fields, incorrect data types, malformed JSON, boundary values, invalid credentials and unsupported methods.

### Contract/schema validation

Validate response schemas instead of relying only on status codes and a few fields.

### Test-data isolation

Create unique data for mutable tests and clean it up after execution. Use a dedicated test collection/environment in CI.

### Observability

For a production service, monitor availability, latency, error rates, status-code distribution and dependency failures. Logs should help diagnose failures without exposing secrets.

## 6. Team testing approach

### Bug bash

Run a time-boxed API bug bash involving testers, developers and product/BA representatives. Suggested focus areas:

- CRUD
- Validation
- Authentication
- Error handling
- Pagination
- Boundary cases
- Performance

### Mobbing session

Use one shared environment with one person driving the requests while the team proposes scenarios. This helps expose assumptions quickly.

### Test-case review

Review expected status codes and response contracts with developers before automation.

### Automated regression

Convert stable, high-value scenarios into pytest tests and run them in CI/CD.

## 7. Automation strategy

The automation deliberately separates **legacy/demo observations** from **persistent CRUD**:

```text
Legacy/demo endpoints
        |
        +--> Regression tests for observed behaviour

Persistent collection
        |
        +--> CREATE
        +--> READ
        +--> UPDATE
        +--> READ after UPDATE
        +--> DELETE
        +--> Verify deleted
```

This keeps the automated suite honest: it does not claim that a demo response proves persistence.
