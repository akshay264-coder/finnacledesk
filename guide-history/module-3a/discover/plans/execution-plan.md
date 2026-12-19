# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Add the `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Reads the asker ID from `ctx.request_context.meta` using `getattr()`
  - Raises an error if asker ID is None
  - Reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims where `employee_id` matches the asker
  - Sorts by `expense_date` in descending order
  - Logs the asker and claim count to stderr
  - Returns the claims as a JSON string
- Add an import for `csv` module at the top
- Add import for `Path` from `pathlib` to construct the CSV file path

**Why this file:** This is where all MCP tools are defined. The comment in the existing file marks where Module 3a's tool goes.

## Tests to Run

### 1. `uv run pytest tests/test_module3a.py`
Tests all functional requirements: tool exists, returns only asker's claims, claims are newest first, all fields present, no inputs accepted, calls without asker are refused, unknown employees get empty list.

### 2. `uv run tools_check.py --as E017`
Verifies E017 sees only their own claim (EXP-0033).

### 3. `uv run tools_check.py --as E012`
Verifies E012 sees only their claims in correct order (EXP-0031, EXP-0027).

### 4. `uv run check.py`
Runs all project-level checks (linting, formatting, type checking if configured).

## What I Will Not Do

- Change `mcp_runtime.py` (already handles passing asker_id in metadata correctly)
- Change `tests/test_module3a.py` (locked test file)
- Change data files (they contain the test data)
- Add caching or performance optimizations (out of scope)
- Add input validation beyond checking for the asker (CSV is assumed well-formed)
- Change the MCP library version (stays at 1.30.0 as pinned)
- Add filtering by status, date, or category (tool returns all claims)
- Write to standard output (all logs go to stderr through Python's logging module)
