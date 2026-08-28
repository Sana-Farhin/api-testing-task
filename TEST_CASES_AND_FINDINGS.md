# Test Cases and Findings

| ID | Area | Scenario | Expected / Observed | Result | Notes |
|---|---|---|---|---|---|
| TC-001 | GET | Get user 2 | 200 + user data | Pass | Required user fields present |
| TC-002 | GET | Get invalid user `2ohk` | 404 | Pass | No useful error body observed |
| TC-003 | GET | List users | 200 + pagination + user records | Pass | Pagination metadata validated |
| TC-004 | LOGIN | Valid fixture credentials | 200 + token | Pass | Token returned |
| TC-005 | LOGIN | Unknown user | 400 + `user not found` | Pass | Useful error message |
| TC-006 | REGISTER | Undefined user | 400 + validation error | Pass | Error explains only defined users succeed |
| TC-007 | PUT | Update user 2 | 200 + submitted values | Pass with limitation | `_meta` identifies read-only demo endpoint |
| TC-008 | DELETE | Delete user 2 | 204 + empty body | Pass | No response body |
| TC-009 | DELETE | Delete invalid ID `1122677aa` | 204 + empty body observed | Pass / Finding | Potentially ambiguous API behaviour |
| TC-010 | CRUD | Persistent collection lifecycle | Create/read/update/delete and verify | Automated | Requires API key |

## Potential issues / recommendations

### BUG-001 — DELETE invalid resource returns success status

**Severity:** Medium

**Description:** DELETE returned `204 No Content` for an invalid/faulty ID as well as for a valid user.

**Impact:** Consumers cannot distinguish a successful deletion from deletion of a resource that did not exist.

**Recommendation:** Either return `404` for a missing resource or explicitly document idempotent DELETE semantics.

### IMP-001 — Invalid GET response lacks useful error information

**Severity:** Low/Medium

**Description:** Invalid GET returned `404` without a useful error message.

**Recommendation:** Standardise an error response such as:

```json
{
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User 2ohk was not found"
  }
}
```

### IMP-002 — Legacy PUT response can be mistaken for persistence

**Severity:** Medium

**Description:** PUT returned `200` and updated-looking data but also explicitly identified itself as a read-only demo endpoint.

**Recommendation:** Use the persistent collections API for CRUD tests and verify the update using a subsequent GET.
