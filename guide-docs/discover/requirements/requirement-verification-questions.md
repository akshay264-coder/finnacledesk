# Module 4: Requirements Verification Questions

## Question 1: Order of rule checks
When a claim fails more than one rule, which one decides?

**Options:**
- A. FIN-008 (duplicate) takes priority over FIN-003 (deadline), because a duplicate is never paid even if it's also late
- B. FIN-003 (deadline) takes priority over FIN-008, because we check deadlines first
- C. Any failed rule can be the decider, whichever is found first
- D. Other (please describe)

**Recommended:** A. FIN-008 takes priority, because the test `test_a_duplicate_wins_over_the_deadline` shows a claim that is both a duplicate and late is refused by FIN-008, not FIN-003.

**Reason:** This matches how duplicates work in finance systems: once a bill was paid, it cannot be paid again, even if someone claims it late.

**[Answer]:** A

---

## Question 2: Grade not on the rule card
The employee's grade is an empty string or a value not in the meal_limit dictionary (for example "4" or "Manager").

**Options:**
- A. Send to manager_review with no decided_by, because we have no limit to approve against
- B. Refuse the claim with decided_by FIN-001
- C. Use a default limit such as the Grade 1 limit
- D. Other (please describe)

**Recommended:** A. Send to manager_review, because "anything not clearly fine goes to a person, never to approval."

**Reason:** A missing or unknown grade is not clearly fine. The manager can look up the right limit.

**[Answer]:** A

---

## Question 3: Expense date format
The claim's expense_date arrives as a string "YYYY-MM-DD". The function's docstring says "compare dates as dates, never as text."

**Options:**
- A. Parse it with `date.fromisoformat(claim["expense_date"])`
- B. Parse it with `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- C. Leave it as a string; the docstring is about earlier_claims only
- D. Other (please describe)

**Recommended:** A. Parse with `date.fromisoformat()`, which is built for ISO format and simpler than strptime.

**Reason:** The function's signature says `today: date`, so the comparison must be between date objects. Python's `date.fromisoformat()` is the standard way to parse ISO dates.

**[Answer]:** A

---

## Question 4: Vendor name normalization
The duplicate check compares vendors "ignoring capitals and extra spaces." Should "Café Aroma" match "Cafe Aroma" (with and without the accent)?

**Options:**
- A. No, only ASCII case and spaces: `.lower()` and collapse spaces with `" ".join(vendor.split())`
- B. Yes, normalize accents with `unicodedata.normalize()` to match café/cafe
- C. Yes, but only common substitutions like removing punctuation
- D. Other (please describe)

**Recommended:** A. Only ASCII case and spaces, because the tests use "CAFE AROMA" and "Cafe  Aroma" with no accents, and the requirement says "capitals and extra spaces" with no mention of accents or punctuation.

**Reason:** Keep it simple to what the requirement states. If accents matter later, the rule can be extended.

**[Answer]:** A

---

## Question 5: Checks list content
Each check in the returned list must have `{"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}`. What level of detail for "checked"?

**Options:**
- A. Human-readable with values: "₹2,600 against the grade 3 limit of ₹2,500"
- B. Variable names only: "amount against meal_limit[grade]"
- C. Brief fact: "Amount is ₹2,600"
- D. Other (please describe)

**Recommended:** A. Human-readable with both values, because the test `test_each_check_says_what_was_compared` and the existing code in `claim_decision.py` show checks with full comparisons like "₹1,200 against the limit of ₹2,000".

**Reason:** This lets a person reading the checks see why a decision was made, without looking up the limits.

**[Answer]:** A

---

## Question 6: When all three rules pass
The docstring says return `"approved"` with `decided_by "AUTO-001"` when all three rules pass. Is this correct?

**Options:**
- A. Yes, `decide_claim()` returns decided_by "AUTO-001" when all three rules pass
- B. No, `decide_claim()` returns decided_by "" or omits it; `claim_decision.decide()` adds AUTO-001 later
- C. Return decided_by "FIN-001" (the last rule that passed)
- D. Other (please describe)

**Recommended:** A. Return "AUTO-001", because the test `test_a_claim_that_passes_all_three_rules_is_approved` checks that `decided_by` is "AUTO-001" when all rules pass.

**Reason:** The three finance rules (FIN-001, FIN-003, FIN-008) are the conditions for automatic approval, so AUTO-001 is the decider when they all pass.

**[Answer]:** A

---

## Assumptions

1. **Date comparison:** The age of a claim is `(today - expense_date).days`, and "30 days passes, 31 fails" means `days <= 30` passes.

2. **Exact amount match:** "Exactly at the meal limit passes" means `amount <= limit`, not `amount < limit`.

3. **Duplicate definition:** A duplicate is any earlier claim with the same normalized vendor and the same date, regardless of amount or other fields.

4. **earlier_claims format:** Each entry in `earlier_claims` has at least `{"vendor": "...", "expense_date": "..."}`, as shown in the tests.

5. **Return shape:** Always return all three keys: `{"decision": str, "decided_by": str, "checks": list}`. The `decided_by` is an empty string when the decision is manager_review.

6. **Check order:** Checks are listed in rule order: FIN-001, FIN-003, FIN-008, as shown in the test.
