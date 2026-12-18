# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can send employee messages to Gemini and return reliable answers with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini with message and system instruction
`call_gemini()` must use the Google Generative AI client to send the user's message text and the system instruction to the `gemini-3.5-flash-lite` model. The client is created with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`, and the call uses `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** Test `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return answer text with real token counts
The function must return a dict with three keys:
- `reply`: the answer text from Gemini (or empty string `""` if Gemini returns no text)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens`, read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total seconds the call took, including any retries and waits (measured as a float or int)

The token counts must come from Gemini's response metadata; they must never be estimated or invented, because LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_answer` checks the reply text; `test_it_returns_the_real_token_counts` verifies the token counts match the response metadata; `test_it_reports_how_long_the_call_took` checks duration is a number >= 0.

### FR3: Retry on failure with exponential backoff
If the Gemini call fails (network error, 5xx server error), the function must retry automatically. It tries at most 3 times in total, waiting between attempts with exponential backoff: 1 second after the first failure, 2 seconds after the second, up to 4 seconds maximum. After 3 failed attempts, it raises `GeminiAPIError` with a short message describing the problem.

**Test:** `test_a_failure_is_retried` checks that one failure is retried and the second attempt succeeds; `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising `GeminiAPIError`.

## Guardrails

### G1: API key security
The API key is read from the environment variable `GEMINI_API_KEY` only, and must never be printed to logs, written to any file, or included in error messages. The code uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client; it does not validate or handle the key itself.

**Enforcement:** No logging or string formatting of the key. The final key check at Finish stage scans staged files to ensure no key was accidentally committed.

### G2: Preserve tracing metadata
The `@traceable` decorator line above `call_gemini()` must remain unchanged. It tells LangSmith to record each call as an AI step with model name, token counts, and cost. The returned `usage_metadata` dict provides the counts that LangSmith reads.

**Enforcement:** Code review during Code Generation Plan checks the decorator is untouched. The tests confirm token counts are present in the return value.

### G3: Use specified library versions
The versions in `pyproject.toml` must be used as given: `google-genai`, `tenacity`, `langsmith`, and others. These versions are tested and known to work together.

**Enforcement:** No changes to `pyproject.toml` dependencies. If a version seems wrong, check the package index (PyPI) rather than relying on memory.

## Summary
This module implements the one missing piece of FinnacleDesk: the function that actually talks to Gemini. When complete, employees will get reliable answers with accurate token usage shown in the chat page, and the desk will gracefully handle temporary Gemini outages.
