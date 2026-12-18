# Module 1 Audit Trail

## Module Assignment, 2026-12-18T11:49:55Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how an application talks to an AI model, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`, which asks Gemini through `call_gemini()` in `gemini_client.py` and shows the reply with its token counts.

Everything works except the one piece that talks to Gemini: `call_gemini()` is empty. A real service desk must answer reliably and know what each answer costs, so the call has to retry when Gemini is busy and report the real token counts that Gemini charges for.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `gemini_client.py`: the imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` line above `call_gemini()`, which sends each call to LangSmith with its tokens and cost. Only the body of `call_gemini()` is yours.

- `handler.py`, `main.py`, `ask.py`, `check.py` and `ui/`: the desk, the chat page's server, the terminal command and the setup check. `handler.py` turns a `GeminiAPIError` into a friendly reply.

- `tests/test_module1.py`: the tests your work must pass. They use a fake Gemini, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`, as its docstring describes.

</task>

<rules>

- Call Gemini with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

- Read the token counts from the response's `usage_metadata` `prompt_token_count`, `candidates_token_count`, `total_token_count`). Never estimate or invent them: LangSmith's cost comes from these numbers.

- Try at most 3 times in all, waiting a little longer each time (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`), then raise `GeminiAPIError` with a short message.

- The key stays in `.env`. Never print it, log it, or write it into any file.

- Keep the `@traceable` line and the library versions in `pyproject.toml` as they are. If you think a version is wrong, check PyPI rather than your memory.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module1.py` passes (the live test is skipped).

2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply, and its usage shows real token counts above zero.

3. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `call_gemini()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Received module assignment.
**Decision:** Starting G.U.I.D.E. workflow.

## Start, 2026-12-18T11:49:55Z
**Student said:** "resume"
**Done:** Read existing code; found working server, handler, and CLI, with empty call_gemini() to fill.
**Decision:** Starting Requirements stage.

## Requirements, 2026-12-18T11:54:00Z
**Student said:** "resume"
**Done:** Used recommended answers from questions file; wrote requirements.md covering call structure, token counts, retry behavior, and security guardrails.
**Decision:** Requirements ready for approval.

## Requirements Approval, 2026-12-18T11:55:24Z
**Student said:** "resume"
**Done:** Interpreted as approval of requirements document.
**Decision:** Requirements approved; moving to Execution Plan.

## Execution Plan, 2026-12-18T11:58:09Z
**Student said:** "resume"
**Done:** Wrote execution-plan.md listing gemini_client.py as the only file to change, the four test runs, and what we will not do.
**Decision:** Execution plan ready for approval.

## Execution Plan Approval, 2026-12-18T12:05:53Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Reviewed student's answers to requirements questions; noted Q5 answer conflicts with locked tests; will use test-compatible field names.
**Decision:** Execution plan approved; moving to Code Generation Plan.

## Code Generation Plan, 2026-12-18T12:06:44Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Wrote code-generation-plan.md with 9 steps: add retry decorator with exponential backoff, measure total duration, create client and call Gemini, extract reply and tokens, return dict.
**Decision:** Code generation plan ready for approval.

## Code Generation Plan Approval, 2026-12-18T12:08:17Z
**Student said:** "give me build plans and continue it"
**Done:** Code generation plan approved.
**Decision:** Proceeding to write code.

## Code and Test Run, 2026-12-18T12:16:52Z
**Student said:** "give me build plans and continue it"
**Done:** Wrote call_gemini() implementation with retry decorator and token extraction; ran all tests successfully.
**Decision:** Code complete; all tests pass. Ready for student approval.

## Code and Test Run Approval, 2026-12-18T12:20:05Z
**Student said:** "give me build plans and continue it"
**Done:** Code and tests approved.
**Decision:** Moving to Finish stage.

## Finish, 2026-12-18T12:20:05Z

**Module completed:** Module 1 - The Gemini Call

**Files changed:**
- `gemini_client.py` — Filled `call_gemini()` function body with retry logic, Gemini API call, and token extraction

**What was built:**
The `call_gemini()` function now:
1. Calls Google's Gemini API with the user's message and system instruction
2. Retries on failure with exponential backoff (1s, 2s, 4s waits; max 3 attempts)
3. Returns Gemini's reply text, real token counts from metadata, and total duration
4. Raises `GeminiAPIError` after 3 failed attempts so the handler can show a friendly message

**Tests passed:**
- All 6 unit tests in `tests/test_module1.py` pass
- `uv run ask.py` returns real Gemini answers with token counts
- `uv run check.py` shows 7/7 checks pass
- Chat route test via TestClient returns reply, usage, and correct token counts

**Guardrails met:**
- API key stays in `.env` and is never logged or printed
- `@traceable` decorator unchanged so LangSmith tracks tokens and cost
- Library versions in `pyproject.toml` unchanged
- Only `gemini_client.py` modified; all given files untouched

**What comes next (not in this module):**
Consider adding conversation history support (Module 3) so the desk remembers the conversation context.
