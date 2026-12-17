
# Day 4 Test Results

## Environment
- Python version: 3.14.3
- FastAPI version: 0.165.0
- OpenAI SDK version: 3.69.1
- Test date: 17 December 2026

## Manual API Tests

| ID | Scenario | Expected | Actual | Result |
|---|---|---|---|---|
| TC01 | Normal receipt | 6500, valid |  [HTTP Response](images/day4-tc01.png) | Pass |
| TC02 | Alternative format | 2900, valid | [HTTP Response](images/day4-tc02.png) | Pass |
| TC03 | Total mismatch | 2000, review_required | [HTTP Response](images/day4-tc03.png) | Pass |
| TC04 | Day 2 cash load | 2500, HTTP 200 | [HTTP Response](images/day4-tc04.png) | Pass |
| TC05 | Invalid denomination | HTTP 422 | [HTTP Response](images/day4-tc05.png) | Pass |

## Automated Tests

Command:
`python -m pytest backend/tests -v`

- Collected: 22
- Passed: 22
- Failed: 0
- Skipped: 0

[Result](images/day4-automated_test.png)
