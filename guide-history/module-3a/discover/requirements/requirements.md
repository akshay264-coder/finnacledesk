# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, newest first. This is the desk's first tool for private data. The tool will be called by an AI agent (built in Module 3b), but for now it's tested directly through the MCP runtime.

## Functional Requirements

### FR1: Return only the asker's claims
The tool reads `data/expense_claims.csv` and returns all claims where `employee_id` matches the asker, sorted by `expense_date` in descending order (newest first). If the employee has no claims, return an empty list `[]`.

**Test:** `uv run tools_check.py --as E017` returns only EXP-0033. `uv run tools_check.py --as E012` returns EXP-0031 and EXP-0027 in that order.

### FR2: Return claims as JSON with all fields
Each claim is a JSON object with eight fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format. Amounts are in rupees (integers or floats as they appear in the CSV).

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields are present and `expense_date` is "2026-12-07" for EXP-0033.

### FR3: Accept no inputs
The tool has zero input parameters, enforced by a Pydantic model with no fields. The AI model cannot name an employee; it can only call the tool with empty arguments `{}`.

**Test:** `test_the_tool_takes_no_inputs` checks the tool's `inputSchema` has no properties.

### FR4: Read the asker from request metadata
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. The desk sets this in every MCP request's `_meta`. If `asker_id` is missing or None, the tool raises an error that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without `_meta` and expects `result.isError` to be true with "asker" in the error message.

## Guardrails

### G1: The model cannot choose whose claims to retrieve
**What must never happen:** The tool must have no way for the AI model to specify an employee ID, even indirectly. If the tool accepted an `employee_id` parameter, a confused or adversarial prompt could trick the model into asking for someone else's claims.

**How code enforces it:** The tool's Pydantic input model accepts zero fields. The MCP library validates this before the tool runs. The tool reads the asker from `ctx.request_context.meta.asker_id`, which the desk sets based on session authentication, not from anything the model writes.

**Test:** `test_the_tool_takes_no_inputs` confirms the tool's schema has no input properties.

### G2: A call with no asker fails immediately
**What must never happen:** If the desk fails to set `asker_id` in the request metadata, the tool must not return all claims or guess an employee ID.

**How code enforces it:** The tool checks `asker_id` is not None. If it is None, the tool raises an error before reading the CSV.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool with no `_meta` and expects an error.

### G3: Logs contain no sensitive data
**What must never happen:** Expense claims are private. The tool must not log claim details (amounts, vendors, categories) to standard output or error.

**How code enforces it:** The tool logs only the asker's ID and the count of claims returned, following the pattern of `search_handbook`. All logs go to standard error (using Python's `logging` module), never to standard output, because the MCP server uses stdout for the protocol.

**Test:** Manual review during code generation. The tool's logging statement is checked to log only `asker_id` and count.

## Out of Scope

- Filtering claims by status, date range, or category (the tool returns all of the asker's claims)
- Pagination or limits (the desk has few employees; no employee has hundreds of claims)
- Validating the CSV file's schema or handling malformed rows
- Caching claims between calls
