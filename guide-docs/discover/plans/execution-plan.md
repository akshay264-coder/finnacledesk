# Module 4: Execution Plan

## Files to change

### claim_rules.py
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules. This is the only file that changes.

## Implementation order

1. **Parse and normalize inputs** — Convert `claim["expense_date"]` from string to `date` object using `date.fromisoformat()`. Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` where normalized_vendor is `" ".join(vendor.lower().split())`.

2. **Check FIN-001: Meal limit** — Look up the employee's grade in `rules["meal_limit"]`. If the grade is not in the dictionary, mark the check as failed (goes to manager review). If the grade exists, compare `claim["amount"]` to the limit. Pass if `amount <= limit`.

3. **Check FIN-003: Deadline** — Calculate age as `(today - expense_date).days`. Pass if `age <= rules["max_age_days"]` (30 days passes, 31 fails).

4. **Check FIN-008: Duplicate** — Normalize the claim's vendor the same way as step 1. Check if `(normalized_vendor, expense_date)` is in the set built in step 1. Pass if not in the set (not a duplicate).

5. **Decide the outcome** — If FIN-008 failed (duplicate), return `"refused"` with `decided_by` "FIN-008". Else if FIN-003 failed (late), return `"refused"` with `decided_by` "FIN-003". Else if FIN-001 failed (over limit or unknown grade), return `"manager_review"` with `decided_by` "". Else all three passed, return `"approved"` with `decided_by` "AUTO-001".

6. **Build check records** — Each check includes `rule_id`, `name`, `checked` (what was compared, with values), and `passed` (boolean). Format amounts as rupees with commas.

## Tests to run

1. `uv run pytest tests/test_module4.py` — All 11 locked tests must pass.
2. `uv run pytest` — All tests from earlier modules must still pass.
3. `uv run check.py` — Code quality checks must pass.
4. Integration test through the chat page with RC-14.png.

## What will not be done

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other given files.
- No additional features beyond the three rules: FIN-001, FIN-003, FIN-008.
- No extra validation of claim fields (amount is a number, vendor is not empty, etc.) — the tests show these are already valid.
