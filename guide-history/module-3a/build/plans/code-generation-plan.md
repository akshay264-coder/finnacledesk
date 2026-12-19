# Code Generation Plan - Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports

**Why:** Need `csv.DictReader` to read the CSV file, and `Path` to construct the file path relative to the project root.

### Step 2: Create the input model
- [x] After `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with no fields and a docstring "The checked input of get_my_expense_claims (empty: no inputs accepted)."

**Why:** Pydantic validates the tool's inputs against this model. An empty model means the tool accepts no parameters, so the AI model has no way to name an employee.

### Step 3: Write the tool function
- [x] Add the `@mcp.tool()` decorator
- [x] Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool returns (the asker's expense claims as JSON)
  - That it takes no input
  - Each field in the response: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on
  - That claims are sorted newest first by expense_date

**Why:** The docstring is the AI model's only guide to when and how to use this tool. It must be complete and precise.

### Step 4: Read and validate the asker
- [x] Get asker_id: `asker_id = asker_id_from(ctx)`
- [x] Check if None: `if asker_id is None: raise ValueError("No asker_id in request metadata. Cannot retrieve claims without knowing who is asking.")`

**Why:** Security guardrail G2. The tool must fail immediately if the desk didn't set who is asking.

### Step 5: Validate the input (empty check)
- [x] Add: `checked = GetMyExpenseClaimsInput()`

**Why:** Explicit validation step matching the pattern of `search_handbook`. Shows that input was checked even though there are no fields.

### Step 6: Read and filter the CSV
- [x] Construct path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Check file exists: `if not claims_file.exists(): raise FileNotFoundError(f"Expense claims file not found: {claims_file}")`
- [x] Open and read with `csv.DictReader`
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

**Why:** Read from the project's data folder. Fail fast if file is missing (answer to Question 2). Filter to only the asker's claims (FR1, guardrail G1).

### Step 7: Sort claims newest first
- [x] Sort the list by `expense_date` in descending order using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** FR1 requires newest first. Sorting by the date string works because YYYY-MM-DD format sorts correctly as text.

### Step 8: Log the result
- [x] Add: `logger.info("get_my_expense_claims called by %s, returning %d claims", asker_id, len(claims))`

**Why:** Matches the logging pattern of `search_handbook`. Logs only asker and count, not sensitive claim details (guardrail G3).

### Step 9: Return as JSON
- [x] Return: `json.dumps(claims, ensure_ascii=False)`

**Why:** MCP tools return strings. The `ensure_ascii=False` matches the existing tool's pattern and handles international vendor names correctly.

### Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 is listed
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass

**Why:** Success criteria. Must show real output for each test.
