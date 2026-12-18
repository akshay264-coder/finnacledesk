# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of the `call_gemini()` function (currently raises `NotImplementedError`).

**Changes:**
- Create a Gemini client with the API key from the environment
- Record start time before making the call
- Call `client.models.generate_content()` with the model name, message text, and system instruction config
- Extract the reply text and token counts from the response's `usage_metadata`
- Calculate total duration including any retries
- Return a dict with `reply`, `usage_metadata`, and `duration`
- Apply tenacity's `@retry` decorator with exponential backoff (3 attempts max)
- If all retries fail, catch the exception and raise `GeminiAPIError`

**Lines affected:** Approximately lines 32-37 (the function body between the docstring and the current `NotImplementedError`)

## Tests to Run

### 1. Module tests: `uv run pytest tests/test_module1.py`
Verify all existing tests pass:
- Answer text is returned correctly
- Real token counts come from response metadata
- Message and system instruction are sent to Gemini
- Duration is measured and returned
- Failures trigger retries
- Exactly 3 attempts are made before giving up

### 2. Live API test: `uv run ask.py "What is FinnacleDesk?" --as E012`
Verify real Gemini call works:
- Returns a reply
- Shows token counts (input, output, total all > 0)
- Completes without errors

### 3. Full setup check: `uv run check.py`
Verify entire system works:
- Environment settings are present
- Chat page loads
- Employees endpoint returns data
- Chat endpoint responds with reply, steps, and usage
- Gemini API answers
- LangSmith tracing is configured
- Handler function returns a reply

### 4. Chat page route test (manual via TestClient)
Test the actual route that the UI uses:
```python
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
response = client.post("/api/chat", json={
    "message": "Hello",
    "employee_id": "E012",
    "history": [],
    "image": None,
    "image_mime": None
})
assert response.status_code == 200
assert "reply" in response.json()
```

## What We Will NOT Do

- **Not changing** any other files: `main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`, or the locked test file `tests/test_module1.py`
- **Not modifying** the imports, `MODEL_NAME`, `GeminiAPIError` class, or `@traceable` decorator in `gemini_client.py`
- **Not adding** conversation history support (that's Module 3)
- **Not implementing** image handling (future module)
- **Not changing** library versions in `pyproject.toml`
- **Not adding** extra logging of the API key (security guardrail)

## Work Estimate
One unit of work: filling one function body with retry logic and response handling.
