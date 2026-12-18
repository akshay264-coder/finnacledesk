# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on failures
When Gemini returns an error (like "503 The model is overloaded"), how should we retry?

**A.** Retry immediately 3 times, no waiting between attempts  
**B.** Retry with exponential backoff: wait 1s, then 2s, then 4s (recommended)  
**C.** Retry with fixed 2-second waits between attempts  
**D.** Other (please describe)

**Recommended: B** — Exponential backoff is standard practice; it gives overloaded services time to recover without hammering them.

[Answer]: B

---

## Question 2: What counts as a "failure" that should be retried?
Which errors should trigger a retry?

**A.** Any exception from the Gemini client  
**B.** Only network errors and 5xx server errors (recommended)  
**C.** Network errors, 5xx errors, and rate limit errors (429)  
**D.** Other (please describe)

**Recommended: B** — 5xx errors (like 503) are temporary; retrying makes sense. 4xx errors (like invalid API key) won't fix themselves, so we shouldn't retry those.

[Answer]: B

---

## Question 3: Empty response handling
If Gemini returns a response but with no text (empty string), what should happen?

**A.** Raise GeminiAPIError  
**B.** Return empty string as the reply (recommended)  
**C.** Return a default message like "No response available"  
**D.** Other (please describe)

**Recommended: B** — The call succeeded; return what we got. The handler can decide how to present it.

[Answer]: B

---

## Question 4: Duration measurement
What should the "duration" field measure?

**A.** Only the time of the successful call  
**B.** Total time including all retries and waits (recommended)  
**C.** Average time per attempt  
**D.** Other (please describe)

**Recommended: B** — This shows the user's actual wait time, including any retry delays.

[Answer]: B

---

## Question 5: Token count field names
The Gemini response has `prompt_token_count`, `candidates_token_count`, `total_token_count`. What should we call them in our returned dict?

**A.** Keep the same names (`prompt_token_count`, etc.)  
**B.** Use `input_tokens`, `output_tokens`, `total_tokens` (recommended)  
**C.** Use `in`, `out`, `total`  
**D.** Other (please describe)

**Recommended: B** — The tests and handler already expect these names.

[Answer]: B

---

## Question 6: API key validation
Should `call_gemini()` check that the API key exists before calling Gemini?

**A.** Yes, raise GeminiAPIError immediately if missing  
**B.** No, let the Gemini client raise its own error (recommended)  
**C.** Check and log a warning but proceed anyway  
**D.** Other (please describe)

**Recommended: B** — The client's error message will be clearer than ours, and we avoid duplicate checking.

[Answer]: B
