# Code Generation Plan - Module 1

## File: `gemini_client.py`

### Step 1: Add retry decorator to call_gemini()
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` decorator above the `@traceable` line
- [x] This makes the function retry exceptions up to 3 times with exponential backoff: 1s, 2s, 4s waits (per Q1 answer B)

### Step 2: Measure total duration including retries
- [x] Record start time using `time.time()` at the very beginning of the function
- [x] This will measure the total time including all retries and waits (per Q4 answer B)

### Step 3: Create Gemini client and make the call
- [x] Create client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Let the client raise its own error if the API key is missing (per Q6 answer B — no manual validation)

### Step 4: Extract reply text from response
- [x] Get text from response: `reply_text = getattr(response, "text", "")`
- [x] Return empty string if Gemini returns no text (per Q3 answer B — don't raise error)

### Step 5: Extract token counts from response
- [x] Get usage metadata: `usage = response.usage_metadata`
- [x] Extract counts: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to expected field names: `input_tokens`, `output_tokens`, `total_tokens` (per Q5 answer B)

### Step 6: Calculate duration
- [x] Record end time: `end_time = time.time()`
- [x] Calculate duration: `duration = end_time - start_time`

### Step 7: Return the result dict
- [x] Return dict with three keys:
  - `reply`: the extracted text
  - `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `duration`: the calculated duration in seconds

### Step 8: Handle retry exhaustion
- [x] The retry decorator will automatically retry exceptions
- [x] After 3 failed attempts, tenacity raises the last exception
- [x] Wrap the entire function logic in try-except to catch this and raise `GeminiAPIError` with a descriptive message

### Step 9: Verification checks before marking complete
- [x] The `@traceable` decorator line remains unchanged
- [x] The function signature and docstring are unchanged
- [x] No logging or printing of the API key
- [x] All imports already exist at the top of the file (tenacity, genai, types, time, os)
