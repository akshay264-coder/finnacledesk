# Requirement Verification Questions - Module 3a

## Question 1: How should the tool handle an employee who exists but has no claims?

A. Return an empty list `[]` **(Recommended)** - Consistent with test_an_unknown_employee_gets_no_claims and simplifies agent logic.  
B. Return an error message  
C. Return `null`  
D. Other (please describe)

**Why recommended:** The test file expects an empty list for E999 (unknown employee), so the same behavior for a valid employee with no claims is consistent.

[Answer]: A

---

## Question 2: Should the tool validate the CSV file exists before attempting to read it?

A. Yes, raise a clear error if the file is missing **(Recommended)** - Fails fast if data is unavailable.  
B. No, let Python's file open error propagate  
C. Return an empty list if file is missing  
D. Other (please describe)

**Why recommended:** Explicit errors help debug deployment and configuration issues.

[Answer]: A

---

## Question 3: What date format should the tool use in its response?

A. YYYY-MM-DD **(Recommended)** - Matches the task rules and is unambiguous.  
B. DD/MM/YYYY  
C. MM/DD/YYYY  
D. Other (please describe)

**Why recommended:** The rules explicitly state "dates as YYYY-MM-DD" and the test checks `claim["expense_date"] == "2026-12-07"`.

[Answer]: A

---

## Question 4: How should the tool log its activity?

A. Log the asker_id and the number of claims returned to stderr **(Recommended)** - Matches search_handbook pattern.  
B. Log nothing  
C. Log full claim details  
D. Other (please describe)

**Why recommended:** Consistent with existing tool's logging pattern, helps troubleshooting without exposing sensitive data.

[Answer]: A

---

## Assumptions

1. **CSV format is fixed:** The columns in `expense_claims.csv` match the test expectations (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on). No validation needed beyond reading the columns.

2. **CSV is well-formed:** No malformed rows, missing values, or encoding issues. Standard CSV parsing is sufficient.

3. **"Newest first" means by expense_date:** The tool sorts by the `expense_date` field in descending order. If two claims have the same date, their order relative to each other doesn't matter.

4. **Amount is in rupees and needs no conversion:** The CSV's `amount` column is already in rupees as an integer or float; return it as-is.

5. **All fields are required:** Every claim in the CSV has all eight fields. No special handling for missing fields.

6. **The tool runs in the project directory:** The CSV path is `data/expense_claims.csv` relative to the project root (where server.py runs).

7. **No caching:** Each call reads the CSV fresh. Performance is not a concern for this module.
