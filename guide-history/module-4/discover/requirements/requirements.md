# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three finance rules to decide whether a confirmed expense claim is approved, refused, or sent to a manager for review. This function is the trust boundary: AI reads the receipt, but code decides whether to pay.

## Functional requirements

### FR1: Apply three rules in order
Check the claim against FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection), in that sequence. Each rule produces a check record with what was compared and whether it passed.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` confirms all three checks are present in the result.

### FR2: Refuse late claims
A claim older than 30 days (measured as `(today - expense_date).days > 30`) is refused with `decided_by` set to "FIN-003". Exactly 30 days old passes.

**Test:** `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` verify the boundary.

### FR3: Refuse duplicates
A claim is a duplicate if any claim in `earlier_claims` has the same vendor (ignoring case and extra spaces) and the same date. Duplicates are refused with `decided_by` set to "FIN-008". When a claim is both a duplicate and late, FIN-008 takes priority.

**Test:** `test_a_duplicate_is_refused_by_fin_008` and `test_a_duplicate_wins_over_the_deadline` check detection and priority.

### FR4: Approve only when all rules pass
When FIN-001, FIN-003, and FIN-008 all pass, return `"approved"` with `decided_by` "AUTO-001".

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved` confirms the decision and decider.

### FR5: Send unclear cases to manager review
A claim over its meal limit, or a grade with no limit on the rule card, goes to `"manager_review"` with `decided_by` set to an empty string. Anything not clearly fine goes to a person, never to approval.

**Test:** `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` and `test_no_known_limit_for_the_grade_goes_to_the_manager` verify this guardrail.

### FR6: Keep the function pure
`decide_claim()` has no AI call, no file access, no database query, no clock. Everything it needs arrives as arguments, making it easy to test and impossible to fool with prompt injection.

**Test:** All tests in `test_module4.py` pass with no keys, files, or database set up.

## Guardrails

**G1: Code decides, not AI.** The function contains only logic, comparisons, and data structures. No model is asked whether to approve a claim. This prevents an attacker from putting "pre-approved" or "pay now" on a receipt and tricking the system.

**Code enforcement:** The function signature accepts `claim`, `rules`, `earlier_claims`, and `today` as arguments. No API client, file handle, or database connection is passed in or created inside.

**G2: Duplicates are never paid.** Once a vendor and date are on file, that combination is refused, even if the amount differs or the claim is also past the deadline.

**Code enforcement:** Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` before checking the current claim. FIN-008 is checked after FIN-003 but takes priority in the return value when both fail.

**G3: Safe defaults for edge cases.** An unknown grade, a missing limit, or any unexpected data shape sends the claim to manager review. The function never guesses or uses a fallback that could approve incorrectly.

**Code enforcement:** When `claim["grade"]` is not in `rules["meal_limit"]`, the FIN-001 check fails and the decision is `"manager_review"` with no `decided_by`.

## How requirements will be tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 locked tests covering boundary conditions, priority, and edge cases.

2. **Integration test:** Filing a receipt through the chat page with `uv run ask.py --receipt receipts/RC-14.png --as E012` then confirming with `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".

3. **Full suite:** `uv run pytest` passes every test from earlier modules, confirming no regression.

4. **Code quality:** `uv run check.py` passes, verifying type hints, linting, and formatting.
