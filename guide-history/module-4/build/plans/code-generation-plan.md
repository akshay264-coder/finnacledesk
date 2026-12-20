# Module 4: Code Generation Plan

## Steps

- [x] **Step 1:** Parse the claim's expense_date from string to date object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 2:** Build a set of (normalized_vendor, date) pairs from earlier_claims. For each earlier claim, normalize vendor as `" ".join(earlier["vendor"].lower().split())` and parse date with `date.fromisoformat(earlier["expense_date"])`.

- [x] **Step 3:** Check FIN-001 (meal limit). Look up `claim["grade"]` in `rules["meal_limit"]`. If not found, the check fails. If found, check if `claim["amount"] <= limit`. Build the check record with rule_id "FIN-001", name "Meal limit for grade", checked showing the amount and limit with ₹ symbol, and passed boolean.

- [x] **Step 4:** Check FIN-003 (deadline). Calculate age as `(today - expense_date).days`. Check if `age <= rules["max_age_days"]`. Build the check record with rule_id "FIN-003", name "Submitted within deadline", checked showing the age and max_age_days, and passed boolean.

- [x] **Step 5:** Check FIN-008 (duplicate). Normalize the claim's vendor the same way as step 2. Check if `(normalized_vendor, expense_date)` is in the set from step 2. The check passes if it's NOT in the set. Build the check record with rule_id "FIN-008", name "Not a duplicate", checked describing what was compared, and passed boolean.

- [x] **Step 6:** Decide the outcome based on which checks passed. Priority: if FIN-008 failed, return `{"decision": "refused", "decided_by": "FIN-008", "checks": [all three checks]}`. Else if FIN-003 failed, return `{"decision": "refused", "decided_by": "FIN-003", "checks": [all three checks]}`. Else if FIN-001 failed, return `{"decision": "manager_review", "decided_by": "", "checks": [all three checks]}`. Else all passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [all three checks]}`.

- [x] **Step 10:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)" appears.

- [ ] **Step 9:** Run `uv run check.py` to verify code quality.

- [ ] **Step 10:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)" appears.
