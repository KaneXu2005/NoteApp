# Class 8 — NotesApp Grade API Authorization

**Student:** Xu Jiexiang · 2023901702

## Finding and fix

The individual grade endpoint authenticated the caller but did not check whether a
student owned the requested grade. This could expose another student's grade and
comment.

The endpoint now checks the authenticated student against the grade's owner before
returning it. It returns HTTP 404 when a student is outside that scope, matching the
response for a missing grade and avoiding disclosure of record existence. Teacher
access to the grade follows the existing role policy.

## Recorded local verification

| Scenario | Expected and observed result |
| --- | --- |
| Student views their own grade | HTTP 200 |
| Student requests a grade outside their scope | HTTP 404 |
| Teacher views a grade permitted by their role | HTTP 200 |
| Administrator views a grade permitted by their role | HTTP 200 |

Implementation commit: `e257c42`.
